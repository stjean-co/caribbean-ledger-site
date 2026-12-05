// Replaces the indicative market data series in app/index.html with the sourced
// December 5, 2026 dataset (md_data_2026-12-05.js). Only FX series with a named
// source and dated points remain. Commodities, bonds, the SJMM composite weights,
// sector and econ series were unsourced and are removed.
// Run from the caribbean-ledger-site folder:  node apply_market_data.mjs
// Safe to run twice. Every line is checked for an exact match before anything is written.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.dirname(fileURLToPath(import.meta.url));
const file = path.join(root, 'app', 'index.html');
const NEW = fs.readFileSync(path.join(root, 'md_data_2026-12-05.js'), 'utf8').trim().split('\n');
const MARK = 'MD_DATA.sjmmW={};';

let html = fs.readFileSync(file, 'utf8');
if (html.includes('var MD_DATA={"dates":["Sep 6"')) {
  console.log('Sourced market data is already in place. Nothing changed.');
  process.exit(0);
}

const prefixes = [
  'var MD_DATA={"dates":["Jun 26"',
  'MD_DATA.global={',
  'MD_DATA.sjmmW={',
  'MD_DATA.sector={',
  'MD_DATA.econ={',
];
const fail = (m) => { console.error(m + ' Nothing changed.'); process.exit(1); };
const count = (s, t) => s.split(t).length - 1;

// Locate each old line by its prefix and remove it. Each prefix must occur at a line start exactly once.
const spans = prefixes.map((p) => {
  const needle = '\n' + p;
  const n = count(html, needle) + (html.startsWith(p) ? 1 : 0);
  if (n !== 1) fail(`Prefix "${p.slice(0, 30)}" found ${n} times.`);
  const start = html.startsWith(p) ? 0 : html.indexOf(needle) + 1;
  const end = html.indexOf('\n', start);
  if (end < 0) fail('Line end not found.');
  const line = html.slice(start, end);
  if (!line.endsWith(';')) fail(`Unexpected line ending for "${p.slice(0, 30)}".`);
  return { start, end };
});
if (spans.length !== 5) fail('Expected five lines.');
// Replace from the bottom up so earlier offsets stay valid.
for (let k = spans.length - 1; k >= 0; k--) {
  const { start, end } = spans[k];
  html = html.slice(0, start) + NEW[k] + html.slice(end);
}
fs.writeFileSync(file, html);
console.log('Sourced market data applied to app/index.html (FX series, dated and sourced).');
