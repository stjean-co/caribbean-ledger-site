#!/usr/bin/env node
// Caribbean Ledger: move articles, photos and breaking items into Supabase.
//
//   node migrate_content.mjs --src <site folder> [--report report.json] [--apply]
//
// Dry run by default: reads the JSON and photos, validates every row, and
// writes a report. Nothing is sent anywhere. Add --apply to write to Supabase.
// With --apply, set SUPABASE_URL and SUPABASE_SERVICE_KEY in the environment.
// The service key bypasses row-level security, so keep it out of the repo.
//
// Every write is an upsert keyed on the natural id, so the script can be
// re-run safely after an interruption.

import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';

const args = process.argv.slice(2);
const arg = (name, fallback) => {
  const i = args.indexOf(name);
  return i >= 0 && args[i + 1] ? args[i + 1] : fallback;
};
const APPLY = args.includes('--apply');
const SRC = arg('--src', '.');
const REPORT = arg('--report', 'migration-report.json');
const CONFLICTS = arg('--conflicts', 'conflicts.json');

// Priority when the same article id appears in more than one file.
// The first file that has the id wins. Every disagreement is written to
// the conflicts file so an editor can review it.
const SOURCES = ['articles.json', 'articles_new.json', 'articles-1.json', 'archive.json'];

const KINDS = new Set(['desk', 'sub', 'island', 'lens', 'focus', 'signed', 'globallens',
  'feature', 'climate', 'global', 'report', 'article', 'island-in-focus', 'island-report', 'lime']);
const ID_RE = /^[a-z0-9][a-z0-9_-]{1,120}$/;
const MONTHS = ['january', 'february', 'march', 'april', 'may', 'june', 'july',
  'august', 'september', 'october', 'november', 'december'];
const EXT = { 'image/jpeg': 'jpg', 'image/png': 'png', 'image/gif': 'gif', 'image/webp': 'webp' };

const readJson = (file) => JSON.parse(fs.readFileSync(path.join(SRC, 'content', file), 'utf8'));
const isTrue = (v) => v === true || v === 'True' || v === 'true';
const canonical = (o) => JSON.stringify(o, Object.keys(o).sort());

function parseFiled(s) {
  const m = /^([A-Za-z]+) (\d{1,2}), (\d{4})(?:,? .*)?$/.exec(String(s || '').trim());
  if (!m) return null;
  const month = MONTHS.indexOf(m[1].toLowerCase());
  if (month < 0) return null;
  return `${m[3]}-${String(month + 1).padStart(2, '0')}-${m[2].padStart(2, '0')}`;
}

function photoFrom(img) {
  const m = /^data:(image\/(?:jpeg|png|gif|webp));base64,(.+)$/s.exec(img || '');
  if (!m) return null;
  const buf = Buffer.from(m[2], 'base64');
  const sha256 = crypto.createHash('sha256').update(buf).digest('hex');
  return { mime: m[1], buf, sha256, storage_path: `${sha256}.${EXT[m[1]]}`, byte_size: buf.length };
}

function blocksOf(a) {
  let b = a.blocks;
  if (typeof b === 'string') { try { b = JSON.parse(b); } catch { b = []; } }
  return Array.isArray(b) ? b.filter((x) => x && typeof x === 'object') : [];
}

function toRow(a, photo) {
  const body = blocksOf(a);
  const bodyText = body.map((b) => (typeof b.x === 'string' ? b.x.replace(/<[^>]+>/g, '') : ''))
    .filter(Boolean).join('\n\n');
  const filedOn = parseFiled(a.filed);
  const archived = isTrue(a.archiveOnly);
  return {
    id: a.id, kind: a.kind, section: a.sec ?? null, subsection: a.sub ?? null,
    eyebrow: a.eyebrow ?? null, headline: a.headline, standfirst: a.stand ?? null,
    byline: a.byline ?? null, filed_on: filedOn, filed_label: a.filed ?? null,
    words: Number.isInteger(Number(a.words)) && a.words !== '' ? Number(a.words) : null,
    body, body_text: bodyText,
    hero_alt: a.imgAlt ?? null, cover_caption: a.coverCaption ?? null, credit: a.credit ?? null,
    sources: a.sources ?? null, island: a.island ?? null, series: a.series ?? null,
    series_key: a.seriesKey ?? null, pillar: a.pillar ?? null, pin_lead: a.pinLead ?? null,
    section_lead: a.sectionLead ?? null, result: a.result ?? null,
    audio_url: typeof a.audio === 'string' && a.audio.startsWith('http') ? a.audio : null,
    audio_note: a.audioNote ?? null,
    all_islands: isTrue(a.allIslands), big_read: isTrue(a.bigRead), front: isTrue(a.front),
    status: archived ? 'archived' : 'published',
    published_at: filedOn ? `${filedOn}T00:00:00Z` : null,
    _photo_sha256: photo ? photo.sha256 : null,
  };
}

function validate(row) {
  const errors = [];
  if (!ID_RE.test(row.id)) errors.push('id does not match the database rule');
  if (!KINDS.has(row.kind)) errors.push(`unknown kind "${row.kind}"`);
  if (!row.headline || row.headline.length < 5 || row.headline.length > 300) errors.push('headline length');
  if (row.status === 'published' && !row.published_at) errors.push('published without a parseable date');
  return errors;
}

// ---- 1. Read every source file, resolve duplicates by priority ----------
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

// ---- 2. Build rows, photos and validation results -----------------------
const photos = new Map();   // sha256 -> photo
const rows = [];
const rejected = [];
let photoBytesInJson = 0;
for (const { article } of byId.values()) {
  if (typeof article.img === 'string') photoBytesInJson += article.img.length;
  const photo = photoFrom(article.img);
  if (photo && !photos.has(photo.sha256)) photos.set(photo.sha256, photo);
  const row = toRow(article, photo);
  const errors = validate(row);
  if (errors.length) rejected.push({ id: article.id, errors });
  else rows.push(row);
}

// Breaking strip (one small file)
const breaking = fs.existsSync(path.join(SRC, 'content', 'breaking.json'))
  ? readJson('breaking.json').filter((b) => b && b.id && b.headline).map((b) => ({
      id: b.id, headline: b.headline, standfirst: b.stand ?? null,
      link: b.link ?? null, when_label: b.when ?? null, status: 'published',
    }))
  : [];

const count = (xs, f) => xs.reduce((acc, x) => { const k = f(x); acc[k] = (acc[k] || 0) + 1; return acc; }, {});
const photoBytesUnique = [...photos.values()].reduce((s, p) => s + p.byte_size, 0);
const report = {
  mode: APPLY ? 'apply' : 'dry-run',
  source_rows: sourceRows,
  unique_articles: byId.size,
  valid_articles: rows.length,
  rejected_articles: rejected,
  conflicting_duplicates: conflicts.length,
  articles_by_status: count(rows, (r) => r.status),
  articles_by_kind: count(rows, (r) => r.kind),
  articles_with_photo: rows.filter((r) => r._photo_sha256).length,
  unique_photos: photos.size,
  photo_bytes_inside_json_text: photoBytesInJson,
  photo_bytes_unique_files: photoBytesUnique,
  breaking_items: breaking.length,
};
fs.writeFileSync(REPORT, JSON.stringify(report, null, 2));
fs.writeFileSync(CONFLICTS, JSON.stringify(conflicts, null, 2));
console.log(JSON.stringify(report, null, 2));
console.log(`Report: ${REPORT}   Conflicts for review: ${CONFLICTS}`);

if (!APPLY) { console.log('Dry run only. Nothing was sent. Re-run with --apply to write.'); process.exit(0); }

// ---- 3. Write to Supabase (only with --apply) ---------------------------
const URL_BASE = process.env.SUPABASE_URL;
const KEY = process.env.SUPABASE_SERVICE_KEY;
if (!URL_BASE || !KEY) { console.error('Set SUPABASE_URL and SUPABASE_SERVICE_KEY.'); process.exit(1); }
const headers = { apikey: KEY, authorization: `Bearer ${KEY}` };

async function must(res, what) {
  if (!res.ok) { console.error(`${what} failed: ${res.status} ${await res.text()}`); process.exit(1); }
  return res;
}

// 3a. Photos into storage (upsert, so re-runs are safe)
let uploaded = 0;
for (const p of photos.values()) {
  await must(await fetch(`${URL_BASE}/storage/v1/object/news-photos/${p.storage_path}`, {
    method: 'POST', headers: { ...headers, 'content-type': p.mime, 'x-upsert': 'true' }, body: p.buf,
  }), `photo ${p.storage_path}`);
  uploaded++;
}
console.log(`Photos uploaded: ${uploaded}`);

// 3b. Photo rows, returning their ids so articles can point at them
const mediaIds = new Map();
const mediaRows = [...photos.values()].map((p) => ({
  sha256: p.sha256, storage_path: p.storage_path, mime_type: p.mime, byte_size: p.byte_size,
}));
for (let i = 0; i < mediaRows.length; i += 100) {
  const res = await must(await fetch(`${URL_BASE}/rest/v1/media_assets?on_conflict=sha256`, {
    method: 'POST',
    headers: { ...headers, 'content-type': 'application/json',
      prefer: 'resolution=merge-duplicates,return=representation' },
    body: JSON.stringify(mediaRows.slice(i, i + 100)),
  }), 'media_assets');
  for (const r of await res.json()) mediaIds.set(r.sha256, r.id);
}

// 3c. Articles, in small batches (bodies are large)
const payload = rows.map(({ _photo_sha256, ...r }) => ({
  ...r, hero_media_id: _photo_sha256 ? mediaIds.get(_photo_sha256) ?? null : null,
}));
for (let i = 0; i < payload.length; i += 50) {
  await must(await fetch(`${URL_BASE}/rest/v1/articles?on_conflict=id`, {
    method: 'POST', headers: { ...headers, 'content-type': 'application/json', prefer: 'resolution=merge-duplicates' },
    body: JSON.stringify(payload.slice(i, i + 50)),
  }), 'articles');
}
console.log(`Articles written: ${payload.length}`);

if (breaking.length) {
  await must(await fetch(`${URL_BASE}/rest/v1/breaking_items?on_conflict=id`, {
    method: 'POST', headers: { ...headers, 'content-type': 'application/json', prefer: 'resolution=merge-duplicates' },
    body: JSON.stringify(breaking),
  }), 'breaking_items');
  console.log(`Breaking items written: ${breaking.length}`);
}
console.log('Done. Check the counts above against the report, then review the conflicts file.');
