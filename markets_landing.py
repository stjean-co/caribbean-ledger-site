# Markets landing page: dist/markets/index.html, in the Economy pillar format.
# Runs inside build.py at the end of the build (same pattern as topics_build.py), so it uses build.py's
# globals: caribbean_pool, esc, BASE, OUT, ROOT, SITE_FOOT, _SEAL_TPL_COMPACT.
# Stories come from the site's own market and economy sections, so new stories appear here on the next build.
# Nothing is invented: every headline, date, image and link comes from content/articles.json.
import os as _mos, json as _mjson

_MK_SECS = {"markets", "market", "companies", "finance", "economy"}
_mk = [r for r in caribbean_pool if (r.get("sec") or "").strip().lower() in _MK_SECS]
_mk.sort(key=lambda r: r.get("pub") or "", reverse=True)

_MK_PILLARS = [
    ("Home", "../", False),
    ("Markets", "./", True),
    ("Economy", "../#economy", False),
    ("Policy &amp; Politics", "../#policy", False),
    ("Global Lens", "../#global", False),
    ("Sport", "../#sport", False),
    ("Life &amp; Arts", "../#lifestyle", False),
    ("My Ledger 360", "../#myledger", False),
]

def _mk_img(r, cls):
    if r.get("img"):
        return "<img class='%s' src='%s' alt='' loading='lazy'>" % (cls, esc(r["img"]))
    return "<span class='%s mk-noimg' aria-hidden='true'></span>" % cls

def _mk_eye(r):
    return esc((r.get("eye") or r.get("sec") or "").upper())

def _mk_by(r):
    return esc(r.get("filed") or "")

def _mk_side(r):
    return ("<article class='mk-side'><div class='mk-date'>%s</div>"
            "<a class='mk-sthumb' href='%s' tabindex='-1'>%s</a>"
            "<div class='mk-sbody'><div class='mk-eye'>%s</div>"
            "<h3><a href='%s'>%s</a></h3><p class='mk-stand'>%s</p></div></article>") % (
            _mk_by(r), esc(r["url"]), _mk_img(r, "mk-simg"), _mk_eye(r),
            esc(r["url"]), esc(r["hd"]), esc(r.get("stand") or ""))

def _mk_row(r):
    return ("<article class='mk-row'><div class='mk-date'>%s</div>"
            "<a class='mk-rthumb' href='%s' tabindex='-1'>%s</a>"
            "<div class='mk-rbody'><div class='mk-eye'>%s</div>"
            "<h3><a href='%s'>%s</a></h3><p class='mk-stand'>%s</p></div></article>") % (
            _mk_by(r), esc(r["url"]), _mk_img(r, "mk-rimg"), _mk_eye(r),
            esc(r["url"]), esc(r["hd"]), esc(r.get("stand") or ""))

def _mk_num(i, r):
    return ("<li class='mk-num'><span class='mk-n'>%d</span><div><div class='mk-eye'>%s</div>"
            "<a href='%s'>%s</a><div class='mk-by'>%s</div></div></li>") % (
            i, _mk_eye(r), esc(r["url"]), esc(r["hd"]), esc(r.get("by") or "The Caribbean Ledger"))

def _mk_lead(r):
    return ("<article class='mk-lead'><a class='mk-lead-img' href='%s' tabindex='-1'>%s</a>"
            "<div class='mk-eye'>%s</div><h2><a href='%s'>%s</a></h2>"
            "<p class='mk-stand'>%s</p><div class='mk-by'>%s &middot; %s</div></article>") % (
            esc(r["url"]), _mk_img(r, "mk-limg"), _mk_eye(r), esc(r["url"]), esc(r["hd"]),
            esc(r.get("stand") or ""), esc(r.get("by") or "The Caribbean Ledger"), _mk_by(r))

# Ticker from the same daily feed the homepage band uses (market_band.json). Only rows with a value and a change are shown.
_mk_ticker = []
try:
    _mb = _mjson.load(open(_mos.path.join(ROOT, "market_band.json"), encoding="utf-8"))
    for _row in (_mb.get("caribbean") or []) + (_mb.get("global") or []):
        if _row.get("value") is None or _row.get("change_pct") is None:
            continue
        _pct = float(_row["change_pct"])
        _cls = "up" if _pct > 0 else ("dn" if _pct < 0 else "flat")
        _arrow = "&#9650;" if _pct > 0 else ("&#9660;" if _pct < 0 else "&#9632;")
        _mk_ticker.append("<span class='mk-tk'><b>%s</b> %s <span class='%s'>%s%s%%</span></span>" % (
            esc(_row.get("label") or ""), "{:,.2f}".format(float(_row["value"])), _cls, _arrow, "{:+.2f}".format(_pct).replace("+", "+") ))
except Exception:
    _mk_ticker = []
_mk_ticker_html = "".join(_mk_ticker) if _mk_ticker else "<span class='mk-tk'>Markets data: see the Markets Data page</span>"

if _mk:
    _mk_top = (
        "<div class='mk-top'>"
        "<aside class='mk-left'>" + "".join(_mk_side(r) for r in _mk[1:3]) + "</aside>"
        "<section class='mk-center'>" + _mk_lead(_mk[0]) + "</section>"
        "<aside class='mk-right'><div class='mk-rhead'>Latest in Markets</div><ol class='mk-nums'>"
        + "".join(_mk_num(i + 1, r) for i, r in enumerate(_mk[3:8])) + "</ol></aside>"
        "</div>")
    _mk_list_html = "".join(_mk_row(r) for r in _mk[8:20])
else:
    _mk_top = ("<div class='mk-empty'>Market and economy stories will appear here as the desk publishes them.</div>")
    _mk_list_html = ""

_mk_nav = "".join(
    "<a href='%s'%s>%s</a>" % (href, " aria-current='page'" if cur else "", label)
    for label, href, cur in _MK_PILLARS)

_MK_CSS = """
:root{--paper:#FBF6E9;--card:#FFFDF7;--ink:#211E17;--ink2:#4A4436;--muted:#7C7460;--gold:#8F6E2E;--gold2:#B89849;--rule:#E4DAC0;--up:#1f7a4d;--dn:#b3261e}
*{box-sizing:border-box}
html,body{margin:0;background:var(--paper);color:var(--ink);font-family:Inter,Arial,sans-serif;-webkit-font-smoothing:antialiased}
a{color:inherit}
.mk-ticker{background:#14120d;color:#e9e1cc;font:600 12px/1 'JetBrains Mono',Menlo,monospace;letter-spacing:.02em;white-space:nowrap;overflow:hidden}
.mk-ticker-in{display:flex;gap:26px;padding:10px 16px;overflow-x:auto;scrollbar-width:none}
.mk-tk b{font-weight:600;color:#fff}
.mk-tk .up{color:#5fd39a}.mk-tk .dn{color:#ff8b82}.mk-tk .flat{color:#cfc6ae}
.mk-mast{max-width:1280px;margin:0 auto;padding:18px 16px 0;display:flex;align-items:center;gap:18px;flex-wrap:wrap}
.mk-brand{display:flex;align-items:center;gap:14px;text-decoration:none;color:var(--ink)}
.mk-seal{width:58px;height:58px;flex:0 0 auto}
.mk-seal svg{width:100%;height:100%;display:block}
.mk-wm{font-family:Fraunces,Georgia,serif;font-weight:700;font-size:30px;letter-spacing:-.01em;line-height:1}
.mk-nav{max-width:1280px;margin:14px auto 0;padding:0 16px;border-bottom:1px solid var(--rule);display:flex;gap:22px;flex-wrap:wrap}
.mk-nav a{display:inline-block;padding:12px 0 11px;font:700 12px/1 Inter,Arial,sans-serif;letter-spacing:.09em;text-transform:uppercase;text-decoration:none;color:var(--ink2);border-bottom:3px solid transparent}
.mk-nav a[aria-current='page']{color:var(--ink);border-bottom-color:var(--ink)}
.mk-nav a:hover{color:var(--ink)}
.mk-wrap{max-width:1280px;margin:0 auto;padding:18px 16px 40px}
.mk-back{display:inline-block;margin:6px 0 10px;font:700 12px/1 Inter,Arial,sans-serif;letter-spacing:.1em;text-transform:uppercase;text-decoration:none;color:var(--ink)}
.mk-back:hover{text-decoration:underline}
.mk-title{font-family:Fraunces,Georgia,serif;font-weight:700;font-size:40px;line-height:1.05;margin:4px 0 8px}
.mk-sub{display:flex;gap:20px;flex-wrap:wrap;border-bottom:1px solid var(--rule);padding-bottom:10px;margin-bottom:22px}
.mk-sub a{font:600 13px/1 Inter,Arial,sans-serif;text-decoration:none;color:var(--ink2);padding:6px 0;border-bottom:2px solid transparent}
.mk-sub a[aria-current='page']{color:var(--ink);border-bottom-color:var(--gold2)}
.mk-sub a:hover{color:var(--ink)}
.mk-top{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.6fr) minmax(0,1fr);gap:0;border-top:6px solid var(--ink);align-items:stretch}
.mk-left{padding:18px 22px 6px 0;border-right:1px solid var(--rule)}
.mk-center{padding:18px 22px}
.mk-right{padding:18px 0 6px 22px;border-left:1px solid var(--rule)}
.mk-date{font:500 12px/1.3 'JetBrains Mono',Menlo,monospace;color:var(--muted)}
.mk-side{display:grid;grid-template-columns:1fr;gap:10px;padding-bottom:18px;margin-bottom:18px;border-bottom:1px solid var(--rule)}
.mk-side:last-child{border-bottom:0;margin-bottom:0}
.mk-sthumb{display:block;aspect-ratio:16/10;overflow:hidden;background:#EFE7D3;border-radius:2px}
.mk-simg{width:100%;height:100%;object-fit:cover;display:block}
.mk-eye{font:700 11px/1.3 Inter,Arial,sans-serif;letter-spacing:.09em;text-transform:uppercase;color:var(--gold);margin:2px 0 6px}
.mk-side h3,.mk-row h3{font-family:Fraunces,Georgia,serif;font-weight:700;font-size:18px;line-height:1.22;margin:0 0 6px;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.mk-side h3 a,.mk-row h3 a{text-decoration:none}
.mk-side h3 a:hover,.mk-row h3 a:hover,.mk-lead h2 a:hover,.mk-num a:hover{text-decoration:underline}
.mk-stand{font:400 14px/1.45 Inter,Arial,sans-serif;color:var(--ink2);margin:0;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.mk-lead-img{display:block;aspect-ratio:16/10;overflow:hidden;background:#EFE7D3;margin-bottom:12px;border-radius:2px}
.mk-limg{width:100%;height:100%;object-fit:cover;display:block}
.mk-lead h2{font-family:Fraunces,Georgia,serif;font-weight:700;font-size:32px;line-height:1.12;margin:0 0 10px}
.mk-lead h2 a{text-decoration:none}
.mk-lead .mk-stand{font-size:17px;line-height:1.5;-webkit-line-clamp:4;margin-bottom:10px}
.mk-by{font:500 12px/1.4 'JetBrains Mono',Menlo,monospace;color:var(--muted)}
.mk-rhead{font:700 12px/1 Inter,Arial,sans-serif;letter-spacing:.12em;text-transform:uppercase;padding-bottom:10px;border-bottom:3px solid var(--ink);margin-bottom:8px}
.mk-nums{list-style:none;margin:0;padding:0}
.mk-num{display:grid;grid-template-columns:34px 1fr;gap:6px;padding:12px 0;border-bottom:1px dotted var(--rule)}
.mk-n{font-family:Fraunces,Georgia,serif;font-weight:700;font-size:30px;line-height:1;color:var(--ink)}
.mk-num a{font:700 16px/1.25 Inter,Arial,sans-serif;text-decoration:none;display:block;margin:2px 0 4px}
.mk-bottom{display:grid;grid-template-columns:minmax(0,1fr) 300px;gap:28px;margin-top:28px;border-top:1px solid var(--rule);padding-top:22px}
.mk-list{min-width:0}
.mk-row{display:grid;grid-template-columns:120px 240px minmax(0,1fr);gap:22px;align-items:start;padding:18px 0;border-bottom:1px solid var(--rule)}
.mk-rthumb{display:block;aspect-ratio:3/2;overflow:hidden;background:#EFE7D3;border-radius:2px}
.mk-rimg{width:100%;height:100%;object-fit:cover;display:block}
.mk-rbody .mk-stand{-webkit-line-clamp:2}
.mk-noimg{display:block;width:100%;height:100%;background:linear-gradient(135deg,#EFE7D3,#E4DAC0)}
.mk-rail{display:grid;gap:18px;align-content:start}
.mk-card{background:var(--card);border:1px solid var(--rule);padding:18px}
.mk-card h4{font-family:Fraunces,Georgia,serif;font-size:20px;margin:6px 0 8px;line-height:1.2}
.mk-card p{font:400 14px/1.5 Inter,Arial,sans-serif;color:var(--ink2);margin:0 0 12px}
.mk-card a.mk-cta{display:inline-block;font:700 13px/1 Inter,Arial,sans-serif;text-decoration:none;color:var(--ink);border-bottom:2px solid var(--gold2);padding-bottom:3px}
.mk-tv{background:#14120d;border:0;border-left:5px solid var(--gold2);color:#f3ecd9}
.mk-tv .mk-eye{color:var(--gold2)}
.mk-tv h4{color:#fff}
.mk-tv p{color:#d9d0b8}
.mk-tv a.mk-cta{color:#fff;border-bottom-color:var(--gold2)}
.mk-empty{padding:40px 0;color:var(--ink2);font:400 16px/1.5 Inter,Arial,sans-serif}
@media (max-width:960px){
 .mk-top{grid-template-columns:1fr}
 .mk-left,.mk-right{border:0;padding:14px 0}
 .mk-left{display:grid;grid-template-columns:1fr 1fr;gap:18px}
 .mk-side{border-bottom:0;margin:0;padding:0}
 .mk-bottom{grid-template-columns:1fr}
 .mk-row{grid-template-columns:96px 180px minmax(0,1fr);gap:14px}
}
@media (max-width:640px){
 .mk-left{grid-template-columns:1fr}
 .mk-title{font-size:32px}
 .mk-lead h2{font-size:26px}
 .mk-row{grid-template-columns:1fr;gap:10px}
 .mk-rthumb{aspect-ratio:16/9}
 .mk-wrap{padding:14px 16px 32px}
 .mk-wm{font-size:22px}
}
"""

_MK_HTML = (
    "<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\">"
    "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
    "<title>Markets | The Caribbean Ledger</title>"
    "<meta name=\"description\" content=\"Caribbean markets, stock exchanges, economy and investing stories from The Caribbean Ledger.\">"
    "<link rel=\"canonical\" href=\"" + BASE + "/markets/\">"
    "<link rel=\"preconnect\" href=\"https://fonts.googleapis.com\"><link rel=\"preconnect\" href=\"https://fonts.gstatic.com\" crossorigin>"
    "<link href=\"https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@500&display=swap\" rel=\"stylesheet\">"
    "<style>" + _MK_CSS + "</style></head><body>"
    "<div class=\"mk-ticker\"><div class=\"mk-ticker-in\">" + _mk_ticker_html + "</div></div>"
    "<header class=\"mk-mast\"><a class=\"mk-brand\" href=\"../\"><span class=\"mk-seal\">" + _SEAL_TPL_COMPACT + "</span>"
    "<span class=\"mk-wm\">The Caribbean Ledger</span></a></header>"
    "<nav class=\"mk-nav\" aria-label=\"Pillars\">" + _mk_nav + "</nav>"
    "<main class=\"mk-wrap\">"
    "<a class=\"mk-back\" href=\"../\">&larr; Back to the front page</a>"
    "<h1 class=\"mk-title\">Markets</h1>"
    "<nav class=\"mk-sub\" aria-label=\"Markets sections\"><a href=\"./\" aria-current=\"page\">Markets</a>"
    "<a href=\"../markets-data/\">Markets Data</a></nav>"
    + _mk_top +
    "<div class=\"mk-bottom\"><section class=\"mk-list\" aria-label=\"More market and economy stories\">"
    + _mk_list_html +
    "</section><aside class=\"mk-rail\">"
    "<div class=\"mk-card\"><div class=\"mk-eye\">Markets Data</div><h4>Indices, exchanges and currencies</h4>"
    "<p>Daily sessions for the Caribbean and global indices, with the stored history behind each chart.</p>"
    "<a class=\"mk-cta\" href=\"../markets-data/\">Open Markets Data &rsaquo;</a></div>"
    "<div class=\"mk-card mk-tv\"><div class=\"mk-eye\">Ledger TV &middot; Join us</div><h4>In the Chair</h4>"
    "<p>The region&rsquo;s most consequential people, on the record. Watch the trailer and see what is next on Ledger TV.</p>"
    "<a class=\"mk-cta\" href=\"../ledger-tv.html\">Watch In the Chair &rsaquo;</a></div>"
    "</aside></div>"
    "</main>"
    + SITE_FOOT +
    "</body></html>"
)

_mk_dir = _mos.path.join(OUT, "markets")
_mos.makedirs(_mk_dir, exist_ok=True)
open(_mos.path.join(_mk_dir, "index.html"), "w", encoding="utf-8").write(_MK_HTML)
sm.append(("/markets/", "0.9", today_d.isoformat()))
print("markets landing: %d market and economy stories" % len(_mk))
