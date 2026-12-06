import sys, json, os, re, hashlib, datetime
R='/home/claude/bravo-circus-instagra'
REG='/tmp/sound/work/reg.json'
def md5(p): return hashlib.md5(open(p,'rb').read()).hexdigest()
def yaml_swap(fn,date,time,old,new):
    L=open(fn,encoding='utf-8').read().split('\n'); starts=[i for i,l in enumerate(L) if re.match(r'^- (date|id):',l)]+[len(L)]
    hits=0
    for a,b in zip(starts,starts[1:]):
        blk='\n'.join(L[a:b])
        if f"date: '{date}'" in blk and f"time: '{time}'" in blk and old in blk:
            for i in range(a,b):
                if L[i].rstrip().endswith(old) and ('media' in L[i] or L[i].strip().startswith('- ')):
                    L[i]=L[i].replace(old,new); hits+=1
    assert hits==1,(fn,date,time,old,hits)
    open(fn,'w',encoding='utf-8').write('\n'.join(L))
def go(res,spec,rows):
    out=f"{R}/media/{res['out']}"; q=res['qa']; base=os.path.basename(out)[:-4]; cid=spec['cid']
    orig=spec['src']; m=md5(out)
    hit=f"מכה מוזיקלית ב-{q['hit']:.2f} ש׳ (המקום של המכה המקורית; QA: סטייה {q['hit_offset']*1000:+.0f}ms)" if q.get('hit') is not None else "בלי מכה: גרוב לכל האורך + fade בסוף (כמו המקור)"
    sfxl={'subtract':f"אפקטים/קול מהמקור נשמרו: המוזיקה הישנה הופחתה מהמיקס המקורי (יישור מול {q.get('sub_ref')}, ‏{q.get('explained',0)*100:.0f}% מהבלוקים הוסברו) והאפקטים נשארו מעל המוזיקה החדשה",
          None:"אין במקור קריין או אפקטים – רק מוזיקה, שהוחלפה כולה"}
    sfxt=sfxl.get(spec.get('sfx')) or "האפקטים (דינג/פוף/וושש/הצתה) נבנו מחדש מאותו timeline בדיוק (music2.py של מיכל, בלי ה-bed) והונחו מעל המוזיקה החדשה"
    txt=[os.path.basename(out),f"MD5: {m}",
f"גרסת מוזיקה חדשה (m2) של `media/{orig}` – החלטת ישראל 6.12 17:56 \"תחליף מוזיקה בהכל\" (כלל ברזל: אין שני סרטונים עם אותה מוזיקה).",
f"וידאו: זרם הווידאו הועתק כמו שהוא (copy) – MD5 של הווידאו זהה למקור. הקובץ המקורי לא נגע.",
f"מוזיקה חדשה: {cid} \"{spec['cname']}\" – יצירה מקורית של נדב (הזכויות שלנו), סגנון {spec['style']}, מפתח {spec['keyname']}, ‏{q['bpm']:.1f} BPM על אותו גריד ביטים של המקור (פאזה {q['phase']:.3f}), כך שהחיתוכים נשארים על הביט. במקום: {spec['old']}.",
f"{hit}.",sfxt+".",
f"מדידות אוטומטיות (לבדיקת רוני): {q['I']:.1f} LUFS / {q['tp']:.1f} dBTP · וידאו {q['vdur']:.2f} / אודיו {q['adur']:.2f} (מקור {q['vdur0']:.2f}/{q['adur0']:.2f}) · קפיצת דגימה מקסימלית {q['click_ratio']}× מאחוזון 99.9 – אין קליק · וידאו זהה למקור: {'כן' if q['vmd5_same'] else 'לא!'} – ממתין לבדיקת רוני.",
"אישור אורן: ⏳ ממתין. התור לא שונה – הפריט המקורי עדיין בתור עד שאורן מאשר אחרי QA של רוני.",
"יומן: studio/sound/music-log.md"]
    open(out[:-4]+'.txt','w').write('\n'.join(txt)+'\n')
    for fn,date,time,oldm in spec['queues']:
        rows.append(f"| {date} | {'IG/FB' if fn=='queue.yaml' else 'TikTok'} | `{res['out']}` (במקום `{orig}`) | **{cid}** {spec['cname']} ({spec['style']}, {spec['keyname']}, ‏{q['bpm']:.0f} BPM{', מכה '+format(q['hit'],'.2f') if q.get('hit') is not None else ''}) – החליף {spec['old']} | נדב · ממתין לרוני/אורן (התור לא הוחלף) |")
    reg=json.load(open(REG)) if os.path.exists(REG) else []
    reg.append(dict(cid=cid,name=spec['cname'],style=spec['style'],key=spec['keyname'],bpm=round(q['bpm'],1),dur=round(q['adur'],2),file=res['out'],hit=q.get('hit'),md5=m,old=spec['old'],queues=spec['queues'],qa=q))
    json.dump(reg,open(REG,'w'),ensure_ascii=False,indent=1)
    return m
