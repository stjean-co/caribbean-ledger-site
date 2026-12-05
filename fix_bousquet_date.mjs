// Fixes the Earl Bousquet Big Read in content/articles.json:
//   1. sets the filing date to December 5, 2026
//   2. adds the SVG namespace to the two charts so they display on the page
// Run from the caribbean-ledger-site folder:
//   node fix_bousquet_date.mjs
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.dirname(fileURLToPath(import.meta.url));
const file = path.join(root, 'content', 'articles.json');
const ID = '20261204-chronicles-bousquet-cip-2027';
const NEW_DATE = 'December 5, 2026';
const PREFIX = 'data:image/svg+xml;base64,';
const NS = 'xmlns="http://www.w3.org/2000/svg"';

const arts = JSON.parse(fs.readFileSync(file, 'utf8'));
const hits = arts.filter((a) => a.id === ID);
if (hits.length !== 1) {
  console.error(`Expected one story named ${ID}, found ${hits.length}. Nothing changed.`);
  process.exit(1);
}
const story = hits[0];
const before = story.filed;
story.filed = NEW_DATE;

let charts = 0;
for (const b of story.blocks || []) {
  if (b && b.t === 'img' && typeof b.src === 'string' && b.src.startsWith(PREFIX)) {
    const svg = Buffer.from(b.src.slice(PREFIX.length), 'base64').toString('utf8');
    if (!svg.includes('xmlns=')) {
      b.src = PREFIX + Buffer.from(svg.replace('<svg ', `<svg ${NS} `), 'utf8').toString('base64');
      charts++;
    }
  }
}

fs.writeFileSync(file, JSON.stringify(arts));
console.log(`Date: "${before}" changed to "${NEW_DATE}".`);
console.log(`Charts repaired: ${charts}.`);
