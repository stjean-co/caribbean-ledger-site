-- Daily market history for the Markets Data page. Run once in the Supabase SQL Editor (project caribbean-ledger).
create table if not exists public.market_quotes (
  series_key text not null,
  as_of date not null,
  value numeric not null,
  label text,
  market text,
  category text,
  change_pct numeric,
  change_abs numeric,
  source text,
  status text,
  feed_date date,
  created_at timestamptz not null default now(),
  primary key (series_key, as_of)
);
alter table public.market_quotes enable row level security;
drop policy if exists market_quotes_public_read on public.market_quotes;
create policy market_quotes_public_read on public.market_quotes for select to anon, authenticated using (true);
create index if not exists market_quotes_as_of_idx on public.market_quotes (as_of desc);
