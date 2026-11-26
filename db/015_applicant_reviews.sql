-- 015: applicant ratings and private notes for employers.
-- Employers on a role can rate an applicant from 1 to 5 and keep a private note.
-- Seekers never see these rows. The Ledger reviewers can read them for support.
--
-- Run after 003_portal.sql (it uses app_is_employer_member, app_job_employer and app_is_admin).

create table if not exists public.application_reviews (
  application_id  uuid primary key references public.job_applications(id) on delete cascade,
  rating          smallint check (rating is null or rating between 1 and 5),
  note            text check (note is null or char_length(note) <= 2000),
  updated_by      uuid not null default public.app_current_user_id(),
  created_at      timestamptz not null default now(),
  updated_at      timestamptz not null default now()
);

drop trigger if exists application_reviews_touch on public.application_reviews;
create trigger application_reviews_touch before update on public.application_reviews
  for each row execute function public.app_touch_updated_at();

alter table public.application_reviews enable row level security;

drop policy if exists "employer reads reviews" on public.application_reviews;
create policy "employer reads reviews" on public.application_reviews
  for select to authenticated
  using (public.app_is_employer_member(public.app_job_employer(
           (select a.job_id from public.job_applications a where a.id = application_id))));

drop policy if exists "reviewer reads reviews" on public.application_reviews;
create policy "reviewer reads reviews" on public.application_reviews
  for select to authenticated
  using (public.app_is_admin());

drop policy if exists "employer writes reviews" on public.application_reviews;
create policy "employer writes reviews" on public.application_reviews
  for insert to authenticated
  with check (
    updated_by = public.app_current_user_id()
    and public.app_is_employer_member(public.app_job_employer(
          (select a.job_id from public.job_applications a where a.id = application_id))));

drop policy if exists "employer updates reviews" on public.application_reviews;
create policy "employer updates reviews" on public.application_reviews
  for update to authenticated
  using (public.app_is_employer_member(public.app_job_employer(
           (select a.job_id from public.job_applications a where a.id = application_id))))
  with check (
    updated_by = public.app_current_user_id()
    and public.app_is_employer_member(public.app_job_employer(
          (select a.job_id from public.job_applications a where a.id = application_id))));

revoke all on public.application_reviews from anon;
grant select, insert, update on public.application_reviews to authenticated;
