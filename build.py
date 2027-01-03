#!/usr/bin/env python3
# The Caribbean Ledger | site build. Cloudflare Pages runs: python3 build.py  (output dir: dist)
import json, re, os, base64, html, datetime, shutil, hashlib
import time as _rt_time

def _rt_read(_path):
    # Windows / OneDrive can hold a file for a moment; retry instead of stopping the build.
    for _i in range(12):
        try:
            with open(_path, encoding="utf-8", errors="ignore") as _f:
                return _f.read()
        except PermissionError:
            if _i == 11:
                raise
            _rt_time.sleep(2.5)

def _rt_write(_path, _text):
    for _i in range(12):
        try:
            with open(_path, "w", encoding="utf-8") as _f:
                _f.write(_text)
            return
        except PermissionError:
            if _i == 11:
                raise
            _rt_time.sleep(2.5)

BASE = os.environ.get("SITE_BASE", "https://www.caribbeanledger.com")
# Google Analytics 4: put your Measurement ID here (looks like G-XXXXXXXXXX). Empty = analytics off.
GA_ID = os.environ.get("SITE_GA_ID", "G-K8WVQGYV3W")
# Consent-gated analytics and cookie notice. Analytics loads only after a visitor clicks Accept.
# Sign-in storage is strictly necessary, so it needs no consent and is not in this banner.
CONSENT_JS = r"""(function(){
 var GA='__GA_ID__';
 window.dataLayer=window.dataLayer||[];
 window.gtag=function(){dataLayer.push(arguments);};
 gtag('consent','default',{analytics_storage:'denied'});
 window.cljLoadAnalytics=function(){
   if(window.__cljGA) return; window.__cljGA=1;
   var s=document.createElement('script'); s.async=true; s.src='https://www.googletagmanager.com/gtag/js?id='+GA; document.head.appendChild(s);
   gtag('js',new Date()); gtag('config',GA,{anonymize_ip:true});
 };
 function get(){ try{ return localStorage.getItem('clj_consent'); }catch(e){ return null; } }
 function save(v){ try{ localStorage.setItem('clj_consent',v); }catch(e){} }
 if(get()==='yes') window.cljLoadAnalytics();
 function banner(){
   if(get()) return;
   var b=document.createElement('div'); b.id='clj-consent'; b.setAttribute('role','dialog'); b.setAttribute('aria-label','Cookie choices');
   b.style.cssText='position:fixed;left:0;right:0;bottom:0;z-index:99999;background:#FFFFFF;color:#1b1a17;border-top:3px solid #1b1a17;padding:18px 20px;font:15px/1.5 Georgia,"Times New Roman",serif;box-shadow:none';
   b.innerHTML='<div style="max-width:1100px;margin:0 auto;display:flex;gap:20px;align-items:center;flex-wrap:wrap;justify-content:space-between"><div style="flex:1 1 460px"><p style="margin:0 0 12px">At The Caribbean Ledger, we use cookies to make sure our website works properly, including keeping you signed in. With your permission, we also use cookies to understand how you use our website, so we can improve it and personalize your experience.</p><p style="margin:0 0 12px">You can accept all cookies by clicking on "Accept All Cookies", or reject the optional ones by clicking on "Reject All Cookies". You can change your choice at any time.</p><p style="margin:0;font-size:13px;color:#4A4436">For more information about the cookies on our website and how we use them, please see our <a href="ledger-home.html#privacy" style="color:#1b1a17;text-decoration:underline">Privacy Notice</a>.</p></div><div style="display:flex;gap:10px;flex-wrap:wrap"><button id="clj-no" style="background:#1b1a17;color:#FBF6E9;border:1px solid #1b1a17;border-radius:0;padding:12px 20px;font:600 14px system-ui,Arial,sans-serif;cursor:pointer">Reject All Cookies</button><button id="clj-yes" style="background:#FBF6E9;color:#1b1a17;border:1px solid #1b1a17;border-radius:0;padding:12px 20px;font:600 14px system-ui,Arial,sans-serif;cursor:pointer">Accept All Cookies</button></div></div>';
   document.body.appendChild(b);
   document.getElementById('clj-yes').onclick=function(){ save('yes'); window.cljLoadAnalytics(); b.remove(); };
   document.getElementById('clj-no').onclick=function(){ save('no'); b.remove(); };
 }
 if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',banner); else banner();
})();"""
def ga_tag():
    if not GA_ID: return ""
    return '<script>' + CONSENT_JS.replace('__GA_ID__', GA_ID) + '</script>'
ROOT = os.path.dirname(os.path.abspath(__file__))
OUT  = os.path.join(ROOT, "dist")
# Clear the old build. On Windows (OneDrive folders) another program can briefly hold a folder,
# so retry each removal, and if Windows still refuses, warn and carry on instead of stopping.
def _clear_old_build(path):
    import stat, time
    def _remove(p, is_dir):
        for _ in range(4):
            try:
                if is_dir:
                    os.rmdir(p)
                else:
                    os.chmod(p, stat.S_IWRITE)
                    os.remove(p)
                return True
            except FileNotFoundError:
                return True
            except OSError:
                time.sleep(1)
        print("WARNING: could not clear " + p + " (Windows is holding it). Build continues.")
        return False
    for root_dir, dirs, files in os.walk(path, topdown=False):
        for f in files:
            _remove(os.path.join(root_dir, f), False)
        for d in dirs:
            _remove(os.path.join(root_dir, d), True)
    _remove(path, True)
_clear_old_build(OUT)
os.makedirs(OUT + "/stories", exist_ok=True); os.makedirs(OUT + "/images", exist_ok=True)
import sys as _sys0
_sys0.path.insert(0, ROOT)
import lifestyle_pages as _lp0
SITE_FOOT = _lp0.site_footer(ROOT)  # home page footer, used on every other page

arts = json.load(open(os.path.join(ROOT, "content", "articles.json"), encoding="utf-8"))

# --- homepage (interactive app): externalize inlined photos so the front page ships light ---
# The authoring file (app/index.html) carries every cover photo inline as a base64 data URI,
# which is why it weighs ~22MB and every visitor downloads the whole paper before it paints.
# Here we lift each photo out to a real, content-hashed file under /img/ (identical bytes, so
# the page renders pixel-for-pixel the same) and replace the inline data with a URL. The
# <img loading="lazy"> tags already in the app then load each photo only as the reader reaches it.
os.makedirs(OUT + "/img", exist_ok=True)
os.makedirs(OUT + "/media", exist_ok=True)
# The photos and clips that used to sit inside app/index.html as base64 now live
# as real files in img/ and media/, under the same names and URLs this build was
# already generating (sha1[:16] of the bytes). Ship them as they are. The
# externalise pass below still runs, so anything new that is pasted in as base64
# keeps working exactly as before.
for _static in ("img", "media"):
    _sp = os.path.join(ROOT, _static)
    if os.path.isdir(_sp):
        shutil.copytree(_sp, os.path.join(OUT, _static), dirs_exist_ok=True)
_front = open(os.path.join(ROOT, "app", "index.html"), encoding="utf-8", errors="ignore").read()
# Homepage Ledger TV loader: point it at the root copy of ledger-tv.html (written later in this build)
# with a fresh cache-buster on every build, so visitors never get an old player.
_front = _front.replace("/news-img/ledger-tv.html?v=20261205a", "/ledger-tv.html?v=" + __import__("datetime").datetime.utcnow().strftime("%Y%m%d%H%M%S"))
# Homepage Ledger TV band: remove the "Now playing / Presented by" sponsor strip under the player.
# The player then runs straight into Brackets and Crossword, and the side columns rebalance (tvBalance).
_strip_blk = '        \'<div class="tvb-strip">\'+\n          \'<div class="tvb-now"><span class="tvb-k">Now playing</span><b id="tvNowTitle">Ledger TV</b></div>\'+\n          \'<div class="tvb-pres"><span class="tvb-k">Presented by</span><a class="tvb-slot" onclick="go(&#39;advertise&#39;)"><span id="tvSlot">Sponsor slot open · Ledger TV</span> &rarr;</a></div>\'+\n        \'</div>\'+\n'
if _front.count(_strip_blk) == 1:
    _front = _front.replace(_strip_blk, "")
    print("homepage: sponsor strip removed")
else:
    print("WARNING: homepage sponsor strip not found exactly once; band left unchanged")
# Homepage enhancements (approved): top banner (fixed height, three slides, slow fade, pause on hover),
# Markets Data in the top nav and the sections drawer, and a market panel under the Ledger TV band.
_hp_css = '\n/* Homepage top banner: fixed-height, labeled, three slides, slow fade, pause on hover, plain fallback */\n.ledad{height:96px;box-sizing:border-box;display:flex;align-items:center}\n.ledad .lab{display:block!important;position:absolute;top:12px;left:34px;font-family:var(--mono);font-size:9px;letter-spacing:.22em;text-transform:uppercase;color:rgba(255,255,255,.62)}\n.ledad .ledad-in{height:100%;width:100%;min-height:0;padding:26px 34px 0;box-sizing:border-box}\n.ledad .ledad-rot{height:30px}\n.ledad .ledad-rot .line{display:block!important;opacity:1!important;filter:opacity(0);position:absolute!important;left:0;right:0;top:0;transform:none!important;animation:ledfade 27s ease-in-out infinite!important}\n.ledad .ledad-rot .line:nth-child(1){animation-delay:0s!important}\n.ledad .ledad-rot .line:nth-child(2){animation-delay:9s!important}\n.ledad .ledad-rot .line:nth-child(3){animation-delay:18s!important}\n@keyframes ledfade{0%{filter:opacity(0)}4%{filter:opacity(1)}29%{filter:opacity(1)}34%{filter:opacity(0)}100%{filter:opacity(0)}}\n.ledad:hover .ledad-rot .line{animation-play-state:paused!important}\n@media(max-width:700px){.ledad{height:112px}.ledad .lab{left:20px}.ledad .ledad-in{padding:30px 20px 0}}\n@media(prefers-reduced-motion:reduce){.ledad .ledad-rot .line{animation:none!important;filter:opacity(0)}.ledad .ledad-rot .line:nth-child(1){filter:none}}\n/* Homepage market panel, beneath the Ledger TV band */\n.hpm{max-width:var(--w);margin:18px auto 8px;padding:0 16px;box-sizing:border-box}\n.hpm-h{display:flex;justify-content:space-between;align-items:center;gap:12px;background:#0b1420;color:#f4efe3;font-family:var(--mono);font-size:11px;letter-spacing:.14em;text-transform:uppercase;padding:10px 16px;border-radius:8px 8px 0 0}\n.hpm-h a{color:#fff;text-decoration:none;border:1px solid #1d2b44;padding:6px 12px;border-radius:3px;white-space:nowrap}\n.hpm-row{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));background:#0b1420;border-top:1px solid #1d2b44;border-radius:0 0 8px 8px;overflow:hidden}\n.hpm-t{padding:12px 14px;border-right:1px solid #1d2b44;min-width:0}\n.hpm-t:last-child{border-right:0}\n.hpm-t b{display:block;font-size:11px;color:#9aa6b8;font-weight:700;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}\n.hpm-t span{display:block;font-size:17px;font-weight:700;color:#fff;font-variant-numeric:tabular-nums;margin-top:2px}\n.hpm-t i{font-style:normal;font-size:12px;font-weight:700}\n.hpm-t i.up{color:#2fbf71}.hpm-t i.dn{color:#ff5a4e}\n@media(max-width:820px){.hpm-row{grid-template-columns:repeat(3,minmax(0,1fr))}.hpm-t:nth-child(3){border-right:0}}\n'
_hp_panel_js = 'function hpMarketPanel(){\n  try{\n    var rows=((SJMM_FEED.global||[]).slice(0,3)).concat((SJMM_FEED.carib||[]).slice(0,3));\n    if(!rows.length) return \'\';\n    var fmtv=function(v){return (typeof v===\'number\')?v.toLocaleString(\'en-US\',{minimumFractionDigits:2,maximumFractionDigits:2}):esc(String(v));};\n    var tiles=rows.map(function(r){var p=Number(r.change_pct)||0;return \'<div class="hpm-t"><b>\'+esc(r.label)+\'</b><span>\'+fmtv(r.value)+\'</span><i class="\'+(p>=0?\'up\':\'dn\')+\'">\'+(p>=0?\'&#9650; \':\'&#9660; \')+Math.abs(p).toFixed(2)+\'%</i></div>\';}).join(\'\');\n    var mo=[\'January\',\'February\',\'March\',\'April\',\'May\',\'June\',\'July\',\'August\',\'September\',\'October\',\'November\',\'December\'];\n    var dm=/^(\\d{4})-(\\d{2})-(\\d{2})/.exec(String(SJMM_FEED.drawn||\'\'));\n    var asof=dm?(mo[parseInt(dm[2],10)-1]+\' \'+parseInt(dm[3],10)+\', \'+dm[1]):esc(String(SJMM_FEED.drawn||\'\'));\n    return \'<section class="hpm" aria-label="Market data"><div class="hpm-h"><span>Markets &middot; Daily snapshot \'+asof+\'</span><a href="markets-data/">Markets Data &rarr;</a></div><div class="hpm-row">\'+tiles+\'</div></section>\';\n  }catch(e){return \'\';}\n}'
def _hp_rep(txt, old, new, label):
    n = txt.count(old)
    if n == 0:
        print("WARNING: homepage " + label + " not found; left unchanged")
        return txt
    print("homepage: " + label + " (%d)" % n)
    return txt.replace(old, new)
_nav_mk = '<div class="nav-i"><a href="ledger-home.html#markets" onclick="if(window.__go){__go(\'ledger-home.html#markets\');return false}">Markets</a></div>'
_front = _hp_rep(_front, _nav_mk, _nav_mk + '<div class="nav-i"><a href="markets-data/">Markets Data</a></div>', "top nav Markets Data")
_front = _hp_rep(_front, "<a onclick=\"nav('markets')\">Markets</a>", "<a onclick=\"nav('markets')\">Markets</a><a href=\"markets-data/\">Markets Data</a>", "drawer Markets Data")
_front = _hp_rep(_front, '<div class="line">Put your brand in front of a region on the move.</div>', "", "banner: third slide kept, fourth removed")
_front = _hp_rep(_front, "{src:'news-img/ad-nagico-home.jpg',alt:'Advertisement: NAGICO',href:'https://www.nagico.com/'},\n", "", "rotation: NAGICO home creative removed")
_front = _hp_rep(_front, '</style></head><body>\n<div class="ledad">', '<style>' + _hp_css + '</style></head><body>\n<div class="ledad">', "banner CSS")
# Homepage band and ticker: market_band.json is written by build_market_page.mjs each day and placed into the SJMM_FEED line.
_mband = os.path.join(ROOT, "market_band.json")
if os.path.isfile(_mband):
    _mbtxt = open(_mband, encoding="utf-8").read().strip()
    _mb_start = _front.find("\nvar SJMM_FEED=")
    if _mb_start < 0 or _front.find("\nvar SJMM_FEED=", _mb_start + 1) >= 0:
        raise SystemExit("BUILD REFUSED: SJMM_FEED line not found exactly once in app/index.html")
    _mb_end = _front.find("\n", _mb_start + 1)
    _front = _front[:_mb_start + 1] + "var SJMM_FEED=" + _mbtxt + ";" + _front[_mb_end:]

# Keep the front-page ART array (homepage, pillar rows, Big Read, search) generated from
# content/articles.json plus content/archive.json. Nothing is dropped: every id in
# content/manifest.json must still exist, or the build stops.
from sync_art import sync_art, check_manifest
arts = json.load(open(os.path.join(ROOT, "content", "articles.json"), encoding="utf-8"))
arts = arts["articles"] if isinstance(arts, dict) else arts
archive = json.load(open(os.path.join(ROOT, "content", "archive.json"), encoding="utf-8")) if os.path.exists(os.path.join(ROOT, "content", "archive.json")) else []

# Dec 8 stories are held in content/articles-dec8.json until they can be written into articles.json.
# Their ids replace any copy in articles.json. If one of them is the Big Read, it is the only Big Read.
_EXTRA_PATH = os.path.join(ROOT, "content", "articles-dec8.json")
_EXTRA_PATHS = [os.path.join(ROOT, "content", "articles-jan02-edition.json"), os.path.join(ROOT, "content", "articles-jan01-edition.json"), os.path.join(ROOT, "content", "articles-dec31-edition.json"), os.path.join(ROOT, "content", "articles-dec30-capital.json"), os.path.join(ROOT, "content", "articles-dec30-edition.json"), os.path.join(ROOT, "content", "articles-dec29-edition.json"), os.path.join(ROOT, "content", "articles-dec28-followup.json"), os.path.join(ROOT, "content", "articles-dec28-breaking.json"), os.path.join(ROOT, "content", "articles-dec28-edition.json"), os.path.join(ROOT, "content", "articles-dec27-edition.json"), os.path.join(ROOT, "content", "articles-dec26-edition.json"), os.path.join(ROOT, "content", "articles-dec25-edition.json"), os.path.join(ROOT, "content", "articles-dec24-edition.json"), os.path.join(ROOT, "content", "articles-dec23-edition.json"), os.path.join(ROOT, "content", "articles-features-dec22.json"), os.path.join(ROOT, "content", "articles-dec22-edition.json"), os.path.join(ROOT, "content", "articles-dec21-edition.json"), os.path.join(ROOT, "content", "articles-dec20-edition.json"), os.path.join(ROOT, "content", "articles-dec19-edition.json"), os.path.join(ROOT, "content", "articles-dec18-edition.json"), _EXTRA_PATH, os.path.join(ROOT, "content", "articles-dec9.json"), os.path.join(ROOT, "content", "articles-barbados.json"), os.path.join(ROOT, "content", "articles-fed-caribbean.json"), os.path.join(ROOT, "content", "articles-dec10.json"), os.path.join(ROOT, "content", "articles-dec11.json"), os.path.join(ROOT, "content", "articles-dec11-edition.json"), os.path.join(ROOT, "content", "articles-dec14-edition.json"), os.path.join(ROOT, "content", "articles-dec12-edition.json"), os.path.join(ROOT, "content", "articles-dec12-joshua.json"), os.path.join(ROOT, "content", "articles-dec13-edition.json")]
_extra = []
for _ep_path in _EXTRA_PATHS:
    if os.path.exists(_ep_path):
        _extra = _extra + json.load(open(_ep_path, encoding="utf-8"))
if _extra:
    _extra_ids = {x.get("id") for x in _extra}
    arts = [x for x in arts if x.get("id") not in _extra_ids]
    if any(x.get("bigRead") for x in _extra):
        for x in arts:
            x["bigRead"] = False
    arts = _extra + arts

# FRONT ORDER: a story keeps its front-page spot only for FRONT_DAYS days after it is filed.
# Older stories lose the front flag, so the home page and section rows show the newest stories
# first and older ones go to the back of the line. Nothing is deleted; the story pages stay.
FRONT_DAYS = 7
def _filed_on(a):
    s = str(a.get("filed") or "").strip()
    for fmt in ("%B %d, %Y", "%b %d, %Y", "%Y-%m-%d"):
        try:
            return datetime.datetime.strptime(s, fmt).date()
        except ValueError:
            pass
    m = re.search(r"(\d{4})-(\d{2})-(\d{2})", str(a.get("id") or "")) or re.match(r"^(\d{4})(\d{2})(\d{2})", str(a.get("id") or ""))
    if m:
        try:
            return datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        except ValueError:
            pass
    return None
_today_front = datetime.date.today()
_moved_back = []
for _a in arts:
    _d = _filed_on(_a)
    if _a.get("front") and _d and (_today_front - _d).days > FRONT_DAYS:
        _a["front"] = False
        _moved_back.append(_a.get("id"))
print("FRONT ORDER: %d older stories moved to the back of the line (older than %d days)" % (len(_moved_back), FRONT_DAYS))

check_manifest(arts, archive, os.path.join(ROOT, "content", "manifest.json"))
# SINGLE SOURCE GUARD: content/articles.json is the only place a story or the Big Read is set.
# A story that exists only in app/index.html would be silently dropped at the next build, and
# two Big Reads would make the home page pick one at random. Either case stops the build.
_art_at = _front.find("const ART = ")
_art_end = _front.find(";\n", _art_at)
_orphans = []
if _art_at >= 0 and _art_end > _art_at:
    try:
        _front_arts = json.loads(_front[_art_at + len("const ART = "):_art_end])
        _orphans = [a.get("id") for a in _front_arts if a.get("id") not in {x.get("id") for x in arts} | {r.get("id") for r in archive}]
    except Exception:
        _orphans = []
if _orphans:
    raise SystemExit("BUILD REFUSED: %d stories exist only in app/index.html and would be dropped. Add them to content/articles.json: %s" % (len(_orphans), ", ".join(_orphans[:10])))
_big = [a.get("id") for a in arts if a.get("bigRead")]
if len(_big) > 1:
    raise SystemExit("BUILD REFUSED: %d stories are marked bigRead in content/articles.json (exactly one allowed): %s" % (len(_big), ", ".join(_big)))
_front = sync_art(_front, arts, archive)
# HOMEPAGE SPOTS fill themselves from the newest eligible stories on every build, so new stories
# show up without anyone editing this file. content/home.json can pin any spot to a story id
# (leave a spot empty or missing to let it fill automatically). Pinned ids go first; the rest
# of the spots take the newest desk stories filed inside FRONT_DAYS, in date order.
#   editorsPick  = top-right Editor's pick
#   topLeft      = top-left lead photo story
#   tvLeft       = Ledger TV left column (4 stories)
#   tvPlaced     = Ledger TV placed stories (2 stories)
_home_cfg = {}
_home_path = os.path.join(ROOT, "content", "home.json")
if os.path.exists(_home_path):
    _home_cfg = json.load(open(_home_path, encoding="utf-8"))
_oldest = datetime.date(1900, 1, 1)
_by_id = {a.get("id"): a for a in arts if a.get("headline")}
_pool = [a for a in arts if a.get("headline") and a.get("kind") == "desk" and not a.get("bigRead")
         and a.get("sec") != "Global Lens" and _filed_on(a) and (_today_front - _filed_on(a)).days <= FRONT_DAYS]
_pool.sort(key=lambda a: _filed_on(a) or _oldest, reverse=True)
_taken = set()
def _pin_one(key):
    v = (_home_cfg.get(key) or "").strip()
    if v and v in _by_id:
        _taken.add(v)
        return v
    return None
def _pin_list(key, n):
    out = [v for v in (_home_cfg.get(key) or []) if v in _by_id and v not in _taken][:n]
    _taken.update(out)
    return out
def _fill(n, need_img=False):
    out = []
    for a in _pool:
        if len(out) >= n:
            break
        i = a.get("id")
        if i in _taken or (need_img and not a.get("img")):
            continue
        out.append(i)
        _taken.add(i)
    return out
SPOT_EP = _pin_one("editorsPick")
SPOT_TL = _pin_one("topLeft")
SPOT_TVL = _pin_list("tvLeft", 4)
SPOT_TVP = _pin_list("tvPlaced", 3)
SPOT_EP = SPOT_EP or (_fill(1) or [None])[0]
SPOT_TL = SPOT_TL or (_fill(1, need_img=True) or [None])[0]
if not _home_cfg.get("tvLeft"): SPOT_TVL += _fill(4 - len(SPOT_TVL))  # pinned Ledger TV spots are used exactly as pinned
if not _home_cfg.get("tvPlaced"): SPOT_TVP += _fill(2 - len(SPOT_TVP))
print("HOME SPOTS: editor's pick=%s, top-left=%s, Ledger TV left=%d, Ledger TV placed=%d, pool=%d" % (SPOT_EP, SPOT_TL, len(SPOT_TVL), len(SPOT_TVP), len(_pool)))
_spot_ids = [x for x in [SPOT_EP, SPOT_TL] + SPOT_TVL + SPOT_TVP if x]
def _sub_one(pattern, repl):
    global _front
    _new_front, _n = re.subn(pattern, lambda m: repl, _front, count=2)
    if _n == 1:
        _front = _new_front
    else:
        print("HOME SPOT: pattern matched %d times, left unchanged: %s" % (_n, pattern[:50]))
if SPOT_EP:
    _sub_one(r"var _epArt = ART\.filter\(function\(a\)\{return a&&a\.id==='[^']*';\}\)",
             "var _epArt = ART.filter(function(a){return a&&a.id==='%s';})" % SPOT_EP)
if SPOT_TL:
    _sub_one(r"var _photoFirst = ART\.filter\(function\(a\)\{return a&&a\.id==='[^']*'&&a\.headline;\}\)",
             "var _photoFirst = ART.filter(function(a){return a&&a.id==='%s'&&a.headline;})" % SPOT_TL)
if SPOT_TVL:
    _tvl = "[" + ",".join("'%s'" % x for x in SPOT_TVL) + "]"
    _sub_one(r"var _tvLeftPlaced=allArticles\(\)\.filter\(function\(a\)\{return a&&a\.id==='[^']*';\}\);",
             "var _tvLeftPlaced=" + _tvl + ".map(function(id){return allArticles().filter(function(a){return a&&a.id===id;})[0];}).filter(Boolean);")
if SPOT_TVP:
    _tvp = "[" + ",".join("'%s'" % x for x in SPOT_TVP) + "]"
    _sub_one(r"var _tvPlaced=\[[^\]]*\]\.map",
             "var _tvPlaced=" + _tvp + ".map")
# Spots already on the home page are kept out of the cadence list so they are not shown twice.
if _spot_ids:
    _sub_one(r"var _cadenceOut=\[", "var _cadenceOut=[" + ",".join("'%s'" % x for x in _spot_ids) + ",")

# Ledger TV Latest column: the three placed stories use a plain row (their own photo, section and headline),
# so each one renders the same way. Other stories keep the existing row.
_LATEST_OLD = "var left=_tvLeftPlaced.concat(_kept2.slice(0,TV_LEFT_N-_tvLeftPlaced.length)).map(row).join('');"
_LATEST_NEW = ("var _lrow=function(a){return '<div class=\"mrow tvb-row\" onclick=\"open_(\\''+esc(a.id)+'\\')\"><div class=\"bd\">'"
               "+'<div class=\"tvb-th\"><img src=\"'+esc(a.img||'')+'\" alt=\"\" style=\"position:absolute;inset:0;width:100%;height:100%;object-fit:cover\"></div>'"
               "+'<div class=\"e\">'+esc(a.sec||'')+'</div><h4>'+esc(a.headline||'')+'</h4></div></div>';};"
               " var _lIds=_tvLeftPlaced.map(function(p){return p.id;}); var left=_tvLeftPlaced.map(_lrow).concat(_kept2.filter(function(a){return _lIds.indexOf(a.id)<0 && a.id!=='20261209-economy-cdb-emtn-programme';}).slice(0,_tvNoAuto?0:TV_LEFT_N-_tvLeftPlaced.length).map(row)).join('');")
# The Latest column is drawn inside the Ledger TV srcdoc frame, which has its own CSS.
# Stretching rule is replaced there, so the stories stack from the top instead of spreading out.
_SRCDOC_STRETCH_OLD = "'.tvb-l .tvb-row{flex:1 1 auto;display:flex;flex-direction:column;justify-content:center}'"
_SRCDOC_STRETCH_NEW = "'.tvb-l .tvb-row{flex:0 0 auto;display:flex;flex-direction:column;justify-content:flex-start}'"
if _front.count(_SRCDOC_STRETCH_OLD) == 1:
    _front = _front.replace(_SRCDOC_STRETCH_OLD, _SRCDOC_STRETCH_NEW, 1)
    print("Latest column stretch rule replaced in TV frame")
else:
    print("Latest stretch rule count:", _front.count(_SRCDOC_STRETCH_OLD), "- left unchanged")
if _front.count(_LATEST_OLD) == 1:
    _front = _front.replace(_LATEST_OLD, _LATEST_NEW, 1)
else:
    print("LATEST list not found once; left unchanged")
# Ledger TV Latest column: rows sit at the top instead of being centred in stretched space,
# so the first story lines up with the Most Read photo and the middle story fits above the rest.
_front = _front.replace("</head>", '<style id="tv-latest-top">.tvb-row{flex:0 0 auto!important;justify-content:flex-start!important}.tvb-row:first-child{padding-top:0}.tvb-row>.bd{justify-content:flex-start!important;align-content:flex-start!important;padding-top:0!important;margin-top:0!important}.tvb-row .tvb-th{margin-top:0!important;align-self:flex-start!important}</style></head>', 1)
# Lead photos (the middle picture on the front and on the pillar pages: Economy, Market, Policy): show the whole picture.
# Many cover photos carry their headline and tag inside the image, and the default cover crop cut those words off.
_front = _front.replace("</head>", '<style id="lead-cover-fit">.lead-vis .cov-img,.pl-lead-img img,.pl-mimg img,.pl-img img{object-fit:contain!important;background:#1b1a17}.pl-lead-img>*,.pl-mimg>*{object-fit:contain!important;background:#1b1a17}</style></head>', 1)
# Sport scoreboard: content/scores.json (asof + scores) replaces the SCORES list in app/index.html at build time.
_scores_path = os.path.join(ROOT, "content", "scores.json")
if os.path.exists(_scores_path):
    _scd = json.load(open(_scores_path, encoding="utf-8"))
    _sc_lines = _front.split("\n")
    _ai = [k for k, ln in enumerate(_sc_lines) if ln.startswith("var SCORES_ASOF='")]
    _si = [k for k, ln in enumerate(_sc_lines) if ln.startswith("var SCORES=[")]
    if len(_ai) != 1 or len(_si) != 1:
        raise SystemExit("BUILD REFUSED: SCORES lines not found exactly once in app/index.html")
    _sc_lines[_ai[0]] = "var SCORES_ASOF='%s';" % _scd["asof"]
    _sc_lines[_si[0]] = "var SCORES=" + json.dumps(_scd["scores"], ensure_ascii=False) + ";"
    _front = "\n".join(_sc_lines)
# The scoreboard's "Updated" line shows the as-of date from scores.json, not the date of the first entry.
_old_upd = "var upd=wd.length?new Date(wd[0].t).toLocaleDateString('en-US',{month:'long',day:'numeric',year:'numeric'}):'';"
_new_upd = "var upd=(typeof SCORES_ASOF!=='undefined'&&SCORES_ASOF)?SCORES_ASOF:'';"
if _front.count(_old_upd) != 1:
    raise SystemExit("BUILD REFUSED: scoreboard Updated line not found exactly once in app/index.html")
_front = _front.replace(_old_upd, _new_upd)
# Breaking News (mid-day): content/breaking.json feeds the strip under the front-page masthead
# and the Breaking page. It is separate from articles.json, so the morning-edition QC is unaffected.
_brk_path = os.path.join(ROOT, "content", "breaking.json")
_brk = json.load(open(_brk_path, encoding="utf-8")) if os.path.exists(_brk_path) else []
_brk = [b for b in _brk if isinstance(b, dict) and b.get("headline")]
# 24-hour rule: an item leaves the strip and the Breaking page 24 hours after its "published" time.
# Items with no usable "published" time are dropped, since their age cannot be checked.
_brk_now = datetime.datetime.now(datetime.timezone.utc)
def _brk_live(b):
    try:
        t = datetime.datetime.fromisoformat(str(b.get("published") or ""))
        if t.tzinfo is None: t = t.replace(tzinfo=datetime.timezone(datetime.timedelta(hours=-4)))
        return datetime.timedelta(0) <= _brk_now - t < datetime.timedelta(hours=24)
    except Exception:
        return False
_brk = [b for b in _brk if _brk_live(b)]
for _b in _brk:
    if len(str(_b.get("headline", ""))) > 63: print("breaking headline over 63 characters:", _b.get("headline"))
_brk_js = "/*BRK_START*/var BREAKING=" + json.dumps(_brk, ensure_ascii=False) + ";/*BRK_END*/"
_brk_re = re.compile(r"/\*BRK_START\*/.*?/\*BRK_END\*/", re.S)
if _brk_re.search(_front):
    _front = _brk_re.sub(lambda m: _brk_js, _front, count=1)
else:
    _front = _front.replace("function homeView(scope){", _brk_js + "\nfunction homeView(scope){", 1)
_front_before = len(_front)
_ext_map = {"jpeg": "jpg", "jpg": "jpg", "png": "png", "webp": "webp", "gif": "gif", "svg+xml": "svg",
            "mpeg": "mp3", "mp3": "mp3", "wav": "wav", "ogg": "ogg", "mp4": "mp4", "webm": "webm"}
_imgcache = {}
_counts = {"image": 0, "audio": 0, "video": 0}
def _externalize(m):
    kind, subtype, b64 = m.group(1), m.group(2), m.group(3)
    if b64 in _imgcache: return _imgcache[b64]
    try:
        raw = base64.b64decode(b64)
    except Exception:
        return m.group(0)  # leave anything that will not decode exactly as it was
    ext = _ext_map.get(subtype, "bin")
    folder = "img" if kind == "image" else "media"
    fn = hashlib.sha1(raw).hexdigest()[:16] + "." + ext
    p = f"{OUT}/{folder}/{fn}"
    if not os.path.exists(p): open(p, "wb").write(raw)
    url = "/%s/%s" % (folder, fn)
    _imgcache[b64] = url
    _counts[kind] += 1
    return url
# Photos, audio and video baked in as base64 are lifted to real files (identical bytes);
# tiny inline utf-8 SVG icons stay put. The app's <img loading="lazy"> and media players
# then fetch each file only when the reader reaches or plays it.
_front = re.sub(r"data:(image|audio|video)/([a-z0-9.+-]+);base64,([A-Za-z0-9+/=]+)", _externalize, _front)
# Normalize the front page's own address to the canonical www host so Facebook, LinkedIn and
# Google treat the homepage as one page (og:url, canonical and the share-image URL all agree).
_front = _front.replace("https://caribbeanledger.com/", "https://www.caribbeanledger.com/")
# STORY ADDRESS (added 2026-11-12, instructed by Fletcher St. Jean): when a reader opens a story
# inside the paper, the address bar shows that story's own page (/stories/<slug>.html) and the tab
# shows its headline, so the link can be copied, shared and bookmarked. Returning to a section
# puts the address back to the front page. Behavior only; no change to the look of any page.
# The slug map repeats the story-page loop below exactly (same order, same slugify and uniq rules).
_slug_used = set(); _story_slugs = {}
for _a in arts:
    _hd = _a.get("headline")
    if not _hd: continue
    _b = re.sub(r"[^a-zA-Z0-9]+", "-", re.sub(r"[’'\"]", "", _a.get("id") or _hd)).strip("-").lower()[:70] or "story"
    _s = _b; _n = 2
    while _s in _slug_used: _s = f"{_b}-{_n}"; _n += 1
    _slug_used.add(_s)
    if _a.get("id"): _story_slugs[_a["id"]] = _s
# The paper runs inside a frame that resolves its relative links (news-img/, ledger-home.html#...)
# against the outer address. Pin the outer base to the site root so a story address cannot
# redirect those links into /stories/.
if not re.search(r"<base\s", _front[:20000], re.I):
    _front = re.sub(r"(<head[^>]*>)", r'\1<base href="/">', _front, count=1)
_story_js = ("<script>(function(){var P;try{P=window.parent;if(!P||!P.history)return;}catch(e){return;}"
    "var SL=" + json.dumps(_story_slugs, ensure_ascii=True) + ";var HT=P.document.title;"
    "function top_(p,t){try{if(P.location.pathname!==p)P.history.replaceState(P.history.state,'',p);P.document.title=t||HT;}catch(e){}}"
    "if(typeof open_==='function'){var o=open_;window.open_=function(id){var r=o.apply(this,arguments);"
    "try{var st=history.state;if(st&&st.v==='read'&&st.id===id&&SL[id]){var a=(typeof byId!=='undefined'&&byId[id])||null;"
    "top_('/stories/'+SL[id]+'.html',a&&a.headline?a.headline+' | The Caribbean Ledger':HT);}}catch(e){}return r;};}"
    "['go','goIsland'].forEach(function(n){var f=window[n];if(typeof f!=='function')return;"
    "window[n]=function(){var r=f.apply(this,arguments);top_('/',HT);return r;};});"
    "})();<\\/script>\n")
_hm_at = _front.find('<script type="text/html" id="pg::ledger-home.html">')
_hm_end = _front.find("</script>", _hm_at) if _hm_at >= 0 else -1
if _hm_end < 0:
    raise SystemExit("STORY ADDRESS: ledger-home template not found; refusing to build without story links")
_front = _front[:_hm_end] + _story_js + _front[_hm_end:]
print("story-address: %d story links wired" % len(_story_slugs))
# One-line breaking strip, written into the front page at build time (no script needed).
# Shows the newest breaking item above the masthead, linking to the Breaking page.
if _brk:
    _b0 = _brk[0]
    _strip_css = ("<style id=\"brk-strip-style\">.brk-strip{display:flex;align-items:center;gap:12px;width:100%;box-sizing:border-box;"
                  "padding:9px 16px;background:#0B2545;color:#FBF6E9;text-decoration:none;font-family:Arial,Helvetica,sans-serif;"
                  "font-size:15px;line-height:1.3;white-space:nowrap;overflow:hidden}.brk-strip .brk-tag{flex:0 0 auto;background:#B89849;"
                  "color:#0B2545;font-size:11px;font-weight:bold;letter-spacing:.08em;padding:4px 8px;border-radius:3px}"
                  ".brk-strip .brk-text{overflow:hidden;text-overflow:ellipsis;font-weight:bold}.brk-strip:hover .brk-text{text-decoration:underline}</style>")
    _strip_html = ('<a class="brk-strip" href="/breaking.html" aria-label="Breaking news: ' + html.escape(_b0.get("headline", ""), quote=True) + '">'
                   '<span class="brk-tag">BREAKING</span><span class="brk-text">' + html.escape(_b0.get("headline", "")) + '</span></a>')
    _m = re.search(r'<nav class="nav" id="nav">(?!</nav>)', _front)
    if _m:
        _at = _front.rfind("<header", 0, _m.start())
        if _at < 0: _at = _m.start()
        _front = _front[:_at] + _strip_css + _strip_html + _front[_at:]
    else:
        print("BREAKING STRIP: nav not found, strip not placed")
open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(_front)
print("front-door: %.1fMB -> %.2fMB  (photos %d, audio %d, video %d externalized)"
      % (_front_before / 1048576, len(_front) / 1048576, _counts["image"], _counts["audio"], _counts["video"]))
# Publish the share card. The paper's <head> references ledger-share.png; earlier builds only
# wrote og-card.png, so homepage shares came back blank. Publish both names so the card resolves.
shutil.copyfile(os.path.join(ROOT, "assets", "og-card.png"), os.path.join(OUT, "og-card.png"))
shutil.copyfile(os.path.join(ROOT, "assets", "og-card.png"), os.path.join(OUT, "ledger-share.png"))
# Ledger TV: publish the channel page and lift its inline open-video out to /media, exactly like
# the front door. Served from the live https host, its YouTube segments play (a local file cannot).
_tvsrc = os.path.join(ROOT, "app", "tv.html")
if os.path.exists(_tvsrc):
    _tv = _rt_read(_tvsrc)
    _tv = re.sub(r"data:(image|audio|video)/([a-z0-9.+-]+);base64,([A-Za-z0-9+/=]+)", _externalize, _tv)
    _tv = _tv.replace("https://caribbeanledger.com/", "https://www.caribbeanledger.com/")
    open(os.path.join(OUT, "tv.html"), "w", encoding="utf-8").write(_tv)
    print("ledger-tv: published tv.html (%.2fMB)" % (len(_tv) / 1048576))
# Ledger TV channel page (app/ledger-tv.html), its self-hosted media, and the schedule card.
_ltv = os.path.join(ROOT, "app", "ledger-tv.html")
if os.path.exists(_ltv):
    _ltv_txt = open(_ltv, encoding="utf-8").read()
    # Market strip: inject the daily snapshot (market_band.json) into the page; the page hides the strip when no data is present.
    _ltv_tok = "null/*__MARKET_DATA__*/"
    if _ltv_txt.count(_ltv_tok) == 1 and os.path.isfile(os.path.join(ROOT, "market_band.json")):
        _mkt_json = open(os.path.join(ROOT, "market_band.json"), encoding="utf-8").read().strip()
        _ltv_txt = _ltv_txt.replace(_ltv_tok, _mkt_json)
        print("ledger-tv: market snapshot injected")
    with open(os.path.join(OUT, "ledger-tv.html"), "w", encoding="utf-8") as _f:
        _f.write(_ltv_txt)
    print("ledger-tv: published ledger-tv.html")
_ltv_media = os.path.join(ROOT, "app", "ledger-tv-media")
if os.path.isdir(_ltv_media):
    shutil.copytree(_ltv_media, os.path.join(OUT, "ledger-tv-media"), dirs_exist_ok=True)
    print("ledger-tv: copied ledger-tv-media")
_card = os.path.join(ROOT, "img", "premier-brantley-schedule-card.png")
if os.path.exists(_card):
    os.makedirs(os.path.join(OUT, "img"), exist_ok=True)
    shutil.copyfile(_card, os.path.join(OUT, "img", "premier-brantley-schedule-card.png"))
    print("ledger-tv: published schedule card")

def slugify(s):
    s = re.sub(r"[’'\"]", "", s or "")
    s = re.sub(r"[^a-zA-Z0-9]+", "-", s).strip("-").lower()
    return s[:70] or "story"
used = set()
def uniq(b):
    s=b; n=2
    while s in used: s=f"{b}-{n}"; n+=1
    used.add(s); return s
MONTHS={m:i for i,m in enumerate(["January","February","March","April","May","June","July","August","September","October","November","December"],1)}
def iso(f):
    m=re.match(r"([A-Z][a-z]+)\s+(\d{1,2}),?\s+(\d{4})",(f or "").strip())
    if not m: return None
    mo=MONTHS.get(m.group(1));
    return f"{int(m.group(3)):04d}-{mo:02d}-{int(m.group(2)):02d}" if mo else None
def esc(x): return html.escape(x or "", quote=True)
def wimg(slug, uri):
    m=re.match(r"data:image/(\w[\w+]*);base64,(.*)", uri, re.S)
    if not m: return None
    ext={"jpeg":"jpg","jpg":"jpg","png":"png","webp":"webp","gif":"gif","svg+xml":"svg"}.get(m.group(1),"jpg")
    fn=f"{slug}.{ext}"; open(f"{OUT}/images/{fn}","wb").write(base64.b64decode(m.group(2))); return fn
POLL_JS = r'''
(function(){
  var SB='https://fxiwvlnjbccmqjcnjvlh.supabase.co/rest/v1/';
  var KEY='sb_publishable_ytWfHGjWBq2O_sJzC2MOIA_eXvfAG90';
  var CSS='.artpoll{margin:30px 0 26px;padding:22px 24px;background:#fff;border:1px solid #E4DAC0;border-radius:4px;font-family:Arial,sans-serif;color:#211E17}'
   +'.artpoll .ap-k{font-size:11px;letter-spacing:.16em;text-transform:uppercase;color:#8F6E2E;margin-bottom:8px}'
   +'.artpoll .ap-q{font-family:Georgia,serif;font-size:20px;line-height:1.3;margin:0 0 14px;color:#0F1B2D}'
   +'.artpoll .ap-opts{display:flex;flex-wrap:wrap;gap:10px}'
   +'.artpoll .ap-btn{font:inherit;font-size:14px;padding:10px 16px;background:#FBF6E9;color:#211E17;border:1px solid #B89849;border-radius:4px;cursor:pointer}'
   +'.artpoll .ap-btn:hover{background:#F3E9CD}.artpoll .ap-btn:disabled{opacity:.6;cursor:default}'
   +'.artpoll .ap-row{margin:12px 0}.artpoll .ap-lab{display:flex;justify-content:space-between;font-size:14px;margin-bottom:5px}'
   +'.artpoll .ap-bar{height:14px;background:#F3E9CD;border-radius:3px;overflow:hidden}.artpoll .ap-fill{height:100%;background:#8F6E2E}'
   +'.artpoll .ap-msg{font-size:13px;color:#7C7460;margin-top:10px}'
   +'.artpoll .ap-note{font-size:12px;color:#7C7460;margin-top:14px;line-height:1.4}';
  function css(){ if(document.getElementById('artpoll-css')) return; var s=document.createElement('style'); s.id='artpoll-css'; s.textContent=CSS; document.head.appendChild(s); }
  function hdr(){ return {apikey:KEY,'Content-Type':'application/json'}; }
  function voterKey(){
    try{
      var k=localStorage.getItem('tcl_poll_voter');
      if(!k){ k=(window.crypto&&crypto.randomUUID)?crypto.randomUUID().replace(/-/g,''):(Date.now().toString(36)+Math.random().toString(36).slice(2)+Math.random().toString(36).slice(2)); localStorage.setItem('tcl_poll_voter',k); }
      return k;
    }catch(e){ return null; }
  }
  function getVoted(id){ try{ return localStorage.getItem('tcl_poll_voted_'+id); }catch(e){ return null; } }
  function setVoted(id,c){ try{ localStorage.setItem('tcl_poll_voted_'+id,c); }catch(e){} }
  function showResults(root,rows){
    var opts=root.querySelector('.ap-opts'), res=root.querySelector('.ap-res'), mine=getVoted(root.getAttribute('data-poll'));
    if(opts) opts.style.display='none';
    var any=rows.some(function(r){return r.pct!==null;});
    var html='';
    root.querySelectorAll('.ap-btn').forEach(function(btn){
      var k=btn.getAttribute('data-k'), l=btn.getAttribute('data-l');
      var row=rows.filter(function(r){return r.choice===k;})[0];
      var p=(row&&row.pct!==null&&row.pct!==undefined)?row.pct:0;
      html+='<div class="ap-row"><div class="ap-lab"><span>'+l+(mine===k?' (your vote)':'')+'</span><span>'+(any?p+'%':'')+'</span></div><div class="ap-bar"><div class="ap-fill" style="width:'+p+'%"></div></div></div>';
    });
    html+='<div class="ap-msg">'+(any?'Share of reader votes. Results are not a forecast.':'Be the first to vote.')+'</div>';
    res.innerHTML=html; res.hidden=false;
  }
  function load(root){
    var id=root.getAttribute('data-poll');
    fetch(SB+'article_poll_results?poll_id=eq.'+encodeURIComponent(id)+'&select=choice,pct',{headers:hdr()})
      .then(function(r){ if(!r.ok) throw new Error('x'); return r.json(); })
      .then(function(rows){ showResults(root,rows); })
      .catch(function(){ var res=root.querySelector('.ap-res'); res.textContent='Results are unavailable right now.'; res.hidden=false; });
  }
  function vote(root,k){
    var id=root.getAttribute('data-poll'), voter=voterKey();
    root.querySelectorAll('.ap-btn').forEach(function(b){ b.disabled=true; });
    fetch(SB+'article_poll_votes',{method:'POST',headers:Object.assign(hdr(),{Prefer:'return=minimal'}),body:JSON.stringify({poll_id:id,voter_key:voter,choice:k})})
      .then(function(r){ if(r.ok||r.status===409){ setVoted(id,k); load(root); } else { throw new Error('vote'); } })
      .catch(function(){ root.querySelectorAll('.ap-btn').forEach(function(b){ b.disabled=false; }); var res=root.querySelector('.ap-res'); res.textContent='Your vote could not be recorded. Please try again.'; res.hidden=false; });
  }
  window.TCLPollInit=function(){
    css();
    document.querySelectorAll('.artpoll[data-poll]:not([data-ready])').forEach(function(root){
      root.setAttribute('data-ready','1');
      var id=root.getAttribute('data-poll');
      root.querySelectorAll('.ap-btn').forEach(function(btn){
        btn.addEventListener('click',function(){ vote(root,btn.getAttribute('data-k')); });
      });
      if(getVoted(id)) load(root);
    });
  };
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',window.TCLPollInit); else window.TCLPollInit();
})();
'''

# Reader support box at the end of each article. Leave SUPPORT_URL empty until the donation
# account is open (Stripe payment link or PayPal donate link); the box stays hidden while it is empty.
SUPPORT_URL = ""
def support_box():
    if not SUPPORT_URL:
        return ""
    return ('<aside class="support-box" style="margin:30px 0 8px;padding:22px 24px;background:#FFFFFF;border:1px solid var(--rule);border-top:3px solid var(--gold);font-family:Arial,sans-serif">'
            '<div style="font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:var(--gold);margin-bottom:8px">Support the Ledger</div>'
            '<p style="margin:0 0 14px;font-size:16px;line-height:1.5;color:var(--ink2);text-align:justify">The Caribbean Ledger is free to read. Reader support keeps our reporting open to everyone, and you can contribute with the button below. Three paid subscription tiers open in January, for readers who want a regular way to support our work.</p>'
            '<a href="' + SUPPORT_URL + '" target="_blank" rel="noopener" style="display:inline-block;padding:10px 20px;background:var(--navy);color:#FBF6E9;text-decoration:none;font-size:14px;font-weight:bold">Support the Ledger</a>'
            '</aside>')

def blocks(bs):
    o=[]
    for b in (bs or []):
        t=b.get("t")
        if t=="p": o.append((f"<p style='text-align:justify'>{esc(b.get('x'))}</p>") if (b.get('align') or '').lower()=='justify' else f"<p>{esc(b.get('x'))}</p>")
        elif t=="h": o.append(f"<h2>{esc(b.get('x'))}</h2>")
        elif t=="table":
            _hd="".join(f"<th>{esc(c)}</th>" for c in (b.get("head") or []))
            _rw="".join("<tr>"+"".join(f"<td>{esc(c)}</td>" for c in r)+"</tr>" for r in (b.get("rows") or []))
            _cp=f"<div class='tbl-cap'>{esc(b.get('cap'))}</div>" if b.get("cap") else ""
            o.append(f"<div class='tbl-wrap'><table class='tbl'><thead><tr>{_hd}</tr></thead><tbody>{_rw}</tbody></table>{_cp}</div>")
        elif t=="stat":
            it="".join(f"<div class='stat'><span class='n'>{esc(i.get('n'))}</span><span class='l'>{esc(i.get('l'))}</span></div>" for i in b.get("items",[]))
            o.append(f"<div class='stats'>{it}</div>")
        elif t=="img":
            _src=b.get('src') or ''
            if _src and not re.match(r'^(https?:|data:|/|\.\./)', _src): _src='../'+_src
            _fl=(b.get('float') or '').strip().lower()
            _fc=(f" class='fl-{'r' if _fl=='right' else 'l'}"+(' fl-sm' if (b.get('size') or '').lower()=='small' else '')+"'") if _fl in ('left','right') else ""
            _cap=b.get('cap') or ''
            _capx=f"<figcaption>{esc(_cap)}</figcaption>" if _cap else ""
            o.append(f"<figure{_fc}><img src='{esc(_src)}' alt='{esc(b.get('alt') or '')}'>{_capx}</figure>")
        elif t=="poll":
            _ch="".join(f"<button type=\"button\" class=\"ap-btn\" data-k=\"{esc(c.get('k'))}\" data-l=\"{esc(c.get('l'))}\">{esc(c.get('l'))}</button>" for c in (b.get("choices") or []))
            o.append(f"<div class='artpoll' data-poll='{esc(b.get('id'))}'><div class='ap-k'>Reader poll</div><div class='ap-q'>{esc(b.get('q'))}</div><div class='ap-opts'>{_ch}</div><div class='ap-res' hidden></div><div class='ap-note'>{esc(b.get('note'))}</div></div><script>{POLL_JS}</script>")
        elif t in ("q","quote"): o.append(f"<blockquote>{esc(b.get('x') or b.get('text'))}</blockquote>")
    return "\n".join(o)
CSS=""":root{--paper:#FBF6E9;--ink:#211E17;--ink2:#4A4436;--muted:#7C7460;--navy:#0F1B2D;--gold:#8F6E2E;--rule:#E4DAC0}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font-family:Georgia,'Times New Roman',serif;line-height:1.6}
.wrap{max-width:720px;margin:0 auto;padding:0 20px}header.mast{border-bottom:2px solid var(--navy);margin-bottom:28px;position:sticky;top:0;z-index:50;background:var(--paper)}
.mast .wrap{padding:18px 20px;display:flex;justify-content:space-between;align-items:baseline}
.mast a.brand{font-weight:bold;font-size:22px;color:var(--navy);text-decoration:none}.mast .tag{font-family:Arial,sans-serif;font-size:11px;letter-spacing:.2em;text-transform:uppercase;color:var(--gold)}
.eyebrow{font-family:Arial,sans-serif;font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:var(--gold);margin-bottom:10px}
h1{font-size:34px;line-height:1.15;margin:0 0 14px;color:var(--navy)}.stand{font-size:19px;color:var(--ink2);margin:0 0 16px}
.byline img.auth{width:44px;height:44px;border-radius:50%;object-fit:cover;vertical-align:middle;margin-right:10px}.byline{font-family:Arial,sans-serif;font-size:13px;color:var(--muted);border-top:1px solid var(--rule);border-bottom:1px solid var(--rule);padding:10px 0;margin-bottom:22px}
.hero{width:100%;border-radius:4px;margin-bottom:22px}article p{font-size:18px;margin:0 0 18px}article h2{font-size:23px;color:var(--navy);margin:28px 0 12px}
.stats{display:grid;grid-template-columns:repeat(2,1fr);gap:14px;margin:22px 0;padding:18px;background:#fff;border:1px solid var(--rule);border-radius:4px}
.stat .n{display:block;font-size:26px;font-weight:bold;color:var(--gold)}.stat .l{display:block;font-family:Arial,sans-serif;font-size:12px;color:var(--muted);line-height:1.4}
figure{margin:20px 0}figure img{width:100%;border-radius:4px}figure figcaption{font-family:Arial,sans-serif;font-size:12px;color:var(--muted);margin-top:6px;line-height:1.4}figure.fl-r,figure.fl-l{width:44%;margin:6px 0 16px}figure.fl-r{float:right;margin-left:22px}figure.fl-l{float:left;margin-right:22px}figure.fl-sm{width:150px;margin:4px 20px 8px 0}figure.fl-sm img{border-radius:50%;aspect-ratio:1/1;object-fit:cover}@media (max-width:640px){figure.fl-r,figure.fl-l{float:none;width:100%;margin:20px 0}}blockquote{border-left:3px solid var(--gold);margin:20px 0;padding:4px 0 4px 18px;font-size:20px;color:var(--ink2)}
footer{border-top:2px solid var(--navy);margin-top:40px;padding:22px 0 40px;font-family:Arial,sans-serif;font-size:13px;color:var(--muted)}footer a{color:var(--gold)}
.readapp{display:inline-block;margin-top:8px;font-family:Arial,sans-serif;font-size:13px}
article p,article h2,article blockquote{text-align:left;hyphens:manual}
.tbl-wrap{margin:24px 0;overflow-x:auto}table.tbl{width:100%;border-collapse:collapse;font-family:Arial,sans-serif;font-size:13px;line-height:1.4}table.tbl th{text-align:left;color:var(--gold);font-weight:bold;border-bottom:2px solid var(--rule);padding:8px 8px 8px 0;vertical-align:bottom}table.tbl td{border-bottom:1px solid var(--rule);padding:9px 8px 9px 0;vertical-align:top;color:var(--ink2)}.tbl-cap{font-family:Arial,sans-serif;font-size:12px;color:var(--muted);margin-top:8px;line-height:1.4}article.jus p,article.jus blockquote{text-align:justify}
"""
# Island article lists: stories that name the island (or carry its island tag) feed the island's list page.
# (list slug, display name, island page file, pattern for stories that name the island)
ISLAND_FEEDS=[
 ("nevis","Nevis","nevis-island-page.html", r"\bnevis|charlestown|brantley|st\.? kitts and nevis|st\.? kitts-nevis"),
 ("st-kitts","St. Kitts","st-kitts-island-page.html", r"st\.? kitts|saint kitts|basseterre|kittitian|\bskn\b"),
 ("jamaica","Jamaica","jamaica-island-page.html", r"jamaic|kingston|\bjse\b|bank of jamaica|\bboj\b|montego|gracekennedy"),
 ("barbados","Barbados","barbados-island-page.html", r"barbado|bridgetown|\bbse\b"),
 ("the-bahamas","The Bahamas","the-bahamas-island-page.html", r"baham|nassau"),
 ("grenada","Grenada","grenada-island-page.html", r"\bgrenada\b|grenadian|st\.? george's"),
 ("st-vincent-and-the-grenadines","St. Vincent and the Grenadines","st-vincent-and-the-grenadines-island-page.html", r"st\.? vincent|saint vincent|kingstown|vincentian|\bsvg\b"),
 ("saint-lucia","Saint Lucia","saint-lucia-island-page.html", r"st\.? lucia|saint lucia|castries|\bslu\b"),
 ("dominica","Dominica","dominica-island-page.html", r"\bdominica\b|roseau"),
 ("antigua-and-barbuda","Antigua and Barbuda","antigua-and-barbuda-island-page.html", r"antigua|barbuda"),
 ("dominican-republic","Dominican Republic","dominican-republic-island-page.html", r"dominican republic|santo domingo"),
 ("belize","Belize","belize-island-page.html", r"\bbelize|belmopan"),
 ("suriname","Suriname","suriname-island-page.html", r"suriname|paramaribo|surinamese"),
 ("guyana","Guyana","guyana-island-page.html", r"guyan|georgetown|stabroek"),
 ("trinidad-and-tobago","Trinidad and Tobago","trinidad-and-tobago-island-page.html", r"trinidad|tobago|port of spain|\bttse\b|point lisas"),
 ("haiti","Haiti","haiti-island-page.html", r"\bhaiti\b|haitian|port-au-prince"),
 ("curacao","Curaçao","curacao-island-page.html", r"cura[cç]ao|willemstad"),
 ("sint-maarten","Sint Maarten","sint-maarten-island-page.html", r"sint maarten|st\.? maarten|philipsburg|\bsxm\b"),
 ("bonaire","Bonaire","bonaire-island-page.html", r"bonaire|kralendijk"),
 ("saba","Saba","saba-island-page.html", r"\bsaba\b"),
 ("sint-eustatius","Sint Eustatius","sint-eustatius-island-page.html", r"eustatius|statia"),
 ("anguilla","Anguilla","anguilla-island-page.html", r"anguilla"),
 ("montserrat","Montserrat","montserrat-island-page.html", r"montserrat|plymouth"),
 ("us-virgin-islands","US Virgin Islands","us-virgin-islands-island-page.html", r"virgin islands|\busvi\b|st\.? thomas|st\.? croix|charlotte amalie"),
 ("st-croix","St. Croix","st-croix-island-page.html", r"st\.? croix|christiansted|frederiksted"),
 ("st-thomas","St. Thomas","st-thomas-island-page.html", r"st\.? thomas|charlotte amalie"),
 ("british-virgin-islands","British Virgin Islands","british-virgin-islands-island-page.html", r"british virgin|\bbvi\b|road town|tortola"),
 ("puerto-rico","Puerto Rico","puerto-rico-island-page.html", r"puerto rico|san juan|puerto rican"),
 ("cuba","Cuba","cuba-island-page.html", r"\bcuba\b|havana|cuban"),
 ("cayman-islands","Cayman Islands","cayman-islands-island-page.html", r"cayman"),
 ("turks-and-caicos","Turks and Caicos","turks-and-caicos-island-page.html", r"turks|caicos|providenciales"),
 ("aruba","Aruba","aruba-island-page.html", r"\baruba\b|oranjestad"),
 ("guadeloupe","Guadeloupe","guadeloupe-island-page.html", r"guadeloupe|pointe-a-pitre|pointe-à-pitre"),
 ("martinique","Martinique","martinique-island-page.html", r"martinique|fort-de-france"),
 ("saint-barthelemy","Saint Barthélemy","saint-barthelemy-island-page.html", r"saint-barth|st\.? barth|gustavia|st\.? barts"),
 ("saint-martin","Saint Martin","saint-martin-island-page.html", r"french st\.? martin|saint-martin|marigot"),
]
ISLAND_FEED_RX={_fs:re.compile(_fp,re.I) for _fs,_fn,_ff,_fp in ISLAND_FEEDS}
island_pools={_fs:[] for _fs,_fn,_ff,_fp in ISLAND_FEEDS}
caribbean_pool=[]  # every story, newest first, for the "Around the Caribbean" row

# Sports-only slide-up banner: shows after the reader passes the middle of an article, once per session, dismissible.
SPORT_POP_ADS=["news-img/ad-nike-run-dont-hide.jpg","news-img/ad-puma-forever-faster-header.jpg","news-img/ad-reebok-dmx-header.jpg","news-img/ad-adidas-campus-header.jpg","news-img/ad-nike-phantom-cleats.jpg"]
SPORT_POP_HTML=("<style>#spop{position:fixed;left:0;right:0;bottom:0;z-index:9999;transform:translateY(110%);transition:transform .35s ease;background:#FFFDF7;border-top:1px solid #d9cfb4;box-shadow:0 -6px 18px rgba(0,0,0,.12)}"
 "#spop.on{transform:translateY(0)}#spop .spop-in{position:relative;max-width:980px;margin:0 auto;padding:8px 44px 8px 12px}"
 "#spop .spop-lab{font:600 9px Inter,Arial,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:#7a7266;margin:0 0 4px}"
 "#spop img{display:block;width:100%;max-height:140px;object-fit:cover}"
 "#spop .spop-x{position:absolute;top:8px;right:8px;width:30px;height:30px;border:1px solid #1d1b16;background:#fff;font-size:18px;line-height:1;cursor:pointer;color:#1d1b16}"
 "@media(max-width:600px){#spop .spop-in{padding:8px 40px 8px 8px}#spop img{max-height:96px}}</style>"
 "<div id='spop' role='complementary' aria-label='Advertisement'><div class='spop-in'><p class='spop-lab'>Advertisement</p><img id='spop-img' alt=''><button type='button' class='spop-x' aria-label='Close advertisement'>&times;</button></div></div>"
 "<script>(function(){var ads="+json.dumps(SPORT_POP_ADS)+";var box=document.getElementById('spop');if(!box)return;var img=document.getElementById('spop-img');var seen=false;try{seen=sessionStorage.getItem('spop-closed')==='1'}catch(e){}"
 "var pick=Math.floor(Math.random()*ads.length);img.src='../'+ads[pick];var shown=false;"
 "function check(){if(shown||seen)return;var h=document.documentElement;var max=h.scrollHeight-window.innerHeight;if(max<=0)return;if(window.scrollY/max>=0.45){shown=true;box.classList.add('on')}}"
 "window.addEventListener('scroll',check,{passive:true});box.querySelector('.spop-x').addEventListener('click',function(){box.classList.remove('on');try{sessionStorage.setItem('spop-closed','1')}catch(e){}});})();</script>")
sm=[("/","1.0",None)]; idx=[]; newsitems=[]; rssitems=[]; allrecs=[]; today_d=datetime.date.today()
for a in arts:
    hd=a.get("headline")
    if not hd: continue
    slug=uniq(slugify(a.get("id") or hd)); url=f"{BASE}/stories/{slug}.html"
    stand=a.get("stand",""); desc=(stand or hd)[:200]; sec=a.get("sec",""); sub=a.get("sub","")
    eye=a.get("eyebrow") or (f"{sec} · {sub}" if sub else sec); by=a.get("byline") or "The Caribbean Ledger"
    filed=a.get("filed",""); pub=iso(filed); imgfn=wimg(slug,a["img"]) if a.get("img") else None
    img_abs=f"{BASE}/images/{imgfn}" if imgfn else f"{BASE}/og-card.png"
    hero=f"<img class='hero' src='../images/{imgfn}' alt='{esc(hd)}'>" if imgfn else ""
    person = by and 'ledger' not in by.lower() and 'desk' not in by.lower() and ' ' in by
    ld={"@context":"https://schema.org","@type":"NewsArticle","headline":hd[:110],"description":desc,"image":[img_abs],
        "mainEntityOfPage":{"@type":"WebPage","@id":url},"author":{"@type":"Person" if person else "Organization","name":by if person else "The Caribbean Ledger"},
        "publisher":{"@type":"Organization","name":"The Caribbean Ledger","logo":{"@type":"ImageObject","url":f"{BASE}/og-card.png"}},"articleSection":sec or "News"}
    if pub: ld["datePublished"]=pub; ld["dateModified"]=pub
    doc=f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg%20xmlns%3D%27http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg%27%20viewBox%3D%270%200%20200%20200%27%3E%3Ccircle%20cx%3D%27100%27%20cy%3D%27100%27%20r%3D%2796%27%20fill%3D%27%23000000%27%2F%3E%3Ctext%20x%3D%27100%27%20y%3D%27129%27%20fill%3D%27%23FFFFFF%27%20font-family%3D%27Georgia%2Cserif%27%20font-weight%3D%27900%27%20font-size%3D%2778%27%20text-anchor%3D%27middle%27%20letter-spacing%3D%27-4%27%3ETCL%3C%2Ftext%3E%3C%2Fsvg%3E">
<title>{esc(hd)} | The Caribbean Ledger</title><meta name="description" content="{esc(desc)}"><link rel="canonical" href="{url}">
<meta property="og:type" content="article"><meta property="og:site_name" content="The Caribbean Ledger"><meta property="og:title" content="{esc(hd)}">
<meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{img_abs}">
{f'<meta property="article:published_time" content="{pub}">' if pub else ''}<meta property="article:section" content="{esc(sec)}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{esc(hd)}"><meta name="twitter:description" content="{esc(desc)}"><meta name="twitter:image" content="{img_abs}">
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script><style>{CSS}</style></head><body>
<header class="mast"><div class="wrap"><a class="brand" href="{BASE}/">The Caribbean Ledger</a><span class="tag">Every island · One Caribbean</span></div></header>
<div class="wrap"><style>.back{{display:inline-block;margin:18px 0 6px;padding:8px 14px;border:1px solid #1d1b16;font:600 12px Inter,Arial,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:#1d1b16;text-decoration:none}}.back:hover{{background:#1d1b16;color:#fff}}.jtxt p{{text-align:justify;hyphens:auto}}</style><a class="back" href="{BASE}/" onclick="if(history.length>1&&document.referrer){{history.back();return false}}">&lsaquo; Back</a><article{'' if a.get('align')!='justify' else ' class="jus"'}><div class="eyebrow">{esc(eye)}</div><h1>{esc(hd)}</h1>{f'<p class="stand">{esc(stand)}</p>' if stand else ''}
<div class="byline">{('<img class="auth" src="'+a.get('authorImg')+'" alt="" width="44" height="44">') if a.get('authorImg') else ''}{esc(by)}{(' · '+esc(filed)) if filed else ''}</div>{hero}<div class="{'jtxt' if a.get('justify') else ''}">{blocks(a.get('blocks'))}</div>{support_box()}<div class="follow-line" style="margin-top:22px;font-family:Arial,sans-serif;font-size:14px;color:#4A4436">Follow The Caribbean Ledger: <a href="https://www.linkedin.com/company/119943944/" target="_blank" rel="noopener" aria-label="The Caribbean Ledger on LinkedIn" style="display:inline-block;width:22px;height:22px;vertical-align:middle;margin-left:8px;color:#0A66C2"><svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" fill="currentColor"><path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"/></svg></a><a href="https://www.facebook.com/profile.php?id=61596617801001" target="_blank" rel="noopener" aria-label="The Caribbean Ledger on Facebook" style="display:inline-block;width:22px;height:22px;vertical-align:middle;margin-left:10px;color:#1877F2"><svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" fill="currentColor"><path d="M24 12.073c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.99 4.388 10.954 10.125 11.854v-8.385H7.078v-3.47h3.047V9.43c0-3.007 1.792-4.669 4.533-4.669 1.312 0 2.686.235 2.686.235v2.953H15.83c-1.491 0-1.956.925-1.956 1.874v2.25h3.328l-.532 3.47h-2.796v8.385C19.612 23.027 24 18.062 24 12.073z"/></svg></a></div><p class="newsroom-contact" style="font-size:13px;color:var(--muted);border-top:1px solid var(--rule);padding-top:12px;margin-top:24px">Send news tips, corrections, or comments to <a href="mailto:newsroom@caribbeanledger.com">newsroom@caribbeanledger.com</a>.</p>
<a class="readapp" href="{BASE}/">Read more at The Caribbean Ledger &rsaquo;</a></article>
</div>{SITE_FOOT}{SPORT_POP_HTML if sec=='Sports' else ''}</body></html>"""
    open(f"{OUT}/stories/{slug}.html","w",encoding="utf-8").write(doc)
    sm.append((f"/stories/{slug}.html","0.8",pub)); idx.append((hd,f"/stories/{slug}.html",sec,filed))
    if pub:
        try:
            pd=datetime.date.fromisoformat(pub)
            rssitems.append((pd,hd,url,desc))
            if (today_d-pd).days<=2: newsitems.append((url,pub,hd))
        except Exception: pass
    allrecs.append((hd, f"/stories/{slug}.html", f"{hd} {stand} {eye} {sec} {sub}".lower(), filed, pub))
    _ihay=f"{hd} {stand} {sec} {sub} {a.get('island') or ''}"
    _irec={"hd":hd,"url":f"../stories/{slug}.html","eye":eye,"sec":sec,"stand":stand,"by":by,"filed":filed,"pub":pub or "","img":(f"../images/{imgfn}" if imgfn else ""),"words":str(a.get("words") or "0"),"big":bool(a.get("bigRead"))}
    caribbean_pool.append(_irec)
    for _fs,_fn,_ff,_fp in ISLAND_FEEDS:
        if _fs=='nevis' and str(a.get('island') or '').strip().lower()!='nevis' and (a.get('id') in {'skn_retail_bond_0924','skn_retail_bond_1007','20261024-kn-retail-bond','caribbean_sweep_0926'} or 'kitts' in str(a.get('sub') or '').lower()): continue
        if a.get("allIslands") or _fs in (a.get("islands") or []) or ISLAND_FEED_RX[_fs].search(_ihay) or str(a.get("island") or "").strip().lower()==_fn.lower():
            island_pools[_fs].append(_irec)
lis="\n".join(f"<li><a href='.{u[len('/stories'):]}'>{esc(h)}</a> <span class='m'>{esc(s)}{(' · '+esc(f)) if f else ''}</span></li>" for h,u,s,f in idx)
open(f"{OUT}/stories/index.html","w",encoding="utf-8").write(f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg%20xmlns%3D%27http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg%27%20viewBox%3D%270%200%20200%20200%27%3E%3Ccircle%20cx%3D%27100%27%20cy%3D%27100%27%20r%3D%2796%27%20fill%3D%27%23000000%27%2F%3E%3Ctext%20x%3D%27100%27%20y%3D%27129%27%20fill%3D%27%23FFFFFF%27%20font-family%3D%27Georgia%2Cserif%27%20font-weight%3D%27900%27%20font-size%3D%2778%27%20text-anchor%3D%27middle%27%20letter-spacing%3D%27-4%27%3ETCL%3C%2Ftext%3E%3C%2Fsvg%3E">
<title>All stories | The Caribbean Ledger</title><meta name="description" content="Every story from The Caribbean Ledger."><link rel="canonical" href="{BASE}/stories/">
<style>{CSS} li{{margin:8px 0;list-style:none}}ul{{padding:0}}.m{{font-family:Arial;font-size:12px;color:var(--muted)}}</style></head><body>
<header class="mast"><div class="wrap"><a class="brand" href="{BASE}/">The Caribbean Ledger</a><span class="tag">All stories</span></div></header>
<div class="wrap"><h1>All stories</h1><ul>{lis}</ul></div>{SITE_FOOT}</body></html>""")
sm.append(("/stories/","0.6",None))

# --- Country and topic hubs: SEO landing pages for the searches people actually type ---
os.makedirs(OUT+"/topics", exist_ok=True)
HUBS=[
 ("jamaica","Jamaica","Jamaica business, markets and economy news, from The Caribbean Ledger.",r"jamaic|kingston|\bjse\b|bank of jamaica|\bboj\b|montego|gracekennedy|ncb"),
 ("guyana","Guyana","Guyana oil, business and economy news, from The Caribbean Ledger.",r"guyan|georgetown|gasci|stabroek|exxon"),
 ("trinidad-and-tobago","Trinidad and Tobago","Trinidad and Tobago business, energy and markets news, from The Caribbean Ledger.",r"trinidad|tobago|port of spain|\bttse\b|ansa|point lisas"),
 ("barbados","Barbados","Barbados business and economy news, from The Caribbean Ledger.",r"barbado|bridgetown|\bbse\b"),
 ("bahamas","The Bahamas","The Bahamas business, tourism and economy news, from The Caribbean Ledger.",r"baham|nassau"),
 ("st-kitts-and-nevis","St. Kitts and Nevis","St. Kitts and Nevis business, markets and economy news, from The Caribbean Ledger.",r"st\.? kitts|saint kitts|\bnevis\b|basseterre|kittitian|\bskn\b|charlestown"),
 ("st-vincent-and-the-grenadines","St. Vincent and the Grenadines","St. Vincent and the Grenadines business and economy news, from The Caribbean Ledger.",r"st\.? vincent|saint vincent|grenadines|kingstown|argyle|vincentian|\bsvg\b"),
 ("grenada","Grenada","Grenada business, tourism and economy news, from The Caribbean Ledger.",r"\bgrenada\b|st\.? george's|st georges|grenadian|spice isle"),
 ("saint-lucia","Saint Lucia","Saint Lucia business, tourism and economy news, from The Caribbean Ledger.",r"st\.? lucia|saint lucia|castries|\bslu\b"),
 ("dominica","Dominica","Dominica business and economy news, from The Caribbean Ledger.",r"\bdominica\b|roseau"),
 ("antigua-and-barbuda","Antigua and Barbuda","Antigua and Barbuda business, tourism and economy news, from The Caribbean Ledger.",r"antigua|barbuda|st\.? john's"),
 ("dominican-republic","Dominican Republic","Dominican Republic business, markets and economy news, from The Caribbean Ledger.",r"dominican republic|santo domingo"),
 ("belize","Belize","Belize business and economy news, from The Caribbean Ledger.",r"\bbelize|belmopan"),
 ("suriname","Suriname","Suriname oil, business and economy news, from The Caribbean Ledger.",r"suriname|paramaribo|surinamese"),
 ("haiti","Haiti","Haiti business, economy and reconstruction news, from The Caribbean Ledger.",r"\bhaiti\b|haitian|port-au-prince"),
 ("curacao-and-st-maarten","Curacao and St. Maarten","Curacao and St. Maarten banking, business and economy news, from The Caribbean Ledger.",r"cura[cç]ao|st\.? maarten|sint maarten|willemstad|philipsburg"),
 ("cayman-islands","Cayman Islands","Cayman Islands finance, funds and economy news, from The Caribbean Ledger.",r"cayman"),
 ("turks-and-caicos","Turks and Caicos","Turks and Caicos business and tourism news, from The Caribbean Ledger.",r"turks|caicos|providenciales"),
 ("aruba","Aruba","Aruba tourism, business and economy news, from The Caribbean Ledger.",r"\baruba\b|oranjestad"),
 ("bonaire","Bonaire","Bonaire news from The Caribbean Ledger: business, tourism, government and the reef economy.",r"bonaire|kralendijk"),
 ("sint-maarten","Sint Maarten","Sint Maarten news from The Caribbean Ledger: government, tourism, finance and Kingdom affairs.",r"sint maarten|st\.? maarten|philipsburg|\bsxm\b"),
 ("anguilla","Anguilla","Anguilla news from The Caribbean Ledger: budgets, tourism, housing and government.",r"anguilla"),
 ("montserrat","Montserrat","Montserrat news from The Caribbean Ledger: budget, public finance, air links and government.",r"montserrat|plymouth|\bmvo\b"),
 ("us-virgin-islands","US Virgin Islands","US Virgin Islands news from The Caribbean Ledger: government, economy, tourism and business.",r"virgin islands|\busvi\b|st\.? thomas|st\.? croix|charlotte amalie"),
 ("british-virgin-islands","British Virgin Islands","British Virgin Islands news from The Caribbean Ledger: government, finance, tourism and business.",r"british virgin|\bbvi\b|road town|tortola"),
 ("puerto-rico","Puerto Rico","Puerto Rico news from The Caribbean Ledger: economy, government, energy and business.",r"puerto rico|san juan|puerto rican"),
 ("cuba","Cuba","Cuba news from The Caribbean Ledger: economy, energy, power and the region.",r"\bcuba\b|havana|cuban"),
 ("saba-and-st-eustatius","Saba and St. Eustatius","Saba and St. Eustatius news from The Caribbean Ledger: government, budgets and island life.",r"\bsaba\b|eustatius|statia"),
 ("energy","Energy","Caribbean oil, gas and energy news, from The Caribbean Ledger.",r"\boil\b|\bgas\b|energy|petroleum|\blng\b|exxon|stabroek|refiner"),
 ("tourism","Tourism","Caribbean tourism and travel-business news, from The Caribbean Ledger.",r"touris|arrivals|hotel|cruise|stayover|visitor"),
 ("banking","Banking and Finance","Caribbean banking, finance and markets news, from The Caribbean Ledger.",r"\bbank|finance|\bloan|credit union|central bank|interest rate|de-risk|de-risk"),
 ("markets","Caribbean Markets","Caribbean markets, stock exchanges and investing news, from The Caribbean Ledger.",r"\bmarket|stock exchange|\bjse\b|\bttse\b|\bbse\b|\bgasci\b|\becse\b|\bdse\b|equit|\bbond\b|investor|\bindex\b|shares?\b|listing"),
 ("economy","Caribbean Economy","Caribbean economy, growth, inflation and public finance news, from The Caribbean Ledger.",r"\beconom|\bgdp\b|inflation|growth|fiscal|public finance|\bdebt\b|\bimf\b|budget|deficit|remittance"),
 ("politics","Caribbean Politics","Caribbean politics, elections and governance news, from The Caribbean Ledger.",r"politic|election|parliament|\bgovernment\b|prime minister|governance|\bcaricom\b|\bminister\b|\bcabinet\b|\bvote\b|opposition"),
 ("policy","Caribbean Policy","Caribbean policy, regulation and reform news, from The Caribbean Ledger.",r"\bpolicy\b|\bpolicies\b|regulat|\breform|legislat|\bfiscal\b|monetary|\btrade\b|public finance|\btariff|sanction|\bframework|\bmandate\b"),
 ("sports","Caribbean Sports","Caribbean sports news: cricket, football, athletics and the diaspora, from The Caribbean Ledger.",r"\bsports?\b|cricket|\bwindies\b|\bt20\b|\bcpl\b|football|\bfifa\b|athletic|olympic|\bnba\b|\bmlb\b|\bnfl\b|premier league|soca warriors|reggae boyz|\btrack\b|sprinter|\bgoal\b|tournament"),
 ("careers","Caribbean Jobs and Careers","Caribbean jobs, careers and hiring news, from The Caribbean Ledger.",r"\bjobs?\b|career|hiring|vacanc|\bemploy|recruit|workforce|labou?r market|\bwages?\b|talent"),
 ("lifestyle","Caribbean Lifestyle","Caribbean lifestyle, food, travel and living, from The Caribbean Ledger.",r"lifestyle|\bfood\b|cuisine|restaurant|\btravel\b|wellness|real estate|propert|luxury|\bliving\b|dining"),
 ("culture","Caribbean Culture","Caribbean culture, arts, music and heritage, from The Caribbean Ledger.",r"cultur|\barts?\b|\bmusic\b|heritage|\bfestival|creole|literature|\bfilm\b|reggae|dancehall|\bsoca\b|calypso|museum"),
 ("carnival","Caribbean Carnival","Caribbean carnival, mas, soca and the road, from The Caribbean Ledger.",r"carnival|\bmas\b|masquerade|\bsoca\b|calypso|j'?ouvert|bacchanal|crop over|junkanoo|\bfete\b"),
]
hub_nav=[]
for hslug,hname,hdesc,pat in HUBS:
    rx=re.compile(pat,re.I)
    ms=[r for r in allrecs if rx.search(r[2])]
    ms.sort(key=lambda r:(r[4] or ""),reverse=True)
    if not ms: continue
    hurl=f"{BASE}/topics/{hslug}.html"
    li=[]
    for h,u,_t,fl,_p in ms[:40]:
        meta=(" <span class='m'>"+esc(fl)+"</span>") if fl else ""
        li.append("<li><a href='../stories/"+esc(u.rsplit('/',1)[-1])+"'>"+esc(h)+"</a>"+meta+"</li>")
    items="".join(li)
    hld={"@context":"https://schema.org","@type":"CollectionPage","name":f"{hname} news | The Caribbean Ledger","description":hdesc,"url":hurl,"isPartOf":{"@type":"WebSite","name":"The Caribbean Ledger","url":BASE+"/"},"publisher":{"@type":"Organization","name":"The Caribbean Ledger"}}
    hdoc=f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg%20xmlns%3D%27http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg%27%20viewBox%3D%270%200%20200%20200%27%3E%3Ccircle%20cx%3D%27100%27%20cy%3D%27100%27%20r%3D%2796%27%20fill%3D%27%23000000%27%2F%3E%3Ctext%20x%3D%27100%27%20y%3D%27129%27%20fill%3D%27%23FFFFFF%27%20font-family%3D%27Georgia%2Cserif%27%20font-weight%3D%27900%27%20font-size%3D%2778%27%20text-anchor%3D%27middle%27%20letter-spacing%3D%27-4%27%3ETCL%3C%2Ftext%3E%3C%2Fsvg%3E">
<title>{esc(hname)} news | The Caribbean Ledger</title><meta name="description" content="{esc(hdesc)}"><link rel="canonical" href="{hurl}">
<meta property="og:type" content="website"><meta property="og:title" content="{esc(hname)} news | The Caribbean Ledger"><meta property="og:description" content="{esc(hdesc)}"><meta property="og:url" content="{hurl}"><meta property="og:image" content="{BASE}/og-card.png">
<script type="application/ld+json">{json.dumps(hld,ensure_ascii=False)}</script>
<style>{CSS} li{{margin:9px 0;list-style:none}}ul{{padding:0}}.m{{font-family:Arial;font-size:12px;color:var(--muted)}}h1{{margin-top:6px}}.lead{{font-size:18px;color:var(--ink2);margin:0 0 22px}}</style></head><body>
<header class="mast"><div class="wrap"><a class="brand" href="{BASE}/">The Caribbean Ledger</a><span class="tag">{esc(hname)}</span></div></header>
<div class="wrap"><div class="eyebrow">Caribbean Ledger · Topic</div><h1>{esc(hname)} news</h1><p class="lead">{esc(hdesc)}</p><ul>{items}</ul>
</div>{SITE_FOOT}</body></html>"""
    open(f"{OUT}/topics/{hslug}.html","w",encoding="utf-8").write(hdoc)
    sm.append((f"/topics/{hslug}.html","0.7",today_d.isoformat()))
    hub_nav.append((hname,hurl,len(ms)))

# --- Island pages: three scrolling article rows, built from the same story data for every island ---
# Rows sit on the island page so readers stay there (advertiser views stay on the page).
# Pages carry placeholders: <!--ISLAND_ROW:markets-->, <!--ISLAND_ROW:sportlife-->, <!--ISLAND_ROW:caribbean-->.
MARKET_SECS={"markets","economy","policy","politics and policy","politics","finance","companies"}
SPORTLIFE_SECS={"sport","sports","lifestyle"}
ISLAND_PAGE_KEYS={_ff:(_fs,_fn) for _fs,_fn,_ff,_fp in ISLAND_FEEDS}
_ICON_SEARCH="<svg viewBox='0 0 24 24' aria-hidden='true' focusable='false'><circle cx='11' cy='11' r='6.5'/><path d='M20 20l-4.2-4.2'/></svg>"
_ICON_LEFT="<svg viewBox='0 0 24 24' aria-hidden='true' focusable='false'><path d='M15 5l-7 7 7 7'/></svg>"
_ICON_RIGHT="<svg viewBox='0 0 24 24' aria-hidden='true' focusable='false'><path d='M9 5l7 7-7 7'/></svg>"
ISLAND_ROW_CSS=""".irow{border-bottom:1px solid #d8cfba;padding-bottom:0!important;margin-bottom:0!important}
.irow .iv2-bh{align-items:center;gap:16px;flex-wrap:wrap;padding-bottom:0}
.irow .iv2-bh .t{font-family:Fraunces,Georgia,serif;font-size:22px;line-height:1.25;font-weight:700;color:#1d1b16}
.irow-tools{display:flex;align-items:center;gap:18px;flex-wrap:wrap;margin-left:auto;min-width:0}
.irow-search{position:relative;display:flex;align-items:center;flex:0 1 340px;width:340px;min-width:240px;max-width:100%;height:44px;box-sizing:border-box;padding:0 8px 0 16px;background:#fff;border:1px solid #d8cfba;border-radius:999px;box-shadow:0 1px 2px rgba(40,30,10,.05);transition:border-color .2s ease,box-shadow .2s ease;cursor:text}
.irow-search:hover{border-color:#c9bd9d}
.irow-search:focus-within{border-color:#B89849;box-shadow:0 0 0 4px rgba(184,152,73,.16)}
.irow-search svg{flex:0 0 auto;width:16px;height:16px;margin-right:10px;color:#8a8273;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.irow-q{flex:1 1 auto;min-width:0;height:100%;border:0;outline:0;background:transparent;font-family:Inter,sans-serif;font-size:14px;color:#1d1b16;padding:0;margin:0;-webkit-appearance:none;appearance:none}
.irow-q::placeholder{color:#8a8273;opacity:1}
.irow-q::-webkit-search-cancel-button,.irow-q::-webkit-search-decoration{-webkit-appearance:none;display:none}
.irow-clear{flex:0 0 auto;width:26px;height:26px;margin-left:6px;border:0;border-radius:50%;background:#f1ebdc;color:#6f6656;font-size:16px;line-height:1;cursor:pointer;padding:0;display:inline-flex;align-items:center;justify-content:center}
.irow-clear[hidden]{display:none}
.irow-clear:hover{background:#e7dfd0;color:#1d1b16}
.irow-count{font-family:Inter,sans-serif;font-size:12px;letter-spacing:.04em;color:#6f6656;white-space:nowrap}
.irow-count[hidden]{display:none}
.irail-ctl{display:inline-flex;align-items:center;gap:12px}
.irail-ctl button{width:40px;height:40px;border-radius:50%;border:1px solid #d8cfba;background:#fff;color:#1d1b16;display:inline-flex;align-items:center;justify-content:center;cursor:pointer;padding:0;margin:0;box-shadow:0 1px 2px rgba(40,30,10,.05);transition:background .2s ease,border-color .2s ease,color .2s ease,opacity .2s ease}
.irail-ctl button svg{width:16px;height:16px;fill:none;stroke:currentColor;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}
.irail-ctl button:hover:not(:disabled){background:#1d1b16;border-color:#1d1b16;color:#F9F4E8}
.irail-ctl button:focus-visible,.irow-clear:focus-visible{outline:2px solid #B89849;outline-offset:2px}
.irail-ctl button:disabled{opacity:.35;cursor:default}
.irail-bar{position:relative;width:72px;height:2px;border-radius:2px;background:#e4dccb;overflow:hidden}
.irail-bar i{position:absolute;left:0;top:0;bottom:0;width:30%;background:#B89849;border-radius:2px;transition:left .3s ease,width .3s ease}
.irow .irail{display:flex!important;flex-wrap:nowrap!important;grid-template-columns:none!important;gap:24px;overflow-x:auto;scroll-snap-type:x mandatory;scroll-behavior:smooth;margin:24px 0 0;padding:0;scrollbar-width:none;-ms-overflow-style:none}
.irow .irail::-webkit-scrollbar{display:none}
.irow .irail .iv2-c{flex:0 0 calc((100% - 72px)/4);width:calc((100% - 72px)/4);min-width:0;padding:0;border:0;scroll-snap-align:start;display:flex;flex-direction:column;align-items:stretch;color:inherit;text-decoration:none!important;cursor:pointer;position:relative}
.irow .irail .iv2-c[hidden]{display:none!important}
.irow .irail .iv2-c+.iv2-c::before{content:"";position:absolute;left:-12px;top:0;bottom:0;width:1px;background:#d8cfba}
.irow .irail .iv2-cov{aspect-ratio:16/9;overflow:hidden;background:#e7dfd0}
.irow .irail .iv2-cov img{width:100%;height:100%;object-fit:cover;display:block;transition:transform .5s ease}
.irow .irail .iv2-c:hover .iv2-cov img{transform:scale(1.03)}
.irow .irail .iv2-eb{display:block;margin-top:14px;font-family:Inter,sans-serif;font-size:11px;font-weight:600;letter-spacing:.12em;text-transform:uppercase;color:#6f6656;line-height:1.4}
.irow .irail .iv2-c h3{font-family:Fraunces,Georgia,serif;font-weight:700;font-size:21px;line-height:1.18;margin:8px 0 0;color:#1d1b16}
.irow .irail .iv2-c p{font-family:Georgia,serif;font-size:15px;line-height:1.5;margin:10px 0 0;color:#3a372f;text-align:left;hyphens:manual;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.irow,.irow *{text-align:left!important}
.irow .irail .iv2-c,.irow .irail .iv2-c *{text-decoration:none!important}
.irow-none{font-family:Georgia,serif;font-style:italic;color:#6f6656;margin:24px 0 0;font-size:15px}
.irow-none[hidden]{display:none}
.irow-empty{font-family:Georgia,serif;color:#6b6457;margin:14px 0}
@media (max-width:900px){.irow .irail .iv2-c{flex-basis:calc((100% - 24px)/2);width:calc((100% - 24px)/2)}}
@media (max-width:520px){.irow .irail .iv2-c{flex-basis:100%;width:100%}.irow-search{width:100%}.irow-tools{width:100%;margin-left:0}}"""
ISLAND_ROW_JS="""(function(){
var reduce=false;try{reduce=window.matchMedia('(prefers-reduced-motion: reduce)').matches}catch(e){}
document.querySelectorAll('.irow').forEach(function(row){
  var rail=row.querySelector('.irail'); if(!rail) return;
  var prev=row.querySelector('.irail-prev'),next=row.querySelector('.irail-next'),bar=row.querySelector('.irail-bar i');
  var q=row.querySelector('.irow-q'),clr=row.querySelector('.irow-clear'),cnt=row.querySelector('.irow-count'),none=row.querySelector('.irow-none');
  function all(){return Array.prototype.slice.call(rail.querySelectorAll('.iv2-c'));}
  function vis(){return all().filter(function(c){return !c.hidden;});}
  function gap(){return parseFloat(getComputedStyle(rail).columnGap)||24;}
  function page(){var cs=vis(); if(cs.length<2) return rail.clientWidth; var g=gap(); var cw=cs[0].offsetWidth+g; var n=Math.max(1,Math.round((rail.clientWidth+g)/cw)); return n*cw;}
  function step(d){rail.scrollBy({left:d*page(),behavior:reduce?'auto':'smooth'});}
  function state(){
    var max=rail.scrollWidth-rail.clientWidth, x=rail.scrollLeft, scrollable=max>4;
    if(prev) prev.disabled=!scrollable||x<=4;
    if(next) next.disabled=!scrollable||x>=max-4;
    if(bar){var w=Math.max(rail.clientWidth/Math.max(rail.scrollWidth,1)*100,18); var left=scrollable?(x/max)*(100-w):0; bar.style.width=(scrollable?w:100)+'%'; bar.style.left=left+'%';}
  }
  if(prev) prev.addEventListener('click',function(){step(-1)});
  if(next) next.addEventListener('click',function(){step(1)});
  rail.addEventListener('scroll',state,{passive:true});
  window.addEventListener('resize',state);
  var paused=false;
  row.addEventListener('mouseenter',function(){paused=true});
  row.addEventListener('mouseleave',function(){paused=false});
  if(!reduce){setInterval(function(){
    if(paused||document.hidden||rail.scrollWidth<=rail.clientWidth+4) return;
    if(rail.scrollLeft+rail.clientWidth>=rail.scrollWidth-4){rail.scrollTo({left:0,behavior:'smooth'});}else{step(1);}
  },6000);}
  function apply(){
    var v=q?q.value.trim().toLowerCase():'';
    all().forEach(function(c){c.hidden=!!v&&(c.getAttribute('data-text')||'').indexOf(v)<0;});
    var n=vis().length, t=all().length;
    if(clr) clr.hidden=!v;
    if(cnt){cnt.hidden=!v; cnt.textContent=n===1?'1 story':n+' of '+t+' stories';}
    if(none) none.hidden=!(v&&n===0);
    rail.scrollTo({left:0});
    state();
  }
  if(q){
    q.addEventListener('input',apply);
    q.addEventListener('keydown',function(e){if(e.key==='Escape'&&q.value){q.value='';apply();}});
  }
  if(clr) clr.addEventListener('click',function(){q.value='';apply();q.focus();});
  state();
});
})();"""
def _row_cards(items):
    out=[]
    for p in items:
        cov=f"<div class='iv2-cov'><img src='{esc(p['img'])}' alt='' loading='lazy'></div>"
        txt=(p["hd"]+" "+p["stand"]+" "+p["sec"]+" "+p["by"]).lower()
        out.append(f"<a class='iv2-c' href='{esc(p['url'])}' data-text=\"{esc(txt)}\">"
                   f"{cov}<span class='iv2-eb'>{esc(p['eye'])}</span><h3>{esc(p['hd'])}</h3><p>{esc(p['stand'])}</p></a>")
    return "".join(out)
def _row_band(kind, iname, title, items, search=False):
    q=(f"<label class='irow-search'>{_ICON_SEARCH}<input class='irow-q' type='search' placeholder='Search {esc(iname)}' aria-label='Search {esc(iname)} articles' autocomplete='off'>"
       f"<button type='button' class='irow-clear' aria-label='Clear search' hidden>&times;</button></label>"
       f"<span class='irow-count' aria-live='polite' hidden></span>") if search else ""
    ctl=(f"<span class='irail-ctl'><button type='button' class='irail-prev' aria-label='Previous stories'>{_ICON_LEFT}</button>"
         f"<span class='irail-bar' aria-hidden='true'><i></i></span>"
         f"<button type='button' class='irail-next' aria-label='Next stories'>{_ICON_RIGHT}</button></span>")
    body=(f"<div class='iv2-g irail'>{_row_cards(items)}</div>"
          f"<p class='irow-none' hidden>No {esc(iname)} stories match that search. Try a name, a sector or a country.</p>") if items \
         else f"<p class='irow-empty'>{esc(iname)} stories will appear here as they are published.</p>"
    return f"<section class='iv2-band irow irow-{kind}'><div class='iv2-bh'><span class='t'>{esc(title)}</span><span class='irow-tools'>{q}{ctl}</span></div>{body}</section>"
def _band_items(primary, cap=12, floor=5, filler=None):
    # Only stories with a cover photo enter a row (FT card standard). Up to 12 island items; if fewer than 8,
    # the row is filled from the whole Ledger so every row scrolls in the same four-column structure.
    out=[]; seen=set()
    def take(src, limit):
        for p in src:
            if len(out)>=limit: break
            if not p.get("img") or p["url"] in seen: continue
            seen.add(p["url"]); out.append(p)
    take(primary, cap)
    if len(out)<floor and filler: take(filler, floor)
    return out
def _row_cards(items):
    out=[]
    for p in items:
        cov=f"<div class='iv2-cov'><img src='{esc(p['img'])}' alt='' loading='lazy'></div>"
        txt=(p["hd"]+" "+p["stand"]+" "+p["sec"]+" "+p["by"]).lower()
        out.append(f"<a class='iv2-c' href='{esc(p['url'])}' data-text=\"{esc(txt)}\">"
                   f"{cov}<span class='iv2-eb'>{esc(p['eye'])}</span><h3>{esc(p['hd'])}</h3><p>{esc(p['stand'])}</p><div class='iv2-by'>The Caribbean Ledger</div></a>")
    return "".join(out)
def _row_band(kind, iname, title, items, search=False):
    q=(f"<input class='irow-q' type='search' placeholder='Search for a specific {esc(iname)} article' aria-label='Search {esc(iname)} articles'>") if search else ""
    ctl="<span class='irail-ctl'><button type='button' class='irail-prev' aria-label='Previous stories'>&lsaquo;</button><button type='button' class='irail-next' aria-label='Next stories'>&rsaquo;</button></span>"
    body=(f"<div class='iv2-g irail'>{_row_cards(items)}</div>" if items
          else f"<p class='irow-empty'>{esc(iname)} stories will appear here as they are published.</p>")
    return f"<section class='iv2-band irow irow-{kind}'><div class='iv2-bh'><span class='t'>{esc(title)}</span><span class='irow-tools'>{q}{ctl}</span></div>{body}</section>"
def _island_rows_sub(fname, s):
    if fname not in ISLAND_PAGE_KEYS or "<!--ISLAND_ROW:" not in s: return s
    fs,fn=ISLAND_PAGE_KEYS[fname]
    pool=island_pools[fs]
    mk=_row_band("markets",fn,f"{fn} Markets, Economy, Policy, and Politics articles",
                 _band_items([p for p in pool if p["sec"].strip().lower() not in SPORTLIFE_SECS], filler=[p for p in caribbean_pool if p["sec"].strip().lower() in MARKET_SECS]),search=True)
    sl=_row_band("sportlife",fn,f"{fn} Sports and Lifestyle articles",
                 _band_items([p for p in pool if p["sec"].strip().lower() in SPORTLIFE_SECS and p["hd"] not in {q["hd"] for q in pool if q["sec"].strip().lower() not in SPORTLIFE_SECS}], filler=[p for p in caribbean_pool if p["sec"].strip().lower() in {"sport","sports"}]))
    # The island page shows only its own stories: no empty "Around the Caribbean" row, no off-topic filler.
    s=s.replace("<!--ISLAND_ROW:markets-->",mk).replace("<!--ISLAND_ROW:sportlife-->",sl).replace("<!--ISLAND_ROW:caribbean-->","")
    # Island pages have no </head> in their source, so the row styles and script go in just before </body>.
    s=s.replace("</body>","<style>"+ISLAND_ROW_CSS+"</style><script>"+ISLAND_ROW_JS+"</script></body>",1)
    return s

today=datetime.date.today().isoformat()
rows=[f"  <url><loc>{BASE}{loc}</loc><lastmod>{lm or today}</lastmod><priority>{pr}</priority></url>" for loc,pr,lm in sm]
open(f"{OUT}/sitemap.xml","w",encoding="utf-8").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+"\n".join(rows)+"\n</urlset>\n")
open(f"{OUT}/robots.txt","w",encoding="utf-8").write(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\nSitemap: {BASE}/news-sitemap.xml\n")

# --- Google News sitemap (articles from the last 2 days only, per Google News rules) ---
nrows=[]
for loc,pub,hd in newsitems:
    nrows.append(f'  <url><loc>{loc}</loc><news:news><news:publication><news:name>The Caribbean Ledger</news:name><news:language>en</news:language></news:publication><news:publication_date>{pub}</news:publication_date><news:title>{esc(hd)}</news:title></news:news></url>')
open(f"{OUT}/news-sitemap.xml","w",encoding="utf-8").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">\n'+"\n".join(nrows)+"\n</urlset>\n")

# --- RSS feed (newest 40, for Google News, aggregators and readers) ---
rssitems.sort(key=lambda r:r[0], reverse=True)
ritems=[]
for pd,hd,url,desc in rssitems[:40]:
    pubrfc=datetime.datetime(pd.year,pd.month,pd.day).strftime("%a, %d %b %Y 08:00:00 GMT")
    ritems.append(f"<item><title>{esc(hd)}</title><link>{url}</link><guid>{url}</guid><pubDate>{pubrfc}</pubDate><description>{esc(desc)}</description></item>")
open(f"{OUT}/rss.xml","w",encoding="utf-8").write('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>The Caribbean Ledger</title><link>'+BASE+'/</link><description>Business, markets and policy across the Caribbean and its diaspora.</description><language>en</language>\n'+"\n".join(ritems)+"\n</channel></rss>\n")

# --- keep the custom domain pinned on every deploy, and serve a graceful 404 ---
host = BASE.split("://")[-1].strip("/")
open(f"{OUT}/CNAME","w",encoding="utf-8").write(host + "\n")
open(f"{OUT}/404.html","w",encoding="utf-8").write(
    '<!doctype html><html lang="en"><head><meta charset="utf-8">'
    '<title>The Caribbean Ledger</title>'
    '<meta name="robots" content="noindex">'
    f'<link rel="canonical" href="{BASE}/">'
    f'<meta http-equiv="refresh" content="0; url={BASE}/">'
    f'<script>location.replace("{BASE}/");</script>'
    '<style>body{background:#FBF6E9;color:#0F1B2D;font-family:Georgia,serif;'
    'display:flex;align-items:center;justify-content:center;height:100vh;margin:0}</style>'
    '</head><body>Taking you to The Caribbean Ledger&hellip;</body></html>')

# --- Breaking News page (mid-day items from content/breaking.json, newest first) ---
_brk_rows = "".join(
    f'<li class="brk-row"><span class="brk-w">{esc(b.get("when") or b.get("filed") or "")}</span>'
    + (f'<a href="{esc(b["link"])}">{esc(b["headline"])}</a>' if b.get("link") else f'<span class="brk-h">{esc(b["headline"])}</span>')
    + (f'<p>{esc(b["stand"])}</p>' if b.get("stand") else "")
    + "</li>"
    for b in _brk)
_brk_empty = '<li class="brk-row"><span class="brk-h">No breaking stories right now.</span></li>'
open(f"{OUT}/breaking.html", "w", encoding="utf-8").write(
    '<!doctype html><html lang="en"><head><meta charset="utf-8">'
    '<meta name="viewport" content="width=device-width,initial-scale=1">'
    '<title>Breaking News | The Caribbean Ledger</title>'
    f'<link rel="canonical" href="{BASE}/breaking.html">'
    '<style>body{margin:0;background:#FBF6E9;color:#0B2545;font-family:Georgia,serif}'
    '.wrap{max-width:760px;margin:0 auto;padding:28px max(16px,env(safe-area-inset-left,0px)) 48px}'
    '.lab{font-family:Arial,sans-serif;font-size:11px;letter-spacing:.18em;text-transform:uppercase;color:#8F6E2E;margin:0 0 6px}'
    'h1{font-size:30px;margin:0 0 6px}.intro{font-family:Arial,sans-serif;font-size:14px;color:#4A4436;margin:0 0 22px}'
    'ul{list-style:none;margin:0;padding:0;border-top:2px solid #0B2545}'
    '.brk-row{padding:16px 0;border-bottom:1px solid #E4DAC0}'
    '.brk-w{display:block;font-family:Arial,sans-serif;font-size:12px;letter-spacing:.06em;color:#8F6E2E;text-transform:uppercase;margin-bottom:4px}'
    '.brk-row a,.brk-h{font-size:21px;font-weight:bold;color:#0B2545;text-decoration:none;line-height:1.25}'
    '.brk-row p{font-size:16px;color:#4A4436;margin:6px 0 0;line-height:1.5}'
    '.back{display:inline-block;margin-top:26px;font-family:Arial,sans-serif;font-size:13px;color:#8F6E2E}</style>'
    '</head><body><main class="wrap">'
    '<div class="lab">The Caribbean Ledger</div><h1>Breaking News</h1>'
    '<p class="intro">Mid-day stories, filed between our morning editions.</p>'
    f'<ul>{_brk_rows or _brk_empty}</ul>'
    '<a class="back" href="index.html">Back to the front page</a>'
    '</main></body></html>')

# --- SEO: give the JavaScript homepage a crawlable headline index ---
# The front page is an app, so a search engine that does not run the app sees no text
# and no links. This adds a no-JS section with the latest headlines and every section,
# so crawlers can read real content and reach each static story page and topic hub.
try:
    _hp_path = os.path.join(OUT, "index.html")
    _hp = _rt_read(_hp_path)
    if "ledger-headlines" not in _hp:
        _items = "".join(
            f'<li><a href="{u}">{esc(h)}</a></li>' for h, u, _se, _fi in idx[:40])
        _hubs = " &middot; ".join(
            f'<a href="{hu}">{esc(hn)}</a>' for hn, hu, _hc in hub_nav)
        _block = (
            '<noscript><section id="ledger-headlines">'
            '<h1>The Caribbean Ledger &mdash; Caribbean business, markets and policy news</h1>'
            "<p>The region's business and policy paper of record. Latest headlines from across the basin:</p>"
            f'<ul>{_items}</ul>'
            f'<p>Sections: {_hubs} &middot; <a href="/stories/">All stories</a></p>'
            '</section></noscript>')
        _hp = _hp.replace("</body>", _block + "</body>", 1)
        _rt_write(_hp_path, _hp)
        print("seo: crawlable homepage index injected (%d headlines, %d sections)"
              % (min(40, len(idx)), len(hub_nav)))
except Exception as _e:
    print("seo: homepage index skipped:", _e)

# --- inject Google Analytics into every generated page (front page, articles, topic hubs) ---
ga_injected = 0
if GA_ID:
    tag = ga_tag()
    for _root, _dirs, _files in os.walk(OUT):
        for _fn in _files:
            if _fn.endswith(".html"):
                _p = os.path.join(_root, _fn)
                _s = _rt_read(_p)
                _changed = False
                # activate any pre-placed GA tag that still holds the placeholder id
                if "G-XXXXXXXXXX" in _s:
                    _s = _s.replace("G-XXXXXXXXXX", GA_ID); _changed = True
                # inject a GA tag into pages that have none
                if "gtag/js?id=" not in _s and "</head>" in _s:
                    _s = _s.replace("</head>", tag + "</head>", 1); _changed = True
                if _changed:
                    _rt_write(_p, _s); ga_injected += 1

# Ledger Table page: approved build, copied as-is into dist/la/
# Lifestyle & Arts pages (pages/lifestyle-arts-*.html) and their pictures are published under dist/la/.
# The locked old island design in archive/ is never copied.
_pages = os.path.join(ROOT, "pages")
if os.path.isdir(_pages):
    _keep = [f for f in os.listdir(_pages)]
    os.makedirs(os.path.join(OUT, "la"), exist_ok=True)
    for _f in _keep:
        _src = os.path.join(_pages, _f)
        if os.path.isdir(_src):
            shutil.copytree(_src, os.path.join(OUT, "la", _f), dirs_exist_ok=True)
        else:
            shutil.copy2(_src, os.path.join(OUT, "la", _f))

# Individual island pages (island-pages/*.html) and their pictures are published under dist/island/.
# At publish time: links to Lifestyle & Arts pages move from ../pages/ to ../la/, the Antigua preview's
# local-file ad links become plain "#" links, its missing saved stylesheet is replaced with the Google Fonts
# stylesheet every page uses, and the word "preview" is removed from the title. The source files are not changed.
# Paused: the individual island pages are not published until they match the approved Antigua layout and are checked visually.
# To publish again, set ISLAND_PAGES_LIVE = True.
ISLAND_PAGES_LIVE = True
_islands = os.path.join(ROOT, "island-pages")
if ISLAND_PAGES_LIVE and os.path.isdir(_islands):
    _iout = os.path.join(OUT, "island")
    os.makedirs(_iout, exist_ok=True)
    _fonts = ('<link href="https://fonts.googleapis.com/css2?family=Fraunces:wght@400;500;600'
              '&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;700&display=swap" rel="stylesheet">')
    for _f in os.listdir(_islands):
        _src = os.path.join(_islands, _f)
        if os.path.isdir(_src):
            shutil.copytree(_src, os.path.join(_iout, _f), dirs_exist_ok=True)
        elif _f.endswith(".html"):
            _s = open(_src, encoding="utf-8").read()
            _s = _s.replace("../pages/", "../la/")
            _s = re.sub(r'file:///[^"#]*#', '#', _s)
            _s = re.sub(r'<!-- saved from url=[^>]*-->', '', _s)
            _s = re.sub(r'<link href="\./[^"]*preview_files/css2" rel="stylesheet">', _fonts, _s)
            if "fonts.googleapis.com" not in _s and "</head>" in _s:
                _s = _s.replace("</head>", _fonts + "</head>", 1)
            _s = _s.replace("Antigua and Barbuda island page preview", "Antigua and Barbuda island page")
            _s = _island_rows_sub(_f, _s)
            open(os.path.join(_iout, _f), "w", encoding="utf-8").write(_s)
        else:
            shutil.copy2(_src, os.path.join(_iout, _f))

# Life & Arts: landing hero (dist/la/index.html) and an expanded Life & Arts section on each Island page.
import sys as _sys
_sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lifestyle_pages
lifestyle_pages.build(ROOT, OUT, arts, _story_slugs)
lifestyle_pages.patch_menu(OUT)

# Travel insurance page and its QR code (insurance/): published as dist/insurance/
_insdir = os.path.join(ROOT, "insurance")
if os.path.isdir(_insdir):
    shutil.copytree(_insdir, os.path.join(OUT, "insurance"), dirs_exist_ok=True)

# News and ad images referenced as news-img/... in the app: copied as-is into dist/news-img/
_newsimg = os.path.join(ROOT, "news-img")
if os.path.isdir(_newsimg):
    shutil.copytree(_newsimg, os.path.join(OUT, "news-img"), dirs_exist_ok=True)

# Weather hero sky photos (wxsky/sky-01..08.jpg) referenced by the weather page: copied as-is into dist/wxsky/
_wxsky = os.path.join(ROOT, "wxsky")
if os.path.isdir(_wxsky):
    shutil.copytree(_wxsky, os.path.join(OUT, "wxsky"), dirs_exist_ok=True)

# Markets Data page (markets-data/index.html, built from the SJMM feed): published as dist/markets-data/
_mdp = os.path.join(ROOT, "markets-data")
if os.path.isdir(_mdp):
    shutil.copytree(_mdp, os.path.join(OUT, "markets-data"), dirs_exist_ok=True)

# Markets Data page: the standard site footer replaces its placeholder in the published copy.
_mdp_out = os.path.join(OUT, "markets-data", "index.html")
if os.path.isfile(_mdp_out):
    _mdp_html = open(_mdp_out, encoding="utf-8").read()
    if _mdp_html.count("<!--SITE_FOOTER-->") != 1:
        raise SystemExit("BUILD REFUSED: footer placeholder missing from markets-data/index.html")
    open(_mdp_out, "w", encoding="utf-8").write(_mdp_html.replace("<!--SITE_FOOTER-->", SITE_FOOT))

# The Ledger Daily Digest: one brief per island, a latest and a dated edition each build (digest_build.py).
import digest_build as _digest
_digest_n = _digest.build(ROOT, OUT, SITE_FOOT)
print("digest: %d island briefs" % _digest_n)


# ---------------------------------------------------------------------------
# PRE-BUILD QC (qc_check.py): stops the build before any output if a story, photo, Big Read or cadence rule fails.
import subprocess as _qcsp
_qc = _qcsp.run([_sys0.executable, os.path.join(ROOT, "qc_check.py")])  # same interpreter as this build (works on Windows, where "python3" is often missing)
if _qc.returncode != 0:
    raise SystemExit("QC check failed: build stopped, live site unchanged")

# QC GUARD. If any check fails, the build stops here, so Cloudflare keeps the
# previous live version and nothing broken is published. Checks are permanent.
# ---------------------------------------------------------------------------
import re as _re
def _qc_failures():
    fails = []
    # 1. Old island design must never be linked or published again.
    for root_dir, _d, files in os.walk(OUT):
        if os.path.abspath(root_dir).startswith(os.path.abspath(os.path.join(OUT, "island"))):
            continue  # new individual island pages link to Lifestyle & Arts pages by design; checked below
        for f in files:
            if f.endswith(".html"):
                t = open(os.path.join(root_dir, f), encoding="utf-8", errors="ignore").read()
                if "lifestyle-arts-" in t:
                    fails.append("old island link found in " + os.path.relpath(os.path.join(root_dir, f), OUT))
    # 1b. New individual island pages (dist/island/): no local file links, no leftover preview files,
    #     no archive references, no pages.dev address, no em dash, no banned word.
    for root_dir, _d, files in os.walk(os.path.join(OUT, "island")) if os.path.isdir(os.path.join(OUT, "island")) else []:
        for f in files:
            if f.endswith(".html"):
                t = open(os.path.join(root_dir, f), encoding="utf-8", errors="ignore").read()
                rel = os.path.relpath(os.path.join(root_dir, f), OUT)
                if "file:///" in t or "preview_files" in t or "archive/" in t or "caribbean-ledger-site.pages.dev" in t:
                    fails.append("island page has a local or old link: " + rel)
                if "\u2014" in t:
                    fails.append("em dash in island page " + rel)
                if _re.search(r"\bflag\b", t, _re.I):
                    fails.append("banned word in island page " + rel)
                if "caribbean-ledger-site.pages.dev" in t:
                    fails.append("pages.dev address found in " + os.path.relpath(os.path.join(root_dir, f), OUT))
    # 2. Homepage template: no negative top margin on the Big Read image (overlap bug).
    app_src = open(os.path.join(ROOT, "app", "index.html"), encoding="utf-8", errors="ignore").read()
    if "margin:-52px -40px 22px" in app_src:
        fails.append("homepage Big Read overlap CSS is back (margin:-52px -40px 22px)")
    if "Read free. Pay for the tools." in app_src:
        fails.append("retired subscription page is back in app/index.html (Read free. Pay for the tools.). It was permanently removed; do not restore it")
    if "ISLE_LA_PAGE" in app_src or "TC_LA_PAGE" in app_src:
        fails.append("old island page map is back in app/index.html")
    # 3. Story text rules: no em dashes, no banned word "flag", no competitor outlet names (Yahoo Finance is allowed as a credit).
    def _strings(o):
        if isinstance(o, str):
            yield o
        elif isinstance(o, list):
            for v in o: yield from _strings(v)
        elif isinstance(o, dict):
            for k, v in o.items():
                if k in ("img", "src", "audio"):
                    continue
                yield from _strings(v)
    for x in json.load(open(os.path.join(ROOT, "content", "articles.json"), encoding="utf-8")) + sum([json.load(open(_ep, encoding="utf-8")) for _ep in _EXTRA_PATHS if os.path.exists(_ep)], []):
        txt = " ".join(_strings(x))
        if "\u2014" in txt:
            fails.append("em dash in story " + str(x.get("id")))
        if _re.search(r"\bflag\b", txt, _re.I) and x.get("id") != "20261030-holness-buju-brand-jamaica":
            fails.append("banned word 'flag' in story " + str(x.get("id")))
        if "Nevis Pages" in txt or _re.search(r"Yahoo(?! Finance)", txt):
            fails.append("competitor outlet name in story " + str(x.get("id")))
    return fails
_qc = _qc_failures()
if _qc:
    print("QC FAILED. Build stopped; the live site will not change.")
    for _m in _qc: print("  - " + _m)
    raise SystemExit(1)
print("QC PASSED: old design absent, overlap fix in place, story rules met.")
# Final pass: add the consent notice to every built page, including pages written after the first pass.
if GA_ID:
    _tag = ga_tag()
    _n = 0
    for _root, _dirs, _files in os.walk(OUT):
        for _fn in _files:
            if _fn.endswith(".html"):
                _p = os.path.join(_root, _fn)
                _s = _rt_read(_p)
                if "consent','default'" not in _s and "</head>" in _s:
                    _s = _s.replace("</head>", _tag + "</head>", 1)
                    _rt_write(_p, _s); _n += 1
    print("consent notice added to", _n, "pages")

# Redirect the default Cloudflare address to the main domain.
with open(os.path.join(OUT, "_redirects"), "w", encoding="utf-8") as _r:
    _r.write("https://caribbean-ledger-site.pages.dev/* https://www.caribbeanledger.com/:splat 301\n")
    # The bare domain was never handled here. CNAME pins www, and the Pages
    # project only lists www as an alias, so anyone typing caribbeanledger.com
    # without the www was being served by something other than this build and
    # saw a site that never updated. Send the apex to the canonical host too.
    _r.write("https://caribbeanledger.com/* https://www.caribbeanledger.com/:splat 301\n")
    _r.write("http://caribbeanledger.com/* https://www.caribbeanledger.com/:splat 301\n")

# TCL seal before every on-page Caribbean Ledger wordmark (the identity mark). Runs over the finished dist/ HTML.
import itertools as _it
_SEAL_TPL = open(os.path.join(ROOT, "assets", "tcl-seal.svg"), encoding="utf-8").read()
_SEAL_TPL_COMPACT = open(os.path.join(ROOT, "assets", "tcl-seal-compact.svg"), encoding="utf-8").read()
_seal_ids = _it.count(1)
def _tcl_seal(style):
    n = next(_seal_ids)
    # 30-34px brand positions: ring wording is too small to read, so the compact mark is used
    return _SEAL_TPL_COMPACT.replace('class="seal"', 'class="tcl-seal" style="%s" focusable="false"' % style, 1)
    s = (_SEAL_TPL.replace('id="st"', 'id="s%d-t"' % n).replace('id="sb"', 'id="s%d-b"' % n)
         .replace('href="#st"', 'href="#s%d-t"' % n).replace('href="#sb"', 'href="#s%d-b"' % n))
    return s.replace('class="seal"', 'class="tcl-seal" style="%s" focusable="false"' % style, 1)
_SEAL_PATS = [
    (re.compile(r'<a class="brand" href="([^"]*)">The Caribbean Ledger</a>'),
     lambda m: '<a class="brand" href="%s">%sThe Caribbean Ledger</a>' % (m.group(1), _tcl_seal('width:30px;height:30px;vertical-align:middle;margin-right:8px;display:inline-block'))),
    (re.compile(r'<p class="lr-fbrand">THE CARIBBEAN'),
     lambda m: '<p class="lr-fbrand">%sTHE CARIBBEAN' % _tcl_seal('width:34px;height:34px;vertical-align:middle;margin-right:10px;display:inline-block')),
    (re.compile(r'(<a class="iv-brand"[^>]*>)(?!<svg)(THE CARIBBEAN)'),
     lambda m: m.group(1) + _tcl_seal('width:34px;height:34px;vertical-align:middle;margin-right:10px;display:inline-block') + m.group(2)),
]
_SEAL_PATS.append((re.compile(r'<div class="wm">The Caribbean Ledger</div>'),
    lambda m: '<div class="wm lfoot-wm">%s<span>The Caribbean Ledger</span></div>' % _tcl_seal('width:34px;height:34px;vertical-align:middle;margin-right:10px;display:inline-block')))
_SEAL_PATS.append((re.compile(r'(<div class="iv-brand">)(?!<svg)(THE CARIBBEAN)'),
    lambda m: m.group(1) + _tcl_seal('width:34px;height:34px;vertical-align:middle;margin-right:10px;display:inline-block') + m.group(2)))
_seal_pages = 0
for _root, _dirs, _files in os.walk(OUT):
    for _f in _files:
        if not _f.endswith(".html"):
            continue
        _path = os.path.join(_root, _f)
        _s = _rt_read(_path)
        _o = _s
        for _rx, _fn in _SEAL_PATS:
            _s = _rx.sub(_fn, _s)
        if _s != _o:
            _rt_write(_path, _s)
            _seal_pages += 1
print("TCL seal added to", _seal_pages, "pages")

# Sport page middle column: every article there takes the Big Read format
# (bronze panel, red eyebrow, two-line standfirst). The rules live in
# assets/sport-middle.css and are written inline into each page that carries the Sport page.
_sport_css_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "sport-middle.css")
_sport_css = open(_sport_css_path, encoding="utf-8").read()
_sport_pages = 0
for _root, _dirs, _files in os.walk(OUT):
    for _f in _files:
        if not _f.endswith(".html"):
            continue
        _p = os.path.join(_root, _f)
        _s = _rt_read(_p)
        if "sp-page" in _s and 'id="sport-middle-css"' not in _s and "</head>" in _s:
            _s = _s.replace("</head>", '<style id="sport-middle-css">' + _sport_css + '</style></head>', 1)
            _rt_write(_p, _s); _sport_pages += 1
print("sport middle format added to", _sport_pages, "pages")

LIFESTYLE_OVERLAY_LIVE = False  # replaced by lifestyle_pages.py (static pages)
# Life & Arts page: full hero (photo changes each hour), five sections and an island search.
# The code lives in assets/lifestyle-page.css and assets/lifestyle-page.js and is written into
# every page that carries the site's page builder.
_la_css = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "lifestyle-page.css"), encoding="utf-8").read()
_la_js = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "lifestyle-page.js"), encoding="utf-8").read()
_la_pages = 0
for _root, _dirs, _files in os.walk(OUT):
    for _f in _files:
        if not _f.endswith(".html"):
            continue
        _p = os.path.join(_root, _f)
        _s = _rt_read(_p)
        if LIFESTYLE_OVERLAY_LIVE and "function pillarHero" in _s and 'id="lifestyle-page-css"' not in _s and "</head>" in _s and "</body>" in _s:
            _s = _s.replace("</head>", '<style id="lifestyle-page-css">' + _la_css + '</style></head>', 1)
            _s = _s.replace("</body>", '<script id="lifestyle-page-js">' + _la_js + '</script></body>', 1)
            _rt_write(_p, _s); _la_pages += 1
print("life and arts page added to", _la_pages, "pages")

# The site draws its pages inside the #stage frame from <script type="text/html" id="pg::...">
# templates, so the Sport and Life & Arts code must also go into those templates. The top-level
# injections above only reach the shell document. Inside a template the closing script tag is
# written as <\/script>, which the loader turns back into </script> (see PAGES in app/index.html).
def _inject_templates(s):
    n_sport = n_la = 0
    pos = 0
    while True:
        i = s.find('<script type="text/html" id="pg::', pos)
        if i < 0:
            break
        e = s.find('</script>', i)
        if e < 0:
            break
        block = s[i:e]
        new = block
        if "sp-page" in new and 'id="sport-middle-css"' not in new and "</head>" in new:
            new = new.replace("</head>", '<style id="sport-middle-css">' + _sport_css + '</style></head>', 1)
            n_sport += 1
        if LIFESTYLE_OVERLAY_LIVE and "function pillarHero" in new and 'id="lifestyle-page-js"' not in new:
            if "</head>" in new and 'id="lifestyle-page-css"' not in new:
                new = new.replace("</head>", '<style id="lifestyle-page-css">' + _la_css + '</style></head>', 1)
            js_safe = _la_js.replace("</script", "<\\/script")
            if "</body>" in new:
                new = new.replace("</body>", '<script id="lifestyle-page-js">' + js_safe + '<\\/script></body>', 1)
            else:
                new = new + '<script id="lifestyle-page-js">' + js_safe + '<\\/script>'
            n_la += 1
        s = s[:i] + new + s[e:]
        pos = i + len(new)
    return s, n_sport, n_la

_tpl_pages = 0
_tpl_sport = _tpl_la = 0
for _root, _dirs, _files in os.walk(OUT):
    for _f in _files:
        if not _f.endswith(".html"):
            continue
        _p = os.path.join(_root, _f)
        _s = _rt_read(_p)
        if 'type="text/html" id="pg::' not in _s:
            continue
        _s2, _ns, _nl = _inject_templates(_s)
        if _ns or _nl:
            _rt_write(_p, _s2)
            _tpl_pages += 1
            _tpl_sport += _ns
            _tpl_la += _nl
print("templates updated:", _tpl_pages, "files;", _tpl_sport, "sport templates;", _tpl_la, "life and arts templates")
# Live update: every built page carries the build id it came from, and app/ledger-live.js
# checks dist/version.json (never cached) so open tabs learn when a newer build is live.
import datetime as _dt
BUILD_ID = _dt.datetime.utcnow().strftime("%Y%m%d%H%M%S")
with open(os.path.join(OUT, "version.json"), "w", encoding="utf-8") as _v:
    _v.write('{"build":"%s"}\n' % BUILD_ID)
shutil.copyfile(os.path.join(ROOT, "app", "ledger-live.js"), os.path.join(OUT, "ledger-live.js"))
with open(os.path.join(OUT, "_headers"), "w", encoding="utf-8") as _h:
    _h.write("/version.json\n  Cache-Control: no-store\n\n/ledger-live.js\n  Cache-Control: public, max-age=300\n")
_LIVE_TAG = '<meta name="ledger-build" content="%s"><script src="/ledger-live.js" defer></script>' % BUILD_ID
_live_pages = 0
for _root, _dirs, _files in os.walk(OUT):
    for _fn in _files:
        if _fn.endswith(".html"):
            _p = os.path.join(_root, _fn)
            _s = _rt_read(_p)
            if 'name="ledger-build"' not in _s and "</head>" in _s:
                _s = _s.replace("</head>", _LIVE_TAG + "</head>", 1)
                _rt_write(_p, _s); _live_pages += 1
print("live update added to", _live_pages, "pages, build", BUILD_ID)
# Back-to-top button, written fresh for the current site. A round ink button with a bronze ring,
# placed bottom-left so it never sits on the chat bubble. It appears once a reader has scrolled
# 400px. Every page gets it at build time. The home page scrolls inside its content frame, so its
# button is placed inside that frame when the frame loads. Nothing from older page versions is used.
_CT_CSS = (
    "#ct-top{position:fixed;left:22px;bottom:26px;width:48px;height:48px;border-radius:50%;"
    "border:1px solid #B89849;background:#1b1a17;color:#FBF6E9;display:flex;align-items:center;"
    "justify-content:center;padding:0;cursor:pointer;box-shadow:0 6px 18px rgba(0,0,0,.25);"
    "opacity:0;visibility:hidden;transform:translateY(8px);"
    "transition:opacity .2s,transform .2s,visibility .2s;z-index:9000}"
    "#ct-top.ct-on{opacity:1;visibility:visible;transform:none}"
    "#ct-top svg{width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:2.2;"
    "stroke-linecap:round;stroke-linejoin:round}"
    "#ct-top:focus-visible{outline:3px solid #B89849;outline-offset:2px}"
    "@media(max-width:640px){#ct-top{left:14px;bottom:18px;width:44px;height:44px}}")
_CT_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 14l8-8 8 8"/></svg>'
_CT_BUTTON = ('<button id="ct-top" type="button" aria-label="Back to top" title="Back to top">'
    + _CT_ICON + '</button>')
_CT_STATIC_JS = (
    "(function(){var b=document.getElementById('ct-top');if(!b)return;"
    "function u(){var y=window.pageYOffset||document.documentElement.scrollTop||0;b.classList.toggle('ct-on',y>400);}"
    "window.addEventListener('scroll',u,{passive:true});"
    "b.addEventListener('click',function(){window.scrollTo({top:0,behavior:'smooth'});});u();})();")
_CT_FRAME_JS = (
    "(function(){var CSS=" + json.dumps(_CT_CSS) + ",ICON=" + json.dumps(_CT_ICON) + ";"
    "function attach(){var st=document.getElementById('stage');if(!st)return;"
    "function add(){try{var d=st.contentDocument,w=st.contentWindow;"
    "if(!d||!d.head||!d.body)return;if(d.getElementById('ct-top'))return;"
    "var s=d.createElement('style');s.id='ct-top-css';s.textContent=CSS;d.head.appendChild(s);"
    "var b=d.createElement('button');b.id='ct-top';b.type='button';"
    "b.setAttribute('aria-label','Back to top');b.title='Back to top';b.innerHTML=ICON;"
    "b.addEventListener('click',function(){w.scrollTo({top:0,behavior:'smooth'});});"
    "d.body.appendChild(b);"
    "function u(){var y=w.pageYOffset||d.documentElement.scrollTop||0;b.classList.toggle('ct-on',y>400);}"
    "w.addEventListener('scroll',u,{passive:true});u();"
    "}catch(e){}}"
    "st.addEventListener('load',add);add();}"
    "if(document.readyState!=='loading')attach();else document.addEventListener('DOMContentLoaded',attach);})();")
_CT_OLD_BUTTON = re.compile(r'<button id="toTop".*?</button><script>\(function\(\)\{function init\(\).*?</script>', re.S)
_CT_OLD_HIDE = "#toTop{display:none!important}"
_ct_index = os.path.join(OUT, "index.html")
_ct_pages = 0
_ct_frame = 0
for _root, _dirs, _files in os.walk(OUT):
    for _f in _files:
        if not _f.endswith(".html"):
            continue
        _path = os.path.join(_root, _f)
        _s = _rt_read(_path)
        if "</body>" not in _s:
            continue
        if _CT_OLD_HIDE in _s:
            _s = _s.replace(_CT_OLD_HIDE, "", 1)
        if _path == _ct_index:
            _s, _n = _CT_OLD_BUTTON.subn("", _s, count=1)
            _s = _s.replace("</body>", "<script>" + _CT_FRAME_JS + "</script></body>", 1)
            _ct_frame += 1
        elif 'id="ct-top"' not in _s:
            _s = _s.replace("</body>", '<style id="ct-top-css">' + _CT_CSS + '</style>' + _CT_BUTTON
                + "<script>" + _CT_STATIC_JS + "</script></body>", 1)
            _ct_pages += 1
        _rt_write(_path, _s)
print("back-to-top: added to", _ct_pages, "pages; home frame script on", _ct_frame, "page")
# Flip editions (flip/*.html): self-contained flip viewers embedded in the homepage and Global Lens slots.
# Copied last, after every page-wide injection (consent notice, seal, live update), so each flip stays clean.
_flipdir = os.path.join(ROOT, "flip")
if os.path.isdir(_flipdir):
    shutil.copytree(_flipdir, os.path.join(OUT, "flip"), dirs_exist_ok=True)

exec(open(os.path.join(ROOT, "topics_build.py"), encoding="utf-8").read())  # topic pages for search
print("BUILD OK | pages:", len(idx), "images:", len(os.listdir(OUT+'/images')), "news-sitemap:", len(newsitems), "rss:", min(40,len(rssitems)), "domain:", host, "analytics:", (GA_ID or "off"), "pages tagged:", ga_injected)
