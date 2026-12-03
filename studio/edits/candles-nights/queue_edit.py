"""אורן/אלון · עריכת תורים לנרות 2–8 – עריכה טקסטואלית (שומרת על פורמט הקובץ), ואז בדיקת YAML.
  python3 queue_edit.py withdraw-ig MEDIA_SUBSTR DATE TIME REASON
  python3 queue_edit.py withdraw-tt ID REASON
  python3 queue_edit.py add-ig  BLOCK_FILE      (בלוק YAML מוכן, מתחיל ב-"- date:")
  python3 queue_edit.py add-tt  BLOCK_FILE      (מתחיל ב-"- id:")
"""
import re, sys, yaml
REPO = '/home/claude/bravo-circus-instagra'
IG, TT = f'{REPO}/content/queue.yaml', f'{REPO}/content/tiktok.yaml'

def blocks(text, head):
    idx = [m.start() for m in re.finditer(rf'^{re.escape(head)}', text, re.M)]
    return idx

def withdraw(path, head, match, reason):
    s = open(path).read(); idx = blocks(s, head) + [len(s)]
    hits = []
    for a, b in zip(idx, idx[1:]):
        blk = s[a:b]
        if match(blk): hits.append((a, b))
    assert len(hits) == 1, f'{len(hits)} matches'
    a, b = hits[0]; blk = s[a:b]
    blk = re.sub(r'^  approved: true$', '  approved: false', blk, flags=re.M)
    if re.search(r'^  status: ', blk, re.M): blk = re.sub(r'^  status: .*$', '  status: withdrawn', blk, count=1, flags=re.M)
    else: blk = re.sub(r'^(  approved: false)$', r'\1\n  status: withdrawn', blk, count=1, flags=re.M)
    assert 'approved: false' in blk
    blk = blk.rstrip('\n') + f'\n  withdrawn_reason: "{reason}"\n'
    s = s[:a] + blk + s[b:]
    open(path, 'w').write(s); yaml.safe_load(open(path)); print('withdrawn in', path)

def add(path, blockfile):
    s = open(path).read().rstrip('\n') + '\n' + open(blockfile).read().rstrip('\n') + '\n'
    open(path, 'w').write(s); yaml.safe_load(open(path)); print('added to', path)

cmd = sys.argv[1]
if cmd == 'withdraw-ig':
    med, date, time, reason = sys.argv[2:6]
    withdraw(IG, '- date:', lambda b: med in b and f"date: '{date}'" in b and f"time: '{time}'" in b, reason)
elif cmd == 'withdraw-tt':
    pid, reason = sys.argv[2:4]
    withdraw(TT, '- id:', lambda b: re.match(rf'- id: {re.escape(pid)}\n', b) is not None, reason)
elif cmd == 'add-ig': add(IG, sys.argv[2])
elif cmd == 'add-tt': add(TT, sys.argv[2])
