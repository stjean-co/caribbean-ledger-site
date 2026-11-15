"""Life & Arts: the landing hero page and the Lifestyle & Arts section on each Island page.

dist/la/index.html            landing hero (photo rotates hourly), find-an-island box, all five sections
dist/island/<slug>-island-page.html
                              a "Lifestyle & Arts" section above the footer with the same five sections,
                              filled from that island's Life & Arts stories and photographs

Photographs for each island come from pages/img/ (named by island). Each photograph is placed in the
section its file name points to (festival and carnival images in Carnival & Festivals, music and art in
Arts & Music, food in Eat & Drink, beaches, falls and forts in Travel & Beaches, the rest in Features & Style).
Stories are matched to islands by their island tag, or by the single island their headline or standfirst
clearly names. Nothing here invents facts: the text only counts and names what the Ledger has filed.
"""
import hashlib
import html as _html
import os
import re
import unicodedata

SECTIONS = [
    ("carnival", "Carnival & Festivals",
     "The events that carry the region's music, costume and crowds.",
     re.compile(r"festival|carnival|\bmas\b|regatta|junkanoo|culturama|pageant|pirates week|spicemas|soca|jazz|horse|kadooment|sumfest|parade|pageantry|flamingo", re.I)),
    ("arts", "Arts & Music",
     "Painters, musicians, filmmakers and the sound of the Caribbean.",
     re.compile(r"\bart\b|arts|music|film|paint|visual|steel|artist|sound|catalog|kompa|bachata|rake|batik|mural|poet|literature|sparrow|singer|monarch|design", re.I)),
    ("eat", "Eat & Drink",
     "Food, rum, the rum shop and the dining table.",
     re.compile(r"food|cuisine|street|\brum\b|market|cookout|dining|restaurant|drink|farming|fisher|dish|jerk|roti|sorrel|coconut|conch|cooking", re.I)),
    ("travel", "Travel & Beaches",
     "Islands to visit, beaches to rank and the trips worth taking.",
     re.compile(r"travel|hopping|waterfall|beach|hot spring|sailing|ferry|route|bath|mud|trip|pitons|island", re.I)),
    ("features", "Features & Style",
     "Features, fashion, style and The Island Lime.",
     None),
]

# Photograph file names (pages/img) that point to a section, checked in this order.
PHOTO_RULES = [
    ("carnival", re.compile(r"carnival|festival|\bmas\b|regatta|junkanoo|culturama|parade|pageant|spicemas|kadooment|sumfest|stilt|jouvert", re.I)),
    ("arts", re.compile(r"music|\bart\b|paint|mural|steel|craft|sound|dance|singer|concert|batik|film|kompa|sparrow", re.I)),
    ("eat", re.compile(r"food|tast|jerk|roti|dish|\brum\b|market|dining|restaurant|cuisine|drink|cook|conch|cafe|table", re.I)),
    ("travel", re.compile(r"beach|falls|waterfall|hot|spring|pitons|fort|bay|coast|bridge|lake|boiling|park|garden|mill|xunantunich|citadelle|staircase|sail|reef|cave|mount|volcano|shore|island|kaieteur|bath", re.I)),
]

# Island photo prefixes, where a page's slug differs from its photo names.
PHOTO_PREFIXES = {
    "curacao": ["curacao", "cura-ao"],
    "st-vincent-and-the-grenadines": ["st-vincent", "stvincent"],
    "sint-maarten": ["sint-maarten", "st-maarten"],
    "the-bahamas": ["the-bahamas", "bahamas"],
    "st-kitts-and-nevis": ["st-kitts"],
    "st-kitts": ["st-kitts"],
    "saint-lucia": ["saint-lucia"],
    "antigua-and-barbuda": ["antigua-and-barbuda", "antigua"],
}

ISLANDS = [
    ("Anguilla", r"\bAnguilla\b"),
    ("Antigua and Barbuda", r"\bAntigua\b|\bBarbuda\b|\bBarbudan\b"),
    ("The Bahamas", r"\bBahamas?\b|\bJunkanoo\b|\bNassau\b"),
    ("Barbados", r"\bBarbados\b|\bBajan\b"),
    ("Belize", r"\bBelize\b"),
    ("Bonaire", r"\bBonaire\b"),
    ("Cayman Islands", r"\bCayman\b"),
    ("Cuba", r"\bCuba\b|\bCuban\b"),
    ("Curacao", r"\bCura[cç]ao\b"),
    ("Dominica", r"\bDominica\b"),
    ("Dominican Republic", r"\bDominican Republic\b"),
    ("Grenada", r"\bGrenada\b|\bSpicemas\b"),
    ("Guyana", r"\bGuyana\b"),
    ("Haiti", r"\bHaiti\b|\bHaitian\b|\bKompa\b"),
    ("Jamaica", r"\bJamaica\b|\bJamaican\b"),
    ("Martinique", r"\bMartinique\b"),
    ("Montserrat", r"\bMontserrat\b"),
    ("Puerto Rico", r"\bPuerto Rico\b"),
    ("Saint Lucia", r"\bSaint Lucia\b|\bSt\.? Lucia\b|\bSoufri[eè]re\b|\bPitons?\b|\bJounen\b"),
    ("St Kitts and Nevis", r"\bSt\.? Kitts\b|\bSaint Kitts\b|\bKitts and Nevis\b"),
    ("Nevis", r"\bNevis\b"),
    ("Sint Maarten", r"\bSint Maarten\b|\bSXM\b|\bSt\.? Maarten\b|\bSt\.? Martin\b"),
    ("St Vincent and the Grenadines", r"\bVincent\b|\bVincy\b|\bGrenadines\b|\bBequia\b|\bMustique\b"),
    ("Suriname", r"\bSuriname\b"),
    ("Trinidad and Tobago", r"\bTrinidad\b|\bTobago\b|\bDivali\b"),
    ("Turks and Caicos", r"\bTurks and Caicos\b"),
    ("Virgin Islands", r"\bVirgin Islands\b|\bUSVI\b|\bTortola\b"),
]
ISLAND_RE = [(n, re.compile(p, re.I)) for n, p in ISLANDS]


def esc(s):
    return _html.escape(str(s or ""), quote=True)


def jsq(s):
    return "'" + str(s).replace("\\", "\\\\").replace("'", "\\'") + "'"


def norm(s):
    s = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode("ascii")
    s = s.lower()
    s = re.sub(r"\b(the|and|st|saint|islands?)\b", "", s)
    return re.sub(r"[^a-z]", "", s)


def island_of(a):
    if a.get("island"):
        return str(a["island"])
    text = (a.get("headline") or "") + " " + (a.get("stand") or "")
    found = [n for n, rx in ISLAND_RE if rx.search(text)]
    if "St Kitts and Nevis" in found:
        found = [n for n in found if n != "Nevis"]
    return found[0] if len(found) == 1 else ""


def section_of(a):
    sub = a.get("sub") or ""
    if sub == "The Lime":
        return "features"
    hay = sub + " " + (a.get("headline") or "")
    if re.search(r"fashion|style", hay, re.I):
        return "features"
    for key, _t, _b, rx in SECTIONS[:-1]:
        if rx.search(sub) or rx.search(a.get("headline") or ""):
            return key
    return "features"


def photo_pool(root):
    src = open(os.path.join(root, "assets", "lifestyle-page.js"), encoding="utf-8").read()
    m = re.search(r"var POOL = \[(.*?)\];", src, re.S)
    return re.findall(r"'([^']+)'", m.group(1)) if m else []


def img_src(p):
    if not p:
        return ""
    if p.startswith("data:") or p.startswith("http") or p.startswith("/"):
        return p
    return "/" + p


def island_photos(img_dir, slug):
    """Photographs for one island, grouped by section key: {key: [file name, ...]}."""
    prefixes = PHOTO_PREFIXES.get(slug, [slug])
    groups = {k: [] for k, _t, _b, _r in SECTIONS}
    if not os.path.isdir(img_dir):
        return groups
    for f in sorted(os.listdir(img_dir)):
        low = f.lower()
        if not low.endswith((".jpg", ".jpeg", ".png", ".webp")):
            continue
        if not any(low.startswith(p + "-") or low.startswith(p + ".") for p in prefixes):
            continue
        key = "features"
        for k, rx in PHOTO_RULES:
            if rx.search(f):
                key = k
                break
        groups[key].append(f)
    return groups


def story_card(a, slugs, fallback=""):
    sid = a.get("id")
    href = "/stories/%s.html" % slugs[sid] if sid in slugs else "#"
    img = img_src(a.get("img") or "") or fallback
    media = ('<img src="%s" alt="%s" loading="lazy">' % (esc(img), esc(a.get("imgAlt") or a.get("headline")))) if img else ""
    eyebrow = a.get("eyebrow") or a.get("sub") or ""
    return ('<a class="lah-card" href="%s"><div class="lah-cv">%s</div><div class="lah-cb">'
            '<div class="lah-e">%s</div><h3 class="lah-h">%s</h3><p class="lah-p">%s</p></div></a>') % (
        esc(href), media, esc(eyebrow), esc(a.get("headline")), esc(a.get("stand") or ""))


def photo_card(src, caption):
    return ('<div class="lah-card"><div class="lah-cv"><img src="%s" alt="%s" loading="lazy"></div>'
            '<div class="lah-cb"><p class="lah-p">%s</p></div></div>') % (esc(src), esc(caption), esc(caption))


def sections_html(records, slugs, photos=None, prefix="", island=None, per=6):
    """Five sections. Stories fill the cards; with no story, a section shows the island's photographs."""
    out = []
    photos = photos or {}
    every = [p for k, _t, _b, _r in SECTIONS for p in photos.get(k, [])]
    for key, title, blurb, _rx in SECTIONS:
        items = [a for a in records if section_of(a) == key][:per]
        pics = [prefix + p for p in photos.get(key, [])] or [prefix + p for p in every]
        if items:
            cards = [story_card(a, slugs, pics[i % len(pics)] if pics else "") for i, a in enumerate(items)]
            cap = "%s, %s" % (island, title) if island else title
            cards += [photo_card(prefix + p, cap) for p in photos.get(key, [])[:3]]
            body = '<div class="lah-grid">' + "".join(cards) + "</div>"
        elif photos.get(key):
            cap = "%s, %s" % (island, title) if island else title
            body = '<div class="lah-grid">' + "".join(photo_card(prefix + p, cap) for p in photos[key][:3]) + "</div>"
        else:
            body = '<p class="lah-none">Desk opening. The Life &amp; Arts desk has not filed in this section yet.</p>'
        out.append('<section class="lah-sec" id="%s"><div class="lah-sh"><div class="lah-st">%s</div>'
                   '<p class="lah-sb">%s</p></div>%s</section>' % (key, esc(title), esc(blurb), body))
    return "\n".join(out)


PAGE_CSS = """
:root{--ink:#1b1a17;--paper:#FBF6E9;--gold:#E9B44C;--cream:#F9F4E8;--bronze:#F4E3D3;--red:#9E1B32;--muted:#4a463d}
*{box-sizing:border-box}
html,body{margin:0;background:var(--paper);color:var(--ink);font-family:Inter,-apple-system,sans-serif}
a{color:inherit}
.lah{position:relative;min-height:100vh;min-height:100svh;display:flex;flex-direction:column;color:var(--cream);
  background:#0d3b5c center/cover no-repeat;overflow:hidden}
.lah-bg{position:absolute;inset:0;background-size:cover;background-position:center;filter:saturate(1.2) contrast(1.05)}
.lah::before{content:"";position:absolute;inset:0;z-index:1;
  background:linear-gradient(180deg,rgba(6,30,52,.42) 0%,rgba(6,30,52,.10) 38%,rgba(6,30,52,.22) 62%,rgba(6,30,52,.82) 100%)}
.lah-top{position:relative;z-index:2;display:flex;align-items:center;justify-content:space-between;gap:16px;padding:22px 36px}
.lah-brand{display:flex;align-items:center;gap:14px;text-decoration:none;font-family:'JetBrains Mono',monospace;
  font-size:13px;letter-spacing:.22em;text-transform:uppercase;color:var(--cream)}
.lah-seal{width:46px;height:46px;border-radius:50%;background:#0b0b0b;color:#fff;display:grid;place-items:center;
  font-family:Fraunces,Georgia,serif;font-weight:700;font-size:13px;border:1px solid var(--gold)}
.lah-brand b{color:var(--gold);font-weight:700}
.lah-nav{display:flex;gap:22px;font-family:'JetBrains Mono',monospace;font-size:12px;letter-spacing:.18em;text-transform:uppercase}
.lah-nav a{text-decoration:none;color:var(--cream)}
.lah-body{position:relative;z-index:2;margin-top:auto;padding:0 36px 44px;max-width:1240px}
.lah-kick{font-family:'JetBrains Mono',monospace;font-size:12px;font-weight:700;letter-spacing:.22em;text-transform:uppercase;color:var(--gold);margin:0 0 14px}
.lah-title{font-family:Fraunces,Georgia,serif;font-weight:800;font-size:clamp(64px,11vw,150px);line-height:.92;letter-spacing:-.02em;margin:0 0 18px;color:#fff;text-shadow:0 4px 30px rgba(0,0,0,.35)}
.lah-deck{font-family:'Source Serif 4',Georgia,serif;font-size:clamp(18px,1.9vw,24px);line-height:1.45;max-width:46ch;color:#F1EAD8;margin:0 0 26px;text-shadow:0 2px 14px rgba(0,0,0,.45)}
.lah-btns{display:flex;gap:12px;flex-wrap:wrap}
.lah-btn{display:inline-flex;align-items:center;gap:8px;padding:14px 26px;border-radius:999px;font-family:'JetBrains Mono',monospace;
  font-weight:700;font-size:13px;letter-spacing:.14em;text-transform:uppercase;text-decoration:none;background:#fff;color:var(--ink);border:1px solid #fff}
.lah-bar{position:relative;z-index:2;display:flex;flex-wrap:wrap;gap:14px;align-items:center;justify-content:space-between;
  padding:16px 36px;border-top:1px solid rgba(249,244,232,.25);font-family:'JetBrains Mono',monospace;font-size:12px;letter-spacing:.16em;text-transform:uppercase}
.lah-bar a{text-decoration:none;color:var(--cream)}
.lah-bar .find{display:flex;gap:10px;align-items:center;color:rgba(249,244,232,.85)}
.lah-bar input{background:rgba(255,255,255,.96);color:var(--ink);border:1px solid rgba(255,255,255,.6);border-radius:10px;padding:10px 14px;
  font-family:Inter,sans-serif;font-size:15px;letter-spacing:0;text-transform:none;min-width:280px}
.lah-wrap{max-width:1200px;margin:0 auto;padding:56px 24px 40px}
.lah-sec{margin:0 0 56px;border-top:2px solid var(--ink);padding-top:16px;scroll-margin-top:20px}
.lah-sh{display:flex;justify-content:space-between;align-items:baseline;gap:14px;flex-wrap:wrap;margin:0 0 18px}
.lah-st{font-family:'JetBrains Mono',monospace;font-size:14px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:#8a6d1f}
.lah-sb{font-family:'Source Serif 4',Georgia,serif;font-size:16px;color:var(--muted);margin:0}
.lah-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:22px}
.lah-card{display:flex;flex-direction:column;background:var(--bronze);text-decoration:none;overflow:hidden}
.lah-card:hover .lah-h{color:var(--red)}
.lah-cv{aspect-ratio:16/10;background:#EDE0C4;overflow:hidden}
.lah-cv img{width:100%;height:100%;object-fit:cover;display:block}
.lah-cb{padding:18px 20px 22px}
.lah-e{font-family:Inter,sans-serif;font-size:11px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:var(--red)}
.lah-h{font-family:Fraunces,Georgia,serif;font-weight:600;font-size:22px;line-height:1.18;margin:8px 0 0;color:var(--ink)}
.lah-p{font-family:'Source Serif 4',Georgia,serif;font-size:16px;line-height:1.45;color:var(--muted);margin:10px 0 0;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.lah-none{font-family:'Source Serif 4',Georgia,serif;font-size:17px;color:var(--muted)}
.lah-split{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.15fr);gap:44px;align-items:start}
.lah-feat{position:sticky;top:24px;height:min(78vh,720px);background:#0d3b5c;overflow:hidden}
.lah-featimg{position:absolute;inset:0;background-size:cover;background-position:center}
.lah-row{display:grid;grid-template-columns:168px minmax(0,1fr);gap:22px;padding:22px 0 26px;border-top:2px solid var(--ink)}
.lah-rimg{aspect-ratio:4/3;background:var(--bronze);overflow:hidden}
.lah-rimg img{width:100%;height:100%;object-fit:cover;display:block}
.lah-row h2{font-family:Fraunces,Georgia,serif;font-weight:700;font-size:28px;line-height:1.1;margin:6px 0 0;color:var(--ink)}
.lah-row .lah-p{-webkit-line-clamp:3}
.lah-links{margin:14px 0 0;padding:0;list-style:none;display:grid;gap:7px}
.lah-links a{font-family:'Source Serif 4',Georgia,serif;font-size:16px;line-height:1.35;color:var(--ink);text-decoration:underline;text-decoration-color:rgba(158,27,50,.4);text-underline-offset:3px}
.lah-links a:hover{color:var(--red)}
@media(max-width:900px){.lah-split{grid-template-columns:1fr}.lah-feat{display:none}.lah-nav{display:none}}
@media(max-width:560px){.lah-row{grid-template-columns:1fr;gap:14px}.lah-row h2{font-size:24px}}
@media(max-width:560px){
  .lah-top{padding:16px 18px}.lah-body{padding:0 18px 28px}.lah-bar{padding:14px 18px}
  .lah-bar input{min-width:0;width:100%}.lah-grid{grid-template-columns:1fr}.lah-wrap{padding:36px 16px 24px}
  .lah-title{font-size:58px}
}
"""

SECTION_CSS = """
.lah-island{background:#FBF6E9;color:#1b1a17;font-family:Inter,-apple-system,sans-serif;padding:8px 0 0}
.lah-island .lah-wrap{max-width:1200px;margin:0 auto;padding:56px 24px 40px}
.lah-island .lah-kicker{font-family:'JetBrains Mono',monospace;font-size:12px;font-weight:700;letter-spacing:.22em;text-transform:uppercase;color:#8a6d1f;margin:0 0 10px}
.lah-island .lah-intro{font-family:'Fraunces',Georgia,serif;font-weight:700;font-size:clamp(34px,4.6vw,56px);line-height:1.02;letter-spacing:-.02em;margin:0 0 14px}
.lah-island .lah-deck{font-family:'Source Serif 4',Georgia,serif;font-size:19px;line-height:1.45;color:#4a463d;max-width:56ch;margin:0 0 36px}
.lah-island .lah-sec{margin:0 0 56px;border-top:2px solid #1b1a17;padding-top:16px;scroll-margin-top:20px}
.lah-island .lah-sh{display:flex;justify-content:space-between;align-items:baseline;gap:14px;flex-wrap:wrap;margin:0 0 18px}
.lah-island .lah-st{font-family:'JetBrains Mono',monospace;font-size:14px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:#8a6d1f}
.lah-island .lah-sb{font-family:'Source Serif 4',Georgia,serif;font-size:16px;color:#4a463d;margin:0}
.lah-island .lah-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:22px}
.lah-island .lah-card{display:flex;flex-direction:column;background:#F4E3D3;text-decoration:none;color:inherit;overflow:hidden}
.lah-island .lah-cv{aspect-ratio:16/10;background:#EDE0C4;overflow:hidden}
.lah-island .lah-cv img{width:100%;height:100%;object-fit:cover;display:block}
.lah-island .lah-cb{padding:18px 20px 22px}
.lah-island .lah-e{font-family:Inter,sans-serif;font-size:11px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:#9E1B32}
.lah-island .lah-h{font-family:Fraunces,Georgia,serif;font-weight:600;font-size:22px;line-height:1.18;margin:8px 0 0;color:#1b1a17}
.lah-island .lah-p{font-family:'Source Serif 4',Georgia,serif;font-size:16px;line-height:1.45;color:#4a463d;margin:10px 0 0;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.lah-island .lah-none{font-family:'Source Serif 4',Georgia,serif;font-size:17px;color:#4a463d}
@media(max-width:900px){.lah-island .lah-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:560px){.lah-island .lah-wrap{padding:36px 16px 24px}.lah-island .lah-grid{grid-template-columns:1fr}}
"""

JS_ROTATE = """
<script>
(function(){
  var POOL=%s;
  var bg=document.getElementById('lahBg');
  if(!bg||!POOL.length) return;
  var i=Math.floor(Date.now()/3600000)%%POOL.length;
  bg.style.backgroundImage="url('"+POOL[i]+"')";
  var f=document.getElementById('lahFeat');
  if(f){ f.style.backgroundImage="url('"+POOL[(i+1)%%POOL.length]+"')"; }
})();
</script>
"""

JS_FIND = """
<script>
(function(){
  var input=document.getElementById('lahFind');
  var map=%s;
  if(!input) return;
  function go(){
    var v=(input.value||'').trim();
    if(map.hasOwnProperty(v)) location.href=map[v];
  }
  input.addEventListener('change',go);
  input.addEventListener('keydown',function(e){ if(e.key==='Enter'){ e.preventDefault(); go(); } });
})();
</script>
"""


def landing_body(records, slugs):
    """Landing below the hero: a large photo on the left, the five sections stacked on the right.
    Each section shows its thumbnail, its count and its latest headlines; islands open from the find box."""
    rows = []
    for key, title, blurb, _rx in SECTIONS:
        items = [a for a in records if section_of(a) == key]
        thumb = next((img_src(a.get("img") or "") for a in items if a.get("img")), "")
        if items:
            count = "%d %s filed" % (len(items), "story" if len(items) == 1 else "stories")
            links = []
            for a in items[:3]:
                sid = a.get("id")
                href = "/stories/%s.html" % slugs[sid] if sid in slugs else "#"
                links.append('<li><a href="%s">%s</a></li>' % (esc(href), esc(a.get("headline"))))
            lst = '<ul class="lah-links">%s</ul>' % "".join(links)
        else:
            count = "Desk opening"
            lst = '<p class="lah-none">The Life &amp; Arts desk has not filed in this section yet.</p>'
        img = ('<img src="%s" alt="%s" loading="lazy">' % (esc(thumb), esc(title))) if thumb else ""
        rows.append('<article class="lah-row" id="%s"><div class="lah-rimg">%s</div><div class="lah-rbody">'
                    '<div class="lah-e">%s</div><h2>%s</h2><p class="lah-p">%s</p>%s</div></article>'
                    % (key, img, esc(count), esc(title), esc(blurb), lst))
    return ('<div class="lah-split"><aside class="lah-feat" aria-hidden="true"><div class="lah-featimg" id="lahFeat"></div></aside>'
            '<div class="lah-list">%s</div></div>') % "".join(rows)


def page_shell(title, kick, heading, deck, bg_html, buttons, find_html, body_html, extra_js=""):
    return """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>%(title)s | The Caribbean Ledger</title>
<meta name="description" content="%(desc)s">
<link href="https://fonts.googleapis.com/css2?family=Fraunces:wght@400;500;600;700;800;900&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;700&family=Source+Serif+4:wght@400;600&display=swap" rel="stylesheet">
<style>%(css)s</style>
</head>
<body>
<section class="lah" id="top">
  %(bg)s
  <div class="lah-top">
    <a class="lah-brand" href="/"><span class="lah-seal">TCL</span><span>The Caribbean <b>Ledger</b></span></a>
    <nav class="lah-nav"><a href="/la/index.html">Life &amp; Arts</a><a href="/">Home</a></nav>
  </div>
  <div class="lah-body">
    <div class="lah-kick">%(kick)s</div>
    <h1 class="lah-title">%(heading)s</h1>
    <p class="lah-deck">%(deck)s</p>
    <div class="lah-btns">%(buttons)s</div>
  </div>
  <div class="lah-bar">
    <div><a href="/">Home</a></div>
    %(find)s
  </div>
</section>
<main class="lah-wrap" id="sections">
%(body)s
</main>
%(extra_js)s
</body>
</html>
""" % dict(title=esc(title), desc=esc(deck)[:300], css=PAGE_CSS, bg=bg_html, kick=esc(kick), heading=esc(heading),
           deck=esc(deck), buttons=buttons, find=find_html, body=body_html, extra_js=extra_js)


def island_block(name, recs, slugs, photos, prefix):
    n = len(recs)
    if n:
        deck = ("Carnival, music, food, beaches and style in %s, as the Ledger's Life & Arts desk has filed them. "
                "%d %s so far." % (name, n, "story" if n == 1 else "stories"))
    else:
        deck = "The Life & Arts desk has not filed from %s yet. Check back soon." % name
    return ('<section class="lah-island" id="lifestyle-and-arts"><style>%s</style><div class="lah-wrap">'
            '<div class="lah-kicker">The Caribbean Ledger &middot; Lifestyle &amp; Arts</div>'
            '<h2 class="lah-intro">Lifestyle &amp; Arts: %s</h2><p class="lah-deck">%s</p>%s</div></section>'
            ) % (SECTION_CSS, esc(name), esc(deck),
                 sections_html(recs, slugs, photos=photos, prefix=prefix, island=name))


def island_pages_in(out):
    d = os.path.join(out, "island")
    found = []
    if not os.path.isdir(d):
        return found
    for f in sorted(os.listdir(d)):
        if not f.endswith("-island-page.html"):
            continue
        s = open(os.path.join(d, f), encoding="utf-8", errors="ignore").read()
        t = re.search(r"<title>(.*?)\s*\|", s)
        name = _html.unescape(t.group(1)).strip() if t else f
        found.append((name, f, f[: -len("-island-page.html")]))
    return found


def build(root, out, arts, story_slugs):
    la_dir = os.path.join(out, "la")
    os.makedirs(la_dir, exist_ok=True)
    pool = photo_pool(root)
    islands = island_pages_in(out)
    img_dir = os.path.join(root, "pages", "img")
    la_records = [a for a in arts if a.get("headline") and a.get("sec") in ("Lifestyle", "Life & Arts")]
    la_records.sort(key=lambda a: str(a.get("filed") or ""), reverse=True)

    # Landing hero: all Life & Arts stories; the photo changes every hour; find an island to open its page.
    first_bg = pool[0] if pool else ""
    bg_landing = '<div class="lah-bg" id="lahBg" style="background-image:url(\'%s\')"></div>' % esc(first_bg)
    find_map = {name: "/island/%s" % f for name, f, _slug in islands}
    find_html = ('<label class="find">Find an island <input id="lahFind" list="lahIslands" '
                 'placeholder="Type an island, e.g. Nevis" autocomplete="off"></label>'
                 '<datalist id="lahIslands">%s</datalist>') % "".join(
        '<option value="%s"></option>' % esc(n) for n in sorted(find_map))
    landing = page_shell(
        "Life & Arts", "The Caribbean Ledger · Culture", "Life & Arts",
        "Art, music, food, travel, style and the culture of the lime, island by island. %d stories filed so far." % len(la_records),
        bg_landing,
        '<a class="lah-btn" href="#sections">Explore Life &amp; Arts &darr;</a>',
        find_html,
        landing_body(la_records, story_slugs),
        JS_ROTATE % ("[" + ",".join(jsq(p) for p in pool) + "]") +
        JS_FIND % ("{" + ",".join("%s:%s" % (jsq(k), jsq(v)) for k, v in find_map.items()) + "}"),
    )
    open(os.path.join(la_dir, "index.html"), "w", encoding="utf-8").write(landing)

    # The Lifestyle & Arts section on each Island page, above the footer.
    injected = 0
    for name, f, slug in islands:
        path = os.path.join(out, "island", f)
        s = open(path, encoding="utf-8").read()
        if 'id="lifestyle-and-arts"' in s:
            continue
        recs = [a for a in la_records if norm(island_of(a)) == norm(name)]
        photos = island_photos(img_dir, slug)
        block = island_block(name, recs, story_slugs, photos, "../la/img/")
        i = s.find('<footer class="lfoot"')
        if i < 0:
            i = s.find("</body>")
        if i < 0:
            continue
        s = s[:i] + block + s[i:]
        open(path, "w", encoding="utf-8").write(s)
        injected += 1
    print("lifestyle and arts: landing page; section added to %d island pages; %d stories filed" % (injected, len(la_records)))


def patch_menu(out):
    """Life & Arts in the site menu opens the static landing page instead of the old in-page view."""
    path = os.path.join(out, "index.html")
    if not os.path.exists(path):
        return 0
    s = open(path, encoding="utf-8").read()
    key = "function go(key){"
    if key not in s or "/la/index.html" in s:
        return 0
    s = s.replace(key, key + "if(key==='lifestyle'){top.location.href='/la/index.html';return;}", 1)
    open(path, "w", encoding="utf-8").write(s)
    return 1
