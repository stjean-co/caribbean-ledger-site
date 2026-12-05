# Bumps the Ledger TV cache version that the home page uses to load the TV page,
# so visitors (and the Ledger TV promo) get the new schedule instead of an older cached copy.
import sys

PATH = 'app/index.html'
OLD = 'ledger-tv.html?v=20261113c'
NEW = 'ledger-tv.html?v=20261205a'

with open(PATH, encoding='utf-8', newline='') as f:
    s = f.read()

if NEW in s and OLD not in s:
    print('Already applied.')
    sys.exit(0)

n = s.count(OLD)
if n != 1:
    sys.exit(f'Expected 1 match, found {n}. Nothing was changed.')

s = s.replace(OLD, NEW)
with open(PATH, 'w', encoding='utf-8', newline='') as f:
    f.write(s)
print('Updated the Ledger TV cache version in app/index.html.')
