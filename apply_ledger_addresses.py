# Replaces email addresses that do not exist with monitored Ledger mailboxes.
# Editorial addresses go to newsroom@, everything else goes to info@. Run from the repo root. Idempotent.
import os, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(ROOT, 'app', 'index.html')

with open(PATH, encoding='utf-8') as f:
    s = f.read()

MAP = {
    'corrections@caribbeanledger.com': 'newsroom@caribbeanledger.com',
    'letters@caribbeanledger.com': 'newsroom@caribbeanledger.com',
    'opinions@caribbeanledger.com': 'newsroom@caribbeanledger.com',
    'feedback@caribbeanledger.com': 'newsroom@caribbeanledger.com',
    'bookings@caribbeanledger.com': 'info@caribbeanledger.com',
    'carnival@caribbeanledger.com': 'info@caribbeanledger.com',
    'dining@caribbeanledger.com': 'info@caribbeanledger.com',
    'employers@caribbeanledger.com': 'info@caribbeanledger.com',
    'festivals@caribbeanledger.com': 'info@caribbeanledger.com',
    'permissions@caribbeanledger.com': 'info@caribbeanledger.com',
    'privacy@caribbeanledger.com': 'info@caribbeanledger.com',
    'legal@caribbeanledger.com': 'info@caribbeanledger.com',
}

if not any(old in s for old in MAP):
    print('Already applied. No changes made.')
    sys.exit(0)

for old, new in MAP.items():
    c = s.count(old)
    if c:
        s = s.replace(old, new)
        print(f'ok: {old} -> {new} ({c})')

with open(PATH, 'w', encoding='utf-8', newline='') as f:
    f.write(s)
print('Done.')
