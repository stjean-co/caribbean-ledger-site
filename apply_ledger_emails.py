# Points the privacy and legal contact addresses on the Ledger site to info@caribbeanledger.com,
# since privacy@ and legal@ are not monitored mailboxes. Run from the repo root. Idempotent.
import os, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(ROOT, 'app', 'index.html')

with open(PATH, encoding='utf-8') as f:
    s = f.read()

if 'privacy@caribbeanledger.com' not in s and 'legal@caribbeanledger.com' not in s:
    print('Already applied. No changes made.')
    sys.exit(0)

for old, new in [('privacy@caribbeanledger.com', 'info@caribbeanledger.com'),
                 ('legal@caribbeanledger.com', 'info@caribbeanledger.com')]:
    c = s.count(old)
    assert c >= 1, f'{old} not found'
    s = s.replace(old, new)
    print('ok:', old, '->', new, c)

with open(PATH, 'w', encoding='utf-8', newline='') as f:
    f.write(s)
print('Done.')
