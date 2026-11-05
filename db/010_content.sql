-- =====================================================================
-- Caribbean Ledger: news content (articles, photos, breaking items)
-- Plain PostgreSQL 14 or later. Run after 001_schema.sql and 003_portal.sql.
-- Safe to run more than once. Nothing here depends on a hosting vendor.
--
-- Rules used throughout (same as 001_schema.sql):
--   1. Photos are files in a storage bucket. Rows only hold their path.
--      No image data is ever stored inside an article row or a web page.
--   2. Every change to an article is kept as a version, and every change
--      is written to audit_log.
--   3. Readers see published rows only. Editors (app_is_admin) see and
--      change everything.
-- =====================================================================

-- ---------------------------------------------------------------------
-- Photos: one row per unique image file (deduplicated by SHA-256)
-- ---------------------------------------------------------------------
create table if not exists public.media_assets (
  id           uuid primary key default gen_random_uuid(),
  sha256       text not null unique check (sha256 ~ '^[0-9a-f]{64}$'),
  storage_path text not null unique,
  mime_type    text not null check (mime_type in ('image/jpeg', 'image/png', 'image/gif', 'image/webp')),
  byte_size    integer not null check (byte_size > 0),
  width        integer check (width is null or width > 0),
  height       integer check (height is null or height > 0),
  credit       text,
  created_at   timestamptz not null default now()
);

-- Photos live in a public storage bucket. Skipped quietly where the
-- storage schema does not exist (plain PostgreSQL).
do $$
begin
  if exists (select 1 from information_schema.tables
             where table_schema = 'storage' and table_name = 'buckets') then
    insert into storage.buckets (id, name, public)
    values ('news-photos', 'news-photos', true)
    on conflict (id) do nothing;
  end if;
end $$;

-- ---------------------------------------------------------------------
-- Articles
-- ---------------------------------------------------------------------
create table if not exists public.articles (
  id            text primary key check (id ~ '^[a-z0-9][a-z0-9_-]{1,120}$'),
  kind          text not null check (kind in (
                  'desk', 'sub', 'island', 'lens', 'focus', 'signed', 'globallens',
                  'feature', 'climate', 'global', 'report', 'article',
                  'island-in-focus', 'island-report', 'lime')),
  section       text,
  subsection    text,
  eyebrow       text,
  headline      text not null check (char_length(headline) between 5 and 300),
  standfirst    text,
  byline        text,
  filed_on      date,
  filed_label   text,
  words         integer check (words is null or words >= 0),
  body          jsonb not null default '[]'::jsonb check (jsonb_typeof(body) = 'array'),
  body_text     text not null default '',
  hero_media_id uuid references public.media_assets (id) on delete set null,
  hero_alt      text,
  cover_caption text,
  credit        text,
  sources       text,
  island        text,
  series        text,
  series_key    text,
  pillar        text,
  pin_lead      text,
  section_lead  text,
  result        text,
  audio_url     text,
  audio_note    text,
  all_islands   boolean not null default false,
  big_read      boolean not null default false,
  front         boolean not null default false,
  status        text not null default 'draft' check (status in ('draft', 'published', 'archived')),
  published_at  timestamptz,
  created_at    timestamptz not null default now(),
  updated_at    timestamptz not null default now(),
  constraint articles_published_has_date check (status <> 'published' or published_at is not null)
);

create index if not exists articles_status_filed_idx on public.articles (status, filed_on desc nulls last);
create index if not exists articles_section_idx      on public.articles (section, filed_on desc nulls last);
create index if not exists articles_kind_idx         on public.articles (kind);
create index if not exists articles_series_idx       on public.articles (series_key) where series_key is not null;
create index if not exists articles_hero_idx         on public.articles (hero_media_id);

drop trigger if exists articles_touch on public.articles;
create trigger articles_touch
  before update on public.articles
  for each row execute function public.app_touch_updated_at();

-- ---------------------------------------------------------------------
-- Version history and audit trail
-- ---------------------------------------------------------------------
create table if not exists public.article_versions (
  id          bigint generated always as identity primary key,
  article_id  text not null references public.articles (id) on delete cascade,
  snapshot    jsonb not null,
  changed_by  uuid,
  changed_at  timestamptz not null default now()
);

create index if not exists article_versions_article_idx on public.article_versions (article_id, changed_at desc);

create or replace function public.articles_history()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
declare
  v_actor uuid := public.app_current_user_id();
begin
  if tg_op = 'UPDATE' then
    insert into public.article_versions (article_id, snapshot, changed_by)
    values (old.id, to_jsonb(old), v_actor);
    insert into public.audit_log (actor, action, entity, entity_id, detail)
    values (coalesce(v_actor::text, 'system'), 'update', 'article', new.id,
            jsonb_build_object('status', new.status));
    return new;
  elsif tg_op = 'INSERT' then
    insert into public.audit_log (actor, action, entity, entity_id, detail)
    values (coalesce(v_actor::text, 'system'), 'insert', 'article', new.id,
            jsonb_build_object('status', new.status));
    return new;
  else
    insert into public.audit_log (actor, action, entity, entity_id, detail)
    values (coalesce(v_actor::text, 'system'), 'delete', 'article', old.id,
            jsonb_build_object('status', old.status));
    return old;
  end if;
end;
$$;

drop trigger if exists articles_history on public.articles;
create trigger articles_history
  after insert or update or delete on public.articles
  for each row execute function public.articles_history();

-- ---------------------------------------------------------------------
-- Breaking strip
-- ---------------------------------------------------------------------
create table if not exists public.breaking_items (
  id          text primary key check (id ~ '^[a-z0-9][a-z0-9_-]{1,120}$'),
  headline    text not null check (char_length(headline) between 5 and 300),
  standfirst  text,
  link        text,
  when_label  text,
  status      text not null default 'published' check (status in ('draft', 'published', 'archived')),
  created_at  timestamptz not null default now(),
  updated_at  timestamptz not null default now()
);

drop trigger if exists breaking_touch on public.breaking_items;
create trigger breaking_touch
  before update on public.breaking_items
  for each row execute function public.app_touch_updated_at();

-- ---------------------------------------------------------------------
-- Row-level security: readers see published content, editors see all
-- ---------------------------------------------------------------------
alter table public.media_assets     enable row level security;
alter table public.articles         enable row level security;
alter table public.article_versions enable row level security;
alter table public.breaking_items   enable row level security;

drop policy if exists media_public_read on public.media_assets;
create policy media_public_read on public.media_assets
  for select using (true);

drop policy if exists media_editor_write on public.media_assets;
create policy media_editor_write on public.media_assets
  for all using (public.app_is_admin()) with check (public.app_is_admin());

drop policy if exists articles_public_read on public.articles;
create policy articles_public_read on public.articles
  for select using (status = 'published');

drop policy if exists articles_editor_write on public.articles;
create policy articles_editor_write on public.articles
  for all using (public.app_is_admin()) with check (public.app_is_admin());

drop policy if exists versions_editor_read on public.article_versions;
create policy versions_editor_read on public.article_versions
  for select using (public.app_is_admin());

drop policy if exists breaking_public_read on public.breaking_items;
create policy breaking_public_read on public.breaking_items
  for select using (status = 'published');

drop policy if exists breaking_editor_write on public.breaking_items;
create policy breaking_editor_write on public.breaking_items
  for all using (public.app_is_admin()) with check (public.app_is_admin());
