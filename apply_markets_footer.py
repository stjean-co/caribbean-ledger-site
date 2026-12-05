# Adds the standard site footer to the Markets Data page at build time.
# Run from the caribbean-ledger-site folder:  python apply_markets_footer.py
# Safe to run twice. The anchor must occur exactly once; otherwise nothing is written.
import os, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(ROOT, 'build.py')
MARK = '_mdp_out = os.path.join(OUT, "markets-data", "index.html")'
ANCHOR = 'shutil.copytree(_mdp, os.path.join(OUT, "markets-data"), dirs_exist_ok=True)'
BLOCK = (
    '\n'
    '# Markets Data page: the standard site footer replaces its placeholder in the published copy.\n'
    '_mdp_out = os.path.join(OUT, "markets-data", "index.html")\n'
    'if os.path.isfile(_mdp_out):\n'
    '    _mdp_html = open(_mdp_out, encoding="utf-8").read()\n'
    '    if _mdp_html.count("<!--SITE_FOOTER-->") != 1:\n'
    '        raise SystemExit("BUILD REFUSED: footer placeholder missing from markets-data/index.html")\n'
    '    open(_mdp_out, "w", encoding="utf-8").write(_mdp_html.replace("<!--SITE_FOOTER-->", SITE_FOOT))\n'
)

with open(BUILD, encoding='utf-8', newline='') as f:
    build = f.read()
if MARK in build:
    print('Markets footer is already in place. Nothing changed.')
    sys.exit(0)
eol = '\r\n' if '\r\n' in build else '\n'
if build.count(ANCHOR) != 1:
    print('build.py: markets-data copy line found %d times. Nothing changed.' % build.count(ANCHOR))
    sys.exit(1)
i = build.index(ANCHOR) + len(ANCHOR)
build = build[:i] + eol + BLOCK.replace('\n', eol).rstrip(eol) + build[i:]
with open(BUILD, 'w', encoding='utf-8', newline='') as f:
    f.write(build)
print('Markets footer added to the build: the Markets page now ends with the standard site footer.')
