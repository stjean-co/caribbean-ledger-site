-- =====================================================================
-- Caribbean Ledger: portal additions (seeker profile fields, employer
-- membership, reviewer role, employer inbox, applicant profiles).
-- Run after 001_schema.sql and 002_access.sql. Safe to run more than once.
-- =====================================================================

-- ---------------------------------------------------------------------
-- Seeker profile: the fields the careers profile form collects
-- ---------------------------------------------------------------------
alter table public.profiles add column if not exists years text
  check (years is null or char_length(years) <= 40);
alter table public.profiles add column if not exists sectors text
  check (sectors is null or char_length(sectors) <= 400);
alter table public.profiles add column if not exists summary text
  check (summary is null or char_length(summary) <= 2000);
alter table public.profiles add column if not exists link text
  check (link is null or char_length(link) <= 300);
-- The CV pasted into the profile. Private to the owner, and shown to an employer
-- only to the applicants of that employer's roles (see the policies below).
alter table public.profiles add column if not exists cv_text text
  check (cv_text is null or char_length(cv_text) <= 20000);

-- ---------------------------------------------------------------------
-- Employer membership and reviewer (admin) roles
-- Memberships and admins are granted by the Ledger, through the table editor
-- or the service role. Nothing in the public site can add itself to either list.
-- ---------------------------------------------------------------------
create table if not exists public.employer_members (
  employer_id  uuid not null references public.employers(id) on delete cascade,
  user_id      uuid not null,
  role         text not null default 'editor' check (role in ('owner','editor','viewer')),
  created_at   timestamptz not null default now(),
  primary key (employer_id, user_id)
);

create index if not exists employer_members_user_idx on public.employer_members (user_id);

create table if not exists public.app_admins (
  user_id     uuid primary key,
  created_at  timestamptz not null default now()
);

-- ---------------------------------------------------------------------
-- Helpers. Security definer so policies can check membership without the
-- caller needing direct read access to the underlying tables.
-- ---------------------------------------------------------------------
create or replace function public.app_is_admin()
returns boolean
language sql
stable
security definer
set search_path = public
as $$
  select exists (select 1 from public.app_admins where user_id = public.app_current_user_id())
$$;

create or replace function public.app_is_employer_member(p_employer uuid)
returns boolean
language sql
stable
security definer
set search_path = public
as $$
  select p_employer is not null and exists (
    select 1 from public.employer_members
     where employer_id = p_employer and user_id = public.app_current_user_id())
$$;

create or replace function public.app_job_employer(p_job uuid)
returns uuid
language sql
stable
security definer
set search_path = public
as $$
  select employer_id from public.jobs where id = p_job
$$;

create or replace function public.app_application_employer(p_app uuid)
returns uuid
language sql
stable
security definer
set search_path = public
as $$
  select j.employer_id
    from public.job_applications a
    join public.jobs j on j.id = a.job_id
   where a.id = p_app
$$;

create or replace function public.app_employer_can_read_profile(p_user uuid)
returns boolean
language sql
stable
security definer
set search_path = public
as $$
  select exists (
    select 1
      from public.job_applications a
     where a.user_id = p_user
       and public.app_is_employer_member(public.app_job_employer(a.job_id)))
$$;

grant execute on function public.app_is_admin() to authenticated;
grant execute on function public.app_is_employer_member(uuid) to authenticated;
grant execute on function public.app_job_employer(uuid) to authenticated;
grant execute on function public.app_application_employer(uuid) to authenticated;
grant execute on function public.app_employer_can_read_profile(uuid) to authenticated;

-- ---------------------------------------------------------------------
-- employer_members: a member can see their own memberships
-- ---------------------------------------------------------------------
alter table public.employer_members enable row level security;
revoke all on public.employer_members from anon, authenticated;

drop policy if exists "member reads own memberships" on public.employer_members;
create policy "member reads own memberships" on public.employer_members
  for select to authenticated
  using (user_id = public.app_current_user_id());

grant select on public.employer_members to authenticated;

-- app_admins: no public access at all.
alter table public.app_admins enable row level security;
revoke all on public.app_admins from anon, authenticated;

-- ---------------------------------------------------------------------
-- employers: members read their own organisation
-- ---------------------------------------------------------------------
drop policy if exists "member reads own employer" on public.employers;
create policy "member reads own employer" on public.employers
  for select to authenticated
  using (public.app_is_employer_member(id));

grant select on public.employers to authenticated;

-- ---------------------------------------------------------------------
-- jobs: employers see every role of their organisation (including pending ones).
-- Reviewers can read all roles, and approve, reject, or feature them.
-- ---------------------------------------------------------------------
drop policy if exists "employer reads own jobs" on public.jobs;
create policy "employer reads own jobs" on public.jobs
  for select to authenticated
  using (public.app_is_employer_member(employer_id));

drop policy if exists "reviewer reads jobs" on public.jobs;
create policy "reviewer reads jobs" on public.jobs
  for select to authenticated
  using (public.app_is_admin());

drop policy if exists "reviewer updates jobs" on public.jobs;
create policy "reviewer updates jobs" on public.jobs
  for update to authenticated
  using (public.app_is_admin())
  with check (public.app_is_admin());

grant select on public.jobs to authenticated;
grant update (status, reviewed_by, reviewed_at, posted_at, reject_reason, featured)
  on public.jobs to authenticated;

-- ---------------------------------------------------------------------
-- job_applications: employers read and progress applications to their roles.
-- ---------------------------------------------------------------------
drop policy if exists "employer reads applications" on public.job_applications;
create policy "employer reads applications" on public.job_applications
  for select to authenticated
  using (public.app_is_employer_member(public.app_job_employer(job_id)));

drop policy if exists "reviewer reads applications" on public.job_applications;
create policy "reviewer reads applications" on public.job_applications
  for select to authenticated
  using (public.app_is_admin());

drop policy if exists "employer progresses applications" on public.job_applications;
create policy "employer progresses applications" on public.job_applications
  for update to authenticated
  using (public.app_is_employer_member(public.app_job_employer(job_id)))
  with check (
    status in ('viewed','shortlisted','declined')
    and public.app_is_employer_member(public.app_job_employer(job_id)));

-- ---------------------------------------------------------------------
-- profiles: employers can read the profile of anyone who applied to their roles
-- ---------------------------------------------------------------------
drop policy if exists "employer reads applicant profile" on public.profiles;
create policy "employer reads applicant profile" on public.profiles
  for select to authenticated
  using (public.app_employer_can_read_profile(user_id));

-- ---------------------------------------------------------------------
-- messages: a thread has a seeker, the employer's members, and the Ledger.
-- ---------------------------------------------------------------------
drop policy if exists "employer reads thread" on public.messages;
create policy "employer reads thread" on public.messages
  for select to authenticated
  using (public.app_is_employer_member(public.app_application_employer(application_id)));

drop policy if exists "employer writes thread" on public.messages;
create policy "employer writes thread" on public.messages
  for insert to authenticated
  with check (
    sender_role = 'employer'
    and sender_id = public.app_current_user_id()
    and public.app_is_employer_member(public.app_application_employer(application_id)));

drop policy if exists "reviewer reads messages" on public.messages;
create policy "reviewer reads messages" on public.messages
  for select to authenticated
  using (public.app_is_admin());

drop policy if exists "reviewer writes thread" on public.messages;
create policy "reviewer writes thread" on public.messages
  for insert to authenticated
  with check (
    sender_role = 'ledger'
    and sender_id = public.app_current_user_id()
    and public.app_is_admin());

-- ---------------------------------------------------------------------
-- Résumé files: the file lives in object storage. The profile keeps the
-- pointer (resume_key). Storage policies are in db/supabase/005_resume_storage.sql.
-- ---------------------------------------------------------------------
