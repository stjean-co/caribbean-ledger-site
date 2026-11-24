-- =====================================================================
-- Caribbean Ledger: job posting fees
--
-- Employers pay a one-time fee for each job posting (Stripe Checkout in
-- payment mode). A role is paid when the webhook says so, and it can be
-- approved only after payment. Run after 001 to 006. Safe to run more than once.
-- =====================================================================

alter table public.jobs add column if not exists payment_status text not null default 'unpaid';
alter table public.jobs add column if not exists stripe_session_id text;
alter table public.jobs add column if not exists paid_at timestamptz;

do $$ begin
  alter table public.jobs add constraint jobs_payment_status_check
    check (payment_status in ('unpaid','paid','refunded'));
exception when duplicate_object then null;
end $$;

create index if not exists jobs_stripe_session_idx on public.jobs (stripe_session_id);

-- Roles that already exist were not sold through checkout (imports and
-- Ledger-entered roles, and every role already approved), so they count as paid.
update public.jobs
   set payment_status = 'paid', paid_at = coalesce(paid_at, created_at)
 where payment_status = 'unpaid'
   and (source <> 'web' or status in ('approved','closed'));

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

-- Payment status is written only by the server (service role). Nothing public can change it.
revoke update (payment_status, stripe_session_id, paid_at) on public.jobs from anon, authenticated;
