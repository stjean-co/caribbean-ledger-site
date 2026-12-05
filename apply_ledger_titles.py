# Sets Fletcher St. Jean's title to Chief Executive on the Caribbean Ledger site
# (TV promo, author title, author bio). Leaves published article bylines unchanged.
# Run from the repo root. Idempotent.
import os, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(ROOT, 'app', 'index.html')

with open(PATH, encoding='utf-8') as f:
    s = f.read()

if '<div class="r">Chief Executive &middot; The Caribbean Ledger</div>' in s:
    print('Already applied. No changes made.')
    sys.exit(0)

def rep(old, new, count, label):
    global s
    c = s.count(old)
    assert c == count, f'{label}: found {c}, expected {count}'
    s = s.replace(old, new)
    print('ok:', label, c)

rep('<div class="r">Publisher &middot; The Caribbean Ledger</div>',
    '<div class="r">Chief Executive &middot; The Caribbean Ledger</div>', 1, 'TV promo title')
rep("return 'Publisher and Chief Executive';", "return 'Chief Executive';", 1, 'author title')
n = s.count('the founder and publisher of The Caribbean Ledger')
assert n >= 1, 'author bio not found'
s = s.replace('the founder and publisher of The Caribbean Ledger', 'the founder and Chief Executive of The Caribbean Ledger')
print('ok: author bio', n)

with open(PATH, 'w', encoding='utf-8', newline='') as f:
    f.write(s)
print('Done.')
