-- 014: confidential executive listings.
-- An employer can ask the Ledger to keep its name off the public listing.
-- The real name is still stored on the job row, so the Ledger reviewer and the
-- employer keep full access through their existing policies. Only the public
-- view changes: anonymous and signed-in visitors see a neutral label instead.
--
-- Run after 002_access.sql (which created jobs_public).

alter table public.jobs
  add column if not exists confidential boolean not null default false;

drop view if exists public.jobs_public;
create view public.jobs_public as
  select id, reference,
         title,
         case when confidential then 'Confidential executive search' else employer end as employer,
         loc, sector, tier, job_type,
         salary, salary_min, salary_max, salary_currency, salary_period,
         summary, responsibilities, requirements, how_to_apply, closing_date,
         quick_apply, featured, posted_at
  from public.jobs
  where status = 'approved';

grant select on public.jobs_public to anon, authenticated;
