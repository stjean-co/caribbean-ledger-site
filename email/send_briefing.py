#!/usr/bin/env python3
"""Send the Ledger daily briefing to subscribers who opted in.

Dry run by default: it reports how many people would receive the email and sends nothing.
Pass --send to deliver. Nothing is sent until the owner sets the environment values below.

Environment (never commit these):
  SUPABASE_URL          the project URL (https://<project>.supabase.co)
  SUPABASE_SERVICE_KEY  server-side key with read access to the subscribers table
  RESEND_API_KEY        the email provider key (Resend in this setup)
  BRIEFING_FROM         a verified sender, e.g. "The Caribbean Ledger <briefing@caribbeanledger.com>"
  SITE_BASE             defaults to https://www.caribbeanledger.com

Expected subscribers columns: email, kind, unsub_token, unsubscribed_at (null while subscribed).
Only rows with kind = 'daily-briefing' and unsubscribed_at null are sent to.
"""
import argparse, datetime, json, os, subprocess, sys, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.environ.get("SITE_BASE", "https://www.caribbeanledger.com")

def fetch_recipients():
    base = os.environ["SUPABASE_URL"].rstrip("/")
    key = os.environ["SUPABASE_SERVICE_KEY"]
    q = "subscribers?select=email,unsub_token&kind=eq.daily-briefing&unsubscribed_at=is.null"
    req = urllib.request.Request(f"{base}/rest/v1/{q}", headers={"apikey": key, "Authorization": "Bearer " + key})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))

def send_one(to, subject, html_body, text_body):
    payload = json.dumps({"from": os.environ["BRIEFING_FROM"], "to": [to], "subject": subject,
                          "html": html_body, "text": text_body}).encode("utf-8")
    req = urllib.request.Request("https://api.resend.com/emails", data=payload, method="POST",
                                 headers={"Authorization": "Bearer " + os.environ["RESEND_API_KEY"],
                                          "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.status

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=datetime.date.today().isoformat())
    ap.add_argument("--send", action="store_true", help="actually send (default is a dry run)")
    args = ap.parse_args()
    stem = os.path.join(HERE, "out", f"briefing-{args.date}")
    if not (os.path.exists(stem + ".html") and os.path.exists(stem + ".txt")):
        subprocess.run([sys.executable, os.path.join(HERE, "build_briefing.py"), "--date", args.date], check=True)
    html_t = open(stem + ".html", encoding="utf-8").read()
    text_t = open(stem + ".txt", encoding="utf-8").read()
    try:
        rows = fetch_recipients()
    except KeyError as e:
        print(f"Not configured: missing {e}. Nothing was sent.")
        return
    print(f"Daily briefing {args.date}: {len(rows)} subscribed recipients.")
    if not args.send:
        print("Dry run. Add --send to deliver.")
        return
    subject = f"The Caribbean Ledger daily briefing, {args.date}"
    sent = failed = 0
    for r in rows:
        unsub = f"{SITE}/unsubscribe.html?t={urllib.parse.quote(r['unsub_token'])}"
        try:
            send_one(r["email"], subject, html_t.replace("{{UNSUBSCRIBE_URL}}", unsub),
                     text_t.replace("{{UNSUBSCRIBE_URL}}", unsub))
            sent += 1
        except Exception as e:
            failed += 1
            print(f"send failed for one recipient: {type(e).__name__}")
    print(f"sent {sent}, failed {failed}")

if __name__ == "__main__":
    main()
