# Removes St. Jean & Co ownership and publisher statements from The Caribbean Ledger site,
# and turns the follow links into icon buttons. Run from the repo root. Idempotent.
import os, re, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(ROOT, 'app', 'index.html')

with open(PATH, encoding='utf-8') as f:
    s = f.read()

if 'lfoot-ico' in s:
    print('Already applied. No changes made.')
    sys.exit(0)

def rep(old, new, count, label):
    global s
    c = s.count(old)
    assert c == count, f'{label}: found {c}, expected {count}'
    s = s.replace(old, new)
    print('ok:', label)

pat = re.compile(r'<div class="lfoot-note"><b>Ownership and independence\.</b>.*?</div>')
new_note = ('<div class="lfoot-note"><b>Independence.</b> The Caribbean Ledger is an independent publication with a Caribbean focus, '
            'covering business, markets, economy, policy and politics, sport, and lifestyle and arts. '
            "Editorial decisions rest solely with the Ledger's editors.</div>")
n = len(pat.findall(s)); assert n >= 10, f'footer notes: {n}'
s = pat.sub(lambda m: new_note, s); print('ok: footer notes', n)

rep('"description":"The business, markets and policy paper for the Caribbean basin and its diaspora, published by St. Jean & Co."',
    '"description":"An independent publication with a Caribbean focus, covering business, markets, economy, policy and politics, sport, and lifestyle and arts."', 1, 'structured data')
rep('{k:"Ownership and independence", b:"The Caribbean Ledger is published by St. Jean & Co, a Caribbean advisory firm. The firm funds the publication; it does not direct it. Editorial decisions rest solely with the Ledger\'s editors."',
    '{k:"Independence", b:"The Caribbean Ledger is an independent publication. Editorial decisions rest solely with the Ledger\'s editors."', 1, 'about ownership row')
rep(' St. Jean & Co. funds the publication but does not direct it.<br><br>', '<br><br>', 1, 'values line')
rep('{k:"Ownership", b:"St. Jean & Company, a Caribbean corporate finance and strategic advisory firm, owns the publishing rights to The Caribbean Ledger."}',
    '{k:"Independence", b:"The Caribbean Ledger is an independent publication. Editorial decisions rest solely with the Ledger\'s editors."}', 1, 'ownership block')
rep('&copy; 2026 The Caribbean Ledger, published by St. Jean &amp; Co. All rights reserved.', '&copy; 2026 The Caribbean Ledger. All rights reserved.', 1, 'copyright')
rep('The Caribbean Ledger name, the Ledger seal, and St. Jean Money &amp; Markets are marks of St. Jean &amp; Co and may not be used without permission.',
    'The Caribbean Ledger name and the Ledger seal may not be used without permission. St. Jean Money &amp; Markets is a separate brand, credited on this site as the source of market data.', 1, 'marks line')
rep('The Caribbean Ledger, published by St. Jean &amp; Co, respects', 'The Caribbean Ledger respects', 1, 'privacy')
rep('The Caribbean Ledger, published by St. Jean &amp; Co, including', 'The Caribbean Ledger, including', 1, 'terms')

m = re.search(r'The Caribbean Ledger is published by St\. Jean &amp; Co, a Caribbean advisory firm\.[^<]*?worth trusting\.', s)
assert m, 'terms disclaimer not found'
s = s.replace(m.group(0), 'The Caribbean Ledger is an independent publication. Editorial decisions rest solely with the Ledger&rsquo;s editors. No coverage is commissioned, reviewed, or approved by any advertiser, sponsor or business partner, and no advertising buys a story, a headline, or a silence. The wall between the newsroom and the business side is what makes the journalism worth trusting.')
print('ok: terms disclaimer')

rep('lead:"Founder and President & CEO of The Caribbean Ledger, and Managing Director of St. Jean & Company."', 'lead:"Founder and President & CEO of The Caribbean Ledger."', 1, 'leadership lead')
rep('Fletcher St. Jean is the founder and President & CEO of The Caribbean Ledger, and Managing Director of St. Jean & Company, a Caribbean corporate finance and strategic advisory firm. St. Jean & Company owns the publishing rights to The Caribbean Ledger, which is built',
    'Fletcher St. Jean is the founder and President & CEO of The Caribbean Ledger. The Ledger is built', 1, 'leadership bio')
rep("'<img src=\"/img/logos/stjean-co.jpg\" alt=\"St. Jean &amp; Company\">',\n", '', 1, 'partner logo strip')

icons = ('<div class="lfoot-follow" style="margin-top:18px"><h4 style="font-size:13px;font-weight:700;color:#fff;margin:0 0 10px">Follow The Ledger</h4>'
 '<div style="display:flex;gap:10px;align-items:center">'
 '<a class="lfoot-ico" href="https://x.com/caribbeanledger" target="_blank" rel="noopener" aria-label="Follow on X" title="X"><svg width="16" height="16" viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M18.9 1.15h3.68l-8.04 9.19L24 22.85h-7.41l-5.8-7.58-6.64 7.58H.47l8.6-9.83L0 1.15h7.59l5.24 6.93Zm-1.29 19.5h2.04L6.49 3.24H4.3Z"/></svg></a>'
 '<a class="lfoot-ico" href="https://www.linkedin.com/company/119943944/" target="_blank" rel="noopener" aria-label="Follow on LinkedIn" title="LinkedIn"><svg width="16" height="16" viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><rect x="2.5" y="9" width="3.4" height="12"/><circle cx="4.2" cy="5" r="2"/><path d="M9.2 9h3.3v1.7c.5-.9 1.7-2 3.5-2 3.7 0 4.4 2.4 4.4 5.6V21h-3.4v-5.5c0-1.3 0-3-1.9-3s-2.1 1.4-2.1 2.9V21H9.2Z"/></svg></a>'
 '<a class="lfoot-ico" href="https://www.facebook.com/profile.php?id=61596617801001" target="_blank" rel="noopener" aria-label="Follow on Facebook" title="Facebook"><svg width="16" height="16" viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M13.6 21v-7.6h2.6l.4-3h-3V8.5c0-.9.3-1.5 1.5-1.5h1.6V4.3c-.3 0-1.2-.1-2.3-.1-2.3 0-3.9 1.4-3.9 4v2.2H8.2v3h2.6V21Z"/></svg></a>'
 '</div></div>')
pat2 = re.compile(r'<div class="lfoot-follow".*?(?=<div class="lfoot-share")', re.S)
n2 = len(pat2.findall(s)); assert n2 >= 10, f'follow blocks: {n2}'
s = pat2.sub(lambda m: icons, s); print('ok: follow blocks', n2)

css = ('.lfoot-ico{display:inline-flex;align-items:center;justify-content:center;width:40px;height:40px;border:1px solid #c3c8d0;'
       'border-radius:50%;color:#e6e9ee;text-decoration:none;transition:background .15s,color .15s}'
       '.lfoot-ico:hover{background:#fff;color:#14181d;border-color:#fff}'
       '.lfoot-ico:focus-visible{outline:2px solid #8ea3bf;outline-offset:2px}')
anchor = '.lfoot-contact{margin-top:18px}'
assert s.count(anchor) >= 1, 'footer css anchor'
s = s.replace(anchor, css + anchor, 1); print('ok: icon styles')

with open(PATH, 'w', encoding='utf-8', newline='') as f:
    f.write(s)
print('Done. Now run build.py, then commit app/index.html.')
