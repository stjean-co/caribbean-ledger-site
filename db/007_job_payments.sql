-- =====================================================================
-- Caribbean Ledger: job posting fees and listing length
--
-- Employers choose a listing length and pay a one-time fee for it
-- (Stripe Checkout in payment mode):
--   7 days US$100, 14 days US$125, 30 days US$250, 45 days US$275, 60 days US$300.
-- A role is paid when the webhook says so, can be approved only after payment,
-- and drops off the public board when its listing expires.
-- Run after 001 to 006. Safe to run more than once.
-- =====================================================================

alter table public.jobs add column if not exists payment_status text not null default 'unpaid';
alter table public.jobs add column if not exists stripe_session_id text;
alter table public.jobs add column if not exists paid_at timestamptz;
alter table public.jobs add column if not exists listing_days integer;
alter table public.jobs add column if not exists expires_at timestamptz;

do $$ begin
  alter table public.jobs add constraint jobs_payment_status_check
    check (payment_status in ('unpaid','paid','refunded'));
exception when duplicate_object then null;
end $$;

do $$ begin
  alter table public.jobs add constraint jobs_listing_days_check
    check (listing_days in (7,14,30,45,60));
exception when duplicate_object then null;
end $$;

create index if not exists jobs_stripe_session_idx on public.jobs (stripe_session_id);
create index if not exists jobs_expires_idx on public.jobs (expires_at);

-- Roles that already exist were not sold through checkout (imports and
-- Ledger-entered roles, and every role already approved), so they count as paid.
update public.jobs
   set payment_status = 'paid', paid_at = coalesce(paid_at, created_at)
 where payment_status = 'unpaid'
   and (source <> 'web' or status in ('approved','closed'));

-- Web roles waiting for payment that were submitted before listing lengths existed get the 30-day default.
update public.jobs
   set listing_days = 30
 where listing_days is null
   and payment_status = 'unpaid'
   and source = 'web';

-- A role cannot be approved until its fee is paid.
create or replace function public.jobs_require_payment()
returns trigger language plpgsql as $$
begin
  if new.status = 'approved' and new.payment_status <> 'paid' then
    raise exception 'A role can be approved only after its posting fee is paid (reference %)', new.reference;
  end if;
  return new;
end $$;

drop trigger if exists jobs_require_payment on public.jobs;
create trigger jobs_require_payment
  before insert or update of status, payment_status on public.jobs
  for each row execute function public.jobs_require_payment();

-- Public board: approved roles whose listing has not expired.
-- Roles with no expiry date (imported or Ledger-entered) stay listed.
drop view if exists public.jobs_public;
create view public.jobs_public as
  select id, reference, title, employer, loc, sector, tier, job_type,
         salary, salary_min, salary_max, salary_currency, salary_period,
         summary, responsibilities, requirements, how_to_apply, closing_date,
         quick_apply, featured, posted_at
  from public.jobs
  where status = 'approved'
    and (expires_at is null or expires_at > now());

grant select on public.jobs_public to anon, authenticated;

-- Payment, expiry and listing length are written only by the server (service role).
revoke update (payment_status, stripe_session_id, paid_at, expires_at, listing_days)
  on public.jobs from anon, authenticated;
