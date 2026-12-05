# Connects the Markets Data page to the live site.
#  1. build.py copies markets-data/ to dist/markets-data/ on every build.
#  2. The Markets tab in app/index.html opens /markets-data/ instead of the old embedded page.
# Run from the caribbean-ledger-site folder:  python apply_markets_route.py
# Safe to run twice. Each anchor must occur exactly once; otherwise nothing is written.
import os, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(ROOT, 'build.py')
APP = os.path.join(ROOT, 'app', 'index.html')

BUILD_MARK = '_mdp = os.path.join(ROOT, "markets-data")'
BUILD_ANCHOR = 'shutil.copytree(_wxsky, os.path.join(OUT, "wxsky"), dirs_exist_ok=True)\n'
BUILD_BLOCK = (
    '\n'
    '# Markets Data page (markets-data/index.html, built from the SJMM feed): published as dist/markets-data/\n'
    '_mdp = os.path.join(ROOT, "markets-data")\n'
    'if os.path.isdir(_mdp):\n'
    '    shutil.copytree(_mdp, os.path.join(OUT, "markets-data"), dirs_exist_ok=True)\n'
)

APP_MARK = "location.href='markets-data/'"
APP_ANCHOR = 'function marketsView(tabKey){'
APP_LINE = "  if(tabKey==='markets'||tabKey==='mk_terminal'){ location.href='markets-data/'; return ''; }"

def read(p):
    with open(p, encoding='utf-8', newline='') as f:
        return f.read()

def write(p, s):
    with open(p, 'w', encoding='utf-8', newline='') as f:
        f.write(s)

def fail(msg):
    print(msg + ' Nothing changed.')
    sys.exit(1)

build = read(BUILD)
app = read(APP)
need_build = BUILD_MARK not in build
need_app = APP_MARK not in app

if not need_build and not need_app:
    print('Markets route is already in place. Nothing changed.')
    sys.exit(0)

if need_build:
    eol = '\r\n' if '\r\n' in build else '\n'
    anchor = BUILD_ANCHOR.replace('\n', eol)
    if build.count(anchor) != 1:
        fail('build.py: wxsky copy line found %d times.' % build.count(anchor))
    build = build.replace(anchor, anchor + BUILD_BLOCK.replace('\n', eol), 1)

if need_app:
    eol = '\r\n' if '\r\n' in app else '\n'
    if app.count(APP_ANCHOR + eol) != 1 and app.count(APP_ANCHOR + '\n') != 1 and app.count(APP_ANCHOR) != 1:
        fail('app/index.html: marketsView function found %d times.' % app.count(APP_ANCHOR))
    if app.count(APP_ANCHOR) != 1:
        fail('app/index.html: marketsView function found %d times.' % app.count(APP_ANCHOR))
    app = app.replace(APP_ANCHOR, APP_ANCHOR + eol + APP_LINE, 1)

if need_build:
    write(BUILD, build)
if need_app:
    write(APP, app)
print('Markets route connected: build.py publishes markets-data/, and the Markets tab opens /markets-data/.')
