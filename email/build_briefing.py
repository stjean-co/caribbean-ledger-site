#!/usr/bin/env python3
"""The Caribbean Ledger daily briefing: builds the standard email (HTML and plain text).

Reads content/articles.json, picks the Big Read plus the newest stories filed on or before
--date, and writes email/out/briefing-YYYY-MM-DD.html and .txt. Recipient-specific values
({{UNSUBSCRIBE_URL}}) stay as placeholders here; send_briefing.py fills them in per subscriber.
"""
import argparse, datetime, html, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SITE = os.environ.get("SITE_BASE", "https://www.caribbeanledger.com")
POSTAL = os.environ.get("LEDGER_POSTAL_ADDRESS", "[Postal address to be added before sending]")
MAX_STORIES = 6

def clean(text):
    """House rule: no em dashes in anything we send."""
    return (text or "").replace(" — ", ", ").replace("—", ", ").strip()

def parse_day(s):
    try:
        return datetime.datetime.strptime(s, "%B %d, %Y").date()
    except Exception:
        return None

def pick_stories(arts, on_or_before):
    rows = []
    for a in arts:
        day = parse_day(a.get("filed") or "")
        if day and day <= on_or_before and a.get("kind") != "audio":
            rows.append((day, a))
    rows.sort(key=lambda r: (r[0], bool(r[1].get("bigRead"))), reverse=True)
    big = next((a for _, a in rows if a.get("bigRead")), None)
    rest = [a for _, a in rows if a is not big and a.get("headline") and a.get("stand")]
    return big, rest[:MAX_STORIES]

def story_url(a):
    return f"{SITE}/stories/{a['id']}.html"

def render(date, big, stories):
    label = date.strftime("%A, %B %d, %Y").replace(" 0", " ")
    def item(a, feature=False):
        head = html.escape(clean(a.get("headline")))
        stand = html.escape(clean(a.get("stand")))
        eye = html.escape(clean(a.get("eyebrow") or a.get("sec") or ""))
        size = "24px" if feature else "18px"
        return (f'<tr><td style="padding:18px 0;border-bottom:1px solid #E4DAC0">'
                f'<div style="font:600 11px/1.4 Arial,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:#8F6E2E">{eye}</div>'
                f'<a href="{story_url(a)}" style="display:block;margin:6px 0 8px;font:700 {size}/1.25 Georgia,serif;color:#211E17;text-decoration:none">{head}</a>'
                f'<div style="font:15px/1.5 Georgia,serif;color:#4A4436">{stand}</div></td></tr>')
    big_block = ""
    if big:
        big_block = (f'<tr><td style="padding:22px 0 8px;font:600 11px Arial,sans-serif;letter-spacing:.1em;text-transform:uppercase;color:#9E1B32">The Big Read</td></tr>'
                     + item(big, feature=True))
    rows = "".join(item(a) for a in stories)
    text_parts = []
    if big:
        text_parts.append(f"THE BIG READ\n{clean(big.get('headline'))}\n{clean(big.get('stand'))}\n{story_url(big)}\n")
    for a in stories:
        text_parts.append(f"{clean(a.get('eyebrow') or a.get('sec'))}\n{clean(a.get('headline'))}\n{clean(a.get('stand'))}\n{story_url(a)}\n")
    footer_txt = (f"\nYou are receiving this because you asked for the daily briefing from The Caribbean Ledger.\n"
                  f"Unsubscribe: {{{{UNSUBSCRIBE_URL}}}}\n{POSTAL}\n")
    text = (f"THE CARIBBEAN LEDGER | DAILY BRIEFING | {label}\n\n" + "\n".join(text_parts) + footer_txt)
    doc = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>The Caribbean Ledger daily briefing, {html.escape(label)}</title></head>
<body style="margin:0;background:#FBF6E9;color:#211E17">
<div style="display:none;max-height:0;overflow:hidden">The day's Big Read and the newest stories from across the region.</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#FBF6E9"><tr><td align="center" style="padding:24px 16px">
<table role="presentation" width="600" cellpadding="0" cellspacing="0" style="max-width:600px;width:100%;background:#FFFFFF;border-top:3px solid #211E17">
<tr><td style="padding:24px 28px 12px;border-bottom:1px solid #E4DAC0">
<div style="font:700 22px Georgia,serif;color:#211E17">The Caribbean Ledger</div>
<div style="font:600 11px Arial,sans-serif;letter-spacing:.1em;text-transform:uppercase;color:#8F6E2E;margin-top:6px">Daily briefing &middot; {html.escape(label)}</div>
</td></tr>
<tr><td style="padding:0 28px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0">{big_block}{rows}</table></td></tr>
<tr><td style="padding:24px 28px;font:13px/1.6 Arial,sans-serif;color:#7C7460">
<p style="margin:0 0 10px">You are receiving this because you asked for the daily briefing from The Caribbean Ledger.</p>
<p style="margin:0 0 10px"><a href="{{{{UNSUBSCRIBE_URL}}}}" style="color:#211E17">Unsubscribe</a> &middot; <a href="{SITE}" style="color:#211E17">Visit the Ledger</a></p>
<p style="margin:0">{html.escape(POSTAL)}</p>
</td></tr>
</table></td></tr></table></body></html>"""
    return doc, text

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", help="YYYY-MM-DD; default is today")
    default = os.path.join(ROOT, "content", "articles.json")
    if not os.path.exists(default):
        default = os.path.join(ROOT, "articles.json")
    ap.add_argument("--articles", default=default)
    args = ap.parse_args()
    date = datetime.date.fromisoformat(args.date) if args.date else datetime.date.today()
    data = json.load(open(args.articles, encoding="utf-8"))
    arts = data["articles"] if isinstance(data, dict) else data
    big, stories = pick_stories(arts, date)
    doc, text = render(date, big, stories)
    out = os.path.join(HERE, "out")
    os.makedirs(out, exist_ok=True)
    stem = os.path.join(out, f"briefing-{date.isoformat()}")
    open(stem + ".html", "w", encoding="utf-8").write(doc)
    open(stem + ".txt", "w", encoding="utf-8").write(text)
    print(f"wrote {stem}.html and .txt | Big Read: {bool(big)} | stories: {len(stories)}")

if __name__ == "__main__":
    main()
