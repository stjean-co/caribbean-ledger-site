# The Caribbean Ledger | topic pages for search.
# Runs at the end of build.py (see the line that execs this file). Uses the same globals as build.py:
# arts, OUT, BASE, esc, slugify, iso. Writes dist/topics/<slug>.html, dist/topics/index.html, and adds the
# topic pages to dist/sitemap.xml. A topic page is written only when at least MIN_STORIES stories match it,
# so no thin pages go live.
import re as _re, os as _os

_TOPIC_MIN = 2
_TOPIC_DIR = _os.path.join(OUT, "topics")

_COUNTRY = {
    "st-kitts-and-nevis": ("St Kitts and Nevis", r"st\.? kitts|saint kitts|\bnevis\b"),
    "st-lucia": ("St Lucia", r"st\.? lucia|saint lucia"),
    "antigua-and-barbuda": ("Antigua and Barbuda", r"\bantigua\b|\bbarbuda\b"),
    "dominica": ("Dominica", r"\bdominica\b"),
    "st-vincent-and-the-grenadines": ("St Vincent and the Grenadines", r"st\.? vincent|saint vincent|grenadines"),
    "anguilla": ("Anguilla", r"\banguilla\b"),
    "grenada": ("Grenada", r"\bgrenada\b"),
    "jamaica": ("Jamaica", r"\bjamaica\b"),
    "trinidad-and-tobago": ("Trinidad and Tobago", r"trinidad|tobago"),
    "guyana": ("Guyana", r"\bguyana\b"),
    "barbados": ("Barbados", r"\bbarbados\b"),
    "bahamas": ("The Bahamas", r"\bbahamas\b"),
    "dutch-caribbean": ("the Dutch Caribbean", r"\baruba\b|bonaire|cura[cç]ao|sint maarten|st\.? maarten|saint martin"),
}

def _text(a):
    return " ".join([a.get("headline") or "", a.get("stand") or "", a.get("sec") or "",
                     a.get("sub") or "", a.get("eyebrow") or ""]).lower()

def _has(a, pattern):
    return _re.search(pattern, _text(a)) is not None

def _sec(a, names):
    return (a.get("sec") or "").strip().lower() in names

TOPICS = [
    ("caribbean-news", "Caribbean news",
     "Breaking and in-depth Caribbean news from The Caribbean Ledger, covering business, economy, policy and public life across the islands and the diaspora.",
     lambda a: True),
    ("caribbean-stock-markets", "Caribbean stock markets",
     "Caribbean stock market and company news from The Caribbean Ledger: listings, shares, earnings and the companies moving the region's markets.",
     lambda a: _sec(a, {"markets", "market", "finance", "companies"}) or _has(a, r"\bstock|\bshares?\b|\bexchange\b|\bmarkets?\b|\blisted\b")),
    ("caribbean-policy", "Caribbean policy",
     "Caribbean policy coverage from The Caribbean Ledger: government decisions, regulation, trade and the rules shaping business across the islands.",
     lambda a: _sec(a, {"policy"}) or _has(a, r"\bpolic(y|ies)\b|\bregulat|\blegislat|\bbill\b")),
    ("caribbean-politics", "Caribbean politics",
     "Caribbean politics from The Caribbean Ledger: elections, parties, ministers and the public debate shaping governments across the islands.",
     lambda a: _sec(a, {"politics"}) or _has(a, r"\bpolitic|\belection|\bopposition\b|\bparliament\b|\bminister")),
    ("caribbean-economy", "Caribbean economy and economies",
     "Caribbean economy news from The Caribbean Ledger: growth, debt, inflation, money, and how the region's economies are performing.",
     lambda a: _sec(a, {"economy", "finance"}) or _has(a, r"\beconom(y|ies|ic)\b|\bgrowth\b|\binflation\b|\bdebt\b|\bmoney\b")),
    ("caribbean-banking", "Caribbean banking",
     "Caribbean banking coverage from The Caribbean Ledger: banks, correspondent banking, lending and financial services across the islands.",
     lambda a: _has(a, r"\bbank(s|ing)?\b|\bcorrespondent\b|\blending\b")),
    ("caribbean-travel", "Caribbean travel",
     "Caribbean travel news from The Caribbean Ledger: tourism, airports, cruise lines and visitor trends across the islands.",
     lambda a: _has(a, r"\btravel|\btourism|\btourist|\bvisitors?\b|\bairport|\bcruise|\bflights?\b|\bairlines?\b")),
    ("best-hotels-and-resorts", "Best hotels and resorts in the Caribbean",
     "Caribbean hotel and resort coverage from The Caribbean Ledger: new properties, resort developments and the hotels shaping Caribbean travel.",
     lambda a: _has(a, r"\bhotels?\b|\bresorts?\b")),
    ("best-beaches", "Best beaches in the Caribbean",
     "Caribbean beaches from The Caribbean Ledger: the Top 10 Caribbean beaches picks, with a photo and a one-line reason for each.",
     lambda a: _has(a, r"\bbeach(es)?\b")),
    ("caribbean-sports", "Caribbean sports",
     "Caribbean sports coverage from The Caribbean Ledger, including the teams, athletes and events across the islands.",
     lambda a: _sec(a, {"sport", "sports"}) or _has(a, r"\bsports?\b|\bcricket\b|\bathlet|\bfootball\b|\bsoccer\b")),
    ("caribbean-lifestyle-and-arts", "Caribbean lifestyle and arts",
     "Caribbean lifestyle and arts from The Caribbean Ledger: food, culture, music, art and the people shaping island life.",
     lambda a: _sec(a, {"lifestyle", "lifestyle & arts", "arts"}) or _has(a, r"\blifestyle\b|\barts?\b|\bculture\b|\bmusic\b|\brestaurants?\b|\bdining\b")),
    ("caribbean-carnival", "Caribbean carnival",
     "Caribbean carnival coverage from The Caribbean Ledger: the season, the bands, the costumes and the economics of carnival across the islands.",
     lambda a: _has(a, r"\bcarnival")),
    ("caribbean-festivals", "Caribbean festivals",
     "Caribbean festival coverage from The Caribbean Ledger, including cultural, music and community festivals across the islands.",
     lambda a: _has(a, r"\bfestivals?\b")),
    ("caribbean-music-festivals", "Caribbean music festivals",
     "Caribbean music festivals from The Caribbean Ledger: the artists, the venues and the business of island music events.",
     lambda a: _has(a, r"\bmusic\b") and _has(a, r"\bfestival|\bconcert|\bstage\b")),
    ("caribbean-islands", "All Caribbean islands",
     "Every Caribbean island in The Caribbean Ledger: news and business coverage from across the region, island by island.",
     lambda a: _sec(a, {"islands"}) or _has(a, r"\bisland")),
    ("caribbean-weather", "Caribbean weather",
     "Caribbean weather and climate coverage from The Caribbean Ledger: hurricanes, storms, drought and what they mean for the islands.",
     lambda a: _sec(a, {"climate"}) or _has(a, r"\bweather|\bhurricane|\bstorm|\bclimate\b|\bdrought\b|\bflood")),
    ("caribbean-governments", "Caribbean governments",
     "Caribbean governments in The Caribbean Ledger: prime ministers, ministers and the decisions that shape each island's public life.",
     lambda a: _has(a, r"\bgovernments?\b|\bprime minister|\bministers?\b|\bcabinet\b")),
    ("caribbean-diaspora", "Caribbean diaspora",
     "Caribbean diaspora coverage from The Caribbean Ledger: the communities abroad, remittances and the link between the islands and their people overseas.",
     lambda a: _has(a, r"\bdiaspora\b|\bremittance|\babroad\b")),
    ("citizenship-by-investment", "Citizenship by investment (CBI)",
     "Citizenship by investment (CBI) coverage from The Caribbean Ledger: programs, revenue, reforms and the policy debate across the region.",
     lambda a: _has(a, r"\bcbi\b|citizenship by investment|citizenship-by-investment|passport program|economic citizenship")),
] + [
    (slug, name, f"{name} news and business coverage from The Caribbean Ledger: economy, policy, companies and public life.",
     (lambda pat: (lambda a: _has(a, pat)))(pat))
    for slug, (name, pat) in _COUNTRY.items()
]

_CSS = ("body{margin:0;background:#FBF6E9;color:#1F1B14;font-family:Georgia,'Times New Roman',serif;line-height:1.5}"
        ".wrap{max-width:860px;margin:0 auto;padding:28px 18px 60px}"
        "a{color:#1F1B14}.top{font-family:Arial,sans-serif;font-size:13px;letter-spacing:.08em;text-transform:uppercase;"
        "border-bottom:2px solid #B89849;padding-bottom:10px;margin-bottom:22px}.top a{text-decoration:none;font-weight:700}"
        "h1{font-size:34px;line-height:1.15;margin:0 0 10px}.intro{font-size:18px;color:#4A4436;margin:0 0 26px}"
        "ul{list-style:none;padding:0;margin:0}li{border-top:1px solid #DDD5C4;padding:14px 0}"
        "li a{font-size:20px;font-weight:700;text-decoration:none}li .meta{font-family:Arial,sans-serif;font-size:12px;"
        "color:#7A6E56;letter-spacing:.04em;text-transform:uppercase;margin-top:4px}"
        "li .dek{font-size:16px;color:#4A4436;margin-top:4px}")

def _topic_page_html(slug, title, desc, items, others):
    url = f"{BASE}/topics/{slug}.html"
    rows = []
    for a in items:
        s = a["_slug"]
        when = a.get("filed") or ""
        dek = a.get("stand") or ""
        rows.append(f'<li><a href="/stories/{esc(s)}.html">{esc(a.get("headline") or "")}</a>'
                    f'<div class="meta">{esc(a.get("sec") or "")}{(" · " + esc(when)) if when else ""}</div>'
                    f'<div class="dek">{esc(dek)}</div></li>')
    other_links = " · ".join(f'<a href="/topics/{esc(o)}.html">{esc(n)}</a>' for o, n in others[:12])
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": title,
          "description": desc, "url": url,
          "publisher": {"@type": "NewsMediaOrganization", "name": "The Caribbean Ledger", "url": BASE + "/"}}
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{esc(title)} | The Caribbean Ledger</title>'
            f'<meta name="description" content="{esc(desc)}"><link rel="canonical" href="{url}">'
            f'<meta property="og:type" content="website"><meta property="og:site_name" content="The Caribbean Ledger">'
            f'<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">'
            f'<meta property="og:url" content="{url}">'
            f'<script type="application/ld+json">{_json_dump(ld)}</script>'
            f'<style>{_CSS}</style></head><body><div class="wrap">'
            f'<div class="top"><a href="/">The Caribbean Ledger</a></div>'
            f'<h1>{esc(title)}</h1><p class="intro">{esc(desc)}</p>'
            f'<ul>{"".join(rows)}</ul>'
            f'<p style="margin-top:30px;font-family:Arial,sans-serif;font-size:14px">Browse more: {other_links}</p>'
            f'</div></body></html>')

def _json_dump(o):
    import json as _j
    return _j.dumps(o, ensure_ascii=False)

# Replicate the story slugs that build.py assigned (same order, same rules).
_seen = set(); _story_rows = []
for _a in arts:
    _hd = _a.get("headline")
    if not _hd: continue
    _b = slugify(_a.get("id") or _hd); _s = _b; _n = 2
    while _s in _seen: _s = f"{_b}-{_n}"; _n += 1
    _seen.add(_s)
    _story_rows.append(dict(_a, _slug=_s))

_os.makedirs(_TOPIC_DIR, exist_ok=True)
_built = []
for _slug, _title, _desc, _match in TOPICS:
    _items = [a for a in _story_rows if _match(a)]
    _items.sort(key=lambda a: a.get("filed") or "", reverse=True)
    if len(_items) < _TOPIC_MIN:
        continue
    _built.append((_slug, _title, _desc, _items))

_hub = [(s, t) for s, t, _, _ in _built]
for _slug, _title, _desc, _items in _built:
    _others = [(s, t) for s, t in _hub if s != _slug]
    open(_os.path.join(_TOPIC_DIR, f"{_slug}.html"), "w", encoding="utf-8").write(
        _topic_page_html(_slug, _title, _desc, _items, _others))

_hub_rows = "".join(f'<li><a href="/topics/{esc(s)}.html">{esc(t)}</a></li>' for s, t in _hub)
open(_os.path.join(_TOPIC_DIR, "index.html"), "w", encoding="utf-8").write(
    '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
    '<title>Topics | The Caribbean Ledger</title><meta name="description" content="Caribbean news by topic: markets, policy, politics, travel, sport, islands and more, from The Caribbean Ledger.">'
    f'<link rel="canonical" href="{BASE}/topics/"><style>{_CSS}</style></head><body><div class="wrap">'
    '<div class="top"><a href="/">The Caribbean Ledger</a></div><h1>Caribbean news by topic</h1>'
    f'<ul>{_hub_rows}</ul></div></body></html>')

# Add the topic pages to the sitemap that build.py already wrote.
_sm_path = _os.path.join(OUT, "sitemap.xml")
if _os.path.exists(_sm_path):
    _sm = open(_sm_path, encoding="utf-8").read()
    _add = [f"  <url><loc>{BASE}/topics/</loc><priority>0.7</priority></url>"]
    _add += [f"  <url><loc>{BASE}/topics/{s}.html</loc><priority>0.7</priority></url>" for s, _, _, _ in _built]
    _sm = _sm.replace("</urlset>", "\n".join(_add) + "\n</urlset>", 1)
    open(_sm_path, "w", encoding="utf-8").write(_sm)

print("topic pages:", len(_built), "| topics with too few stories (skipped):", len(TOPICS) - len(_built))
