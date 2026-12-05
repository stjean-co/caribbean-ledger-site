// Sets the filing date of the Earl Bousquet Big Read to December 5, 2026
// in content/articles.json. Run from the caribbean-ledger-site folder:
//   node fix_bousquet_date.mjs
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.dirname(fileURLToPath(import.meta.url));
const file = path.join(root, 'content', 'articles.json');
const ID = '20261204-chronicles-bousquet-cip-2027';
const NEW_DATE = 'December 5, 2026';

const arts = JSON.parse(fs.readFileSync(file, 'utf8'));
const hits = arts.filter((a) => a.id === ID);
if (hits.length !== 1) {
  console.error(`Expected one story named ${ID}, found ${hits.length}. Nothing changed.`);
  process.exit(1);
}
const before = hits[0].filed;
hits[0].filed = NEW_DATE;
fs.writeFileSync(file, JSON.stringify(arts));
console.log(`Changed the Big Read date from "${before}" to "${NEW_DATE}".`);
