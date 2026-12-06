"""The Ledger Daily Digest.

One brief per island (150 words each), taken from the opening of the newest business
story for that island. Written by build.py on every build:

  dist/digest/index.html              the latest edition
  dist/digest/YYYY-MM-DD/index.html   the dated edition for that day
  dist/digest/img/*                   16:9 cover thumbnails, copied from each story

Rules applied: no outlet or media names in any brief; text justified; a story link only
where that story's page exists in the build; no em dashes and no "flag" in any brief.
"""
import base64
import datetime
import html
import json
import os
import re

WINDOW_DAYS = 14
LIMIT = 150

BUSINESS_SECS = {'Economy', 'Business', 'Finance', 'Companies', 'Markets', 'Market', 'Policy',
                 'Islands', 'Work and Careers', 'Climate'}

ISLANDS = {
    'Antigua and Barbuda': ['antigua', 'barbuda'], 'Anguilla': ['anguilla'], 'Aruba': ['aruba'],
    'Bahamas': ['bahamas'], 'Barbados': ['barbados', 'bridgetown'], 'Belize': ['belize'],
    'Bermuda': ['bermuda'], 'Bonaire': ['bonaire'], 'British Virgin Islands': ['british virgin', 'bvi'],
    'Cayman Islands': ['cayman'], 'Cuba': ['cuba', 'havana'], 'Curaçao': ['curaçao', 'curacao'],
    'Dominica': ['dominica'], 'Dominican Republic': ['dominican republic'], 'Grenada': ['grenada'],
    'Guadeloupe': ['guadeloupe'], 'Guyana': ['guyana', 'essequibo', 'georgetown'], 'Haiti': ['haiti'],
    'Jamaica': ['jamaica', 'kingston'], 'Martinique': ['martinique'], 'Montserrat': ['montserrat'],
    'Nevis': ['nevis'], 'Puerto Rico': ['puerto rico'], 'Saint Lucia': ['saint lucia', 'st lucia', 'st. lucia'],
    'St Kitts': ['st kitts', 'st. kitts', 'saint kitts'],
    'St Vincent and the Grenadines': ['st vincent', 'saint vincent', 'grenadines'],
    'Sint Maarten': ['sint maarten', 'st. maarten', 'st maarten'], 'Suriname': ['suriname'],
    'Trinidad and Tobago': ['trinidad', 'tobago'], 'Turks and Caicos': ['turks and caicos'],
    'US Virgin Islands': ['st. croix', 'st croix', 'virgin islands'],
}
TAG_MAP = {'antigua-and-barbuda': 'Antigua and Barbuda', 'jamaica': 'Jamaica'}

# Sentences naming a media outlet, or the trade words that signal one, are dropped from briefs.
OUTLET_RE = re.compile('|'.join([
    r'chronicle', r'gleaner', r'observer', r'\bnation\b', r'newsday', r'\bguardian\b', r'\bexpress\b',
    r'\btribune\b', r'\bloop\b', r'\bradio\b', r'television', r'\btv\b', r'\bshow\b', r'newspaper',
    r'newsletter', r'imi daily', r'\bIMI\b', r'caribbean business review', r'caribbean financial dispatch',
    r'caribbean national weekly', r'sknvibes', r'stabroek', r'kaieteur', r'barbados today',
    r'dominica news', r'caribbean 360', r'caribbean news', r'cmc\b', r'caribbean media', r'radio ca',
    r'\bnews\b(?!room)', r'\bjournal\b', r'\bpress\b', r'\bmedia\b', r'\bbroadcast']), re.I)


def _pdate(s):
    try:
        return datetime.datetime.strptime(str(s).strip(), '%B %d, %Y').date()
    except Exception:
        return None


def _plain(s):
    s = html.unescape(re.sub(r'<[^>]+>', '', s or ''))
    return re.sub(r'\s+', ' ', s).strip()


def _slugify(s):
    s = re.sub(r"[’'\"]", "", s or "")
    s = re.sub(r"[^a-zA-Z0-9]+", "-", s).strip("-").lower()
    return s[:70] or "story"


def _island_for(item):
    tag = str(item.get('island') or '').strip()
    if tag and tag.lower() != 'none':
        return TAG_MAP.get(tag.lower(), tag.replace('-', ' ').title() if tag.islower() else tag)
    hay = (_plain(item.get('headline')) + ' ' + _plain(item.get('stand'))).lower()
    hits = [name for name, keys in ISLANDS.items() if any(k in hay for k in keys)]
    if len(hits) == 1:
        return hits[0]
    if len(hits) > 1:
        return 'Regional'
    return None


def _opening(item, limit=LIMIT):
    """Whole sentences from the story body, cut to exactly `limit` words. None if the story is too short."""
    paras = [_plain(b.get('x', '')) for b in (item.get('blocks') or []) if b.get('t') == 'p']
    text = ' '.join(p for p in paras if p)
    if not text:
        text = _plain(item.get('stand', ''))
    out, n = [], 0
    for snt in re.split(r'(?<=[.!?])\s+', text):
        if OUTLET_RE.search(snt) or '—' in snt or re.search(r'\bflag\b', snt, re.I):
            continue
        w = snt.split()
        if not w:
            continue
        if n + len(w) > limit:
            out.append(' '.join(w[:limit - n]) + '…')
            n = limit
            break
        out.append(snt)
        n += len(w)
        if n >= limit:
            break
    if n < limit:
        return None
    return ' '.join(out)


def _load(root):
    base = os.path.join(root, 'content')
    items, seen = [], set()
    for f in ['articles.json', 'articles-1.json', 'articles-2.json']:
        p = os.path.join(base, f)
        if not os.path.isfile(p):
            continue
        data = json.load(open(p, encoding='utf-8'))
        if isinstance(data, dict):
            data = data.get('articles', [])
        for it in data:
            key = it.get('id') or it.get('headline')
            if key in seen:
                continue
            seen.add(key)
            items.append(it)
    return items


def _cover(item, imgdir, name):
    m = re.match(r'data:image/(jpeg|jpg|png|webp);base64,(.*)$', item.get('img') or '', re.S)
    if not m:
        return None
    ext = 'jpg' if m.group(1) in ('jpeg', 'jpg') else m.group(1)
    fn = f'{name}.{ext}'
    open(os.path.join(imgdir, fn), 'wb').write(base64.b64decode(m.group(2)))
    return fn


def _cards(root, out, today):
    cands = {}
    seen = set()
    stories_dir = os.path.join(out, 'stories')
    for it in _load(root):
        d = _pdate(it.get('filed'))
        if not d or not (today - datetime.timedelta(days=WINDOW_DAYS) <= d <= today):
            continue
        if it.get('sec') not in BUSINESS_SECS:
            continue
        key = _plain(it.get('headline')).lower()
        if key in seen:
            continue
        seen.add(key)
        isl = _island_for(it)
        if not isl:
            continue
        txt = _opening(it)
        if not txt:
            continue
        cands.setdefault(isl, []).append((d, it, txt))
    cards = []
    for isl, lst in cands.items():
        lst.sort(key=lambda r: r[0], reverse=True)
        d, it, txt = lst[0]
        slug = _slugify(it.get('id') or _plain(it.get('headline')))
        has_story = os.path.isfile(os.path.join(stories_dir, slug + '.html'))
        cards.append({'island': isl, 'date': d, 'headline': _plain(it.get('headline')),
                      'sec': it.get('sec') or '', 'byline': _plain(it.get('byline')),
                      'brief': txt, 'story': f'/stories/{slug}.html' if has_story else '',
                      'alt': _plain(it.get('imgAlt') or it.get('headline') or ''), 'item': it,
                      'isl_slug': _slugify(isl)})
    cards.sort(key=lambda c: (c['island'] == 'Regional', c['island']))
    return cards


def _page(cards, today, canonical, foot):
    wd = today.strftime('%A, %B %-d, %Y') if os.name != 'nt' else today.strftime('%A, %B %#d, %Y')
    body = []
    for c in cards:
        img = ''
        if c.get('thumb'):
            img = (f'<img class="thumb" src="/digest/img/{c["thumb"]}" alt="{html.escape(c["alt"])}" '
                   f'width="480" height="270" loading="lazy">')
        link = (f'<a class="full" href="{c["story"]}">Read the full story</a>' if c['story'] else '')
        byline = f' &middot; {html.escape(c["byline"])}' if c['byline'] else ''
        body.append(
            f'<article class="card">{img}<div class="isl">{html.escape(c["island"])}</div>'
            f'<h2>{html.escape(c["headline"])}</h2>'
            f'<div class="meta">{html.escape(c["date"].strftime("%B %-d, %Y") if os.name != "nt" else c["date"].strftime("%B %#d, %Y"))} '
            f'&middot; {html.escape(c["sec"])}{byline}</div>'
            f'<p>{html.escape(c["brief"])}</p>{link}</article>')
    if not body:
        body = ['<p class="none">No business briefs in the last two weeks.</p>']
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>The Ledger Daily Digest | The Caribbean Ledger</title>
<meta name="description" content="The latest business brief from each Caribbean island, from The Caribbean Ledger.">
<link rel="canonical" href="https://www.caribbeanledger.com{canonical}">
<style>
:root{{--paper:#FBF6E9;--ink:#14213d;--gold:#B89849;--mut:#4A4436;--line:#e6dcc3}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--paper);color:var(--ink);font-family:Georgia,"DejaVu Serif",serif}}
.wrap{{max-width:980px;margin:0 auto;padding:28px 20px 64px}}
.mast{{display:flex;align-items:center;gap:18px;border-bottom:4px solid var(--ink);padding-bottom:12px;flex-wrap:wrap}}
.mast .wm{{font-size:40px;font-weight:900;letter-spacing:-.5px;white-space:nowrap}}
.mast .sub{{margin-left:auto;font:600 12px/1.4 "DejaVu Sans Mono",monospace;letter-spacing:2px;text-transform:uppercase;color:var(--mut);text-align:right}}
.rule{{height:1px;background:var(--gold);margin:14px 0 22px}}
h1{{font-size:34px;margin:0 0 6px}}
.dek{{font-style:italic;color:var(--mut);margin:0 0 22px;font-size:17px}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:18px}}
.card{{background:#fff;border:1px solid var(--line);padding:0 20px 18px;display:flex;flex-direction:column}}
.thumb{{display:block;width:calc(100% + 40px);margin:0 -20px 16px;height:auto;aspect-ratio:16/9;object-fit:cover;background:var(--line)}}
.isl{{font:700 11px/1 "DejaVu Sans Mono",monospace;letter-spacing:2px;text-transform:uppercase;color:var(--gold);margin-bottom:10px}}
.card h2{{font-size:19px;line-height:1.25;margin:0 0 8px}}
.meta{{font:12px/1.4 "DejaVu Sans Mono",monospace;color:var(--mut);margin-bottom:12px}}
.card p{{font-size:15px;line-height:1.55;margin:0 0 12px;flex:1;text-align:justify;hyphens:auto;-webkit-hyphens:auto}}
.full{{font:600 13px system-ui,Arial,sans-serif;color:var(--ink);text-decoration:underline;text-underline-offset:3px}}
.none{{color:var(--mut)}}
.note{{margin-top:28px;font-size:13px;color:var(--mut);border-top:1px solid var(--line);padding-top:14px;line-height:1.6}}
@media (max-width:720px){{.grid{{grid-template-columns:1fr}}.mast .wm{{font-size:26px;white-space:normal}}.mast .sub{{display:none}}}}
</style></head><body><div class="wrap">
<header class="mast"><div class="wm">The Ledger Daily Digest</div><div class="sub">The Caribbean Ledger<br>{html.escape(wd)}</div></header>
<div class="rule"></div>
<h1>The latest business brief from each island</h1>
<p class="dek">One brief per island, 150 words each, drawn from the opening of The Caribbean Ledger's own reporting. Islands with no recent business story are not shown.</p>
<section class="grid">
{chr(10).join(body)}
</section>
<p class="note">Each brief is the opening of the Ledger story it summarizes, cut at 150 words. Figures and names come from the full story. Each card shows the latest business story for that island.</p>
</div>
{foot}
</body></html>'''


def build(root, out, foot, today=None):
    """Write the digest pages into `out` (the dist folder). Called by build.py after the stories are written."""
    today = today or datetime.date.today()
    base = os.path.join(out, 'digest')
    imgdir = os.path.join(base, 'img')
    os.makedirs(imgdir, exist_ok=True)
    cards = _cards(root, out, today)
    for c in cards:
        c['thumb'] = _cover(c['item'], imgdir, c['isl_slug'])
    latest = _page(cards, today, '/digest/', foot)
    dated = _page(cards, today, f'/digest/{today.isoformat()}/', foot)
    for page in (latest, dated):
        body = page.split('<body>', 1)[1]
        if re.search(r'\bflag\b', body, re.I) or '—' in body:
            raise SystemExit('BUILD REFUSED: the Ledger Daily Digest contains a banned word or em dash')
    open(os.path.join(base, 'index.html'), 'w', encoding='utf-8').write(latest)
    os.makedirs(os.path.join(base, today.isoformat()), exist_ok=True)
    open(os.path.join(base, today.isoformat(), 'index.html'), 'w', encoding='utf-8').write(dated)
    return len(cards)
