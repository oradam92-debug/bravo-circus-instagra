import sys, json; sys.path.insert(0,'/tmp/sound')
import item, finalize
from specs import SPECS
sel=sys.argv[1].split(','); rows=[]
for sp in SPECS:
    if sp['cid'] not in sel: continue
    out,q=item.run(sp); print(sp['cid'],out,json.dumps(q,ensure_ascii=False),flush=True)
    bad=[k for k,v in [('lufs',abs(q['I']+14)>0.3),('tp',q['tp']>-1.0),('vid',not q['vmd5_same']),('len',abs(q['adur']-(q['adur0'] or q['vdur0']))>0.05),('click',q['click_ratio']>3)] if v]
    if q.get('hit') is not None and (q['hit_offset'] is None or abs(q['hit_offset'])>0.06): bad.append('hit')
    print('CHECK',sp['cid'],bad or 'ok')
    finalize.go({'out':out,'qa':q},sp,rows)
open('/tmp/sound/work/rows.txt','a').write(''.join(r+'\n' for r in rows))
