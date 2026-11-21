-- =====================================================================
-- Caribbean Ledger: payments and plan access (Stripe-ready)
-- Run after 001 to 004. Safe to run more than once.
--
-- subscriptions is the single source of truth for a member's plan.
-- Rows are written only by the server (the stripe-webhook and
-- create-checkout Edge Functions, which use the service role, or by the
-- Ledger in the SQL editor for a manual grant). Members can read their own
-- row and nothing else. The site asks app_current_plan() which plan applies.
-- =====================================================================

create table if not exists public.subscriptions (
  user_id                  uuid primary key,
  plan                     text not null default 'free'
                             check (plan in ('free','plus','premium','pro')),
  period                   text check (period is null or period in ('monthly','annual')),
  status                   text not null default 'inactive'
                             check (status in ('inactive','trialing','active','past_due','canceled')),
  provider                 text not null default 'manual' check (provider in ('manual','stripe')),
  provider_customer_id     text check (provider_customer_id is null or char_length(provider_customer_id) <= 120),
  provider_subscription_id text unique check (provider_subscription_id is null or char_length(provider_subscription_id) <= 120),
  seats                    integer check (seats is null or seats >= 0),
  current_period_end       timestamptz,
  created_at               timestamptz not null default now(),
  updated_at               timestamptz not null default now()
);

drop trigger if exists subscriptions_touch on public.subscriptions;
create trigger subscriptions_touch before update on public.subscriptions
  for each row execute function public.app_touch_updated_at();

alter table public.subscriptions enable row level security;
revoke all on public.subscriptions from anon, authenticated;
grant select on public.subscriptions to authenticated;

drop policy if exists "subscription owner read" on public.subscriptions;
create policy "subscription owner read" on public.subscriptions
  for select to authenticated
  using (user_id = public.app_current_user_id());

-- The plan that applies right now. A paid plan counts only while its status
-- is active or trialing and its period has not ended. Anyone else is Free.
create or replace function public.app_current_plan()
returns text
language sql
stable
security definer
set search_path = public
as $$
  select coalesce(
    (select case
              when s.status in ('active','trialing')
               and (s.current_period_end is null or s.current_period_end > now())
              then s.plan
              else 'free'
            end
       from public.subscriptions s
      where s.user_id = public.app_current_user_id()),
    'free')
$$;

grant execute on function public.app_current_plan() to authenticated;
