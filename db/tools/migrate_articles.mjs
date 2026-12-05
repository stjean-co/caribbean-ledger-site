#!/usr/bin/env node
// Caribbean Ledger: copy stories and breaking items into the live Supabase
// tables (public.articles, public.breaking_items). Built for the table that
// exists now, keyed on legacy_id so re-running updates instead of duplicating.
//
//   node migrate_articles.mjs --src <site folder>            dry run (default)
//   node migrate_articles.mjs --src <site folder> --apply    writes to Supabase
//
// With --apply, set SUPABASE_URL and SUPABASE_SERVICE_KEY in the environment.
// Nothing is sent unless --apply is given.

import fs from 'node:fs';
import path from 'node:path';

const args = process.argv.slice(2);
const arg = (name, fallback) => {
  const i = args.indexOf(name);
  return i >= 0 && args[i + 1] ? args[i + 1] : fallback;
};
const APPLY = args.includes('--apply');
const SRC = arg('--src', '.');
const REPORT = arg('--report', 'migration-report.json');
const CONFLICTS = arg('--conflicts', 'conflicts.json');
const BATCH = 20;

// First file that has a story id wins. Disagreements go to the conflicts file.
const SOURCES = ['articles.json', 'articles_new.json', 'articles-1.json', 'archive.json'];
const KINDS = new Set(['desk', 'sub', 'island', 'lens', 'focus', 'signed', 'globallens',
  'feature', 'climate', 'global', 'report', 'article', 'island-in-focus', 'island-report', 'lime']);
const ID_RE = /^[a-z0-9][a-z0-9_-]{1,120}$/;
const MONTHS = ['january', 'february', 'march', 'april', 'may', 'june', 'july',
  'august', 'september', 'october', 'november', 'december'];

const readJson = (file) => JSON.parse(fs.readFileSync(path.join(SRC, 'content', file), 'utf8'));
const isTrue = (v) => v === true || v === 'True' || v === 'true';
const canonical = (o) => JSON.stringify(o, Object.keys(o).sort());
const str = (v) => (v === undefined || v === null || v === 'None' || v === '') ? null : String(v);

function parseFiled(s) {
  const m = /^([A-Za-z]+) (\d{1,2}), (\d{4})(?:,? .*)?$/.exec(String(s || '').trim());
  if (!m) return null;
  const month = MONTHS.indexOf(m[1].toLowerCase());
  if (month < 0) return null;
  return `${m[3]}-${String(month + 1).padStart(2, '0')}-${m[2].padStart(2, '0')}`;
}

function blocksOf(a) {
  let b = a.blocks;
  if (typeof b === 'string') { try { b = JSON.parse(b); } catch { b = []; } }
  return Array.isArray(b) ? b.filter((x) => x && typeof x === 'object') : [];
}

function toRow(a) {
  const body = blocksOf(a);
  const bodyText = body.map((b) => (typeof b.x === 'string' ? b.x.replace(/<[^>]+>/g, '') : ''))
    .filter(Boolean).join('\n\n');
  const filedOn = parseFiled(a.filed);
  const archived = isTrue(a.archiveOnly);
  const words = Number(a.words);
  return {
    legacy_id: a.id,
    slug: a.id,
    kind: str(a.kind),
    section: str(a.sec),
    subsection: str(a.sub),
    eyebrow: str(a.eyebrow),
    headline: a.headline,
    standfirst: str(a.stand),
    byline: str(a.byline),
    blocks: body,
    body_text: bodyText,
    cover_url: str(a.img),
    words: Number.isInteger(words) && a.words !== '' ? words : null,
    series: str(a.series),
    series_key: str(a.seriesKey),
    is_lead: isTrue(a.bigRead),
    status: archived ? 'archived' : 'published',
    filed_label: str(a.filed),
    filed_on: filedOn,
    published_at: filedOn ? `${filedOn}T00:00:00Z` : null,
    hero_alt: str(a.imgAlt),
    cover_caption: str(a.coverCaption),
    credit: str(a.credit),
    sources: str(a.sources),
    island: str(a.island),
    pillar: str(a.pillar),
    pin_lead: str(a.pinLead),
    section_lead: str(a.sectionLead),
    result: str(a.result),
    audio_url: typeof a.audio === 'string' && a.audio.startsWith('http') ? a.audio : null,
    audio_note: str(a.audioNote),
    all_islands: isTrue(a.allIslands),
    front: isTrue(a.front),
  };
}

function validate(row) {
  const errors = [];
  if (!ID_RE.test(row.legacy_id)) errors.push('id does not match the rule');
  if (!row.kind || !KINDS.has(row.kind)) errors.push(`unknown kind "${row.kind}"`);
  if (!row.headline || row.headline.length < 5 || row.headline.length > 300) errors.push('headline length');
  if (row.status === 'published' && !row.published_at) errors.push('published without a parseable date');
  return errors;
}

// ---- 1. Read sources, resolve duplicates -------------------------------
const byId = new Map();
const conflicts = [];
let sourceRows = 0;
for (const file of SOURCES) {
  if (!fs.existsSync(path.join(SRC, 'content', file))) continue;
  for (const a of readJson(file)) {
    sourceRows++;
    if (!a || !a.id) continue;
    if (!byId.has(a.id)) { byId.set(a.id, { article: a, file }); continue; }
    const kept = byId.get(a.id);
    if (canonical(kept.article) !== canonical(a)) {
      conflicts.push({ id: a.id, kept_from: kept.file, dropped_from: file,
        kept_filed: kept.article.filed, dropped_filed: a.filed });
    }
  }
}

// ---- 2. Build rows and validate ----------------------------------------
const rows = [];
const rejected = [];
for (const { article } of byId.values()) {
  const row = toRow(article);
  const errors = validate(row);
  if (errors.length) rejected.push({ id: article.id, errors });
  else rows.push(row);
}

const breaking = fs.existsSync(path.join(SRC, 'content', 'breaking.json'))
  ? readJson('breaking.json').filter((b) => b && b.id && b.headline).map((b) => ({
      id: b.id, headline: b.headline, standfirst: str(b.stand),
      link: str(b.link), when_label: str(b.when), status: 'published',
    }))
  : [];

const report = {
  mode: APPLY ? 'apply' : 'dry-run',
  source_rows: sourceRows,
  unique_articles: byId.size,
  valid_articles: rows.length,
  rejected_articles: rejected.length,
  conflicting_duplicates: conflicts.length,
  big_reads: rows.filter((r) => r.is_lead).map((r) => r.legacy_id),
  breaking_items: breaking.length,
  rejected,
};
fs.writeFileSync(REPORT, JSON.stringify(report, null, 2));
fs.writeFileSync(CONFLICTS, JSON.stringify(conflicts, null, 2));
console.log(JSON.stringify({ ...report, rejected: report.rejected.length }, null, 2));
console.log(`Report: ${REPORT}   Conflicts for review: ${CONFLICTS}`);

if (!APPLY) {
  console.log('Dry run only. Nothing was sent. Re-run with --apply to write.');
  process.exit(0);
}

// ---- 3. Write to Supabase -----------------------------------------------
const BASE = process.env.SUPABASE_URL;
const KEY = process.env.SUPABASE_SERVICE_KEY;
if (!BASE || !KEY) {
  console.error('Set SUPABASE_URL and SUPABASE_SERVICE_KEY before using --apply.');
  process.exit(1);
}
const headers = { apikey: KEY, Authorization: `Bearer ${KEY}`, 'Content-Type': 'application/json' };

async function call(method, url, body, prefer) {
  const res = await fetch(url, {
    method,
    headers: prefer ? { ...headers, Prefer: prefer } : headers,
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  if (!res.ok) throw new Error(`${method} ${url} failed: ${res.status} ${await res.text()}`);
  const text = await res.text();
  return text ? JSON.parse(text) : null;
}

// Existing rows, so stories already in the table are updated, not duplicated.
const existing = await call('GET', `${BASE}/rest/v1/articles?select=id,slug,legacy_id,headline&limit=10000`);
const byLegacy = new Map(existing.filter((r) => r.legacy_id).map((r) => [r.legacy_id, r]));
const bySlug = new Map(existing.map((r) => [r.slug, r]));
const byHeadline = new Map(existing.map((r) => [r.headline, r]));

const toInsert = [];
const toUpdate = [];
for (const row of rows) {
  const match = byLegacy.get(row.legacy_id) || bySlug.get(row.slug) || byHeadline.get(row.headline);
  if (match) toUpdate.push({ id: match.id, data: row });
  else toInsert.push(row);
}

// Big Read: only one story may hold it. Clear the flag first, then set it below.
await call('PATCH', `${BASE}/rest/v1/articles?is_lead=eq.true`, { is_lead: false }, 'return=minimal');

let inserted = 0;
for (let i = 0; i < toInsert.length; i += BATCH) {
  await call('POST', `${BASE}/rest/v1/articles`, toInsert.slice(i, i + BATCH), 'return=minimal');
  inserted += Math.min(BATCH, toInsert.length - i);
}
let updated = 0;
for (const { id, data } of toUpdate) {
  await call('PATCH', `${BASE}/rest/v1/articles?id=eq.${id}`, data, 'return=minimal');
  updated++;
}

if (breaking.length) {
  await call('POST', `${BASE}/rest/v1/breaking_items?on_conflict=id`, breaking,
    'resolution=merge-duplicates,return=minimal');
}

console.log(`Done. Inserted ${inserted}, updated ${updated}, breaking items ${breaking.length}.`);
