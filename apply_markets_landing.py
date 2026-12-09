# Makes the Markets pillar use the same view as the Economy pillar, inside the main site.
#  1. app/index.html: the Markets view is built by economyView (the Economy layout, with the site header,
#     ticker, ad band, thumbnails and right rail), using a Markets story set. Stories come from the site's
#     market and economy sections, so new stories appear automatically.
#  2. build.py no longer builds the separate static Markets page (markets_landing.py), which is retired.
# Run from the caribbean-ledger-site folder:  python apply_markets_landing.py
# Safe to run twice. Each anchor must occur exactly once; otherwise nothing is written.
import os, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(ROOT, 'build.py')
APP = os.path.join(ROOT, 'app', 'index.html')

APP_MARK = "mk_home:{title:'Markets'"

# Each entry: (anchor, replacement). The anchor must occur exactly once in the file.
APP_EDITS = [
    ("var ECON_CFG={",
     "var ECON_CFG={\n"
     "  mk_home:{title:'Markets',eyebrow:'Markets',blurb:'Caribbean exchanges, listed companies, currencies and the money that moves them, from The Caribbean Ledger.',"
     "secs:['Markets','Market','Companies','Finance','Economy'],leftSecs:['Markets','Market','Companies','Finance','Economy'],match:null,src:'markets'},"),
    ("margin-bottom:3px\">Economy</div><h1>",
     "margin-bottom:3px\">'+esc(cfg.eyebrow||'Economy')+'</div><h1>"),
    ("<div class=\"h3-lab\">Latest in Economy</div>",
     "<div class=\"h3-lab\">Latest in '+esc(cfg.eyebrow||'Economy')+'</div>"),
    ("return a&&a.headline&&['Economy','Companies','Finance'].indexOf(a.sec)>=0;})),6);",
     "return a&&a.headline&&(cfg.leftSecs||['Economy','Companies','Finance']).indexOf(a.sec)>=0;})),6);"),
    ("else if(key==='markets'){v.innerHTML=marketsView('markets');try{marketsDataBandDraw();}catch(e){}}",
     "else if(key==='markets'){v.innerHTML=economyView('mk_home');}"),
]

BUILD_BLOCK = (
    '# Markets landing page (dist/markets/): built from the site\'s market and economy stories.\n'
    'exec(open(os.path.join(ROOT, "markets_landing.py"), encoding="utf-8").read())\n'
)

def read(p):
    with open(p, encoding='utf-8', newline='') as f:
        return f.read()

def write(p, s):
    with open(p, 'w', encoding='utf-8', newline='') as f:
        f.write(s)

def fail(msg):
    print(msg + ' Nothing changed.')
    sys.exit(1)

app = read(APP)
build = read(BUILD)
need_app = APP_MARK not in app
need_build = BUILD_BLOCK in build or 'markets_landing.py' in build

if not need_app and not need_build:
    print('Markets pillar is already connected. Nothing changed.')
    sys.exit(0)

if need_app:
    eol = '\r\n' if '\r\n' in app else '\n'
    for anchor, new in APP_EDITS:
        n = app.count(anchor)
        if n != 1:
            fail('app/index.html: an anchor was found %d times (%s).' % (n, anchor[:60]))
        app = app.replace(anchor, new.replace('\n', eol), 1)

if need_build:
    eol = '\r\n' if '\r\n' in build else '\n'
    block = BUILD_BLOCK.replace('\n', eol)
    if build.count(block) == 1:
        build = build.replace(block, '', 1)
    elif build.count('markets_landing.py') == 0:
        pass
    else:
        fail('build.py: the markets_landing block is not in the expected form.')

if need_app:
    write(APP, app)
if need_build:
    write(BUILD, build)
print('Markets pillar connected: Markets now uses the Economy layout inside the site.')
