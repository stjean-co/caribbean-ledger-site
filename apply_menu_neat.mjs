// Applies the compact dropdown menu style to app/index.html.
// Run from the caribbean-ledger-site folder:  node apply_menu_neat.mjs
// Safe to run twice: it skips the change if it is already in place.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.dirname(fileURLToPath(import.meta.url));
const file = path.join(root, 'app', 'index.html');
const MARK = 'id="tcl-mega-neat"';
const BLOCK = `<style id="tcl-mega-neat">
/* Compact pillar menu (desktop). Same four columns and The Ledger row, tighter.
   Images kept: small square thumbnails. Promo descriptions removed for one-line links. */
@media(min-width:1001px){
 body .drop.mega{padding:12px max(var(--g),calc((100% - var(--w)) / 2)) 10px!important;max-height:min(330px,calc(100vh - 120px))!important}
 body .drop.mega .mg-col{padding:0 18px!important}
 body .drop.mega .mg-col:first-child{padding-left:0!important}
 body .drop.mega .mg-col:last-child{padding-right:0!important}
 body .drop.mega .mg-h{font-size:10px!important;margin:0 0 5px!important}
 body .drop.mega a{padding:2px 0!important;font-size:13.5px!important;line-height:1.25!important}
 body .drop.mega .mg-all{margin-top:6px!important;font-size:11.5px!important}
 body .drop.mega .mg-story{font-size:13.5px!important;line-height:1.25!important;padding:2px 0!important;-webkit-line-clamp:2!important}
 body .drop.mega .mg-col:nth-child(3),body .drop.mega .mg-col:nth-child(4){gap:0 14px!important}
 body .drop.mega .mg-feat{grid-template-columns:44px minmax(0,1fr)!important;gap:0 10px!important;padding:3px 0!important}
 body .drop.mega .mg-feat img,body .drop.mega .mg-th{width:44px!important;height:44px!important;min-width:44px!important}
 body .drop.mega .mg-feat .mg-hl{font-size:13px!important;line-height:1.25!important;-webkit-line-clamp:2!important}
 body .drop.mega .mg-ledger{margin-top:10px!important;padding-top:8px!important}
 body .drop.mega .mg-promos{grid-template-columns:repeat(4,minmax(0,1fr))!important}
 body .drop.mega .mg-promo{padding:0 18px!important}
 body .drop.mega .mg-promo:first-child{padding-left:0!important}
 body .drop.mega .mg-promo:last-child{padding-right:0!important}
 body .drop.mega .mg-promo b{font-size:13px!important;line-height:1.25!important}
 body .drop.mega .mg-promo span{display:none!important}
}
</style>`;

let html = fs.readFileSync(file, 'utf8');
if (html.includes(MARK)) {
  console.log('Menu style is already in place. Nothing changed.');
  process.exit(0);
}
if (html.split('</head>').length !== 2) {
  console.error('Could not find a single </head> in app/index.html. Nothing changed.');
  process.exit(1);
}
html = html.replace('</head>', BLOCK + '\n</head>');
fs.writeFileSync(file, html);
console.log('Compact menu style added to app/index.html.');
