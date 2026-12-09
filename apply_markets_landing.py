# Makes Markets use the same pillar view as Economy, inside the main site.
#  - Markets articles use the Economy layout: bronze lead, thumbnail rows, "Most Read" rail.
#  - Under the Markets title there are exactly two links: Markets and Markets Data.
#  - The Markets sub-pillars (Equities, Bonds and Debt, Currencies, Central Banks) are removed from the header.
#  - build.py no longer builds the retired standalone Markets page (markets_landing.py).
# Run from the caribbean-ledger-site folder:  python apply_markets_landing.py
# Safe to run any number of times, on the original site file or on one that already has an earlier version of this patch.
import os, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(ROOT, 'build.py')
APP = os.path.join(ROOT, 'app', 'index.html')

# (alternatives, replacement). The replacement is skipped when already present.
# Exactly one alternative must occur once in the file; otherwise nothing is written.
APP_EDITS = [
    # Markets route: the Economy-format pillar view.
    ([
        "else if(key==='markets'){v.innerHTML=marketsView('markets');try{marketsDataBandDraw();}catch(e){}}",
        "else if(key==='markets'){v.innerHTML=economyView('mk_home');}",
    ], "else if(key==='markets'){v.innerHTML=landView('markets');}"),

    # Markets layout config (title, description), next to Economy's.
    (["economy:{t:'Economy',d:"],
     "markets:{t:'Markets',d:'Caribbean exchanges, listed companies, currencies and the money that moves them, from The Caribbean Ledger.',subs:[]},\n  economy:{t:'Economy',d:"),

    # Markets stories: market, companies, finance and economy sections.
    (["  else if(key==='companies') items=bySec('Companies');"],
     "  else if(key==='companies') items=bySec('Companies');\n  else if(key==='markets') items=[].concat(bySec('Markets'),bySec('Market'),bySec('Companies'),bySec('Finance'),bySec('Economy'));"),

    # Same layout as Economy: bronze lead and thumbnail rows.
    (["else if(['economy','policy','global'].indexOf(key)>=0) body=pillarMkLayout(key,items,L);"],
     "else if(['economy','policy','global','markets'].indexOf(key)>=0) body=pillarMkLayout(key,items,L);"),
    (["var PL_RAIL={economy:'Most Read',"],
     "var PL_RAIL={markets:'Most Read',economy:'Most Read',"),

    # Under the Markets title: two links only.
    (["  const _gtabs=(key==='global')?globalTabs('global'):"],
     "  const _gtabs=(key==='markets')?marketsTwoTabs():(key==='global')?globalTabs('global'):"),
    (["function economyTabs(active){"],
     "function marketsTwoTabs(){\n"
     "  var tabs=[['markets','Markets'],['mk_terminal','Markets Data']];\n"
     "  return '<div class=\"lifetabs\">'+tabs.map(function(t){return '<a class=\"'+(t[0]==='markets'?'on':'')+'\" onclick=\"go(&#39;'+t[0]+'&#39;)\">'+esc(t[1])+'</a>';}).join('')+'</div>';\n"
     "}\n"
     "function economyTabs(active){"),

    # Header: keep the full pillar bar on Markets, as on Economy.
    (["function mkTopNav(key){\n  var nav="],
     "function mkTopNav(key){\n  return; // Markets uses the same header as Economy\n  var nav="),

    # Rail and cross-links: same as Economy.
    (["'subscribe','economy','policy','global'].includes(key)"],
     "'subscribe','economy','policy','global','markets'].includes(key)"),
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
eol = '\r\n' if '\r\n' in app else '\n'

todo = []
for alts, new in APP_EDITS:
    new_e = new.replace('\n', eol)
    if new_e in app:
        continue  # already in place
    hits = [a.replace('\n', eol) for a in alts if app.count(a.replace('\n', eol)) == 1]
    if len(hits) != 1:
        fail('app/index.html: could not find exactly one place to edit (%s).' % alts[0][:60])
    todo.append((hits[0], new))

for old, new in todo:
    app = app.replace(old, new.replace('\n', eol), 1)

need_build = 'markets_landing.py' in build
if need_build:
    block = BUILD_BLOCK.replace('\n', eol)
    if build.count(block) == 1:
        build = build.replace(block, '', 1)
    else:
        fail('build.py: the markets_landing block is not in the expected form.')

if not todo and not need_build:
    print('Markets pillar is already connected. Nothing changed.')
    sys.exit(0)

if todo:
    write(APP, app)
if need_build:
    write(BUILD, build)
print('Markets pillar connected: Markets uses the Economy layout, with Markets and Markets Data links.')
