# Connects the homepage market band and ticker to the daily SJMM build.
#  1. app/index.html: the band's chart draws the JSE history from the daily data (no unsourced composite).
#  2. build.py: each site build places market_band.json (written by build_market_page.mjs) into the SJMM_FEED line.
# Run from the caribbean-ledger-site folder:  python apply_home_band.py
# Safe to run twice. Each anchor must occur exactly once; otherwise nothing is written.
import os, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
APP = os.path.join(ROOT, 'app', 'index.html')
BUILD = os.path.join(ROOT, 'build.py')

APP_MARK = 'function mdbBandLine(){'
APP_ANCHOR = 'function marketsDataBandDraw(){'
APP_FN = """function mdbBandLine(){
  var el=document.getElementById('mkband-chart'); if(!el) return;
  var p=(SJMM_FEED.jse||[]).filter(function(q){return q&&typeof q.v==='number';});
  if(p.length<2){ el.innerHTML='<div style="font-size:12px;color:var(--ink2);line-height:1.5">JSE Main Index history builds with each daily feed.</div>'; return; }
  var W=520,H=150,vals=p.map(function(q){return q.v;}),lo=Math.min.apply(null,vals),hi=Math.max.apply(null,vals),pad=((hi-lo)*0.1)||1;
  lo-=pad; hi+=pad;
  var d=vals.map(function(v,i){var x=i/(vals.length-1)*(W-8)+4,y=H-6-((v-lo)/(hi-lo))*(H-12);return (i?'L':'M')+x.toFixed(1)+' '+y.toFixed(1);}).join(' ');
  var up=vals[vals.length-1]>=vals[0];
  el.innerHTML='<svg viewBox="0 0 '+W+' '+H+'" width="100%" height="'+H+'" role="img" aria-label="JSE Main Index history"><path d="'+d+'" fill="none" stroke="'+(up?'#1d7a3c':'#c0182b')+'" stroke-width="2" stroke-linejoin="round"/></svg>'
    +'<div style="font-family:JetBrains Mono,monospace;font-size:10px;color:var(--ink2)">JSE Main Index, '+p.length+' sessions, '+p[0].d+' to '+p[p.length-1].d+'</div>';
}
"""
APP_CALL = "  try{ if(typeof SJMM_FEED!=='undefined' && SJMM_FEED.jse && SJMM_FEED.jse.length){ mdbBandLine(); return; } }catch(e){}"

BUILD_MARK = 'market_band.json'
BUILD_ANCHOR = '_front = open(os.path.join(ROOT, "app", "index.html"), encoding="utf-8", errors="ignore").read()'
BUILD_BLOCK = (
    '\n'
    '# Homepage band and ticker: market_band.json is written by build_market_page.mjs each day and placed into the SJMM_FEED line.\n'
    '_mband = os.path.join(ROOT, "market_band.json")\n'
    'if os.path.isfile(_mband):\n'
    '    _mbtxt = open(_mband, encoding="utf-8").read().strip()\n'
    '    _mb_start = _front.find("\\nvar SJMM_FEED=")\n'
    '    if _mb_start < 0 or _front.find("\\nvar SJMM_FEED=", _mb_start + 1) >= 0:\n'
    '        raise SystemExit("BUILD REFUSED: SJMM_FEED line not found exactly once in app/index.html")\n'
    '    _mb_end = _front.find("\\n", _mb_start + 1)\n'
    '    _front = _front[:_mb_start + 1] + "var SJMM_FEED=" + _mbtxt + ";" + _front[_mb_end:]\n'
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
need_build = BUILD_MARK not in build
if not need_app and not need_build:
    print('Homepage band is already connected. Nothing changed.')
    sys.exit(0)

if need_app:
    eol = '\r\n' if '\r\n' in app else '\n'
    if app.count(APP_ANCHOR) != 1:
        fail('app/index.html: marketsDataBandDraw found %d times.' % app.count(APP_ANCHOR))
    fn = APP_FN.replace('\n', eol)
    i = app.index(APP_ANCHOR)
    app = app[:i] + fn + app[i:]
    anchor_line = APP_ANCHOR + eol
    j = app.index(APP_ANCHOR) + len(APP_ANCHOR)
    app = app[:j] + eol + APP_CALL + app[j:]

if need_build:
    if build.count(BUILD_ANCHOR) != 1:
        fail('build.py: front-page read line found %d times.' % build.count(BUILD_ANCHOR))
    eol = '\r\n' if '\r\n' in build else '\n'
    build = build.replace(BUILD_ANCHOR, BUILD_ANCHOR + BUILD_BLOCK.replace('\n', eol), 1)

if need_app:
    write(APP, app)
if need_build:
    write(BUILD, build)
print('Homepage band connected: the band and ticker now read the daily SJMM build.')
