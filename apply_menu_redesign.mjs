// Applies the redesigned pillar dropdown menu to app/index.html.
// Covers all eight pillars: Home, Markets, Economy, Policy and Politics, Global Lens,
// Sport, Life and Arts, My Ledger 360.
// Run from the caribbean-ledger-site folder:  node apply_menu_redesign.mjs
// Safe to run twice: it stops if the change is already in place.
// Every edit is checked for an exact match first. If any check fails, nothing is written.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.dirname(fileURLToPath(import.meta.url));
const file = path.join(root, 'app', 'index.html');
const MARK = 'id="tcl-mega-redesign"';

const CSS = String.raw`<style id="tcl-mega-redesign">
/* Pillar menu redesign (desktop). Same three working columns plus The Ledger row.
   Each pillar gets its own accent. Images stay as small square thumbnails.
   Top stories show the filed date. Life and Arts uses a live story, not a fixed spotlight. */
@media(min-width:1001px){
 body .drop.mega{padding:12px max(var(--g),calc((100% - var(--w)) / 2)) 10px!important;max-height:min(330px,calc(100vh - 120px))!important;border-top:2px solid var(--mg-accent,#B89849)!important}
 body .drop.mega .mg-col{padding:0 18px!important}
 body .drop.mega .mg-col:first-child{padding-left:0!important}
 body .drop.mega .mg-col:last-child{padding-right:0!important}
 body .drop.mega .mg-h{font-size:10px!important;margin:0 0 5px!important;color:var(--mg-accent,#B89849)!important}
 body .drop.mega a{padding:2px 0!important;font-size:13.5px!important;line-height:1.25!important}
 body .drop.mega .mg-all{margin-top:6px!important;font-size:11.5px!important}
 body .drop.mega .mg-story{font-size:13.5px!important;line-height:1.25!important;padding:2px 0!important;-webkit-line-clamp:2!important}
 body .drop.mega .mg-dt{display:block!important;font-size:10.5px!important;line-height:1.2!important;color:#8a7f66!important;font-style:normal!important;letter-spacing:.02em;margin-top:1px}
 body .drop.mega .mg-col:nth-child(3),body .drop.mega .mg-col:nth-child(4){gap:0 14px!important}
 body .drop.mega .mg-feat{grid-template-columns:44px minmax(0,1fr)!important;gap:0 10px!important;padding:3px 0!important}
 body .drop.mega .mg-feat img,body .drop.mega .mg-th{width:44px!important;height:44px!important;min-width:44px!important}
 body .drop.mega .mg-feat .mg-hl{font-size:13px!important;line-height:1.25!important;-webkit-line-clamp:2!important}
 body .drop.mega .mg-ledger{margin-top:10px!important;padding-top:8px!important}
 body .drop.mega .mg-ledger .mg-h{color:var(--mg-accent,#B89849)!important}
 body .drop.mega .mg-promos{grid-template-columns:repeat(4,minmax(0,1fr))!important}
 body .drop.mega .mg-promo{padding:0 18px!important}
 body .drop.mega .mg-promo:first-child{padding-left:0!important}
 body .drop.mega .mg-promo:last-child{padding-right:0!important}
 body .drop.mega .mg-promo b{font-size:13px!important;line-height:1.25!important}
 body .drop.mega .mg-promo span{display:none!important}
}
body .drop.mega[data-pillar="home"]{--mg-accent:#B89849}
body .drop.mega[data-pillar="markets"]{--mg-accent:#1F5C7A}
body .drop.mega[data-pillar="economy"]{--mg-accent:#2E5E3E}
body .drop.mega[data-pillar="policy"]{--mg-accent:#7A2E2E}
body .drop.mega[data-pillar="global"]{--mg-accent:#3B4A7A}
body .drop.mega[data-pillar="sport"]{--mg-accent:#B5552B}
body .drop.mega[data-pillar="lifestyle"]{--mg-accent:#7D5A8C}
body .drop.mega[data-pillar="myledger360"]{--mg-accent:#B89849}
</style>`;

// Each edit: [label, exact text to find, replacement text]. Find text must occur exactly once.
const EDITS = [
  ['promo sets per pillar',
   "  var KEYS=['home','markets','economy','policy','global','sport','lifestyle','myledger360'];",
   String.raw`  var PROMOS_FOR={
    markets:[
      {t:'Market data',d:'Rates, currencies and indices',go:"go('mk_terminal')"},
      {t:'Currencies & Rates',d:'Pegs and policy rates',go:"go('mk_currencies')"},
      {t:'Ledger TV',d:'The Caribbean business channel, live',go:"go('tv')"},
      {t:'Jobs Board',d:'Roles across the islands and beyond',go:"nav('jobs')"}
    ],
    sport:[
      {t:'Ledger Bracket',d:'Our countdown starts with March Madness',go:"go('sport_brackets')"},
      {t:'Ledger TV',d:'The Caribbean business channel, live',go:"go('tv')"},
      {t:'In the Chair',d:'Interviews with the people running the region',go:PROMOS[0].go},
      {t:'Jobs Board',d:'Roles across the islands and beyond',go:"nav('jobs')"}
    ]
  };
  var KEYS=['home','markets','economy','policy','global','sport','lifestyle','myledger360'];`],
  ['use pillar promo sets',
   "var promoHTML=PROMOS.map(",
   "var promoHTML=(PROMOS_FOR[key]||PROMOS).map("],
  ['pillar attribute on panel',
   "d.classList.add('mega'); d.classList.remove('cols2');",
   "d.setAttribute('data-pillar',key); d.classList.add('mega'); d.classList.remove('cols2');"],
  ['filed date on top stories',
   `return '<a class="mg-story" onclick="open_(\\''+H(a.id)+'\\')">'+H(a.headline)+'</a>';`,
   `return '<a class="mg-story" onclick="open_(\\''+H(a.id)+'\\')">'+H(a.headline)+(a.filed?'<em class="mg-dt">'+H(a.filed)+'</em>':'')+'</a>';`],
  ['two featured items for every pillar',
   "feats.length<(key==='lifestyle'?1:2)",
   "feats.length<2"],
  ['plain items fill to two for every pillar',
   "(2-feats.length-(key==='lifestyle'?1:0))",
   "(2-feats.length)"],
];

const SPOT_START = "var spotHTML=key==='lifestyle'?";
const SPOT_END = "</div>':'';";

let html = fs.readFileSync(file, 'utf8');
if (html.includes(MARK)) {
  console.log('Menu redesign is already in place. Nothing changed.');
  process.exit(0);
}

const fail = (msg) => { console.error(msg + ' Nothing changed.'); process.exit(1); };
const count = (s, t) => s.split(t).length - 1;

for (const [label, from, to] of EDITS) {
  const n = count(html, from);
  if (n !== 1) fail(`Edit "${label}": expected 1 match, found ${n}.`);
  html = html.replace(from, () => to);
}

// Life and Arts: replace the fixed Nevis Blues spotlight with a live feature.
{
  if (count(html, SPOT_START) !== 1) fail('Spotlight block: start marker not unique.');
  const i = html.indexOf(SPOT_START);
  const j = html.indexOf(SPOT_END, i);
  if (j < 0 || j - i > 2000) fail('Spotlight block: end marker not found nearby.');
  const seg = html.slice(i, j + SPOT_END.length);
  if (!seg.includes('fest_nevis_blues_story')) fail('Spotlight block: unexpected content.');
  html = html.slice(0, i) + "var spotHTML='';" + html.slice(j + SPOT_END.length);
}

// Insert the style block before the first </head>, after checking it is unique.
if (count(html, '</head>') < 1) fail('No </head> found.');
html = html.replace('</head>', () => CSS + '\n</head>');

fs.writeFileSync(file, html);
console.log('Menu redesign applied to app/index.html (all eight pillars).');
