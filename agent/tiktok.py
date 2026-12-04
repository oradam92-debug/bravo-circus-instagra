"""TikTok via Buffer (official TikTok partner) – GraphQL API at api.buffer.com.

The agent never talks to TikTok directly: it hands each approved post to Buffer
with an exact publish time, and Buffer publishes it publicly to @circusbravo.
Free Buffer plan: up to 10 scheduled posts per channel at a time, so we only
hand over posts that are due within the next TIKTOK_HORIZON_HOURS.
"""
from __future__ import annotations

import datetime as dt
import logging
import os
from pathlib import Path
from zoneinfo import ZoneInfo

import requests
import yaml

from .config import ROOT

log = logging.getLogger("tiktok")
API = "https://api.buffer.com"
TIKTOK_FILE = ROOT / "content" / "tiktok.yaml"
MAX_QUEUED = 10  # Buffer free plan limit per channel
BANNED = ("₪", "קוד הנחה", "קופון", "הנחה")  # user rule: no prices, no discount codes


class BufferError(RuntimeError):
    pass


class Buffer:
    def __init__(self, api_key: str):
        self.h = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}

    def gql(self, query: str, variables: dict | None = None) -> dict:
        r = requests.post(API, headers=self.h, json={"query": query, "variables": variables or {}}, timeout=90)
        try:
            data = r.json()
        except ValueError:
            raise BufferError(f"HTTP {r.status_code}: {r.text[:300]}")
        if data.get("errors"):
            raise BufferError("; ".join(e.get("message", str(e)) for e in data["errors"]))
        return data["data"]

    def tiktok_channel(self) -> dict:
        orgs = self.gql("query { account { organizations { id name } } }")["account"]["organizations"]
        for org in orgs:
            chans = self.gql("query($i: ChannelsInput!) { channels(input: $i) { id name service } }",
                             {"i": {"organizationId": org["id"]}})["channels"]
            want = os.getenv("TIKTOK_CHANNEL_NAME", "circusbravo").lower().lstrip("@")
            for c in chans:
                # several TikTok channels can share this Buffer org (e.g. wipark_isr) –
                # only ever post to the circus channel, matched by name
                if c["service"].lower() == "tiktok" and c.get("name", "").lower().lstrip("@") == want:
                    return {**c, "org": org["id"]}
        raise BufferError("לא נמצא ערוץ הטיקטוק @circusbravo ב-Buffer – לא מתזמנים כלום")

    def scheduled_count(self, org: str, channel: str) -> int:
        q = """query($i: PostsInput!) { posts(input: $i, first: 50) { edges { node { id status } } } }"""
        try:
            d = self.gql(q, {"i": {"organizationId": org, "filter": {"channelIds": [channel], "status": ["scheduled"]}}})
            return len(d["posts"]["edges"])
        except BufferError as e:  # schema drift – don't block publishing on a count
            log.warning("could not count scheduled posts: %s", e)
            return 0

    def schedule_video(self, channel: str, text: str, video_url: str, due: dt.datetime, ai: bool, cover_ms: int = 1500) -> tuple[str, bool]:
        """Returns (post_id, ai_flag_applied)."""
        mutation = """mutation($input: CreatePostInput!) { createPost(input: $input) {
            ... on PostActionSuccess { post { id dueAt } }
            ... on MutationError { message } } }"""
        base = {
            "text": text, "channelId": channel, "schedulingType": "automatic",
            "mode": "customScheduled", "dueAt": due.astimezone(dt.timezone.utc).isoformat().replace("+00:00", "Z"),
            "assets": [{"video": {"url": video_url, "metadata": {"thumbnailOffset": int(cover_ms)}}}],
        }
        attempts = [({**base, "metadata": {"tiktok": {"isAiGenerated": True}}}, True)] if ai else []
        attempts.append((base, False))
        last = None
        for inp, flag in attempts:
            try:
                res = self.gql(mutation, {"input": inp})["createPost"]
            except BufferError as e:
                last = e
                if flag:
                    log.warning("AI-label field rejected, retrying without it: %s", e)
                    continue
                raise
            if res.get("post"):
                return res["post"]["id"], flag
            raise BufferError(res.get("message", "createPost failed"))
        raise last or BufferError("createPost failed")


def load() -> list[dict]:
    if not TIKTOK_FILE.exists():
        return []
    return (yaml.safe_load(TIKTOK_FILE.read_text(encoding="utf-8")) or {}).get("posts", [])


def save(posts: list[dict]) -> None:
    header = ("# תור הטיקטוק של @circusbravo (מתפרסם דרך Buffer).\n"
              "# approved: true -> הסוכן מתזמן ב-Buffer לתאריך ולשעה. approved: false -> טיוטה.\n"
              "# כל קובץ media מופיע פעם אחת בלבד. בלי מחירים ובלי קודי הנחה.\n")
    TIKTOK_FILE.write_text(header + yaml.safe_dump({"posts": posts}, allow_unicode=True, sort_keys=False, width=1000),
                           encoding="utf-8")


def validate(posts: list[dict]) -> list[str]:
    errs, seen, seen_cover = [], {}, {}
    for p in posts:
        m = p.get("media")
        if p.get("status") == "withdrawn" and not p.get("buffer_id"):
            continue
        if m in seen:
            errs.append(f"{p.get('id')}: הקובץ {m} כבר משמש את {seen[m]}")
        seen[m] = p.get("id")
        if not (ROOT / "media" / m).exists():
            errs.append(f"{p.get('id')}: חסר קובץ media/{m}")
        key = (p.get("cover_group") or p.get("media"), p.get("cover_ms", 1500))
        if p.get("status") != "withdrawn" and p.get("cover_group"):
            if key in seen_cover:
                errs.append(f"{p.get('id')}: תמונת שער כמו {seen_cover[key]} – ייראה כפול בעמוד")
            seen_cover[key] = p.get("id")
        if any(b in p.get("caption", "") for b in BANNED):
            errs.append(f"{p.get('id')}: בכיתוב יש מחיר/הנחה")
    return errs


def sync(cfg, notify) -> None:
    """Hand approved, due-soon TikTok posts to Buffer. Idempotent (buffer_id is saved)."""
    posts = load()
    errs = validate(posts)
    if errs:
        raise SystemExit("שגיאות בתור הטיקטוק:\n" + "\n".join(errs))
    tz = ZoneInfo(cfg.timezone)
    now = dt.datetime.now(tz)
    horizon = now + dt.timedelta(hours=float(os.getenv("TIKTOK_HORIZON_HOURS", "72")))
    todo = []
    for p in posts:
        if not p.get("approved") or p.get("buffer_id") or p.get("status") in {"scheduled", "published", "withdrawn"}:
            continue
        due = dt.datetime.fromisoformat(f"{p['date']}T{p.get('time', '12:00')}").replace(tzinfo=tz)
        if due <= horizon:
            todo.append((due, p))
    todo.sort(key=lambda t: t[0])
    if not todo:
        print("אין פוסטי טיקטוק לתזמון כרגע.")
        return
    if os.getenv("TIKTOK_DRY_RUN", "false").lower() == "true":
        for due, p in todo:
            print(f"[DRY RUN] היה מתוזמן {due:%d.%m %H:%M}: {p['id']}")
        return
    key = os.getenv("BUFFER_API_KEY", "")
    if not key:
        raise SystemExit("חסר הסוד BUFFER_API_KEY")
    buf = Buffer(key)
    ch = buf.tiktok_channel()
    room = MAX_QUEUED - buf.scheduled_count(ch["org"], ch["id"])
    lines, slot = [], now + dt.timedelta(minutes=10)
    for due, p in todo:
        if room <= 0:
            lines.append(f"- ⏸️ התור ב-Buffer מלא (10). {p['id']} יתוזמן בהרצה הבאה.")
            break
        if due < slot:  # missed / immediate posts: spread a few minutes apart
            due, slot = slot, slot + dt.timedelta(minutes=4)
        url = f"{cfg.media_base_url}/{p['media']}"
        try:
            pid, ai_ok = buf.schedule_video(ch["id"], p["caption"], url, due, p.get("ai", True), p.get("cover_ms", 1500))
        except BufferError as e:
            lines.append(f"- ❌ {p['id']}: {e}")
            continue
        p.update(buffer_id=pid, status="scheduled", scheduled_for=due.strftime("%Y-%m-%d %H:%M"))
        if p.get("ai", True) and not ai_ok:
            p["ai_label"] = "missing"
        room -= 1
        lines.append(f"- ✅ טיקטוק {due:%d.%m %H:%M} – {p['id']}"
                     + ("" if ai_ok or not p.get("ai", True) else " (⚠️ תווית AI לא נתמכה ב-API – לסמן באפליקציה)"))
        save(posts)
    print("\n".join(lines))
    notify(cfg, ["### טיקטוק – תוזמן ב-Buffer", *lines])


def cleanup(cfg, notify) -> None:
    """Delete from Buffer: withdrawn posts, and caption-less posts the agent did not create."""
    key = os.getenv("BUFFER_API_KEY", "")
    if not key:
        raise SystemExit("חסר הסוד BUFFER_API_KEY")
    buf = Buffer(key)
    ch = buf.tiktok_channel()
    posts = load()
    ours = {p.get("buffer_id") for p in posts if p.get("buffer_id") and p.get("status") != "withdrawn"}
    withdrawn = {p.get("buffer_id"): p for p in posts if p.get("buffer_id") and p.get("status") == "withdrawn"}
    q = """query($i: PostsInput!) { posts(input: $i, first: 50) { edges { node { id text dueAt status } } } }"""
    nodes = [e["node"] for e in buf.gql(q, {"i": {"organizationId": ch["org"],
             "filter": {"channelIds": [ch["id"]], "status": ["scheduled"]}}})["posts"]["edges"]]
    lines = []
    for n in nodes:
        # כל פוסט מתוזמן שלא רשום אצלנו בתור (כולל כפילויות שנוצרו כשהשמירה נכשלה) – נמחק
        if n["id"] in ours:
            continue
        d = buf.gql("""mutation($i: DeletePostInput!) { deletePost(input: $i) {
                       ... on DeletePostSuccess { __typename } ... on VoidMutationError { message } } }""",
                    {"i": {"id": n["id"]}})["deletePost"]
        ok = d.get("__typename") == "DeletePostSuccess"
        if ok and n["id"] in withdrawn:
            withdrawn[n["id"]]["buffer_id"] = None
        lines.append(f"- {'🗑️ נמחק' if ok else '❌ לא נמחק'} פוסט שתוזמן ל-{n.get('dueAt')} ({n['id']}) {d.get('message','')}")
    save(posts)
    print("\n".join(lines) or "לא נמצאו פוסטים מיותרים.")
    print(f"נשארו מתוזמנים: {len(nodes) - sum('נמחק' in l and '❌' not in l for l in lines)}")
    if lines:
        notify(cfg, ["### טיקטוק – ניקוי Buffer", *lines])


def check(cfg) -> None:
    key = os.getenv("BUFFER_API_KEY", "")
    if not key:
        raise SystemExit("חסר הסוד BUFFER_API_KEY")
    buf = Buffer(key)
    ch = buf.tiktok_channel()
    print(f"Buffer OK – ערוץ טיקטוק: {ch['name']} ({ch['id']}), מתוזמנים כרגע: {buf.scheduled_count(ch['org'], ch['id'])}")
    try:
        t = buf.gql('query { __type(name: "PostInputMetaData") { inputFields { name } } }')["__type"]
        print("שדות metadata:", [f["name"] for f in (t or {}).get("inputFields") or []])
    except BufferError as e:
        print("introspection:", e)
    errs = validate(load())
    print("תור טיקטוק תקין" if not errs else "\n".join(errs))
    q = """query($i: PostsInput!) { posts(input: $i, first: 50) { edges { node { id text dueAt status error { message } } } } }"""
    for st in ("sent", "error", "sending", "scheduled"):
        try:
            nodes = [e["node"] for e in buf.gql(q, {"i": {"organizationId": ch["org"],
                     "filter": {"channelIds": [ch["id"]], "status": [st]}}})["posts"]["edges"]]
        except BufferError as e:
            print(st, "?", e); continue
        for n in nodes:
            err = (n.get("error") or {}).get("message", "")
            print(f"STATUS {st} | {n.get('dueAt')} | {(n.get('text') or '')[:40]} | {err}")
