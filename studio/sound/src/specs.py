K={60:'C',61:'C#',62:'D',63:'Eb',64:'E',65:'F',66:'F#',67:'G',68:'Ab',69:'A',70:'Bb',71:'B'}
def S(cid,cname,src,style,key,seed,queues,old,mode='maj',**kw):
    d=dict(cid=cid,cname=cname,src=src,style=style,key=key,seed=seed,queues=queues,old=old,mode=mode,keyname=K[key]+(' מינור' if mode=='min' else (' פריגיש' if mode=='frey' else ' מז׳ור')))
    d.update(kw); return d
Q='queue.yaml'; T='tiktok.yaml'
SPECS=[
S('C09','קליופה – ואלס קרקס','real/2026-12-06-19-story-v3.mp4','calliope',62,11,[(Q,'2026-12-06','19:00','real/2026-12-06-19-story-v3.mp4')],'V2 (v01 19.6–25.6)',hit=None),
S('C10','נבל ומיתרים – רשת באוויר','incoming/2026-12-02_meet-cast-net.mp4','harp6',63,12,[(T,'2026-12-06','21:30','incoming/2026-12-02_meet-cast-net.mp4')],'V3 הרמוני מואט ×0.55 + V9 אקורד הסיום',half=True,hit=11.75),
S('C11','מרימבה בוקר','real/2026-12-07-09-story-v2.mp4','marimba',65,13,[(Q,'2026-12-07','09:00','real/2026-12-07-09-story-v2.mp4')],'V2 (v01 19.6–25.6)',hit=None),
S('C12','פיציקטו רמזים','incoming/2026-12-06_gift-hints-v2.mp4','pizz',60,14,[(T,'2026-12-07','11:00','incoming/2026-12-06_gift-hints-v2.mp4'),(Q,'2026-12-08','13:00','incoming/2026-12-06_gift-hints-v2.mp4')],'V4/V5 (v01 34.1–42.1)',sfx='subtract'),
S('C13','מיתרים דוהרים','tiktok/real/guess-socks.mp4','strings16',62,15,[(T,'2026-12-07','13:00','tiktok/real/guess-socks.mp4')],'V6–V8 (v01 44.0–51.0)',mode='min',bpm=139.67,hit=None),
S('C14','צ׳לסטה – פוסטר איטי','incoming/2026-12-07_candle-night-4-v2.mp4','celesta',69,16,[(Q,'2026-12-07','16:00','incoming/2026-12-07_candle-night-4-v2.mp4'),(T,'2026-12-07','16:00','incoming/2026-12-07_candle-night-4-v2.mp4')],'V1 + V7–V9 מואטים ×0.8',sfx='raw:/tmp/rs/n4_sfx.wav',bedraw='/tmp/rs/n4_bed.wav',hit=10.48),
]
SPECS+=[
S('C15','גיטרה ומחיאות','real/2026-12-07-19-story-1-v3.mp4','guitar',67,21,[(Q,'2026-12-07','19:00','real/2026-12-07-19-story-1-v3.mp4')],'V2 (v01 19.6–25.6)',hit=None),
S('C16','פאנק קלאבינט','real/2026-12-07-19-story-2-v3.mp4','funk',64,22,[(Q,'2026-12-07','19:01','real/2026-12-07-19-story-2-v3.mp4')],'V2 (v01 19.6–25.6)',mode='min',hit=None),
S('C17','פסנתר פופ – פרטים קטנים','incoming/2026-12-01_one-frame-3-details.mp4','piano_pop',63,23,[(Q,'2026-12-07','20:30','incoming/2026-12-01_one-frame-3-details.mp4'),(T,'2026-12-12','08:00','incoming/2026-12-01_one-frame-3-details.mp4')],'P1–P3 (פרומו 3.0–18.0)',sfx='subtract',hit=None),
S('C18','מארש שלוש קפיצות','incoming/2026-12-03_three-jumps-split.mp4','march',70,24,[(T,'2026-12-07','21:00','incoming/2026-12-03_three-jumps-split.mp4')],'V2 מואץ ×1.06 + V9',sfx='hits3j',hit='last_sfx_hit'),
S('C19','צ׳יפטיון 8-ביט','real/2026-12-08-09-story-v2.mp4','chip',60,25,[(Q,'2026-12-08','09:00','real/2026-12-08-09-story-v2.mp4')],'V2 (v01 19.6–25.6)',hit=None),
S('C20','פנפרה 10/10','incoming/2026-12-03_tt-ten-of-ten.mp4','fanfare',65,26,[(T,'2026-12-08','10:30','incoming/2026-12-03_tt-ten-of-ten.mp4')],'V2 + V9 (מכת הסיום)'),
S('C21','ויברפון – שאלה ותשובה','incoming/2026-12-01_reply-age.mp4','vibes',70,27,[(T,'2026-12-08','13:00','incoming/2026-12-01_reply-age.mp4')],'P4–P6 (פרומו 24.0–31.0)',sfx='subtract',hit=None),
S('C22','בנג׳ו סטופ-מושן','incoming/2026-12-08_candle-night-5.mp4','banjo',67,28,[(Q,'2026-12-08','16:00','incoming/2026-12-08_candle-night-5.mp4'),(T,'2026-12-08','16:00','incoming/2026-12-08_candle-night-5.mp4')],'V2–V5 מואץ ×1.06',sfx='raw:/tmp/rs/n5_sfx.wav',bedraw='/tmp/rs/n5_bed.wav',hit=13.259,bpm=148.05),
S('C23','סינת׳-פופ – רק בני אדם','incoming/2026-12-05_only-humans.mp4','synthpop',69,29,[(T,'2026-12-08','18:30','incoming/2026-12-05_only-humans.mp4')],'V5–V7 (v01 39.0–47.0)',mode='min',hit=None,bpm=139.67),
S('C24','תופי פלדה','real/2026-12-08-19-story-v3.mp4','steel',68,30,[(Q,'2026-12-08','19:00','real/2026-12-08-19-story-v3.mp4')],'V2 (v01 19.6–25.6)',hit=None),
S('C25','מקהלה ופעמונים – רצועות','incoming/2026-12-02_meet-cast-straps.mp4','choir',60,31,[(Q,'2026-12-08','20:00','incoming/2026-12-02_meet-cast-straps.mp4')],'V5 הרמוני מואט ×0.55 + V9 אקורד',half=True,hit=11.78),
S('C26','קופסת נגינה 4/4 – אחינומי','incoming/2026-12-02_meet-cast-ahinoam.mp4','musicbox4',64,32,[(T,'2026-12-08','21:30','incoming/2026-12-02_meet-cast-ahinoam.mp4'),(Q,'2026-12-09','20:30','incoming/2026-12-02_meet-cast-ahinoam.mp4')],'V1 מואט ×0.28 + V9 אקורד',half=True,hit=13.2),
S('C27','טנגו','real/2026-12-09-08-story-v3.mp4','tango',62,33,[(Q,'2026-12-09','09:00','real/2026-12-09-08-story-v3.mp4')],'V2 (v01 19.6–25.6)',mode='min',hit=None),
S('C28','פסנתר פופ – פרלקסה','tiktok/real/parallax.mp4','piano_pop',69,34,[(T,'2026-12-09','13:00','tiktok/real/parallax.mp4')],'V2–V4 (v01 23.5–33.5)',hit=None),
S('C29','ניצוצות חלומיים – נר 6','incoming/2026-12-09_candle-night-6.mp4','shimmer',62,35,[(Q,'2026-12-09','16:00','incoming/2026-12-09_candle-night-6.mp4'),(T,'2026-12-09','16:00','incoming/2026-12-09_candle-night-6.mp4')],'V2–V3 הרמוני מואט ×0.85',sfx='raw:/tmp/rs/n6_sfx.wav',bedraw='/tmp/rs/n6_bed.wav',half=True,hit=10.8),
S('C30','מוזט – אקורדיון','real/2026-12-10-09-story-v2.mp4','musette',60,36,[(Q,'2026-12-10','09:00','real/2026-12-10-09-story-v2.mp4')],'V2 (v01 19.6–25.6)',hit=None),
S('C31','כליזמר חנוכה','incoming/2026-12-01_spot-the-difference-2.mp4','klezmer',62,37,[(Q,'2026-12-10','13:00','incoming/2026-12-01_spot-the-difference-2.mp4')],'P2–P3 (פרומו 9.0–23.0)',mode='frey',sfx='subtract',hit=None),
S('C32','מרימבה – גלריה','incoming/2026-12-01_phone-gallery.mp4','marimba',70,38,[(T,'2026-12-10','13:00','incoming/2026-12-01_phone-gallery.mp4')],'P3 (פרומו 14.0–22.0)',sfx='subtract',hit=None),
S('C33','אפי – שבעה רגעי שיא','incoming/2026-12-10_candle-night-7.mp4','epic',62,39,[(Q,'2026-12-10','16:00','incoming/2026-12-10_candle-night-7.mp4'),(T,'2026-12-10','16:00','incoming/2026-12-10_candle-night-7.mp4')],'V4–V8 (v01 33.0–52.3, פתוח/עמום)',mode='min',sfx='raw:/tmp/rs/n7_sfx.wav',bedraw='/tmp/rs/n7_bed.wav',hit=12.52),
S('C34','פיציקטו ערב','real/2026-12-10-19-story-v2.mp4','pizz',67,40,[(Q,'2026-12-10','19:00','real/2026-12-10-19-story-v2.mp4')],'V2 (v01 19.6–25.6)',hit=None),
S('C35','חיג׳אז – מאחורי הקלעים','incoming/2026-12-01_backstage-imagined.mp4','hijaz',62,41,[(Q,'2026-12-10','20:30','incoming/2026-12-01_backstage-imagined.mp4')],'P3–P4 (פרומו 14.0–27.0)',sfx='subtract',hit=None),
S('C36','ויברפון בוקר','real/2026-12-11-08-story-v3.mp4','vibes',65,42,[(Q,'2026-12-11','08:30','real/2026-12-11-08-story-v3.mp4')],'V2 (v01 19.6–25.6)',hit=None),
S('C37','גיטרה – כמה זמן המופע','incoming/2026-12-01_reply-length.mp4','guitar',62,43,[(Q,'2026-12-11','12:00','incoming/2026-12-01_reply-length.mp4'),(T,'2026-12-12','17:00','incoming/2026-12-01_reply-length.mp4')],'P1–P2 (פרומו 3.0–11.0)',sfx='subtract',hit=None),
S('C38','קליופה – מצאו הבדלים','incoming/2026-12-01_spot-the-difference-1.mp4','calliope',67,44,[(T,'2026-12-11','13:00','incoming/2026-12-01_spot-the-difference-1.mp4')],'P3–P6 (פרומו 20.0–31.0)',sfx='subtract',hit=None),
S('C39','מיתרים חגיגיים – נר 8','incoming/2026-12-11_candle-night-8.mp4','strings16',67,45,[(Q,'2026-12-11','15:15','incoming/2026-12-11_candle-night-8.mp4'),(T,'2026-12-11','15:15','incoming/2026-12-11_candle-night-8.mp4')],'V3–V5 (v01 24.85–40.4)',sfx='raw:/tmp/rs/n8_sfx.wav',bedraw='/tmp/rs/n8_bed.wav',hit=10.442),
S('C40','מרימבה שבת','real/2026-12-12-08-story-v3.mp4','marimba',62,46,[(Q,'2026-12-12','08:00','real/2026-12-12-08-story-v3.mp4')],'V2 (v01 19.6–25.6)',hit=None),
S('C41','פאנק סיכום','real/2026-12-12-0830-recap.mp4','funk',69,47,[(Q,'2026-12-12','08:30','real/2026-12-12-0830-recap.mp4')],'V2–V5 + V9 (v01 19.6–37.6 + 55.7)',hit=17.12),
]
