-- 013_member_ledger.sql
-- One saved My Ledger 360 workspace per member account.
-- Each signed-in member reads and writes only their own row.

create table if not exists public.member_ledger (
  user_id    uuid primary key references auth.users(id) on delete cascade,
  data       jsonb not null default '{}'::jsonb,
  updated_at timestamptz not null default now()
);

alter table public.member_ledger enable row level security;

drop policy if exists "member_ledger_select_own" on public.member_ledger;
create policy "member_ledger_select_own" on public.member_ledger
  for select to authenticated
  using (auth.uid() = user_id);

drop policy if exists "member_ledger_insert_own" on public.member_ledger;
create policy "member_ledger_insert_own" on public.member_ledger
  for insert to authenticated
  with check (auth.uid() = user_id);

drop policy if exists "member_ledger_update_own" on public.member_ledger;
create policy "member_ledger_update_own" on public.member_ledger
  for update to authenticated
  using (auth.uid() = user_id)
  with check (auth.uid() = user_id);

revoke all on public.member_ledger from anon;
grant select, insert, update on public.member_ledger to authenticated;
