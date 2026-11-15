/* Life & Arts page, rebuilt on the island-page pattern.
   Loaded at the end of the site page. When the Life & Arts page is drawn, this
   replaces its body with: a full hero (photo changes every hour), five sections
   laid out like the island Stay section, and a search that filters by island.
   Records are read from the live ART list; nothing in the content files changes.
   Island tags are read from the headline and standfirst when a record has none. */
(function () {
  'use strict';

  // Photographs already on the site under Life & Arts. The hero shows one per hour.
  var POOL = [
    '/img/b5d565b70fde05e0.jpg',
    '/img/4cab63cb98a99401.jpg',
    '/img/563cb0aa804bd154.jpg',
    '/img/66af47dad0335fa6.jpg',
    'news-img/nevis-blues-festival-hero.jpg',
    'news-img/dm-festival-crowd.jpg',
    'news-img/dm-festival-stage.jpg',
    'news-img/jm-jcdc-festival-stage.jpg',
    'news-img/jm-treasure-beach-festival-singers.jpg',
    'news-img/ed1018_a6-cover.jpg',
    '/img/01009933d49f797a.jpg',
    '/img/07d4fc17648ffe41.jpg',
    '/img/1a9d8f8d27486358.jpg',
    '/img/292ce2357fdd8f88.jpg',
    '/img/31c19188ab78c32f.jpg',
    '/img/333de8ebcd2bcaf4.jpg',
    '/img/35ee4e74d01e8ae8.jpg',
    '/img/4a1728ba775c0a99.jpg',
    '/img/4cd4ebd06a8901b0.jpg',
    '/img/4f56461e336fbdd8.jpg',
    '/img/6fd9a2cbb3461ab9.jpg',
    '/img/7133ac013fd91475.jpg',
    '/img/8daf80b99a8642c1.jpg',
    '/img/92a9b37c33c5e9a2.jpg',
    '/img/9460aad9aec2b266.jpg',
    '/img/953fbf87e5bf0212.jpg',
    '/img/99c33106a0560eef.jpg',
    '/img/9c2b17a3ccbf5389.jpg',
    '/img/a5c0a51fb00db734.jpg',
    '/img/afb3701d2841ef83.jpg',
    '/img/b63de81189b3f4d6.jpg',
    '/img/c0e5ee2d8bbe8c4d.jpg',
    '/img/c214f53753e1bc50.jpg',
    '/img/e24d4368096501a9.jpg',
    '/img/f86d4a0d3f489ebb.jpg'
  ];

  // Island names and the words that clearly point to them.
  var ISLANDS = [
    ['Anguilla', /\bAnguilla\b/i],
    ['Antigua and Barbuda', /\bAntigua\b|\bBarbuda\b|\bBarbudan\b/i],
    ['The Bahamas', /\bBahamas?\b|\bJunkanoo\b|\bNassau\b/i],
    ['Barbados', /\bBarbados\b|\bBajan\b/i],
    ['Belize', /\bBelize\b/i],
    ['Bonaire', /\bBonaire\b/i],
    ['Cayman Islands', /\bCayman\b/i],
    ['Cuba', /\bCuba\b|\bCuban\b/i],
    ['Curaçao', /\bCura[cç]ao\b/i],
    ['Dominica', /\bDominica\b/i],
    ['Dominican Republic', /\bDominican Republic\b/i],
    ['Grenada', /\bGrenada\b|\bSpicemas\b/i],
    ['Guyana', /\bGuyana\b/i],
    ['Haiti', /\bHaiti\b|\bHaitian\b|\bKompa\b/i],
    ['Jamaica', /\bJamaica\b|\bJamaican\b/i],
    ['Martinique', /\bMartinique\b/i],
    ['Montserrat', /\bMontserrat\b/i],
    ['Puerto Rico', /\bPuerto Rico\b/i],
    ['Saint Lucia', /\bSaint Lucia\b|\bSt\.? Lucia\b|\bSoufri[eè]re\b|\bPitons?\b|\bJounen\b/i],
    ['St Kitts and Nevis', /\bSt\.? Kitts\b|\bSaint Kitts\b|\bKitts and Nevis\b/i],
    ['Nevis', /\bNevis\b/i],
    ['Sint Maarten', /\bSint Maarten\b|\bSXM\b|\bSt\.? Maarten\b|\bSt\.? Martin\b/i],
    ['St Vincent and the Grenadines', /\bVincent\b|\bVincy\b|\bGrenadines\b|\bBequia\b|\bMustique\b/i],
    ['Suriname', /\bSuriname\b/i],
    ['Trinidad and Tobago', /\bTrinidad\b|\bTobago\b|\bDivali\b/i],
    ['Turks and Caicos', /\bTurks and Caicos\b/i],
    ['Virgin Islands', /\bVirgin Islands\b|\bUSVI\b|\bTortola\b/i]
  ];

  // Five sections, in the order they are checked. The first match wins.
  var SECTIONS = [
    { key: 'carnival', title: 'Carnival & Festivals',
      blurb: 'The events that carry the region’s music, costume and crowds.',
      re: /festival|carnival|\bmas\b|regatta|junkanoo|culturama|pageant|pirates week|spicemas|soca|jazz|horse|kadooment|sumfest|parade|pageantry|flamingo/i },
    { key: 'arts', title: 'Arts & Music',
      blurb: 'Painters, musicians, filmmakers and the sound of the Caribbean.',
      re: /\bart\b|arts|music|film|paint|visual|steel|artist|sound|catalog|kompa|bachata|rake|batik|mural|poet|literature|sparrow|singer|monarch|design/i },
    { key: 'eat', title: 'Eat & Drink',
      blurb: 'Food, rum, the rum shop and the dining table.',
      re: /food|cuisine|street|\brum\b|market|cookout|dining|restaurant|drink|farming|fisher|dish|jerk|roti|sorrel|coconut|conch|cooking/i },
    { key: 'travel', title: 'Travel & Beaches',
      blurb: 'Islands to visit, beaches to rank and the trips worth taking.',
      re: /travel|hopping|waterfall|beach|hot spring|sailing|ferry|route|bath|mud|trip|pitons|island/i },
    { key: 'features', title: 'Features & Style',
      blurb: 'Features, fashion, style and The Island Lime.',
      re: null }
  ];

  var SUB_ALIAS = { 'The Lime': 'features' };

  function esc(s) {
    return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }

  function lifeRecords() {
    try {
      return (typeof ART !== 'undefined' ? ART : []).filter(function (a) {
        return a && (a.sec === 'Lifestyle' || a.sec === 'Life & Arts');
      });
    } catch (e) { return []; }
  }

  // Island for a record: its own tag, or the single island its text clearly names.
  function islandOf(a) {
    if (a.island) return String(a.island);
    var text = (a.headline || '') + ' ' + (a.stand || '');
    var found = [];
    ISLANDS.forEach(function (pair) {
      if (pair[1].test(text)) found.push(pair[0]);
    });
    if (found.indexOf('St Kitts and Nevis') >= 0) found = found.filter(function (n) { return n !== 'Nevis'; });
    return found.length === 1 ? found[0] : '';
  }

  function sectionOf(a) {
    var sub = a.sub || '';
    if (SUB_ALIAS[sub]) return SUB_ALIAS[sub];
    var hay = sub + ' ' + (a.headline || '');
    if (/fashion|style/i.test(hay)) return 'features';
    for (var i = 0; i < SECTIONS.length - 1; i++) {
      if (SECTIONS[i].re.test(sub) || SECTIONS[i].re.test(a.headline || '')) return SECTIONS[i].key;
    }
    return 'features';
  }

  function hourIndex() {
    return Math.floor(Date.now() / 3600000) % POOL.length;
  }

  function heroStyle() {
    return "background-image:url('" + POOL[hourIndex()] + "')";
  }

  function coverHTML(a) {
    try { return typeof coverArt === 'function' ? coverArt(a) : ''; } catch (e) { return ''; }
  }

  function openHTML(a) {
    return "open_('" + esc(a.id) + "')";
  }

  function sectionHTML(sec, items) {
    if (!items.length) return '';
    var lead = items.filter(function (a) { return a.img; })[0] || items[0];
    var rest = items.filter(function (a) { return a !== lead; }).slice(0, 4);
    var list = rest.map(function (a) {
      return '<div class="lal-item" onclick="' + openHTML(a) + '">' +
        '<div class="lal-thumb">' + coverHTML(a) + '</div>' +
        '<div class="lal-txt"><div class="lal-e">' + esc(a.eyebrow || a.sub || '') + '</div>' +
        '<h3>' + esc(a.headline) + '</h3>' +
        '<p>' + esc(a.stand || '') + '</p></div></div>';
    }).join('');
    return '<section class="lal-sec" id="lal-' + sec.key + '">' +
      '<div class="lal-sh"><span class="lal-st">' + esc(sec.title) + '</span>' +
      '<span class="lal-sb">' + esc(sec.blurb) + '</span></div>' +
      '<div class="lal-grid">' +
      '<div class="lal-lead" onclick="' + openHTML(lead) + '">' + coverHTML(lead) +
      '<div class="lal-lead-t"><div class="lal-e">' + esc(lead.eyebrow || lead.sub || '') + '</div>' +
      '<h2>' + esc(lead.headline) + '</h2><p>' + esc(lead.stand || '') + '</p></div></div>' +
      '<div class="lal-list">' + list + '</div>' +
      '</div></section>';
  }

  function islandOptions() {
    return '<option value="">All islands</option>' + ISLANDS.map(function (pair) {
      return '<option value="' + esc(pair[0]) + '">' + esc(pair[0]) + '</option>';
    }).join('');
  }

  function heroHTML() {
    return '<section class="lal-hero" id="lalHero">' +
      '<div class="lal-bg" id="lalBg" style="' + heroStyle() + '"></div>' +
      '<div class="lal-hero-in">' +
      '<div class="lal-kick">The Caribbean Ledger &middot; Culture</div>' +
      '<h1 class="lal-h1">Life &amp; Arts</h1>' +
      '<p class="lal-deck">Art, music, food, travel, style and the culture of the lime, across the Caribbean.</p>' +
      '<div class="lal-search">' +
      '<input id="lalQ" type="text" placeholder="Search Life &amp; Arts: an artist, a beach, a festival, a table..." />' +
      '<select id="lalIsland" aria-label="Island">' + islandOptions() + '</select>' +
      '<button id="lalGo" type="button">Search</button></div>' +
      '</div></section>' +
      '<div class="lal-wrap">' +
      '<div id="lalResults" class="lal-results" hidden></div>' +
      '<div id="lalSections">' + sectionsHTML() + '</div>' +
      '</div>';
  }

  function sectionsHTML() {
    var recs = lifeRecords();
    var buckets = {};
    SECTIONS.forEach(function (s) { buckets[s.key] = []; });
    recs.forEach(function (a) { buckets[sectionOf(a)].push(a); });
    return SECTIONS.map(function (s) { return sectionHTML(s, buckets[s.key]); }).join('');
  }

  function resultCard(a) {
    return '<div class="lal-card" onclick="' + openHTML(a) + '">' +
      '<div class="lal-cv">' + coverHTML(a) + '</div>' +
      '<div class="lal-e">' + esc(a.eyebrow || a.sub || '') + '</div>' +
      '<h3>' + esc(a.headline) + '</h3>' +
      '<p>' + esc(a.stand || '') + '</p></div>';
  }

  function runSearch() {
    var q = (document.getElementById('lalQ').value || '').trim().toLowerCase();
    var isl = document.getElementById('lalIsland').value || '';
    var box = document.getElementById('lalResults');
    var secs = document.getElementById('lalSections');
    if (!q && !isl) {
      box.hidden = true; box.innerHTML = ''; secs.hidden = false; return;
    }
    var hits = lifeRecords().filter(function (a) {
      if (isl && islandOf(a) !== isl) return false;
      if (!q) return true;
      var t = ((a.headline || '') + ' ' + (a.stand || '') + ' ' + (a.sub || '') + ' ' + (a.eyebrow || '')).toLowerCase();
      return t.indexOf(q) >= 0;
    });
    var label = (isl ? ' on ' + isl : '') + (q ? ' for "' + esc(q) + '"' : '');
    box.innerHTML = '<div class="lal-rh">' + hits.length + ' stor' + (hits.length === 1 ? 'y' : 'ies') + label + '</div>' +
      (hits.length ? '<div class="lal-results-grid">' + hits.slice(0, 24).map(resultCard).join('') + '</div>'
        : '<p class="lal-none">Nothing filed here yet. Try another island or word.</p>');
    box.hidden = false; secs.hidden = true;
  }

  function wire() {
    var go = document.getElementById('lalGo');
    var q = document.getElementById('lalQ');
    var isl = document.getElementById('lalIsland');
    if (go) go.onclick = runSearch;
    if (q) q.onkeydown = function (e) { if (e.key === 'Enter') runSearch(); };
    if (isl) isl.onchange = runSearch;
  }

  function refreshHero() {
    var bg = document.getElementById('lalBg');
    if (bg) bg.style.backgroundImage = "url('" + POOL[hourIndex()] + "')";
  }

  function build(c) {
    c.innerHTML = heroHTML();
    c.setAttribute('data-lal', '1');
    wire();
  }

  function check() {
    var c = document.getElementById('view');
    if (!c) return;
    var h = c.querySelector('.pl-h1');
    if (!h || h.textContent.trim() !== 'Life & Arts') return;
    if (c.querySelector('#lalHero')) return;
    build(c);
  }

  function start() {
    var c = document.getElementById('view');
    if (!c) return;
    new MutationObserver(check).observe(c, { childList: true, subtree: true });
    setInterval(refreshHero, 60000);
    check();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();
