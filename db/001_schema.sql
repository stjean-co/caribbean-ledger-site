-- =====================================================================
-- Caribbean Ledger: core database schema
-- Plain PostgreSQL 14 or later. Nothing here depends on a hosting vendor.
--
-- Safe to run more than once. On a fresh database it creates everything.
-- On the existing Supabase project it adds whatever is missing and leaves
-- existing rows alone. Run it before 002_access.sql.
--
-- Portability rules used throughout:
--   1. Tables never reference an auth vendor's tables. A user is a plain uuid
--      (user_id). Whatever signs people in later only has to supply that uuid.
--   2. Business logic lives in the database (triggers, check constraints,
--      generated columns), not in browser code or a vendor's functions.
--   3. Email is written to notification_outbox, a plain table. A small worker
--      sends the mail (see db/worker). Moving hosts never changes the rows.
-- =====================================================================

-- ---------------------------------------------------------------------
-- Shared helpers
-- ---------------------------------------------------------------------

-- Returns the signed-in user's id from the request token, or null.
-- This is the ONE place that knows how the caller is identified. If the
-- sign-in provider changes, change the body of this function and nothing else.
create or replace function public.app_current_user_id()
returns uuid
language sql
stable
as $$
  select nullif(
           (nullif(current_setting('request.jwt.claims', true), '')::jsonb) ->> 'sub',
           '')::uuid
$$;

create or replace function public.app_touch_updated_at()
returns trigger
language plpgsql
as $$
begin
  new.updated_at := now();
  return new;
end;
$$;

-- Site-wide settings the team can change without a deploy.
create table if not exists public.app_settings (
  key         text primary key,
  value       text not null,
  updated_at  timestamptz not null default now()
);

insert into public.app_settings (key, value)
values ('review_inbox', 'careers@caribbeanledger.com')
on conflict (key) do nothing;

-- ---------------------------------------------------------------------
-- Employers (organisations that post roles)
-- ---------------------------------------------------------------------
create table if not exists public.employers (
  id             uuid primary key default gen_random_uuid(),
  name           text not null check (char_length(name) between 2 and 160),
  website        text check (website is null or char_length(website) <= 200),
  island         text check (island is null or char_length(island) <= 80),
  contact_email  text check (contact_email is null or char_length(contact_email) <= 160),
  verified       boolean not null default false,
  created_at     timestamptz not null default now(),
  updated_at     timestamptz not null default now()
);

drop trigger if exists employers_touch on public.employers;
create trigger employers_touch before update on public.employers
  for each row execute function public.app_touch_updated_at();

-- ---------------------------------------------------------------------
-- Roles (jobs)
-- ---------------------------------------------------------------------
create table if not exists public.jobs (
  id                uuid primary key default gen_random_uuid(),
  -- Stable reference shown to employers, computed from the id so it can never drift.
  reference         text generated always as
                      ('CLB-' || upper(substr(replace(id::text, '-', ''), 1, 8))) stored,
  employer_id       uuid references public.employers(id) on delete set null,
  title             text not null check (char_length(title) between 3 and 120),
  employer          text not null check (char_length(employer) between 2 and 120),
  loc               text not null check (char_length(loc) between 2 and 120),
  sector            text not null check (char_length(sector) between 2 and 80),
  tier              text not null default 'mgmt' check (tier in ('exec','mgmt','prof')),
  job_type          text not null default 'Full-time'
                      check (job_type in ('Full-time','Part-time','Contract')),
  -- Pay as the employer wrote it (shown on the listing) and, when given as numbers,
  -- the parsed range that the salary tools will use later.
  salary            text check (salary is null or char_length(salary) <= 80),
  salary_min        numeric check (salary_min is null or salary_min >= 0),
  salary_max        numeric check (salary_max is null or salary_max >= salary_min),
  salary_currency   text check (salary_currency is null or salary_currency ~ '^[A-Z]{3}$'),
  salary_period     text check (salary_period is null or salary_period in ('year','month','hour')),
  summary           text not null check (char_length(summary) between 20 and 1200),
  responsibilities  text check (responsibilities is null or char_length(responsibilities) <= 3000),
  requirements      text check (requirements is null or char_length(requirements) <= 3000),
  how_to_apply      text check (how_to_apply is null or char_length(how_to_apply) <= 300),
  contact_name      text check (contact_name is null or char_length(contact_name) <= 120),
  closing_date      date,
  quick_apply       boolean not null default false,
  featured          boolean not null default false,
  status            text not null default 'pending'
                      check (status in ('pending','approved','rejected','closed')),
  submitted_by      text not null check (char_length(submitted_by) <= 160),
  authorized_at     timestamptz,
  source            text not null default 'web' check (source in ('web','import','admin')),
  submitted_at      timestamptz not null default now(),
  posted_at         timestamptz,
  reviewed_by       text,
  reviewed_at       timestamptz,
  reject_reason     text check (reject_reason is null or char_length(reject_reason) <= 500),
  created_at        timestamptz not null default now(),
  updated_at        timestamptz not null default now()
);

-- Columns added after the first version of this table. Each line is a no-op on a fresh database.
alter table public.jobs add column if not exists employer_id uuid references public.employers(id) on delete set null;
alter table public.jobs add column if not exists responsibilities text;
alter table public.jobs add column if not exists requirements text;
alter table public.jobs add column if not exists how_to_apply text;
alter table public.jobs add column if not exists contact_name text;
alter table public.jobs add column if not exists closing_date date;
alter table public.jobs add column if not exists salary_min numeric;
alter table public.jobs add column if not exists salary_max numeric;
alter table public.jobs add column if not exists salary_currency text;
alter table public.jobs add column if not exists salary_period text;
alter table public.jobs add column if not exists authorized_at timestamptz;
alter table public.jobs add column if not exists source text not null default 'web';
alter table public.jobs add column if not exists reject_reason text;
alter table public.jobs add column if not exists created_at timestamptz not null default now();
alter table public.jobs add column if not exists updated_at timestamptz not null default now();
alter table public.jobs add column if not exists reference text generated always as
  ('CLB-' || upper(substr(replace(id::text, '-', ''), 1, 8))) stored;

create index if not exists jobs_status_posted_idx on public.jobs (status, posted_at desc);
create index if not exists jobs_sector_idx on public.jobs (sector);
create index if not exists jobs_loc_idx on public.jobs (loc);
create unique index if not exists jobs_reference_idx on public.jobs (reference);

drop trigger if exists jobs_touch on public.jobs;
create trigger jobs_touch before update on public.jobs
  for each row execute function public.app_touch_updated_at();

-- ---------------------------------------------------------------------
-- Seekers: profile, saved roles, alerts, applications, messages
-- ---------------------------------------------------------------------
create table if not exists public.profiles (
  user_id            uuid primary key,
  full_name          text check (full_name is null or char_length(full_name) <= 120),
  email              text check (email is null or char_length(email) <= 160),
  phone              text check (phone is null or char_length(phone) <= 40),
  headline           text check (headline is null or char_length(headline) <= 160),
  island             text check (island is null or char_length(island) <= 80),
  sector             text check (sector is null or char_length(sector) <= 80),
  level              text check (level is null or level in ('exec','mgmt','prof')),
  -- The résumé file itself is stored in object storage; this row records which file is current.
  resume_key         text check (resume_key is null or char_length(resume_key) <= 300),
  resume_name        text check (resume_name is null or char_length(resume_name) <= 200),
  resume_bytes       integer check (resume_bytes is null or resume_bytes >= 0),
  resume_updated_at  timestamptz,
  newsletter         boolean not null default false,
  created_at         timestamptz not null default now(),
  updated_at         timestamptz not null default now()
);

drop trigger if exists profiles_touch on public.profiles;
create trigger profiles_touch before update on public.profiles
  for each row execute function public.app_touch_updated_at();

create table if not exists public.saved_jobs (
  user_id     uuid not null,
  job_id      uuid not null references public.jobs(id) on delete cascade,
  created_at  timestamptz not null default now(),
  primary key (user_id, job_id)
);

create table if not exists public.job_alerts (
  id          uuid primary key default gen_random_uuid(),
  user_id     uuid not null,
  email       text not null check (char_length(email) <= 160),
  keywords    text check (keywords is null or char_length(keywords) <= 160),
  island      text check (island is null or char_length(island) <= 80),
  sector      text check (sector is null or char_length(sector) <= 80),
  frequency   text not null default 'daily' check (frequency in ('instant','daily','weekly')),
  active      boolean not null default true,
  created_at  timestamptz not null default now(),
  updated_at  timestamptz not null default now()
);

create index if not exists job_alerts_user_idx on public.job_alerts (user_id);

drop trigger if exists job_alerts_touch on public.job_alerts;
create trigger job_alerts_touch before update on public.job_alerts
  for each row execute function public.app_touch_updated_at();

create table if not exists public.job_applications (
  id          uuid primary key default gen_random_uuid(),
  job_id      uuid not null references public.jobs(id) on delete cascade,
  user_id     uuid not null,
  cover_note  text check (cover_note is null or char_length(cover_note) <= 2000),
  status      text not null default 'submitted'
                check (status in ('submitted','viewed','shortlisted','declined','withdrawn')),
  created_at  timestamptz not null default now(),
  updated_at  timestamptz not null default now(),
  unique (job_id, user_id)
);

create index if not exists job_applications_user_idx on public.job_applications (user_id);
create index if not exists job_applications_job_idx on public.job_applications (job_id);

drop trigger if exists job_applications_touch on public.job_applications;
create trigger job_applications_touch before update on public.job_applications
  for each row execute function public.app_touch_updated_at();

create table if not exists public.messages (
  id           uuid primary key default gen_random_uuid(),
  application_id uuid not null references public.job_applications(id) on delete cascade,
  sender_role  text not null check (sender_role in ('seeker','employer','ledger')),
  sender_id    uuid,
  body         text not null check (char_length(body) between 1 and 4000),
  read_at      timestamptz,
  created_at   timestamptz not null default now()
);

create index if not exists messages_application_idx on public.messages (application_id, created_at);

-- ---------------------------------------------------------------------
-- Email capture (newsletter, team alerts, beach votes, and similar lists)
-- ---------------------------------------------------------------------
create table if not exists public.subscribers (
  id          uuid primary key default gen_random_uuid(),
  email       text not null check (email ~ '^[^@\s]+@[^@\s]+\.[^@\s]+$' and char_length(email) <= 160),
  kind        text not null check (char_length(kind) between 1 and 60),
  extra       text not null default '',
  source      text not null default 'caribbeanledger.com',
  created_at  timestamptz not null default now(),
  unique (email, kind)
);

create or replace function public.subscribers_normalise()
returns trigger
language plpgsql
as $$
begin
  new.email := lower(trim(new.email));
  return new;
end;
$$;

drop trigger if exists subscribers_normalise on public.subscribers;
create trigger subscribers_normalise before insert on public.subscribers
  for each row execute function public.subscribers_normalise();

-- ---------------------------------------------------------------------
-- Outgoing email. The database writes here; a worker sends and marks rows.
-- ---------------------------------------------------------------------
create table if not exists public.notification_outbox (
  id          bigint generated always as identity primary key,
  kind        text not null,
  to_address  text not null,
  reply_to    text,
  subject     text not null,
  body        text not null,
  payload     jsonb not null default '{}'::jsonb,
  status      text not null default 'queued' check (status in ('queued','sent','failed')),
  attempts    integer not null default 0,
  last_error  text,
  created_at  timestamptz not null default now(),
  sent_at     timestamptz
);

create index if not exists notification_outbox_queue_idx on public.notification_outbox (status, created_at);

-- ---------------------------------------------------------------------
-- Audit trail: every status change to a role is recorded.
-- ---------------------------------------------------------------------
create table if not exists public.audit_log (
  id          bigint generated always as identity primary key,
  actor       text,
  action      text not null,
  entity      text not null,
  entity_id   text not null,
  detail      jsonb not null default '{}'::jsonb,
  created_at  timestamptz not null default now()
);

create index if not exists audit_log_entity_idx on public.audit_log (entity, entity_id, created_at);

-- ---------------------------------------------------------------------
-- Triggers: email on new submission, audit on status change
-- ---------------------------------------------------------------------
create or replace function public.jobs_queue_review_email()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
declare
  inbox text;
  details text;
begin
  select value into inbox from public.app_settings where key = 'review_inbox';
  inbox := coalesce(inbox, 'careers@caribbeanledger.com');

  details := concat_ws(E'\n',
    'Reference: '         || new.reference,
    'Role: '              || new.title,
    'Employer: '          || new.employer,
    'Location: '          || new.loc,
    'Sector: '            || new.sector,
    'Level: '             || new.tier,
    'Job type: '          || new.job_type,
    'Pay shown: '         || coalesce(new.salary, 'Not provided'),
    'Closing date: '      || coalesce(new.closing_date::text, 'Not provided'),
    'Submitted by: '      || new.submitted_by,
    'Contact name: '      || coalesce(new.contact_name, 'Not provided'),
    'How candidates apply: ' || coalesce(new.how_to_apply, 'Not provided'),
    '',
    'Role overview:',
    new.summary,
    '',
    'Key responsibilities:',
    coalesce(new.responsibilities, 'Not provided'),
    '',
    'Requirements:',
    coalesce(new.requirements, 'Not provided'),
    '',
    'To approve, set status to approved for this reference in the jobs table.',
    'Reply to this email to reach the employer.');

  insert into public.notification_outbox (kind, to_address, reply_to, subject, body, payload)
  values (
    'role_submitted',
    inbox,
    new.submitted_by,
    'Role for review: ' || new.title || ' at ' || new.employer || ' (' || new.reference || ')',
    'A new role has been submitted for review on the Caribbean Ledger Jobs Board.' || E'\n\n' || details,
    jsonb_build_object('job_id', new.id, 'reference', new.reference)
  );
  return new;
end;
$$;

drop trigger if exists jobs_review_email on public.jobs;
create trigger jobs_review_email after insert on public.jobs
  for each row when (new.status = 'pending')
  execute function public.jobs_queue_review_email();

create or replace function public.jobs_audit_status()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
begin
  if tg_op = 'INSERT' then
    insert into public.audit_log (actor, action, entity, entity_id, detail)
    values (null, 'submitted', 'job', new.id::text, jsonb_build_object('status', new.status, 'reference', new.reference));
  elsif new.status is distinct from old.status then
    insert into public.audit_log (actor, action, entity, entity_id, detail)
    values (coalesce(new.reviewed_by, 'system'), 'status_changed', 'job', new.id::text,
            jsonb_build_object('from', old.status, 'to', new.status, 'reference', new.reference));
  end if;
  return new;
end;
$$;

drop trigger if exists jobs_audit on public.jobs;
create trigger jobs_audit after insert or update on public.jobs
  for each row execute function public.jobs_audit_status();
