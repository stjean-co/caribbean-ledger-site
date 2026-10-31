# Caribbean Ledger database

This folder holds everything the database needs to run the careers site, the job board, and the email that goes with it. The schema is plain PostgreSQL. It runs today on the Supabase project already used by the site (fxiwvlnjbccmqjcnjvlh), and it is written so the site can move to another PostgreSQL host later without rewriting the data model.

## What is here

| File | Purpose |
|---|---|
| `001_schema.sql` | Tables, checks, generated reference numbers, triggers, the review email queue, and the audit trail. Safe to run more than once. |
| `002_access.sql` | Who can read and write what. Visitors can submit a role and join a list. Seekers see and change only their own profile, saved roles, alerts, applications, and messages. Nothing public can read employers, the email queue, or the audit log. |
| `worker/send-outbox.mjs` | Sends the queued emails. Plain Node 18 or later with the `pg` driver. |
| `worker/package.json` | Declares the one dependency. |
| `tests/` | Behaviour tests that run against any PostgreSQL 14+ database. |

Run the two SQL files in order. The site's older schema files (`careers/jobs_schema.sql`, `careers/jobs_migration_v2.sql`) are superseded by these and can be ignored.

## The tables

Jobs and employers: `employers`, `jobs` (with a `reference` such as CLB-1A2B3C4D that is computed from the id), and the public view `jobs_public`, which shows approved roles only and never shows a submitter's email or contact name.

Seekers: `profiles` (one row per user), `saved_jobs`, `job_alerts`, `job_applications` (one per user per role), and `messages` (threads on an application).

Capture and operations: `subscribers` (newsletter and list signups), `notification_outbox` (email waiting to be sent), `audit_log` (every new role and every status change), and `app_settings` (for example, the review inbox, which can be changed in the table without a deploy).

## Running it on Supabase

1. Open the SQL editor for project fxiwvlnjbccmqjcnjvlh and run `001_schema.sql`, then `002_access.sql`. Both can be run again without harm.
2. Check the result with one test submission from the employer form. A new row should appear in `jobs` as pending, a row should appear in `notification_outbox`, and the role should not appear on the public board until it is approved.
3. Schedule the worker. On a small server or any host with Node 18, set `DATABASE_URL`, `RESEND_API_KEY`, and `FROM_ADDRESS`, then run `node worker/send-outbox.mjs` every five minutes. The worker reads the connection string from `DATABASE_URL`, so it does not care where the database lives.
4. Verify the sending domain in Resend, or no email will be delivered.

To approve a role, set its status in the `jobs` table to `approved` and fill `reviewed_by` and `posted_at`. The audit log records the change. Reviewer tooling can come later.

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

## Still to wire up in the site

The schema supports these features now. The site writes to the database for applications and for employer submissions, and reads approved roles from `jobs_public`. Saved roles, job alerts, seeker profiles, and messages are still held in the browser for the moment. They can be connected to the tables above one at a time, through `TCLDB`, when each feature is ready to go live.
