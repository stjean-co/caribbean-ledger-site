# Standards page: adds error reporting and complaints, replaces the corrections paragraph with
# corrections and editor's notes wording, adds a Standards link to the footer bar, and justifies
# paragraphs on legal and standards pages. Run from the repo root. Idempotent.
import os, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(ROOT, 'app', 'index.html')

with open(PATH, encoding='utf-8') as f:
    s = f.read()

if 'Reporting an error' in s:
    print('Already applied. No changes made.')
    sys.exit(0)

def rep(old, new, count, label):
    global s
    c = s.count(old)
    assert c == count, f'{label}: found {c}, expected {count}'
    s = s.replace(old, new)
    print('ok:', label, c)

# 1. Standards page only: replace the Corrections block (search limited to standardsBody)
i = s.find('function standardsBody()')
assert i >= 0, 'standards function not found'
k = s.find('<h3 style="${h3}">Advertising and the firewall</h3>', i)
start = s.find('<h3 style="${h3}">Corrections</h3>', i)
assert 0 < start < k, 'corrections block not found inside standardsBody'
new_block = (
 '<h3 style="${h3}">Corrections and editor&rsquo;s notes</h3>\n'
 '   <p class="ap">When we get something wrong, we correct it promptly and visibly. Each correction is marked at the foot of the affected article with its date and a plain description of what changed. We do not quietly rewrite published copy. Where an error changes the meaning of a story, the correction appears alongside the original headline or standfirst, so readers see both.</p>\n'
 '   <h3 style="${h3}">Reporting an error</h3>\n'
 '   <p class="ap">Spotted a mistake? Write to <b style="color:var(--ink)">newsroom@caribbeanledger.com</b> with the article title, its web address, the date you read it, and the specific sentence or figure in question. The editors review every report, and confirmed corrections are published on the article.</p>\n'
 '   <h3 style="${h3}">Complaints</h3>\n'
 '   <p class="ap">If you are unhappy with how we covered a story, or with how we handled a request, write to <b style="color:var(--ink)">info@caribbeanledger.com</b>. Include the same details as above and your contact information. We acknowledge every complaint in writing and reply with the outcome. A complaint about editorial judgment is reviewed by an editor who did not write or edit the piece.</p>\n'
 '   ')
s = s[:start] + new_block + s[k:]
print('ok: standards corrections, reporting and complaints')

# 2. Wrap legal and standards bodies so the justified rule applies to them only
rep('<div style="max-width:760px">${inner}</div><div style="height:44px"></div></div>`;',
    '<div class="legal-body" style="max-width:760px">${inner}</div><div style="height:44px"></div></div>`;', 1, 'legal wrapper class')
i = s.find('function standardsBody()')
j = s.find('<div style="max-width:760px">', i)
assert 0 <= j - i < 200, 'standards wrapper not found'
s = s[:j] + '<div class="legal-body" style="max-width:760px">' + s[j + len('<div style="max-width:760px">'):]
print('ok: standards wrapper class')

# 3. Justified paragraphs on legal and standards pages
css_anchor = '.ap{line-height:1.75;margin-bottom:14px;color:var(--ink2);max-width:760px;text-align:justify}'
rep(css_anchor, css_anchor + '\n.legal-body p,.legal-body .abtlede{text-align:justify;hyphens:auto}', 1, 'justified paragraphs')

# 4. Footer bar: Standards link before Privacy (every footer copy)
rep('<span><a onclick="go(\'privacy\')">Privacy</a>',
    '<span><a onclick="go(\'standards\')">Standards</a> &middot; <a onclick="go(\'privacy\')">Privacy</a>', 10, 'footer Standards link')

with open(PATH, 'w', encoding='utf-8', newline='') as f:
    f.write(s)
print('Done.')
