# Connects the Markets landing page (dist/markets/) to the build and to the Markets tab.
#  1. build.py runs markets_landing.py just before the topic pages, so the landing page is built from the
#     site's market and economy stories on every build.
#  2. The Markets tab in app/index.html opens /markets/ (the landing page). Markets Data keeps its own route.
# Run from the caribbean-ledger-site folder:  python apply_markets_landing.py
# Safe to run twice. Each anchor must occur exactly once; otherwise nothing is written.
import os, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(ROOT, 'build.py')
APP = os.path.join(ROOT, 'app', 'index.html')

BUILD_MARK = 'markets_landing.py'
BUILD_ANCHOR = 'exec(open(os.path.join(ROOT, "topics_build.py"), encoding="utf-8").read())'
BUILD_LINE = ('# Markets landing page (dist/markets/): built from the site\'s market and economy stories.\n'
              'exec(open(os.path.join(ROOT, "markets_landing.py"), encoding="utf-8").read())\n')

APP_OLD = "  if(tabKey==='markets'||tabKey==='mk_terminal'){ location.href='markets-data/'; return ''; }"
APP_NEW = ("  if(tabKey==='markets'){ location.href='markets/'; return ''; }\n"
           "  if(tabKey==='mk_terminal'){ location.href='markets-data/'; return ''; }")
APP_MARK = "location.href='markets/'"

def read(p):
    with open(p, encoding='utf-8', newline='') as f:
        return f.read()

def write(p, s):
    with open(p, 'w', encoding='utf-8', newline='') as f:
        f.write(s)

def fail(msg):
    print(msg + ' Nothing changed.')
    sys.exit(1)

if not os.path.isfile(os.path.join(ROOT, 'markets_landing.py')):
    fail('markets_landing.py is missing from this folder.')

build = read(BUILD)
app = read(APP)
need_build = BUILD_MARK not in build
need_app = APP_MARK not in app

if not need_build and not need_app:
    print('Markets landing is already connected. Nothing changed.')
    sys.exit(0)

if need_build:
    eol = '\r\n' if '\r\n' in build else '\n'
    if build.count(BUILD_ANCHOR) != 1:
        fail('build.py: topic page line found %d times.' % build.count(BUILD_ANCHOR))
    build = build.replace(BUILD_ANCHOR, BUILD_LINE.replace('\n', eol) + BUILD_ANCHOR, 1)

if need_app:
    eol = '\r\n' if '\r\n' in app else '\n'
    old = APP_OLD
    if app.count(old) != 1:
        fail('app/index.html: Markets route line found %d times.' % app.count(old))
    app = app.replace(old, APP_NEW.replace('\n', eol), 1)

if need_build:
    write(BUILD, build)
if need_app:
    write(APP, app)
print('Markets landing connected: build.py builds markets/, and the Markets tab opens /markets/.')
