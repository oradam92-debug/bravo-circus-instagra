"""אלון · בלוקים לתור מתוך ה-.txt של הערב (הכיתובים בסוף הקובץ). Usage: python3 make_blocks.py N DATE TIME MEDIA AI(true/false) IDEA"""
import sys, yaml
N, DATE, TIME, MEDIA, AI, IDEA = sys.argv[1:7]; AI = AI == 'true'
txt = open(f'/home/claude/bravo-circus-instagra/media/{MEDIA[:-4]}.txt').read()
ig = txt.split('כיתוב (אינסטגרם + פייסבוק + סטורי):\n', 1)[1].split('\n\nכיתוב טיקטוק:\n')[0].strip()
tt = txt.split('כיתוב טיקטוק:\n', 1)[1].strip()
dump = lambda o: yaml.safe_dump(o, allow_unicode=True, sort_keys=False, width=10000)
open(f'/tmp/candles/ig_n{N}.yaml', 'w').write(dump([{'date': DATE, 'time': TIME, 'media': [MEDIA], 'caption': ig, 'idea': IDEA,
                                                      'approved': True, 'ai_generated': AI}]))
open(f'/tmp/candles/tt_n{N}.yaml', 'w').write(dump([{'id': f'candle-night-{N}', 'date': DATE, 'time': TIME, 'media': MEDIA, 'caption': tt, 'ai': AI,
                                                      'approved': True, 'buffer_id': None, 'status': 'pending',
                                                      'source': IDEA, 'review': 'אושר ע"י אורן (סמכות תור + הוראת ישראל 3.12 "כל נר סרטון חדש") אחרי רוני והדס'}]))
print(open(f'/tmp/candles/ig_n{N}.yaml').read()[:300]); print(open(f'/tmp/candles/tt_n{N}.yaml').read())
