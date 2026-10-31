-- =====================================================================
-- Caribbean Ledger: who may read and write what
-- Run after 001_schema.sql. Safe to run more than once.
--
-- The two roles below are the names PostgREST (and Supabase) use:
--   anon           a visitor who has not signed in
--   authenticated  a signed-in seeker or employer
-- Elsewhere, create them as NOLOGIN roles and point PostgREST at them.
--
-- Supabase gives these roles full access to new tables by default. So this
-- file first removes all access from every app table, then grants back only
-- what each table needs. Anything not granted here is closed.
-- =====================================================================

do $$
begin
  if not exists (select 1 from pg_roles where rolname = 'anon') then
    create role anon nologin;
  end if;
  if not exists (select 1 from pg_roles where rolname = 'authenticated') then
    create role authenticated nologin;
  end if;
end
$$;

grant usage on schema public to anon, authenticated;

-- Start from nothing for each app table.
revoke all on public.employers, public.jobs, public.profiles, public.saved_jobs,
              public.job_alerts, public.job_applications, public.messages,
              public.subscribers, public.notification_outbox, public.audit_log,
              public.app_settings
  from anon, authenticated;

-- Helper functions. Policies call them, so the signed-in role needs execute.
grant execute on function public.app_current_user_id() to anon, authenticated;

create or replace function public.job_is_open(p_job uuid)
returns boolean
language sql
stable
security definer
set search_path = public
as $$
  select exists (select 1 from public.jobs where id = p_job and status = 'approved')
$$;

grant execute on function public.job_is_open(uuid) to anon, authenticated;

-- Trigger functions are never called over the API, so nobody may run them directly.
revoke execute on function public.jobs_queue_review_email() from public, anon, authenticated;
revoke execute on function public.jobs_audit_status() from public, anon, authenticated;
revoke execute on function public.subscribers_normalise() from public, anon, authenticated;
revoke execute on function public.app_touch_updated_at() from public, anon, authenticated;

-- ---------------------------------------------------------------------
-- Roles: anyone may submit, only the Ledger may approve
-- ---------------------------------------------------------------------
alter table public.jobs enable row level security;

drop policy if exists "submit pending role" on public.jobs;
create policy "submit pending role" on public.jobs
  for insert to anon, authenticated
  with check (
    status = 'pending'
    and posted_at is null
    and reviewed_by is null
    and reviewed_at is null
    and featured = false
    and source = 'web'
    and authorized_at is not null
    and submitted_by ~ '^[^@\s]+@[^@\s]+\.[^@\s]+$'
  );

grant insert on public.jobs to anon, authenticated;

-- Public reads go through this view. It shows approved roles only and never
-- shows the submitter's email or contact name.
drop view if exists public.jobs_public;
create view public.jobs_public as
  select id, reference, title, employer, loc, sector, tier, job_type,
         salary, salary_min, salary_max, salary_currency, salary_period,
         summary, responsibilities, requirements, how_to_apply, closing_date,
         quick_apply, featured, posted_at
  from public.jobs
  where status = 'approved';

grant select on public.jobs_public to anon, authenticated;

-- ---------------------------------------------------------------------
-- Email capture: anyone may add an address, nobody may read the list
-- ---------------------------------------------------------------------
alter table public.subscribers enable row level security;

drop policy if exists "add subscriber" on public.subscribers;
create policy "add subscriber" on public.subscribers
  for insert to anon, authenticated
  with check (true);

grant insert on public.subscribers to anon, authenticated;

-- ---------------------------------------------------------------------
-- Seeker profile: owner only
-- ---------------------------------------------------------------------
alter table public.profiles enable row level security;

drop policy if exists "profile owner read" on public.profiles;
create policy "profile owner read" on public.profiles
  for select to authenticated using (user_id = public.app_current_user_id());

drop policy if exists "profile owner insert" on public.profiles;
create policy "profile owner insert" on public.profiles
  for insert to authenticated with check (user_id = public.app_current_user_id());

drop policy if exists "profile owner update" on public.profiles;
create policy "profile owner update" on public.profiles
  for update to authenticated
  using (user_id = public.app_current_user_id())
  with check (user_id = public.app_current_user_id());

grant select, insert, update on public.profiles to authenticated;

-- ---------------------------------------------------------------------
-- Saved roles and job alerts: owner only
-- ---------------------------------------------------------------------
alter table public.saved_jobs enable row level security;

drop policy if exists "saved owner all" on public.saved_jobs;
create policy "saved owner all" on public.saved_jobs
  for all to authenticated
  using (user_id = public.app_current_user_id())
  with check (user_id = public.app_current_user_id() and public.job_is_open(job_id));

grant select, insert, delete on public.saved_jobs to authenticated;

alter table public.job_alerts enable row level security;

drop policy if exists "alerts owner all" on public.job_alerts;
create policy "alerts owner all" on public.job_alerts
  for all to authenticated
  using (user_id = public.app_current_user_id())
  with check (user_id = public.app_current_user_id());

grant select, insert, update, delete on public.job_alerts to authenticated;

-- ---------------------------------------------------------------------
-- Applications: a seeker applies to an open role and can see and withdraw their own
-- ---------------------------------------------------------------------
alter table public.job_applications enable row level security;

drop policy if exists "apply as self" on public.job_applications;
create policy "apply as self" on public.job_applications
  for insert to authenticated
  with check (user_id = public.app_current_user_id() and public.job_is_open(job_id));

drop policy if exists "applications owner read" on public.job_applications;
create policy "applications owner read" on public.job_applications
  for select to authenticated
  using (user_id = public.app_current_user_id());

drop policy if exists "withdraw own application" on public.job_applications;
create policy "withdraw own application" on public.job_applications
  for update to authenticated
  using (user_id = public.app_current_user_id())
  with check (user_id = public.app_current_user_id() and status = 'withdrawn');

grant select, insert on public.job_applications to authenticated;
grant update (status) on public.job_applications to authenticated;

-- ---------------------------------------------------------------------
-- Messages: visible to the seeker on their own application. Employers and
-- the Ledger will post through a server function once that is built.
-- ---------------------------------------------------------------------
alter table public.messages enable row level security;

drop policy if exists "messages owner read" on public.messages;
create policy "messages owner read" on public.messages
  for select to authenticated
  using (exists (
    select 1 from public.job_applications a
    where a.id = messages.application_id and a.user_id = public.app_current_user_id()));

drop policy if exists "seeker writes own thread" on public.messages;
create policy "seeker writes own thread" on public.messages
  for insert to authenticated
  with check (
    sender_role = 'seeker'
    and sender_id = public.app_current_user_id()
    and exists (
      select 1 from public.job_applications a
      where a.id = messages.application_id and a.user_id = public.app_current_user_id()));

grant select, insert on public.messages to authenticated;

-- ---------------------------------------------------------------------
-- Tables with no public access at all. Only the database owner and the
-- server (service role or worker) can read or write these.
--   employers, notification_outbox, audit_log, app_settings
-- RLS is on so that a future grant cannot open them by accident.
-- ---------------------------------------------------------------------
alter table public.employers enable row level security;
alter table public.notification_outbox enable row level security;
alter table public.audit_log enable row level security;
alter table public.app_settings enable row level security;
