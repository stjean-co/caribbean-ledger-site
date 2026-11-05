-- =====================================================================
-- Caribbean Ledger: full-text search for articles.
-- Run after 010_content.sql. Safe to run more than once.
--
-- Headline outranks standfirst, which outranks byline and body text.
-- The index is kept up to date by the database itself, so no code
-- has to remember to refresh it.
-- =====================================================================

alter table public.articles
  add column if not exists search tsvector
  generated always as (
    setweight(to_tsvector('english', coalesce(headline, '')),   'A') ||
    setweight(to_tsvector('english', coalesce(standfirst, '')), 'B') ||
    setweight(to_tsvector('english', coalesce(byline, '')),     'C') ||
    setweight(to_tsvector('english', coalesce(body_text, '')),  'D')
  ) stored;

create index if not exists articles_search_idx on public.articles using gin (search);

-- Readers can search with plain words, quotes and minus signs:
--   select * from search_articles('hurricane "grenada" -election');
create or replace function public.search_articles(q text, max_results integer default 20)
returns setof public.articles
language sql
stable
security invoker
set search_path = public
as $$
  select a.*
  from public.articles a
  where a.status = 'published'
    and a.search @@ websearch_to_tsquery('english', q)
  order by ts_rank(a.search, websearch_to_tsquery('english', q)) desc,
           a.filed_on desc nulls last
  limit least(greatest(max_results, 1), 100)
$$;
