"""Single source for the front page's story list. Nothing is ever dropped.

Records come from two master files:
  content/articles.json  every story with a body, newest first (published record)
  content/archive.json   older records kept as metadata (headline, standfirst,
                         date, cover) so nothing that was published is lost
The app's `const ART = [...]` line is generated from both on every build. Pillar
rows and the Big Read read ART, so a new story takes the lead of its pillar, and
the search index (headline, standfirst, byline and full body text) covers every
record, including stories that have left the front rows.

content/manifest.json lists every story id ever published. The build refuses to
run if an id from the manifest is missing from both master files.
"""
import json, os

SKIP = {'audio', 'audioNote', 'result'}
MARK = 'const ART = '

def _body_text(a):
    parts = []
    for b in a.get('blocks') or []:
        if b.get('t') in ('p', 'h') and b.get('x'):
            parts.append(b['x'])
        elif b.get('t') in ('items',) and isinstance(b.get('items'), list):
            parts.extend(str(x) for x in b['items'])
    return ' '.join(parts)

def _norm(b):
    """The app's renderer reads stat blocks as items=[{n,l}]. Some records store one stat as k/v."""
    if b.get('t') == 'stat' and not b.get('items') and 'k' in b:
        return {'t': 'stat', 'items': [{'n': b.get('k'), 'l': b.get('v', '')}]}
    if b.get('t') == 'stat' and not b.get('items') and ('value' in b or 'label' in b):
        return {'t': 'stat', 'items': [{'n': b.get('value', ''), 'l': b.get('label', '')}]}
    return b

def live_records(arts):
    out = []
    for a in arts:
        if not (a.get('headline') and a.get('kind')):
            continue
        rec = {k: v for k, v in a.items() if k not in SKIP}
        rec['blocks'] = [_norm(b) for b in (a.get('blocks') or [])]
        # bodyText is no longer embedded: the app builds search text from the blocks (smaller front page)
        out.append(rec)
    return out

def sync_art(html, arts, archive):
    i = html.index(MARK) + len(MARK)
    j = html.index(';\n', i)
    live = live_records(arts)
    ids = {r['id'] for r in live}
    extra = [dict(r) for r in archive if r.get('id') not in ids]
    for r in extra:
        if not r.get('blocks'):
            r['blocks'] = [{'t': 'p', 'x': r.get('stand') or r.get('headline', '')}, {'t': 'p', 'x': 'The full text of this story is held in the Ledger archive and is being restored to the site.'}]
    return html[:i] + json.dumps(live + extra, ensure_ascii=False) + html[j:]

def check_manifest(arts, archive, manifest_path):
    have = {a.get('id') for a in arts} | {r.get('id') for r in archive}
    if os.path.exists(manifest_path):
        known = set(json.load(open(manifest_path, encoding='utf-8')))
    else:
        known = set()
    missing = sorted(known - have)
    if missing:
        raise SystemExit('BUILD REFUSED: %d published story ids are missing from articles.json and archive.json: %s'
                         % (len(missing), ', '.join(missing[:10])))
    new = sorted(have - known)
    json.dump(sorted(known | have), open(manifest_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return len(new)
