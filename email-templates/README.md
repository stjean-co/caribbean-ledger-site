# Sign-up emails: make them come from The Caribbean Ledger

The confirmation email is sent by Supabase Auth. Its sender name and template are set in the Supabase dashboard, not in this code.

Steps (project owner, Supabase dashboard):

1. Authentication > Emails > SMTP Settings: turn on custom SMTP. Set Sender name to `The Caribbean Ledger` and Sender email to `info@caribbeanledger.com` (a sender on the caribbeanledger.com domain, verified with SPF, DKIM and DMARC at the mail provider).
2. Authentication > Emails > Confirm signup: set the subject to `Confirm your Caribbean Ledger account` and paste `confirm-signup.html` as the body.
3. Authentication > URL Configuration: Site URL `https://www.caribbeanledger.com`. Add `https://www.caribbeanledger.com/**` to Redirect URLs.
4. Authentication > Settings: set the email link expiry (OTP expiry) to 86400 seconds (24 hours), so a link clicked a few hours later still works. The default is one hour, which is a common cause of "I clicked it and it still says confirm".

The site code sends new sign-ups to `https://www.caribbeanledger.com/` after confirmation and resends links through the sign-in screen.
