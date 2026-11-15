"""Life & Arts: the landing page and the Lifestyle & Arts section on each Island page.

dist/la/index.html            landing: hero (photo rotates hourly), find-an-island box, then the five sections
                              in the Stay layout (large photo left, scrolling list right), and the site footer
dist/island/<slug>-island-page.html
                              a "Lifestyle & Arts" section above the footer, in the same Stay layout:
                              large photo left, the island's stories and photographs grouped under the five sections

Photographs for each island come from pages/img/ (named by island). Each photograph is placed in the
section its file name points to (festival and carnival images in Carnival & Festivals, music and art in
Arts & Music, food in Eat & Drink, beaches, falls and forts in Travel & Beaches, the rest in Features & Style).
Stories are matched to islands by their island tag, or by the single island their headline or standfirst
clearly names. Nothing here invents facts: the text only counts and names what the Ledger has filed.
"""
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


def story_href(a, slugs):
    sid = a.get("id")
    return "/stories/%s.html" % slugs[sid] if sid in slugs else ""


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


def item_html(thumb, eyebrow, title, desc, href="", extra="", anchor=""):
    """One row of the Stay layout: thumbnail left; eyebrow, serif title and description right."""
    img = ('<img src="%s" alt="%s" loading="lazy">' % (esc(thumb), esc(title))) if thumb else ""
    ttl = ('<a href="%s">%s</a>' % (esc(href), esc(title))) if href else esc(title)
    d = ('<p class="lah-ip">%s</p>' % esc(desc)) if desc else ""
    idattr = (' id="%s"' % anchor) if anchor else ""
    return ('<article class="lah-item"%s><div class="lah-ithumb">%s</div><div class="lah-ibody">'
            '<div class="lah-ie">%s</div><h4 class="lah-ih">%s</h4>%s%s</div></article>') % (
        idattr, img, esc(eyebrow), ttl, d, extra)


def footer_from(out, islands):
    """The site footer and its styles, copied from an existing island page so every page ends the same way."""
    for _name, f, _slug in islands:
        path = os.path.join(out, "island", f)
        if not os.path.exists(path):
            continue
        s = open(path, encoding="utf-8").read()
        m = re.search(r'<footer class="lfoot".*?</footer>', s, re.S)
        if not m:
            continue
        css = []
        # Keep rules and @media blocks in their original order, so the footer's responsive rules still win.
        token = re.compile(r"@media[^{]+\{(?:[^{}]*\{[^{}]*\})*\s*\}|[^{}@]*\{[^{}]*\}")
        for st in re.findall(r"<style[^>]*>(.*?)</style>", s, re.S):
            st = re.sub(r"/\*.*?\*/", "", st, flags=re.S)
            for tok in token.finditer(st):
                if "lfoot" in tok.group(0):
                    css.append(tok.group(0).strip())
        return m.group(0), "\n".join(css)
    return "", ""


STAY_CSS = """
.lah-stay{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.2fr);height:clamp(640px,80vh,840px);color:var(--ink)}
.lah-stayimg{position:relative;overflow:hidden;background:#0d3b5c;margin-right:40px}
.lah-stayimg img,.lah-featimg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block;background-size:cover;background-position:center}
.lah-cap{position:absolute;left:0;right:0;bottom:0;padding:70px 22px 20px;background:linear-gradient(180deg,rgba(6,20,34,0),rgba(6,20,34,.78));
  color:#F9F4E8;font-family:'JetBrains Mono',monospace;font-size:13px;font-weight:700;letter-spacing:.16em;text-transform:uppercase}
.lah-staylist{overflow-y:auto;min-width:0;padding-right:14px}
.lah-sthead{position:sticky;top:0;z-index:2;background:var(--paper);display:flex;justify-content:space-between;align-items:baseline;gap:16px;flex-wrap:wrap;
  padding:6px 0 14px;border-bottom:3px solid var(--ink);font-family:'JetBrains Mono',monospace;font-size:14px;letter-spacing:.16em;text-transform:uppercase}
.lah-sthead .a{color:#8a6d1f;font-weight:700}
.lah-sthead .b{color:#7d776b;font-size:12px}
.lah-grp{padding:22px 0 0}
.lah-grph{font-family:'JetBrains Mono',monospace;font-size:13px;font-weight:700;letter-spacing:.16em;text-transform:uppercase;color:#8a6d1f;margin:0}
.lah-grpb{font-family:'Source Serif 4',Georgia,serif;font-size:17px;line-height:1.4;color:var(--muted);margin:6px 0 0}
.lah-item{display:grid;grid-template-columns:260px minmax(0,1fr);gap:26px;padding:22px 0;border-bottom:1px solid #d9cfb9}
.lah-item:last-child{border-bottom:0}
.lah-ithumb{aspect-ratio:4/3;background:var(--bronze);overflow:hidden}
.lah-ithumb img{width:100%;height:100%;object-fit:cover;display:block}
.lah-ie{font-family:'JetBrains Mono',monospace;font-size:12px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:#7d776b}
.lah-ih{font-family:Fraunces,Georgia,serif;font-weight:700;font-size:28px;line-height:1.12;margin:8px 0 0;color:var(--ink)}
.lah-ih a{color:inherit;text-decoration:none}
.lah-ih a:hover{color:var(--red)}
.lah-ip{font-family:'Source Serif 4',Georgia,serif;font-size:18px;line-height:1.45;color:#3c3830;margin:10px 0 0;display:-webkit-box;-webkit-line-clamp:4;-webkit-box-orient:vertical;overflow:hidden}
.lah-links{margin:12px 0 0;padding:0;list-style:none;display:grid;gap:6px}
.lah-links a{font-family:'Source Serif 4',Georgia,serif;font-size:17px;line-height:1.35;color:var(--ink);text-decoration:underline;text-decoration-color:rgba(158,27,50,.4);text-underline-offset:3px}
.lah-links a:hover{color:var(--red)}
.lah-none{font-family:'Source Serif 4',Georgia,serif;font-size:17px;color:var(--muted);margin:10px 0 0}
@media(max-width:900px){
  .lah-stay{grid-template-columns:1fr;height:auto}
  .lah-stayimg{height:300px;margin:0 0 24px}
  .lah-staylist{overflow:visible}
  .lah-item{grid-template-columns:200px minmax(0,1fr)}
}
@media(max-width:560px){
  .lah-item{grid-template-columns:1fr;gap:14px}
  .lah-ih{font-size:24px}
  .lah-ip{font-size:17px}
}
"""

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
@media(max-width:900px){.lah-nav{display:none}}
@media(max-width:560px){
  .lah-top{padding:16px 18px}.lah-body{padding:0 18px 28px}.lah-bar{padding:14px 18px}
  .lah-bar input{min-width:0;width:100%}.lah-wrap{padding:36px 16px 24px}
  .lah-title{font-size:58px}
}
""" + STAY_CSS

SECTION_CSS = """
.lah-island{background:#FBF6E9;color:#1b1a17;font-family:Inter,-apple-system,sans-serif;padding:8px 0 0}
.lah-island .lah-wrap{max-width:1200px;margin:0 auto;padding:56px 24px 40px}
.lah-island .lah-kicker{font-family:'JetBrains Mono',monospace;font-size:12px;font-weight:700;letter-spacing:.22em;text-transform:uppercase;color:#8a6d1f;margin:0 0 10px}
.lah-island .lah-intro{font-family:'Fraunces',Georgia,serif;font-weight:700;font-size:clamp(34px,4.6vw,56px);line-height:1.02;letter-spacing:-.02em;margin:0 0 14px}
.lah-island .lah-deck{font-family:'Source Serif 4',Georgia,serif;font-size:19px;line-height:1.45;color:#4a463d;max-width:56ch;margin:0 0 36px}
@media(max-width:560px){.lah-island .lah-wrap{padding:36px 16px 24px}}
""" + STAY_CSS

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
    """Landing below the hero: a large photo on the left that spans the full height of the list,
    and on the right the five sections in the Stay layout, scrolling within the same height."""
    rows = []
    for key, title, blurb, _rx in SECTIONS:
        items = [a for a in records if section_of(a) == key]
        thumb = next((img_src(a.get("img") or "") for a in items if a.get("img")), "")
        if items:
            eyebrow = "%d %s filed" % (len(items), "story" if len(items) == 1 else "stories")
            links = "".join('<li><a href="%s">%s</a></li>' % (esc(story_href(a, slugs)), esc(a.get("headline")))
                            for a in items[:3])
            extra = '<ul class="lah-links">%s</ul>' % links
        else:
            eyebrow = "Desk opening"
            extra = '<p class="lah-none">The Life &amp; Arts desk has not filed in this section yet.</p>'
        rows.append(item_html(thumb, eyebrow, title, blurb, "", extra, anchor=key))
    return ('<div class="lah-stay"><div class="lah-stayimg" aria-hidden="true"><div class="lah-featimg" id="lahFeat"></div>'
            '<div class="lah-cap">Life &amp; Arts</div></div>'
            '<div class="lah-staylist"><div class="lah-sthead"><span class="a">Life &amp; Arts</span>'
            '<span class="b">Five sections</span></div>%s</div></div>') % "".join(rows)


def page_shell(title, kick, heading, deck, bg_html, buttons, find_html, body_html, extra_js="", foot_html=""):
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
%(foot)s
%(extra_js)s
</body>
</html>
""" % dict(title=esc(title), desc=esc(deck)[:300], css=PAGE_CSS, bg=bg_html, kick=esc(kick), heading=esc(heading),
           deck=esc(deck), buttons=buttons, find=find_html, body=body_html, foot=foot_html, extra_js=extra_js)


def island_block(name, recs, slugs, photos, prefix):
    """The Lifestyle & Arts section for one island: large photo left, the five sections in a scrolling list right."""
    n = len(recs)
    if n:
        deck = ("Carnival, music, food, beaches and style in %s, as the Ledger's Life & Arts desk has filed them. "
                "%d %s so far." % (name, n, "story" if n == 1 else "stories"))
    else:
        deck = "The Life & Arts desk has not filed from %s yet. Check back soon." % name
    lead = next((img_src(a.get("img")) for a in recs if a.get("img")), "")
    if not lead:
        for k, _t, _b, _r in SECTIONS:
            if photos.get(k):
                lead = prefix + photos[k][0]
                break
    stay_img = ('<img src="%s" alt="%s">' % (esc(lead), esc(name))) if lead else ""
    groups = []
    for key, title, blurb, _rx in SECTIONS:
        items = [a for a in recs if section_of(a) == key][:6]
        pics = photos.get(key, [])[:3]
        body = []
        for a in items:
            eyebrow = a.get("eyebrow") or a.get("sub") or "Life & Arts"
            if name.lower() not in eyebrow.lower():
                eyebrow = "%s · %s" % (eyebrow, name)
            body.append(item_html(img_src(a.get("img") or ""), eyebrow, a.get("headline"), a.get("stand") or "",
                                  story_href(a, slugs)))
        for p in pics:
            body.append(item_html(prefix + p, "Photograph · %s" % name, "%s, %s" % (name, title), "", ""))
        if not body:
            body.append('<p class="lah-none">Desk opening. The Life &amp; Arts desk has not filed in this section yet.</p>')
        groups.append('<div class="lah-grp" id="%s"><h3 class="lah-grph">%s</h3><p class="lah-grpb">%s</p>%s</div>'
                      % (key, esc(title), esc(blurb), "".join(body)))
    return ('<section class="lah-island" id="lifestyle-and-arts"><style>%s</style><div class="lah-wrap">'
            '<div class="lah-kicker">The Caribbean Ledger &middot; Lifestyle &amp; Arts</div>'
            '<h2 class="lah-intro">Lifestyle &amp; Arts: %s</h2><p class="lah-deck">%s</p>'
            '<div class="lah-stay"><div class="lah-stayimg">%s<div class="lah-cap">%s &middot; Lifestyle &amp; Arts</div></div>'
            '<div class="lah-staylist"><div class="lah-sthead"><span class="a">Lifestyle &amp; Arts</span>'
            '<span class="b">%s &middot; %d %s</span></div>%s</div></div>'
            '</div></section>') % (SECTION_CSS, esc(name), esc(deck), stay_img, esc(name), esc(name), n,
                                   "story" if n == 1 else "stories", "".join(groups))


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

    # Landing: hero (photo changes every hour; find an island to open its page), the five sections, the site footer.
    first_bg = pool[0] if pool else ""
    bg_landing = '<div class="lah-bg" id="lahBg" style="background-image:url(\'%s\')"></div>' % esc(first_bg)
    find_map = {name: "/island/%s" % f for name, f, _slug in islands}
    find_html = ('<label class="find">Find an island <input id="lahFind" list="lahIslands" '
                 'placeholder="Type an island, e.g. Nevis" autocomplete="off"></label>'
                 '<datalist id="lahIslands">%s</datalist>') % "".join(
        '<option value="%s"></option>' % esc(n) for n in sorted(find_map))
    foot_html, foot_css = footer_from(out, islands)
    foot = ('<style>%s</style>\n%s' % (foot_css, foot_html)) if foot_html else ""
    landing = page_shell(
        "Life & Arts", "The Caribbean Ledger · Culture", "Life & Arts",
        "Art, music, food, travel, style and the culture of the lime, island by island. %d stories filed so far." % len(la_records),
        bg_landing,
        '<a class="lah-btn" href="#sections">Explore Life &amp; Arts &darr;</a>',
        find_html,
        landing_body(la_records, story_slugs),
        JS_ROTATE % ("[" + ",".join(jsq(p) for p in pool) + "]") +
        JS_FIND % ("{" + ",".join("%s:%s" % (jsq(k), jsq(v)) for k, v in find_map.items()) + "}"),
        foot,
    )
    open(os.path.join(la_dir, "index.html"), "w", encoding="utf-8").write(landing)

    # The Lifestyle & Arts section on each Island page, above the footer. Any earlier copy is replaced.
    injected = 0
    for name, f, slug in islands:
        path = os.path.join(out, "island", f)
        s = open(path, encoding="utf-8").read()
        s = re.sub(r'<section class="lah-island" id="lifestyle-and-arts">.*?(?=<footer class="lfoot"|</body>)', "", s, flags=re.S)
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
