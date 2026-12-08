"""Run one OpenMontage tool job inside GitHub Actions (API keys come from repo secrets).

Job file (YAML) – written by the team, committed to studio/openmontage/jobs/:
  tool: video_trimmer            # OpenMontage tool name (see AGENT_GUIDE / provider_menu)
  inputs: {...}                  # tool inputs; paths relative to the bravo repo root
  outputs: [path, ...]           # files the tool writes (relative to repo root) – copied to media/incoming/
  max_usd: 0                     # spending allowed for THIS job (0 = free tools only)
  approved_by: ""                # REQUIRED when max_usd > 0: Israel's approval, e.g. "ישראל 9.12 10:31 – 'מאשר'"
  note: "..."                    # what & why (Hebrew)

Safety: the job is refused if the dry-run estimate > max_usd, if max_usd > OPENMONTAGE_MAX_USD
(repo variable, default 0 = no paid calls at all), or if a paid job has no approved_by.
"""
import json, os, shutil, sys
from pathlib import Path
import yaml

ROOT = Path(os.environ.get("BRAVO_ROOT", ".")).resolve()
OM = Path(os.environ["OPENMONTAGE_DIR"]).resolve()
job_path = ROOT / sys.argv[1]
job = yaml.safe_load(job_path.read_text(encoding="utf-8"))
cap = float(os.environ.get("OPENMONTAGE_MAX_USD") or 0)
max_usd = float(job.get("max_usd") or 0)
result = {"job": str(job_path.relative_to(ROOT)), "tool": job["tool"]}

def done(status, **kw):
    result.update(status=status, **kw)
    out = job_path.with_suffix(".result.json")
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    sys.exit(0 if status == "ok" else 1)

if max_usd > cap:
    done("refused", reason=f"max_usd {max_usd} > OPENMONTAGE_MAX_USD {cap} (ישראל צריך להעלות את התקרה)")
if max_usd > 0 and not str(job.get("approved_by") or "").strip():
    done("refused", reason="paid job without approved_by – needs Israel's explicit approval")

sys.path.insert(0, str(OM)); os.chdir(OM)
from tools.tool_registry import registry  # noqa: E402
registry.discover()
tool = registry.get(job["tool"])
if tool is None:
    done("error", reason=f"unknown tool {job['tool']}")

def absolutize(v):
    if isinstance(v, str) and (v.startswith("media/") or v.startswith("studio/") or v.startswith("out/")):
        return str(ROOT / v)
    if isinstance(v, list): return [absolutize(x) for x in v]
    if isinstance(v, dict): return {k: absolutize(x) for k, x in v.items()}
    return v

inputs = absolutize(job.get("inputs") or {})
for o in job.get("outputs") or []:
    (ROOT / o).parent.mkdir(parents=True, exist_ok=True)
dry = tool.dry_run(inputs)
est = dry.get("estimated_cost_usd")
result["dry_run"] = dry
if dry.get("status") not in (None, "available"):
    done("error", reason=f"tool not available here: {dry.get('status')} (missing key/dependency?)")
if est is None and max_usd == 0:
    done("refused", reason="cost needs a quote and max_usd is 0")
if est is not None and est > max_usd + 1e-9:
    done("refused", reason=f"estimate ${est} > max_usd ${max_usd}")

res = tool.execute(inputs)
data = res.model_dump() if hasattr(res, "model_dump") else getattr(res, "__dict__", {"result": str(res)})
result["tool_result"] = json.loads(json.dumps(data, default=str))
ok = bool(data.get("success", True))
copied = []
for o in job.get("outputs") or []:
    p = ROOT / o
    if p.exists():
        dest = ROOT / "media/incoming" / p.name
        if p.resolve() != dest.resolve():
            shutil.copy2(p, dest)
        copied.append(str(dest.relative_to(ROOT)))
result["copied"] = copied
done("ok" if ok and copied else "error", reason=None if ok and copied else "tool failed or no output")
