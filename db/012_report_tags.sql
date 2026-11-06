-- =====================================================================
-- Caribbean Ledger: tag reports apart from articles
-- Run after 010_content.sql. Safe to run more than once.
--
-- A report is an investigation (for example, the Ledger Investigations desk).
-- Every existing row stays an article until it is tagged. Readers can filter
-- on format; nothing is removed or renamed.
-- =====================================================================

alter table public.articles
  add column if not exists format text not null default 'article';

do $$
begin
  if not exists (select 1 from pg_constraint where conname = 'articles_format_check') then
    alter table public.articles
      add constraint articles_format_check check (format in ('article', 'report'));
  end if;
end $$;

-- Pillar rule: anything filed to the Ledger Investigations pillar is a report.
update public.articles
   set format = 'report'
 where section = 'Ledger Investigations'
   and format <> 'report';

create index if not exists articles_format_idx
  on public.articles (format, status, filed_on desc nulls last);
