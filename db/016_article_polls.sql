-- Reader poll for the Dominica election (Hyperpolitics article).
-- Votes are stored once per browser. Readers can see only percentages, never vote counts.

create table if not exists public.article_poll_votes (
  poll_id    text        not null,
  voter_key  text        not null check (char_length(voter_key) between 16 and 64),
  choice     text        not null,
  created_at timestamptz not null default now(),
  primary key (poll_id, voter_key),
  check (poll_id = 'dominica-2026-12-16'),
  check (choice in ('dlp', 'uwp'))
);

alter table public.article_poll_votes enable row level security;

drop policy if exists "readers can vote once" on public.article_poll_votes;
create policy "readers can vote once"
  on public.article_poll_votes
  for insert
  to anon, authenticated
  with check (true);

revoke all on public.article_poll_votes from anon, authenticated;
grant insert on public.article_poll_votes to anon, authenticated;

-- Public view: percentage share per choice only. No counts, no total.
create or replace view public.article_poll_results as
with choices(poll_id, choice) as (
  values ('dominica-2026-12-16', 'dlp'), ('dominica-2026-12-16', 'uwp')
),
counts as (
  select poll_id, choice, count(*) as n
  from public.article_poll_votes
  group by poll_id, choice
),
totals as (
  select poll_id, count(*) as t
  from public.article_poll_votes
  group by poll_id
)
select c.poll_id,
       c.choice,
       case when coalesce(t.t, 0) = 0 then null
            else round(100.0 * coalesce(k.n, 0) / t.t)
       end as pct
from choices c
left join counts k using (poll_id, choice)
left join totals t using (poll_id);

grant select on public.article_poll_results to anon, authenticated;
