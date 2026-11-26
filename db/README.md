# Caribbean Ledger database

This folder holds everything the database needs to run the careers site, the job board, and the email that goes with it. The schema is plain PostgreSQL. It runs today on the Supabase project already used by the site (fxiwvlnjbccmqjcnjvlh), and it is written so the site can move to another PostgreSQL host later without rewriting the data model.

## What is here

| File | Purpose |
|---|---|
| `001_schema.sql` | Tables, checks, generated reference numbers, triggers, the review email queue, and the audit trail. Safe to run more than once. |
| `002_access.sql` | Who can read and write what. Visitors can submit a role and join a list. Seekers see and change only their own profile, saved roles, alerts, applications, and messages. Nothing public can read employers, the email queue, or the audit log. |
| `003_portal.sql` | The employer inbox and reviewer screens: employer membership, reviewer role, applicant profiles, employer and Ledger messages, and the profile fields the careers form collects. |
| `004_notifications.sql` | Email for job alerts (instant and daily or weekly digests), messages, and application status. Message text is never put in an email. |
| `006_payments.sql` | Member subscriptions (plans, status, Stripe links) and the webhook's write rules. |
| `007_job_payments.sql` | Job posting fees and listing length (7, 14, 30, 45 or 60 days at US$100, US$125, US$250, US$275 and US$300). Roles cannot be approved until paid, and expired listings drop off the public board. |
| `supabase/005_resume_storage.sql` | Résumé file storage on Supabase. Supabase only. Other hosts use their own object storage with the same folder rule. The current copy is at `db/supabase/005_resume_storage.sql`. |
| `worker/send-outbox.mjs` | Sends the queued emails. Plain Node 18 or later with the `pg` driver. |
| `worker/package.json` | Declares the one dependency. |
| `tests/` | Behaviour tests. `access_tests.sql` and `portal_tests.sql` each run on their own scratch database. |

Also in the repository: `.github/workflows/send-outbox.yml` runs the worker every five minutes.

Run the SQL files in order: `001_schema.sql`, `002_access.sql`, `003_portal.sql`, `004_notifications.sql`, `006_payments.sql`, `007_job_payments.sql`, then on Supabase `db/supabase/005_resume_storage.sql`, then `014_confidential_listings.sql` (it recreates the public `jobs_public` view, so it must run after 002 and last). Then `015_applicant_reviews.sql` (it uses the employer helpers from 003, so it must run after 003). Run `013_member_ledger.sql` for My Ledger 360 member data only once that file is confirmed in the repository, because it is not in the current copy of `db/`. `014_confidential_listings.sql` adds confidential executive listings: the employer name is hidden on the public view only. `015_applicant_reviews.sql` adds private employer ratings and notes on applicants, visible only to employers on the role and Ledger reviewers. The site's older schema files (`careers/jobs_schema.sql`, `careers/jobs_migration_v2.sql`) are superseded by these and can be ignored.

## The tables

Jobs and employers: `employers`, `jobs` (with a `reference` such as CLB-1A2B3C4D that is computed from the id), and the public view `jobs_public`, which shows approved roles only and never shows a submitter's email or contact name.

Seekers: `profiles` (one row per user), `saved_jobs`, `job_alerts`, `job_applications` (one per user per role), and `messages` (threads on an application).

Capture and operations: `subscribers` (newsletter and list signups), `notification_outbox` (email waiting to be sent), `audit_log` (every new role and every status change), and `app_settings` (for example, the review inbox, which can be changed in the table without a deploy).

## Running it on Supabase

1. Open the SQL editor for project fxiwvlnjbccmqjcnjvlh and run `001_schema.sql`, then `002_access.sql`. Both can be run again without harm.
2. Run `003_portal.sql`, `004_notifications.sql`, `006_payments.sql` and `007_job_payments.sql` in order, then `db/supabase/005_resume_storage.sql`. Each file can be run again without harm.
3. Check the result with one test submission from the employer form. A new row should appear in `jobs` as pending with a listing length, a row should appear in `notification_outbox`, and the role should not appear on the public board until it is approved and paid.
4. Set the worker's secrets in GitHub (Settings, Secrets and variables, Actions): the secret `DATABASE_URL` (the connection string from Supabase, Settings, Database), the secret `RESEND_API_KEY`, and the variable `FROM_ADDRESS`. The workflow then sends queued email every five minutes. You can also run it once from the Actions tab with "Run workflow."
5. Verify the sending domain in Resend, or no email will be delivered.

## Setting up people

Nothing in the public site can grant access. The Ledger does it, in the Supabase table editor or the SQL editor, using the user's id from Supabase Auth.

To link an employer's account to its organisation, add a row to `employer_members` with the employer's id from `employers`, the user's id, and a role of owner, editor, or viewer. Members see their organisation's roles, including pending ones, and the applications and messages for them. They can progress applications and reply to candidates. They cannot approve roles.

To give a reviewer access, add the user's id to `app_admins`. Reviewers see the role review page at the address `careers_review` and can approve or decline roles, post as the Ledger in an application thread, and see every application.

To create an employer organisation, add a row to `employers` first, then link jobs to it by setting `jobs.employer_id`.

To approve a role by hand instead, set its status to `approved` and fill `reviewed_by` and `posted_at`. The audit log records the change.

## Keeping the move to another host easy

Four rules keep the data portable. Follow them when you add to the database.

First, tables never reference a sign-in provider's own tables. A user is a plain `uuid` in `user_id`. Today those ids come from Supabase Auth. Later they can come from any provider, as long as it supplies the same id.

Second, the function `app_current_user_id()` in `001_schema.sql` is the only place that knows how the caller is identified. It reads the token claims that PostgREST provides. If the sign-in changes, change that one function. Every policy goes through it.

Third, the site talks to the database only through `TCLDB` in `index.html`. It has `insert` and `apply`, and `sbAddSubscriber` uses the same REST path. Moving to a different API means changing those few functions.

Fourth, email is written to `notification_outbox` by the database, and a separate worker sends it. The business rules never depend on a mail vendor or on a trigger that calls out to a web service.

## Moving off Supabase, step by step

1. Dump the schema and data with `pg_dump` (plain format), then restore to the new PostgreSQL 14+ host.
2. Create the roles `anon` and `authenticated` on the new host. Run `002_access.sql`, which assumes they exist.
3. Replace the body of `app_current_user_id()` with the new provider's way of reading the user id from the request.
4. Point the API layer at the new host. If PostgREST is used there too, nothing else changes. If not, replace the `TCLDB` functions with calls to the new API.
5. Point the worker's `DATABASE_URL` at the new host and redeploy it.
6. Move the résumé files from Supabase Storage (or wherever they sit) to the new object store. The database keeps only the `resume_key` of the current file.

## What the site does with the database

Signed-in seekers save their profile, save roles, set job alerts, apply to roles, and message employers, all stored in the database. Their résumé file goes to Supabase Storage in their own folder, and the profile keeps the pointer. Signed-out visitors can still browse and submit roles as before.

Email goes out for a matching new role (instant alerts), a daily or weekly digest of new matching roles, a message on either side of an application thread, and a shortlisting or decline decision. The emails name the role and its reference and ask the reader to sign in. They never quote a message. The worker queues digests itself, and each alert is processed once per period.

Employers use the employer inbox (`employer_inbox`) to see applications to their roles, move them through viewed, shortlisted, or declined, and message candidates. The Ledger uses the role review page (`careers_review`) to approve or decline roles, which publishes them on the board and records the decision in the audit log.

The page code calls the database only through `TCLDB` in the portal module. Changing hosts means changing that module, not every screen.

## My Ledger 360 member data

`013_member_ledger.sql` adds one table, `member_ledger`, with one row per member account. The row holds that member's saved My Ledger 360 workspace (watchlist, alerts, goals, budget and preferences) as a single JSON document. Row level security lets each signed-in member read and write only their own row, keyed by `auth.uid()`. The site pulls the row when a member opens My Ledger 360 and saves changes back a moment after each edit. Signed-out visitors keep a demo workspace stored in their own browser, and a member's local copy is cleared on sign-out.

## Tests

Run `access_tests.sql`, `portal_tests.sql`, and `notify_tests.sql` on separate scratch databases, each after `001` through `004`. Each prints a PASS or FAIL line per check. The test roles file creates `anon` and `authenticated` only if they do not already exist.
