// Builds the Markets Data page (markets-data/index.html) from the daily SJMM feed.
// Run from the caribbean-ledger-site folder each day after the feed is saved:
//   node build_market_page.mjs ledger_market_feed_YYYY-MM-DD.json
// Keeps market_store.json, which adds one dated point per series each day, so the
// charts grow from real sessions. Gaps are never filled. Safe to run more than once a day.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.dirname(fileURLToPath(import.meta.url));
const feedArg = process.argv[2];
if (!feedArg) { console.error('Give the feed file, e.g. node build_market_page.mjs ledger_market_feed_2026-12-05.json'); process.exit(1); }
const feedPath = path.isAbsolute(feedArg) ? feedArg : path.join(root, feedArg);
const feed = JSON.parse(fs.readFileSync(feedPath, 'utf8'));
const storePath = path.join(root, 'market_store.json');
const seedPath = path.join(root, 'market_history_sourced_2026-12-05.json');
const tplPath = path.join(root, 'market-data.template.html');
const outDir = path.join(root, 'markets-data');
fs.mkdirSync(outDir, { recursive: true });
const outPath = path.join(outDir, 'index.html');

const ISO = /^\d{4}-\d{2}-\d{2}$/;
let store;
if (fs.existsSync(storePath)) {
  store = JSON.parse(fs.readFileSync(storePath, 'utf8'));
} else {
  // First run: seed from the sourced history file (dated, source-named points only).
  const seed = JSON.parse(fs.readFileSync(seedPath, 'utf8'));
  store = { series: {} };
  const put = (key, source, pairs) => { store.series[key] = { source, points: pairs.map(([d, v]) => ({ d, v })) }; };
  put('usd_jmd', seed.usd_jmd.source, seed.usd_jmd.dates.map((d, i) => [d, seed.usd_jmd.values[i]]));
  put('usd_ttd', seed.usd_ttd.source, seed.usd_ttd.dates.map((d, i) => [d, seed.usd_ttd.values[i]]));
  for (const k of ['jse_main_index', 'bsx_index', 'bisx_all_share_index']) {
    put(k, seed[k].source || 'SJMM end-of-day store', seed[k].points.filter(p => ISO.test(p.as_of)).map(p => [p.as_of, p.value]));
  }
}

// Upsert today's feed: each dated value replaces the stored point for that date.
const rows = [...feed.global_markets, ...feed.caribbean_markets];
let added = 0;
for (const r of rows) {
  if (r.value == null || !ISO.test(r.as_of || '')) continue;
  const s = store.series[r.key] || (store.series[r.key] = { source: r.source, points: [] });
  s.source = r.source;
  const i = s.points.findIndex(p => p.d === r.as_of);
  if (i >= 0) s.points[i].v = r.value; else { s.points.push({ d: r.as_of, v: r.value }); added++; }
  s.points.sort((a, b) => (a.d < b.d ? -1 : 1));
}
fs.writeFileSync(storePath, JSON.stringify(store, null, 1));

const data = {
  meta: { drawn: feed.meta.drawn, feed_date: feed.meta.feed_date, market_status: feed.meta.market_status },
  rows: rows.map(r => ({ key: r.key, label: r.label, market: r.market, category: r.category, value: r.value, change_pct: r.change_pct, change_abs: r.change_abs, unit: r.unit, as_of: r.as_of, source: r.source, status: r.status, note: r.note })),
  store: store.series,
};
// Keep the embedded JSON safe inside a script tag.
// Homepage band and ticker data: the site build copies this into app/index.html (market_band.json).
const band = {
  drawn: feed.meta.drawn,
  global: feed.global_markets,
  carib: feed.caribbean_markets,
  jse: (store.series.jse_main_index ? store.series.jse_main_index.points : []),
};
fs.writeFileSync(path.join(root, 'market_band.json'), JSON.stringify(band));
const LS = String.fromCharCode(0x2028), PS = String.fromCharCode(0x2029);
const json = JSON.stringify(data).split('<').join('\\u003c').split(LS).join('\\u2028').split(PS).join('\\u2029');
const tpl = fs.readFileSync(tplPath, 'utf8');
if (tpl.split('/*__MD_DATA__*/null').length !== 2) { console.error('Template placeholder not found once. Nothing written.'); process.exit(1); }
fs.writeFileSync(outPath, tpl.replace('/*__MD_DATA__*/null', () => json));
console.log(`Markets page written: markets-data/index.html. New dated points today: ${added}. Series in store: ${Object.keys(store.series).length}.`);

// Optional daily write of today's dated values to the Supabase market_quotes table.
// Runs only when SUPABASE_URL and SUPABASE_SERVICE_KEY are set for this run. The key is never saved to the repo.
const SB_URL = process.env.SUPABASE_URL, SB_KEY = process.env.SUPABASE_SERVICE_KEY;
if (SB_URL && SB_KEY) {
  const dated = rows.filter(r => r.value != null && ISO.test(r.as_of || '')).map(r => ({
    series_key: r.key, as_of: r.as_of, value: r.value, label: r.label, market: r.market, category: r.category,
    change_pct: r.change_pct, change_abs: r.change_abs, source: r.source, status: r.status, feed_date: feed.meta.feed_date,
  }));
  let res;
  try { res = await fetch(`${SB_URL}/rest/v1/market_quotes?on_conflict=series_key,as_of`, {
    method: 'POST',
    headers: { apikey: SB_KEY, Authorization: `Bearer ${SB_KEY}`, 'Content-Type': 'application/json', Prefer: 'resolution=merge-duplicates,return=minimal' },
    body: JSON.stringify(dated),
  }); } catch (e) { console.error('Supabase write failed: ' + e.message); process.exit(1); }
  if (!res.ok) { console.error('Supabase write failed: ' + res.status + ' ' + (await res.text())); process.exit(1); }
  console.log(`Supabase market_quotes: ${dated.length} rows written.`);
} else {
  console.log('Supabase write skipped (no key given for this run).');
}
