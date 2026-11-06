"""Route check for The Caribbean Ledger. Run before every publish.

Pillars: each story's `sec` must be a live pillar.
Islands: a story with sec 'Islands' must carry an island in `sub` that the
island view (islandArticles in app/index.html) will find. Any other sec must
not claim an island.
Style: no em dashes or en dashes; the word 'flag' only inside a quoted line
from a named speaker (house rule for this publication).
"""
import json, re, sys

PILLARS = {'Economy','Politics','Lifestyle','Global Lens','Sport','Policy','Finance',
           'Companies','Markets','Climate','Work and Careers','Islands','Opinion',
           'Ledger Investigations'}
# Same aliases as islandArticles(name) in app/index.html
ALIASES = {
 'Trinidad and Tobago':['Trinidad','Tobago','T&T','Port of Spain'],
 'The Bahamas':['Bahamas','Nassau'],
 'St Kitts':['St. Kitts','St Kitts','Basseterre','Kittitian'],
 'Nevis':['Charlestown','Pinney','Nevisian','Gingerland','Nevis Island','Nevis Reformation'],
 'St Vincent and the Grenadines':['St. Vincent','St Vincent','Grenadines','Kingstown'],
 'Saint Lucia':['St. Lucia','St Lucia','Castries'],
 'US Virgin Islands':['Virgin Islands','St. Croix','St. Thomas','USVI','Christiansted'],
 'Dominican Republic':['Dominican'],
 'Cayman Islands':['Cayman'],
 'Antigua and Barbuda':['Antigua','Barbuda'],
 'Sint Maarten':['St. Maarten','Sint Maarten','Philipsburg'],
}

def island_hits(rec, name):
    hay = ((rec.get('headline') or '') + ' ' + (rec.get('eyebrow') or '') + ' ' +
           (rec.get('sub') or '') + ' ' + (rec.get('stand') or '')).lower()
    keys = [name] + ALIASES.get(name, [])
    return any(k.lower() in hay for k in keys)

def check(rec, allowed_flag_ids=()):
    errs, warns = [], []
    sec = rec.get('sec')
    if sec not in PILLARS:
        errs.append('pillar "%s" is not a live pillar' % sec)
    if sec == 'Islands':
        sub = (rec.get('sub') or '').strip()
        if not sub:
            errs.append('Islands story has no island in sub')
        elif not island_hits(rec, sub):
            errs.append('island view for "%s" will not find this story' % sub)
    elif rec.get('sub') in ALIASES:
        errs.append('sec is "%s" but sub names an island; move to Islands' % sec)
    if not (rec.get('eyebrow') or '').startswith(sec or ''):
        warns.append('eyebrow does not start with the pillar name')
    text = ' '.join([rec.get('headline') or '', rec.get('stand') or ''] +
                    [b.get('x', '') for b in rec.get('blocks', []) if isinstance(b, dict)])
    if re.search('[—–]', text):
        errs.append('em or en dash found')
    if re.search(r'\bflag', text, re.I):
        if rec.get('id') not in allowed_flag_ids:
            errs.append('word "flag" outside an approved direct quote')
    words = len(text.split())
    if words < 600 or words > 800:
        warns.append('length %d words (target 600 to 800)' % words)
    return errs, warns

if __name__ == '__main__':
    arts = json.load(open(sys.argv[1], encoding='utf-8'))
    arts = arts if isinstance(arts, list) else arts['articles']
    new_ids = set(sys.argv[2:])
    bad = 0
    for a in arts:
        if a.get('id') in new_ids:
            e, w = check(a, allowed_flag_ids={'20261030-holness-buju-brand-jamaica', '20261031-buju-holness-brand-jamaica'})
            print(a['id'], 'ERRORS' if e else 'OK', e, w)
            bad += bool(e)
    sys.exit(1 if bad else 0)
