"""Life & Arts: the landing page and the Lifestyle & Arts section on each Island page.

dist/la/index.html            landing: hero (a Life & Arts photograph that changes every hour), find-an-island box,
                              then the five sections in the Stay layout (the hour's photograph on the left, the
                              sections on the right). Clicking a section opens a popup with its photographs and summary.
                              The site footer closes the page.
dist/island/<slug>-island-page.html
                              a "Lifestyle & Arts" section above the footer in the same layout, for that island.

Photographs come from pages/img/ and are used only at least MIN_PX pixels wide, so they stay sharp at full size.
Each photograph is filed to the section its file name points to (festival and carnival images in Carnival &
Festivals, music and art in Arts & Music, food in Eat & Drink, beaches, falls and forts in Travel & Beaches, the
rest in Features & Style). Stories are matched to islands by their island tag, or by the single island their
headline or standfirst clearly names. Nothing here invents facts: the text only counts and describes what the
Ledger has filed.
"""
import html as _html
import json
import os
import re
import struct
import unicodedata

import life_landing

MIN_PX = 1600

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

# What each section is, for the popup. Plain and high level; no figures.
SUMMARY = {
    "carnival": "The festivals and carnivals that carry the region's music, costume and crowds. This is where the calendar of masquerade, steel, soca and parade is reported, from the large carnival stages to the village festivals that keep older traditions alive.",
    "arts": "Painters, musicians, filmmakers and the sound of the Caribbean. The desk follows the studios, galleries, recording rooms and stages where the region's artists work, and the sound that travels from them.",
    "eat": "Food, rum, the rum shop and the dining table. Coverage here follows the cook, the farm, the fishing boat and the restaurant, and what each one says about how an island feeds itself and its visitors.",
    "travel": "Islands to visit, beaches to rank and the trips worth taking. Falls, forts, hot springs, sailing routes and the ferries between islands, reported for readers planning their next trip.",
    "features": "Features, fashion, style and The Island Lime. Long reads on how people dress, live and gather, and on the Lime itself, the unhurried art of spending time together.",
}

# Photograph file names (pages/img) that point to a section, checked in this order.
PHOTO_RULES = [
    ("carnival", re.compile(r"carnival|festival|\bmas\b|regatta|junkanoo|culturama|parade|pageant|spicemas|kadooment|sumfest|stilt|jouvert", re.I)),
    ("arts", re.compile(r"music|\bart\b|paint|mural|steel|craft|sound|dance|singer|concert|batik|film|kompa|sparrow", re.I)),
    ("eat", re.compile(r"food|tast|jerk|roti|dish|\brum\b|market|dining|restaurant|cuisine|drink|cook|conch|cafe|table", re.I)),
    ("travel", re.compile(r"beach|falls|waterfall|hot|spring|pitons|fort|bay|coast|bridge|lake|boiling|park|garden|mill|xunantunich|citadelle|staircase|sail|reef|cave|mount|volcano|shore|island|kaieteur|bath", re.I)),
]

# Section for each photograph, set by reading the picture itself. Names alone are not enough
# (a Barbados carnival costume and a Nevis beach can both carry the island name).
PHOTO_SECTION = {
    "antigua-and-barbuda-stilt-dancers.jpg": "carnival",
    "barbados-carnival-full.jpg": "carnival",
    "barbados.jpg": "carnival",
    "dominica.jpg": "carnival",
    "grenada.jpg": "carnival",
    "jamaica.jpg": "carnival",
    "barbados-bridgetown-waterfront.jpg": "features",
    "bonaire-kralendijk-waterfront.jpg": "features",
    "curacao-willemstad.jpg": "features",
    "suriname-fort-zeelandia.jpg": "features",
    "aruba.jpg": "travel",
    "bahamas-queens-staircase.jpg": "travel",
    "belize-xunantunich.jpg": "travel",
    "cayman-islands-pond.jpg": "travel",
    "cayman-islands-turtle-centre.jpg": "travel",
    "dominica-boiling-lake.jpg": "travel",
    "dominican-republic-fortaleza-san-felipe.jpg": "travel",
    "grenada-annandale-falls.jpg": "travel",
    "guyana-kaieteur-falls.jpg": "travel",
    "jamaica-dunns-river-falls.jpg": "travel",
    "nevis.jpg": "travel",
    "saint-lucia-pitons-full.jpg": "travel",
    "sint-maarten.jpg": "travel",
    "st-kitts.jpg": "travel",
    "st-maarten-fort.jpg": "travel",
    "st-vincent-bequia.jpg": "travel",
    "antigua-and-barbuda-island.jpg": "travel",
    "antigua-carnival-mas.jpg": "carnival",
    "aruba-bushiribana-gold-mill.jpg": "travel",
    "belize.jpg": "travel",
    "bonaire.jpg": "carnival",
    "dominica-festival-concert.jpg": "carnival",
    "dominican-republic.jpg": "carnival",
    "haiti-citadelle.jpg": "travel",
    "nevis-mount-nevis.jpg": "travel",
    "s-cross_dominica.jpg": "travel",
    "s-food_jerk.jpg": "eat",
    "s-food_roti.jpg": "eat",
    "s-lif2.jpg": "arts",
    "s-lifestyle_miss_grand_jamaica_1008.jpg": "features",
    "s-tast_dishes.jpg": "eat",
    "s-tast_street.jpg": "eat",
    "st-kitts-brimstone-hill.jpg": "travel",
    "stvincent-bay.jpg": "travel",
    "suriname.jpg": "features",
    "the-bahamas.jpg": "carnival",
    "trinidad-and-tobago.jpg": "carnival",
}

# Full-size photographs in pages/img that are not Life & Arts: sport (the Curacao squad, a sprinter) and the oil rig.
NOT_LIFE_ARTS = {"curacao-handelskade.jpg", "saint-lucia.jpg", "guyana.jpg",
                 "s-isl_pr_gomez_1013.jpg", "fletcher-st-jean-grey.jpg"}

# The hand-picked photographs of the earlier hero pool (img/ and news-img/ in the repo), filed to a section by
# looking at each picture. Their size decides whether they can take the hero; all of them show in the popups.
LEGACY_SECTION = {
    "img/01009933d49f797a.jpg": "carnival",
    "img/07d4fc17648ffe41.jpg": "eat",
    "img/1a9d8f8d27486358.jpg": "travel",
    "img/292ce2357fdd8f88.jpg": "travel",
    "img/31c19188ab78c32f.jpg": "travel",
    "img/333de8ebcd2bcaf4.jpg": "travel",
    "img/35ee4e74d01e8ae8.jpg": "eat",
    "img/4a1728ba775c0a99.jpg": "travel",
    "img/4cab63cb98a99401.jpg": "carnival",
    "img/4cd4ebd06a8901b0.jpg": "eat",
    "img/4f56461e336fbdd8.jpg": "travel",
    "img/563cb0aa804bd154.jpg": "arts",
    "img/66af47dad0335fa6.jpg": "carnival",
    "img/6fd9a2cbb3461ab9.jpg": "eat",
    "img/7133ac013fd91475.jpg": "travel",
    "img/8daf80b99a8642c1.jpg": "travel",
    "img/92a9b37c33c5e9a2.jpg": "eat",
    "img/9460aad9aec2b266.jpg": "travel",
    "img/953fbf87e5bf0212.jpg": "travel",
    "img/99c33106a0560eef.jpg": "eat",
    "img/9c2b17a3ccbf5389.jpg": "travel",
    "img/a5c0a51fb00db734.jpg": "travel",
    "img/afb3701d2841ef83.jpg": "eat",
    "img/b5d565b70fde05e0.jpg": "carnival",
    "img/b63de81189b3f4d6.jpg": "carnival",
    "img/c0e5ee2d8bbe8c4d.jpg": "travel",
    "img/c214f53753e1bc50.jpg": "travel",
    "img/e24d4368096501a9.jpg": "eat",
    "img/f86d4a0d3f489ebb.jpg": "travel",
    "news-img/dm-festival-crowd.jpg": "carnival",
    "news-img/dm-festival-stage.jpg": "carnival",
    "news-img/ed1018_a6-cover.jpg": "arts",
    "news-img/jm-jcdc-festival-stage.jpg": "carnival",
    "news-img/jm-treasure-beach-festival-singers.jpg": "arts",
    "news-img/nevis-blues-festival-hero.jpg": "carnival",
}

IMG_EXT = (".jpg", ".jpeg", ".png", ".webp")


def photo_section(f):
    """The section a photograph is filed to: the picture-by-picture list first, then the file name rules."""
    if f in PHOTO_SECTION:
        return PHOTO_SECTION[f]
    for k, rx in PHOTO_RULES:
        if rx.search(f):
            return k
    return "features"


# Files in pages/img that belong to other pages (advertising, sport, the table art), never to Life & Arts.
PHOTO_EXCLUDE = ("ad-", "s-sport", "s-spt", "s-alfred", "table-", "julien-")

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
    """The older hand-picked pool in assets/lifestyle-page.js, used only if no photograph qualifies."""
    src = open(os.path.join(root, "assets", "lifestyle-page.js"), encoding="utf-8").read()
    m = re.search(r"var POOL = \[(.*?)\];", src, re.S)
    return re.findall(r"'([^']+)'", m.group(1)) if m else []


def image_size(path):
    """Pixel width and height of a JPEG, PNG or WebP file, read from its header (no imaging library needed)."""
    try:
        with open(path, "rb") as f:
            head = f.read(30)
            if head[:8] == b"\x89PNG\r\n\x1a\n":
                w, h = struct.unpack(">II", head[16:24])
                return w, h
            if head[:2] == b"\xff\xd8":
                f.seek(2)
                while True:
                    b = f.read(1)
                    while b and b != b"\xff":
                        b = f.read(1)
                    while b == b"\xff":
                        b = f.read(1)
                    if not b:
                        return None
                    m = b[0]
                    if m in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                        f.read(3)
                        h, w = struct.unpack(">HH", f.read(4))
                        return w, h
                    ln = struct.unpack(">H", f.read(2))[0]
                    f.seek(ln - 2, 1)
            if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
                f.seek(0)
                d = f.read(32)
                if d[12:16] == b"VP8X":
                    return 1 + int.from_bytes(d[24:27], "little"), 1 + int.from_bytes(d[27:30], "little")
    except (OSError, struct.error):
        return None
    return None


def big_enough(path):
    s = image_size(path)
    return bool(s) and s[0] >= MIN_PX


def img_src(p):
    if not p:
        return ""
    if p.startswith("data:") or p.startswith("http") or p.startswith("/"):
        return p
    return "/" + p


def island_for_file(f, islands):
    """The island whose page prefix a photograph's file name starts with (the longest match wins)."""
    low = f.lower()
    best, best_len = "", 0
    for name, _f, slug in islands:
        for p in PHOTO_PREFIXES.get(slug, [slug]):
            if (low.startswith(p + "-") or low.startswith(p + ".")) and len(p) > best_len:
                best, best_len = name, len(p)
    return best


def story_photo_rel(img):
    """The site path of a story's own photograph when it lives in the repo's img/ or news-img/, else ""."""
    s = str(img or "").lstrip("/")
    return s if s.startswith(("img/", "news-img/")) else ""


def all_photos(root, la_records, islands):
    """Every Life & Arts photograph once, at any size: {rel, section, island, w}. rel is the path under the site root."""
    found, seen = [], set()
    img_dir = os.path.join(root, "pages", "img")
    if os.path.isdir(img_dir):
        for f in sorted(os.listdir(img_dir)):
            low = f.lower()
            if not low.endswith(IMG_EXT) or low.startswith(PHOTO_EXCLUDE) or low in NOT_LIFE_ARTS:
                continue
            s = image_size(os.path.join(img_dir, f))
            if not s:
                continue
            rel = "la/img/" + f
            found.append({"rel": rel, "section": photo_section(f), "island": island_for_file(f, islands), "w": s[0]})
            seen.add(rel)
    for rel, sec in LEGACY_SECTION.items():
        s = image_size(os.path.join(root, rel))
        if s and rel not in seen:
            found.append({"rel": rel, "section": sec, "island": island_for_file(os.path.basename(rel), islands), "w": s[0]})
            seen.add(rel)
    # A story's own photograph joins the section its story is filed to, unless it is already placed above.
    for a in la_records:
        rel = story_photo_rel(a.get("img"))
        base = os.path.basename(rel).lower()
        if not rel or base.startswith(PHOTO_EXCLUDE) or "sport" in base or base in NOT_LIFE_ARTS:
            continue
        if rel in seen:
            for p in found:
                if p["rel"] == rel and not p["island"]:
                    p["island"] = island_of(a) or island_for_file(base, islands)
            continue
        s = image_size(os.path.join(root, rel))
        if not s:
            continue
        found.append({"rel": rel, "section": section_of(a), "island": island_of(a) or island_for_file(base, islands), "w": s[0]})
        seen.add(rel)
    return found


def group(photos):
    """Photographs grouped by section key, full-width ones first so the lead image is the sharpest one."""
    g = {k: [] for k, _t, _b, _r in SECTIONS}
    for p in sorted(photos, key=lambda p: (p["w"] < MIN_PX, p["rel"])):
        g[p["section"]].append(p)
    return g


def interleave(groups):
    """Photographs taken in turn from each section, so consecutive hours show different sections."""
    lists = [groups.get(k, []) for k, _t, _b, _r in SECTIONS]
    out = []
    for i in range(max(len(x) for x in lists) if lists else 0):
        for lst in lists:
            if i < len(lst):
                out.append(lst[i])
    return out


def item_html(thumb, eyebrow, title, desc, attrs="", anchor=""):
    """One row of the Stay layout: thumbnail left; eyebrow, serif title and description right."""
    img = ('<img src="%s" alt="" loading="lazy">' % esc(thumb)) if thumb else ""
    d = ('<p class="lah-ip">%s</p>' % esc(desc)) if desc else ""
    idattr = (' id="%s"' % anchor) if anchor else ""
    return ('<article class="lah-item"%s %s><div class="lah-ithumb">%s</div><div class="lah-ibody">'
            '<div class="lah-ie">%s</div><h4 class="lah-ih">%s</h4>%s</div></article>') % (
        idattr, attrs, img, esc(eyebrow), esc(title), d)


_SITE_FOOT = {}
def site_footer(root):
    """The home page footer (app/index.html) with its styles. Every other page ends with this footer.
    Its navigation links become /#section links, as the island pages already use."""
    if root in _SITE_FOOT:
        return _SITE_FOOT[root]
    path = os.path.join(root, "app", "index.html")
    out = ""
    if os.path.exists(path):
        s = open(path, encoding="utf-8", errors="ignore").read()
        i = s.find('<footer class="lfoot"')
        if i >= 0:
            j = s.find("</footer>", i) + len("</footer>")
            foot = re.sub(r"onclick=\"go\('([^']+)'\)\"", lambda m: 'href="/#%s"' % m.group(1), s[i:j])
            token = re.compile(r"@media[^{]+\{(?:[^{}]*\{[^{}]*\})*\s*\}|[^{}@]*\{[^{}]*\}")
            css = []
            for st in re.findall(r"<style[^>]*>(.*?)</style>", s, re.S):
                st = re.sub(r"/\*.*?\*/", "", st, flags=re.S)
                for tok in token.finditer(st):
                    if "lfoot" in tok.group(0):
                        css.append(tok.group(0).strip())
            out = "<style>%s</style>\n%s" % ("\n".join(css), foot)
    _SITE_FOOT[root] = out
    return out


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
.lah-item{display:grid;grid-template-columns:260px minmax(0,1fr);gap:26px;padding:22px 0;border-bottom:1px solid #d9cfb9;cursor:pointer}
.lah-item:last-child{border-bottom:0}
.lah-item:focus-visible{outline:2px solid var(--red);outline-offset:4px}
.lah-item:hover .lah-ih{color:var(--red)}
.lah-ithumb{aspect-ratio:4/3;background:var(--bronze);overflow:hidden}
.lah-ithumb img{width:100%;height:100%;object-fit:cover;display:block}
.lah-ie{font-family:'JetBrains Mono',monospace;font-size:11px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:#7d776b}
.lah-ih{font-family:Fraunces,Georgia,serif;font-weight:700;font-size:22px;line-height:1.12;margin:8px 0 0;color:var(--ink);transition:color .15s}
.lah-ip{font-family:'Source Serif 4',Georgia,serif;font-size:17px;line-height:1.5;color:#3c3830;margin:10px 0 0}
.lah-none{font-family:'Source Serif 4',Georgia,serif;font-size:17px;color:var(--muted);margin:10px 0 0}
@media(max-width:900px){
  .lah-stay{grid-template-columns:1fr;height:auto}
  .lah-stayimg{height:300px;margin:0 0 24px}
  .lah-staylist{overflow:visible}
  .lah-item{grid-template-columns:200px minmax(0,1fr)}
}
@media(max-width:560px){
  .lah-item{grid-template-columns:1fr;gap:14px}
  .lah-ih{font-size:22px}
  .lah-ip{font-size:16px}
}
.lah-modal{position:fixed;inset:0;z-index:10000;background:rgba(10,22,38,.74);display:flex;align-items:center;justify-content:center;padding:24px}
.lah-modal[hidden]{display:none}
.lah-mpanel{position:relative;background:#fff;width:min(880px,100%);max-height:calc(100vh - 48px);overflow-y:auto;box-shadow:0 24px 80px rgba(0,0,0,.45);font-family:Inter,sans-serif;color:#1b1a17}
.lah-mclose{position:sticky;top:12px;float:right;margin:12px 12px 0 0;z-index:3;width:48px;height:48px;border-radius:50%;border:0;background:#fff;color:#13294b;font-size:32px;line-height:1;cursor:pointer;box-shadow:0 2px 10px rgba(0,0,0,.25)}
.lah-mstage{position:relative;width:100%;background:#0d1b2a}
.lah-mstage img{display:block;width:100%;height:auto}
.lah-marrow{position:absolute;top:40vh;transform:translateY(-50%);width:44px;height:44px;border-radius:50%;border:0;background:rgba(255,255,255,.88);color:#13294b;font-size:30px;line-height:1;cursor:pointer}
.lah-mprev{left:14px}
.lah-mnext{right:14px}
.lah-mcount{position:absolute;left:18px;top:16px;background:rgba(0,0,0,.6);color:#fff;font-family:'JetBrains Mono',monospace;font-size:15px;padding:6px 12px;letter-spacing:.08em}
.lah-mthumbs{display:flex;gap:10px;padding:14px 18px;overflow-x:auto;background:#fff}
.lah-thumb{flex:0 0 150px;height:104px;padding:0;border:3px solid transparent;background:#eee;cursor:pointer;overflow:hidden}
.lah-thumb img{width:100%;height:100%;object-fit:cover;display:block}
.lah-thumb.on{border-color:#c9a24a}
.lah-mbody{padding:12px 36px 36px}
.lah-me{font-family:'JetBrains Mono',monospace;font-size:14px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:#b8903a}
.lah-mh{font-family:Fraunces,Georgia,serif;font-weight:700;font-size:28px;line-height:1.1;margin:10px 0 14px;color:#13294b}
.lah-mp{font-family:'Source Serif 4',Georgia,serif;font-size:21px;line-height:1.5;color:#2a2a2a;margin:0}
@media(max-width:560px){
  .lah-modal{padding:0}
  .lah-mpanel{max-height:100vh;height:100vh}
  .lah-mh{font-size:24px}
  .lah-mbody{padding:12px 20px 28px}
  .lah-mp{font-size:18px}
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
.lah-wrap{max-width:1280px;margin:0 auto;padding:56px 24px 40px}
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
  if(!POOL.length) return;
  var i=Math.floor(Date.now()/3600000)%%POOL.length;
  var src="url('"+POOL[i]+"')";
  var bg=document.getElementById('lahBg');
  if(bg) bg.style.backgroundImage=src;
  var f=document.getElementById('lahFeat');
  if(f) f.style.backgroundImage=src;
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

MODAL_HTML = ('<div class="lah-modal" id="lahModal" hidden role="dialog" aria-modal="true" aria-labelledby="lahMTitle">'
              '<div class="lah-mpanel"><button type="button" class="lah-mclose" aria-label="Close">&times;</button>'
              '<div class="lah-mstage" id="lahMStage"><img id="lahMImg" alt="">'
              '<button type="button" class="lah-marrow lah-mprev" aria-label="Previous photograph">&lsaquo;</button>'
              '<button type="button" class="lah-marrow lah-mnext" aria-label="Next photograph">&rsaquo;</button>'
              '<div class="lah-mcount" id="lahMCount"></div></div>'
              '<div class="lah-mthumbs" id="lahMThumbs"></div>'
              '<div class="lah-mbody"><div class="lah-me" id="lahMEye"></div>'
              '<h3 class="lah-mh" id="lahMTitle"></h3><p class="lah-mp" id="lahMSum"></p></div>'
              '</div></div>')

MODAL_JS = """
(function(){
  var DATA=__DATA__;
  var modal=document.getElementById('lahModal');
  if(!modal) return;
  var stage=document.getElementById('lahMStage');
  var img=document.getElementById('lahMImg');
  var cnt=document.getElementById('lahMCount');
  var thumbs=document.getElementById('lahMThumbs');
  var eye=document.getElementById('lahMEye');
  var ttl=document.getElementById('lahMTitle');
  var sum=document.getElementById('lahMSum');
  var cur=null, idx=0, back=null;
  function show(i){
    if(!cur||!cur.photos.length) return;
    idx=(i+cur.photos.length)%cur.photos.length;
    var p=cur.photos[idx];
    img.src=p.src; img.alt=p.alt||'';    cnt.textContent=(idx+1)+' / '+cur.photos.length;
    var bs=thumbs.querySelectorAll('.lah-thumb');
    for(var k=0;k<bs.length;k++){ bs[k].className='lah-thumb'+(k===idx?' on':''); }
  }
  function open(key, from){
    var d=DATA[key];
    if(!d) return;
    cur=d; back=from||null;
    eye.textContent=d.eyebrow; ttl.textContent=d.title; sum.textContent=d.summary;
    thumbs.innerHTML='';
    if(d.photos.length){
      stage.style.display=''; thumbs.style.display='';
      d.photos.forEach(function(p,i){
        var b=document.createElement('button');
        b.type='button'; b.className='lah-thumb'; b.setAttribute('aria-label','Photograph '+(i+1));
        var t=document.createElement('img'); t.src=p.src; t.alt=''; t.loading='lazy';
        b.appendChild(t);
        b.addEventListener('click', function(){ show(i); });
        thumbs.appendChild(b);
      });
      show(0);
    } else {
      stage.style.display='none'; thumbs.style.display='none'; img.removeAttribute('src');
    }
    modal.hidden=false;
    document.body.style.overflow='hidden';
    modal.querySelector('.lah-mclose').focus();
  }
  function close(){
    modal.hidden=true;
    document.body.style.overflow='';
    if(back&&back.focus) back.focus();
  }
  var rows=document.querySelectorAll('[data-lah-sec]');
  for(var r=0;r<rows.length;r++){
    (function(row){
      row.addEventListener('click', function(){ open(row.getAttribute('data-lah-sec'), row); });
      row.addEventListener('keydown', function(e){
        if(e.key==='Enter'||e.key===' '){ e.preventDefault(); open(row.getAttribute('data-lah-sec'), row); }
      });
    })(rows[r]);
  }
  modal.querySelector('.lah-mclose').addEventListener('click', close);
  modal.querySelector('.lah-mprev').addEventListener('click', function(){ show(idx-1); });
  modal.querySelector('.lah-mnext').addEventListener('click', function(){ show(idx+1); });
  modal.addEventListener('click', function(e){ if(e.target===modal) close(); });
  document.addEventListener('keydown', function(e){
    if(modal.hidden) return;
    if(e.key==='Escape') close();
    else if(e.key==='ArrowRight') show(idx+1);
    else if(e.key==='ArrowLeft') show(idx-1);
  });
})();
"""


def modal_block(data):
    """The section popup (markup and script), wrapped in markers so a rebuild can replace it."""
    j = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    return ("<!--lah-modal-start-->" + MODAL_HTML + "<script>" + MODAL_JS.replace("__DATA__", j) +
            "</script><!--lah-modal-end-->")


def count_line(n, where):
    if n:
        return "%d %s filed %s so far." % (n, "story" if n == 1 else "stories", where)
    return "The Life & Arts desk has not filed %s in this section yet." % where


def landing_body(records, groups, slugs_unused=None):
    """Landing below the hero: the hour's photograph on the left, the five sections on the right."""
    rows = []
    for key, title, blurb, _rx in SECTIONS:
        n = len([a for a in records if section_of(a) == key])
        pics = groups.get(key, [])
        thumb = ("/" + pics[0]["rel"]) if pics else ""
        eyebrow = ("%d %s filed" % (n, "story" if n == 1 else "stories")) if n else "Desk opening"
        rows.append(item_html(thumb, eyebrow, title, blurb,
                              attrs='data-lah-sec="%s" role="button" tabindex="0"' % key, anchor=key))
    return ('<div class="lah-stay"><div class="lah-stayimg" aria-hidden="true"><div class="lah-featimg" id="lahFeat"></div>'
            '<div class="lah-cap">Life &amp; Arts</div></div>'
            '<div class="lah-staylist"><div class="lah-sthead"><span class="a">Life &amp; Arts</span>'
            '<span class="b">Five sections</span></div>%s</div></div>') % "".join(rows)


def landing_data(records, groups):
    data = {}
    for key, title, _blurb, _rx in SECTIONS:
        n = len([a for a in records if section_of(a) == key])
        note = "" if groups.get(key) else " No photograph is on file for this section yet."
        data[key] = {
            "eyebrow": "Life & Arts · All islands",
            "title": title,
            "summary": SUMMARY[key] + " " + count_line(n, "across the islands") + note,
            "photos": [{"src": "/" + p["rel"], "alt": title, "w": p["w"]} for p in groups.get(key, [])],
        }
    return data


def page_shell(title, kick, heading, deck, bg_html, buttons, find_html, body_html, extra_js="", foot_html="", subnav="", topbar=""):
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
%(topbar)s
%(subnav)s
<main class="lah-wrap" id="sections">
%(body)s
</main>
%(foot)s
%(extra_js)s
</body>
</html>
""" % dict(title=esc(title), desc=esc(deck)[:300], css=PAGE_CSS, bg=bg_html, kick=esc(kick), heading=esc(heading),
           deck=esc(deck), buttons=buttons, find=find_html, body=body_html, foot=foot_html, extra_js=extra_js,
           subnav=subnav, topbar=topbar)


def island_block(name, recs, photos, prefix):
    """The Lifestyle & Arts section for one island: the island's photograph on the left, the five sections on the right."""
    n = len(recs)
    if n:
        deck = ("Carnival, music, food, beaches and style in %s, as the Ledger's Life & Arts desk has filed them. "
                "%d %s so far." % (name, n, "story" if n == 1 else "stories"))
    else:
        deck = "The Life & Arts desk has not filed from %s yet. Check back soon." % name
    lead = ""
    for key, _t, _b, _r in SECTIONS:
        if photos.get(key):
            lead = prefix + photos[key][0]["rel"]
            break
    stay_img = ('<img src="%s" alt="%s">' % (esc(lead), esc(name))) if lead else ""
    rows = []
    for key, title, blurb, _rx in SECTIONS:
        ns = len([a for a in recs if section_of(a) == key])
        pics = photos.get(key, [])
        thumb = (prefix + pics[0]["rel"]) if pics else ""
        eyebrow = ("%d %s filed" % (ns, "story" if ns == 1 else "stories")) if ns else "Desk opening"
        rows.append(item_html(thumb, eyebrow, title, blurb,
                              attrs='data-lah-sec="%s" role="button" tabindex="0"' % key, anchor=key))
    return ('<section class="lah-island" id="lifestyle-and-arts"><style>%s</style><div class="lah-wrap">'
            '<div class="lah-kicker">The Caribbean Ledger &middot; Lifestyle &amp; Arts</div>'
            '<h2 class="lah-intro">Lifestyle &amp; Arts: %s</h2><p class="lah-deck">%s</p>'
            '<div class="lah-stay"><div class="lah-stayimg">%s<div class="lah-cap">%s &middot; Lifestyle &amp; Arts</div></div>'
            '<div class="lah-staylist"><div class="lah-sthead"><span class="a">Lifestyle &amp; Arts</span>'
            '<span class="b">%s &middot; %d %s</span></div>%s</div></div>'
            '</div></section>') % (SECTION_CSS, esc(name), esc(deck), stay_img, esc(name), esc(name), n,
                                   "story" if n == 1 else "stories", "".join(rows))


def island_data(name, recs, photos, prefix):
    data = {}
    for key, title, _blurb, _rx in SECTIONS:
        ns = len([a for a in recs if section_of(a) == key])
        pics = photos.get(key, [])
        note = "" if pics else " No photograph is on file for this section yet."
        data[key] = {
            "eyebrow": "Life & Arts · " + name,
            "title": title,
            "summary": SUMMARY[key] + " " + count_line(ns, "from " + name) + note,
            "photos": [{"src": prefix + p["rel"], "alt": "%s, %s" % (name, title), "w": p["w"]} for p in pics],
        }
    return data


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


def _story_image_urls(out, la_records, story_slugs):
    """Each Life & Arts story's picture as published in dist/images/ (the same file build.py writes), or its own path."""
    urls = {}
    for a in la_records:
        aid, raw = a.get("id"), (a.get("img") or "")
        if not aid or not raw:
            continue
        if raw.startswith("data:"):
            m = re.match(r"data:image/(\w[\w+]*);base64,", raw)
            if not m:
                continue
            ext = {"jpeg": "jpg", "jpg": "jpg", "png": "png", "webp": "webp", "gif": "gif", "svg+xml": "svg"}.get(m.group(1), "jpg")
            slug = story_slugs.get(aid)
            if slug and os.path.exists(os.path.join(out, "images", "%s.%s" % (slug, ext))):
                urls[aid] = "/images/%s.%s" % (slug, ext)
        else:
            urls[aid] = raw if raw.startswith("/") else "/" + raw
    return urls



def _sub_page_without_hero(doc, page):
    """Sub-pillar pages open like FT: top bar, sub-pillar bar, then the section title. No hero photograph."""
    doc, n = re.subn(r'<section class="lah" id="top">.*?</section>\n', '', doc, count=1, flags=re.S)
    assert n == 1, "hero not found"
    title = ('<div class="lah-ptitle"><div class="lah-ptitle-row"><div><p class="lah-ptitle-k">Life &amp; Arts</p>'
             '<h1>%s</h1><p class="lah-ptitle-d">%s</p></div><a class="lah-subscribe" href="/#subscribe">Subscribe</a>'
             '</div></div>') % (esc(page["title"]), esc(page["deck"]))
    return doc.replace('<main class="lah-wrap" id="sections">', title + '\n<main class="lah-wrap" id="sections">', 1)

def build(root, out, arts, story_slugs):
    la_dir = os.path.join(out, "la")
    os.makedirs(la_dir, exist_ok=True)
    # The old per-island landing pages (pages/lifestyle-arts-*.html) are retired; they are not published.
    for f in os.listdir(la_dir):
        if f.startswith("lifestyle-arts-") and f.endswith(".html"):
            os.remove(os.path.join(la_dir, f))
    img_dir = os.path.join(root, "pages", "img")
    islands = island_pages_in(out)
    la_records = [a for a in arts if a.get("headline") and a.get("sec") in ("Lifestyle", "Life & Arts")]
    la_records.sort(key=lambda a: str(a.get("filed") or ""), reverse=True)

    # Landing: the hero and the left-hand photograph share one Life & Arts photograph that changes every hour.
    # Every photograph, at any size, fills the popups. Only those at least MIN_PX wide reach the hero rotation.
    photos = all_photos(root, la_records, islands)
    groups = group(photos)
    # Hero rotation: the Caribbean's own carnival, festival, music and fashion photographs. Tourism views (beaches,
    # falls, forts) are not in the rotation. The Ledger's fashion lookbook photographs are added to it.
    hero_photos = [p for p in photos if p["w"] >= MIN_PX and p["section"] in ("carnival", "arts")]
    cap_pool = ["/" + p["rel"] for p in interleave(group(hero_photos))]
    look_pool = ["/img/fashion-look-%s.jpg" % n for n in ("08", "11", "12", "13", "10")]
    pool = []
    for i in range(max(len(cap_pool), len(look_pool))):
        if i < len(look_pool):
            pool.append(look_pool[i])
        if i < len(cap_pool):
            pool.append(cap_pool[i])
    pool = pool or photo_pool(root)
    first_bg = pool[0] if pool else ""
    bg_landing = '<div class="lah-bg" id="lahBg" style="background-image:url(\'%s\')"></div>' % esc(first_bg)
    find_map = {name: "/island/%s" % f for name, f, _slug in islands}
    find_html = ('<label class="find">Find an island <input id="lahFind" list="lahIslands" '
                 'placeholder="Type an island, e.g. Nevis" autocomplete="off"></label>'
                 '<datalist id="lahIslands">%s</datalist>') % "".join(
        '<option value="%s"></option>' % esc(n) for n in sorted(find_map))
    foot = site_footer(root)
    landing_extra = (JS_ROTATE % ("[" + ",".join(jsq(p) for p in pool) + "]") +
                     JS_FIND % ("{" + ",".join("%s:%s" % (jsq(k), jsq(v)) for k, v in find_map.items()) + "}"))
    seal_raw = open(os.path.join(root, "assets", "tcl-seal-compact.svg"), encoding="utf-8").read()
    landing = page_shell(
        "Life & Arts", "The Caribbean Ledger · Culture", "Life & Arts",
        "Art, music, food, travel, style and the culture of the lime, island by island. %d stories filed so far." % len(la_records),
        bg_landing,
        '<a class="lah-btn" href="#sections">Explore Life &amp; Arts &darr;</a>'
        '<a class="lah-btn" href="#laArtWall">Art &darr;</a>'
        '<a class="lah-btn" href="/#subscribe">Subscribe</a>',
        find_html,
        life_landing.body(la_records, story_slugs, _story_image_urls(out, la_records, story_slugs)),
        landing_extra + life_landing.LOCK_JS,
        foot,
        subnav=life_landing.modal_html(),
        topbar=life_landing.topbar_html(seal_raw, life_landing.nav_links_html("life")),
    )
    # Same identity as the home page: the TCL seal in the header and the site's icon in the tab.
    seal_svg = open(os.path.join(root, "assets", "tcl-seal-compact.svg"), encoding="utf-8").read().replace(
        'class="seal"', 'class="tcl-seal" style="width:34px;height:34px;vertical-align:middle;margin-right:10px;display:inline-block" focusable="false"', 1)
    landing = landing.replace('<span class="lah-seal">TCL</span>', seal_svg, 1)
    landing = landing.replace('<meta name="viewport" content="width=device-width,initial-scale=1">',
                              '<meta name="viewport" content="width=device-width,initial-scale=1">' + life_landing.FAVICON, 1)
    landing = landing.replace("</head>", "<style>" + life_landing.CSS + "</style></head>", 1)
    open(os.path.join(la_dir, "index.html"), "w", encoding="utf-8").write(landing)

    # Sub-pillars (Arts, Books, Food & Drink, Style, Travel): one page each under dist/la/<slug>/.
    imgs = _story_image_urls(out, la_records, story_slugs)
    seal_style = 'width:34px;height:34px;vertical-align:middle;margin-right:10px;display:inline-block'
    seal_svg = open(os.path.join(root, "assets", "tcl-seal-compact.svg"), encoding="utf-8").read().replace(
        'class="seal"', 'class="tcl-seal" style="%s" focusable="false"' % seal_style, 1)
    for i, page in enumerate(life_landing.SUB_PAGES):
        bg_url = pool[(i * 3) % len(pool)] if pool else ""
        bg_html = '<div class="lah-bg" style="background-image:url(\'%s\')"></div>' % esc(bg_url)
        page_html = page_shell(
            "%s" % page["title"], "Life & Arts", page["title"], page["deck"], bg_html,
            '<a class="lah-btn" href="/la/index.html">&larr; Life &amp; Arts</a>',
            "",
            life_landing.subpage_body(page, la_records, story_slugs, imgs),
            life_landing.LOCK_JS,
            foot,
            subnav=life_landing.modal_html(),
            topbar=life_landing.topbar_html(seal_raw, life_landing.nav_links_html(page["slug"])),
        )
        page_html = page_html.replace('<span class="lah-seal">TCL</span>', seal_svg, 1)
        page_html = page_html.replace('<meta name="viewport" content="width=device-width,initial-scale=1">',
                                      '<meta name="viewport" content="width=device-width,initial-scale=1">' + life_landing.FAVICON, 1)
        page_html = page_html.replace("</head>", "<style>" + life_landing.CSS + "</style></head>", 1)
        page_html = _sub_page_without_hero(page_html, page)
        sub_dir = os.path.join(la_dir, page["slug"])
        os.makedirs(sub_dir, exist_ok=True)
        open(os.path.join(sub_dir, "index.html"), "w", encoding="utf-8").write(page_html)

    # Island pages do not carry a Life & Arts section. Any left from earlier builds is removed here.
    cleaned = 0
    for name, f, slug in islands:
        path = os.path.join(out, "island", f)
        if not os.path.exists(path):
            continue
        s = open(path, encoding="utf-8").read()
        s2 = re.sub(r"<!--lah-modal-start-->.*?<!--lah-modal-end-->", "", s, flags=re.S)
        s2 = re.sub(r'<section class="lah-island" id="lifestyle-and-arts">.*?(?=<footer class="lfoot"|</body>)', "", s2, flags=re.S)
        if s2 != s:
            open(path, "w", encoding="utf-8").write(s2)
            cleaned += 1
    injected = 0
    print("lifestyle and arts: %d photographs (%d in the hero rotation); Life & Arts section removed from %d island pages; %d stories filed"
          % (len(photos), len(pool), cleaned, len(la_records)))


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
