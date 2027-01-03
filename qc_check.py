"""Pre-build QC for The Caribbean Ledger. Stdlib only. Run from the repo root: python3 qc_check.py
Exits 1 on any failure; build.py calls this first, so a failure keeps the live site unchanged."""
import json, os, re, sys
from datetime import datetime, timezone
ROOT = os.path.dirname(os.path.abspath(__file__))
fails, warns = [], []
def fail(msg): fails.append(msg)

# 1. Load stories and homepage data
arts = json.load(open(os.path.join(ROOT, "content", "articles.json"), encoding="utf-8"))
for _ef in ("articles-jan02-edition.json", "articles-jan01-edition.json", "articles-dec31-edition.json", "articles-dec30-capital.json", "articles-dec30-edition.json", "articles-dec29-edition.json", "articles-dec28-followup.json", "articles-dec28-breaking.json", "articles-dec28-edition.json", "articles-dec27-edition.json", "articles-dec26-edition.json", "articles-dec25-edition.json", "articles-dec24-edition.json", "articles-dec18-edition.json", "articles-dec19-edition.json", "articles-dec20-edition.json", "articles-dec21-edition.json", "articles-dec23-edition.json", "articles-features-dec22.json", "articles-dec22-edition.json"):
    _epath = os.path.join(ROOT, "content", _ef)
    if os.path.exists(_epath):
        _x = json.load(open(_epath, encoding="utf-8")); _xid = {a.get("id") for a in _x}
        arts = [a for a in arts if a.get("id") not in _xid] + _x
        if any(x.get("bigRead") for x in _x):
            for a in arts:
                if a.get("id") not in _xid:
                    a["bigRead"] = False
html = open(os.path.join(ROOT, "app", "index.html"), encoding="utf-8").read()
ids = [a.get("id") for a in arts]
for i in {x for x in ids if ids.count(x) > 1}: fail(f"duplicate story id in articles.json: {i}")
art_ids = re.findall(r'"id": "([^"]+)"', html[html.index("const ART = ["):html.index("const ART = [")+7000000])
for i in {x for x in art_ids if art_ids.count(x) > 1}: fail(f"duplicate id in homepage data: {i}")

def parse_date(s):
    try: return datetime.strptime(s.strip().split(",  ")[0].split(", 12:")[0].strip(), "%B %d, %Y")
    except Exception: return None
dates = {a["id"]: parse_date(a.get("filed", "")) for a in arts}
for a in arts:
    if dates[a["id"]] is None: warns.append(f"filed date not 'Month D, YYYY' in {a['id']}: {a.get('filed')!r}")
# newest edition = latest date that is not in the future (future-dated items are ignored, never published early)
now = datetime.now(timezone.utc).replace(tzinfo=None)
past = [d for d in dates.values() if d and d <= now.replace(hour=23, minute=59)]
newest = max(past)
today_ids = [a["id"] for a in arts if dates[a["id"]] == newest]
legacy_ids = set(a["id"] for a in arts) - set(today_ids)

# 2. Banned text anywhere in story text (images and src excluded)
BANNED = [("em dash", "—"), ("banned word 'flag'", r"\bflag\b"), ("credit wording", r"no credit|credit needed|no credit line"),
          ("competitor name 'Nevis Pages'", "Nevis Pages"), ("competitor name 'Yahoo' (Yahoo Finance allowed)", r"Yahoo(?! Finance)")]
def strings(o, key=""):
    if isinstance(o, str):
        if key not in ("img", "src", "audio"): yield key, o
    elif isinstance(o, list):
        for v in o: yield from strings(v, key)
    elif isinstance(o, dict):
        for k, v in o.items(): yield from strings(v, k)
for a in arts:
    for k, txt in strings(a):
        for label, pat in BANNED:
            if a["id"] in ("20261030-holness-buju-brand-jamaica", "20261031-buju-holness-brand-jamaica") and "flag" in pat: continue  # approved direct quote from Holness
            if re.search(pat, txt, re.I if "flag" in pat else 0):
                (warns if a["id"] in legacy_ids else fails).append(f"{label} in {a['id']} ({k})")
    for b in a.get("blocks", []):
        if b.get("t") == "img":
            cap = (b.get("cap") or "") + " " + (b.get("alt") or "")
            if re.search(r"approved for use|no credit|credit needed", cap, re.I): (warns if a["id"] in legacy_ids else fails).append(f"photo caption wording in {a['id']}")

# 3. Images: every body photo file must exist in news-img/, covers must be embedded
for a in arts:
    new = a["id"] not in legacy_ids
    if not str(a.get("img", "")).startswith("data:image/") and a.get("img"):
        (fails if new else warns).append(f"cover not embedded as data URI: {a['id']}")
    for b in a.get("blocks", []):
        if b.get("t") == "img" and not str(b.get("src", "")).startswith("data:"):
            p = os.path.join(ROOT, b.get("src", ""))
            if not os.path.isfile(p): (fails if new else warns).append(f"missing photo {b.get('src')} in {a['id']}")

# 4. Big Read: one story, desk kind, from the newest edition date, and listed in homepage data
# Read the Big Read from the ART list the build publishes (sync_art output), not from the stale authoring copy on disk.
import sys as _sys
_sys.path.insert(0, ROOT)
from sync_art import sync_art as _sync_art
_arch = json.load(open(os.path.join(ROOT, "content", "archive.json"), encoding="utf-8"))
_syn = _sync_art(html, arts, _arch)
_i = _syn.index("const ART = ") + len("const ART = ")
_j = _syn.index(";\n", _i)
br = [r["id"] for r in json.loads(_syn[_i:_j]) if r.get("bigRead") is True]
if len(br) != 1: fail(f"expected exactly one Big Read in homepage data, found {len(br)}")
for i in br:
    s = next((a for a in arts if a["id"] == i), None)
    if not s: fail(f"Big Read {i} not in articles.json")
    else:
        if s.get("kind") != "desk": fail(f"Big Read {i} must be kind 'desk' (is {s.get('kind')})")
        if dates.get(i) != newest: fail(f"Big Read {i} is from {s.get('filed')}, not the newest edition date: repeated Big Read")
        if not str(s.get("img", "")).startswith("data:image/"): fail(f"Big Read {i} has no embedded cover, so the homepage center would have no picture")
# The homepage center must render the flagged Big Read record first. A fallback story here is how the wrong Big Read appeared.
bl = next((ln for ln in html.splitlines() if ln.lstrip().startswith("var bigRead =")), "")
if not bl: fail("homepage Big Read assignment not found in app/index.html")
elif "_brRec" not in bl or html.find("var _brRec") < 0: fail("homepage Big Read no longer prefers the bigRead record; the center would show a fallback story")
# The Big Read must not also lead the left column or fill the rails: the lead and the pool both exclude it.
if "allArticles().filter(function(a){return a&&a.headline&&!a.bigRead;})" not in html:
    fail("homepage lead picker can select the Big Read; the left column would repeat the center story")
pool_line = next((ln for ln in html.splitlines() if ln.lstrip().startswith("var pool = GS")), "")
if "!a.bigRead" not in pool_line: fail("homepage story pool includes the Big Read; it would repeat in the left column and rails")
# The lead cannot silently replace the Big Read: the center cover and Big Read block must both point at the flagged id.
if len(br) == 1 and "_bigCov = GS ? lead : (bigRead || lead)" not in html: fail("homepage center cover no longer uses the Big Read (expected GS ? lead : (bigRead || lead)), so the center would show the lead or a fallback")

# 5. Newest edition: each story has a headline, byline, cover, body, and cadence rules
for i in today_ids:
    a = next(x for x in arts if x["id"] == i)
    for k in ("headline", "byline", "img", "blocks", "eyebrow", "sec"):
        if not a.get(k): fail(f"missing {k} in {i}")
    if not re.fullmatch(r"\d+", str(a.get("words", ""))): fail(f"words not numeric in {i}")
    last_img, p_since, prev_float = None, 99, None
    for b in a.get("blocks", []):
        if b.get("t") == "p": p_since += 1
        if b.get("t") == "img":
            if last_img is not None and p_since < 2: fail(f"photos too close in {i}: need two paragraphs between")
            if prev_float and b.get("float") == prev_float: fail(f"photos not alternating left/right in {i}")
            last_img, p_since, prev_float = True, 0, b.get("float")
# lead: a newest-edition front story must exist
if not any(next(x for x in arts if x["id"] == i).get("front") for i in today_ids): fail("no front-page story in the newest edition")

# 6. House cadence (FT, Reuters, Bloomberg practice). Newest edition must meet it; older stories only warn.
def sentence_count(t):
    t=re.sub(r"\b(U\.S|U\.K|Dr|Mr|Mrs|Ms|St|No|Inc|Jr|vs|Co|Corp|approx)\.", lambda m: m.group(0).replace(".", "#"), t)
    return len([x for x in re.split(r"(?<=[.!?])\s+(?=[\"\u201c(A-Z0-9])", t) if x.strip()])
TITLE_CASE_OK = {"20261202-opinion-warren-buffett-remembered"}  # headline kept as approved by Fletcher St. Jean, 2026-12-02
DATELINE_OK = {"20261202-sport-stephan-pascal-feature"}  # dateline given by Fletcher St. Jean as Tuesday, December 1, 2026; no place supplied, 2026-12-02
def cadence(a, bucket):
    i = a["id"]
    if not str(a.get("stand", "")).strip(): bucket(f"standfirst missing in {i}")
    blocks = a.get("blocks", [])
    paras = [b.get("x", "") for b in blocks if b.get("t") == "p"]
    if paras and i not in DATELINE_OK and not re.match(r"^[A-Z][A-Z.' -]{2,}\. \S", paras[0]):
        bucket(f"dateline missing in {i}: open the first paragraph with a capitalized place, e.g. KINGSTON.")
    for n, t in enumerate(paras, 1):
        if sentence_count(t) > 4: bucket(f"paragraph {n} of {i} has {sentence_count(t)} sentences (house maximum is 4)")
    hs = [h for h in headline_words(a.get("headline", ""))]
    if hs and i not in TITLE_CASE_OK and sum(1 for w in hs if w[0].isupper()) / len(hs) > 0.5:
        bucket(f"headline in {i} reads as title case; use sentence case (capitalize the first word and proper nouns only)")
    if int(str(a.get("words") or 0).replace(",", "") or 0) >= 900 and sum(1 for b in blocks if b.get("t") == "h") < 2:
        bucket(f"long feature {i} needs at least two subheads")
def headline_words(h):
    w = re.findall(r"[A-Za-z][A-Za-z'\u2019-]*", h)[1:]
    return [x for x in w if len(x) > 1 or x in ("I",)]
CADENCE_START = datetime(2026, 10, 23)  # the house cadence applies to every story filed on or after this date
for a in arts:
    d = dates.get(a["id"])
    if d and CADENCE_START <= d <= now.replace(hour=23, minute=59): cadence(a, fail)  # published-now stories must meet it; future-dated drafts only warn
    else: cadence(a, warns.append)
print(f"QC: {len(arts)} stories, newest edition {newest:%B %d, %Y}, {len(today_ids)} stories in it, Big Read = {br}")
for w in warns[:15]: print("WARN", w)
if len(warns) > 15: print(f"WARN ... {len(warns)-15} more legacy warnings (older stories, not blocking)")
for f in fails: print("FAIL", f)
if fails:
    print(f"QC FAILED: {len(fails)} problem(s). Build stopped; the live site will not change.")
    sys.exit(1)
print("QC PASSED: wording, photos, Big Read, cadence and lead checks.")
