/* BusJatri — app logic. Hash-based router over a single local JSON dataset. */

let DATA = null, BUSES = {}, ROUTES = {}, STOPS = {}, FULL_BUSES = null, LANG = 'en', SN = [], TOP_ROUTES = null, FULL_PROMISE = null;

const ICONS = {
  bus: '<svg class="icon" viewBox="0 0 24 24"><path d="M4 16V6a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v10"/><path d="M4 16h16"/><path d="M4 16v2a1 1 0 0 0 1 1h1a1 1 0 0 0 1-1v-2"/><path d="M17 16v2a1 1 0 0 0 1 1h1a1 1 0 0 0 1-1v-2"/><path d="M6 10h12"/><circle cx="7.5" cy="16" r="0"/></svg>',
  sun: '<svg class="icon" viewBox="0 0 24 24"><circle cx="12" cy="12" r="4"/><path d="M12 2v2.5M12 19.5V22M4.2 4.2l1.8 1.8M18 18l1.8 1.8M2 12h2.5M19.5 12H22M4.2 19.8 6 18M18 6l1.8-1.8"/></svg>',
  moon: '<svg class="icon" viewBox="0 0 24 24"><path d="M20.5 14.5a8.5 8.5 0 1 1-9-11 7 7 0 0 0 9 11Z"/></svg>',
  chevronLeft: '<svg class="icon" viewBox="0 0 24 24"><path d="M14.5 5 8 12l6.5 7"/></svg>',
  clock: '<svg class="icon" viewBox="0 0 24 24"><circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/></svg>',
  map: '<svg class="icon" viewBox="0 0 24 24"><path d="M9 4 3 6.5v13L9 17l6 3 6-2.5v-13L15 7 9 4Z"/><path d="M9 4v13M15 7v13"/></svg>',
  pin: '<svg class="icon" viewBox="0 0 24 24"><path d="M12 21s7-6.1 7-11.3A7 7 0 0 0 5 9.7C5 14.9 12 21 12 21Z"/><circle cx="12" cy="9.5" r="2.3"/></svg>',
  stops: '<svg class="icon" viewBox="0 0 24 24"><circle cx="6" cy="6" r="2"/><circle cx="6" cy="18" r="2"/><path d="M6 8v8"/><path d="M6 12h9a3 3 0 0 0 3-3V7"/></svg>',
  search: '<svg class="icon" viewBox="0 0 24 24"><circle cx="10.5" cy="10.5" r="6.5"/><path d="m20 20-4.3-4.3"/></svg>',
  mountain: '<svg class="icon" viewBox="0 0 24 24"><path d="m3 19 6.5-11L14 15l2.5-4L21 19Z"/></svg>',
  waves: '<svg class="icon" viewBox="0 0 24 24"><path d="M2 8c2 2 4 2 6 0s4-2 6 0 4 2 6 0"/><path d="M2 14c2 2 4 2 6 0s4-2 6 0 4 2 6 0"/><path d="M2 20c2 2 4 2 6 0s4-2 6 0 4 2 6 0"/></svg>',
  landmark: '<svg class="icon" viewBox="0 0 24 24"><path d="M4 10h16L12 4z"/><path d="M5 10v9M9 10v9M15 10v9M19 10v9"/><path d="M3 21h18"/></svg>',
  building: '<svg class="icon" viewBox="0 0 24 24"><rect x="5" y="3" width="14" height="18" rx="1"/><path d="M9 7h.01M9 11h.01M9 15h.01M15 7h.01M15 11h.01M15 15h.01"/></svg>',
  factory: '<svg class="icon" viewBox="0 0 24 24"><path d="M3 21V11l5 3v-3l5 3V9l5 3v9Z"/><path d="M3 21h18"/><path d="M8 5.5c0-1 1-1 1-2s-1-1-1-2"/></svg>',
  train: '<svg class="icon" viewBox="0 0 24 24"><rect x="5" y="4" width="14" height="13" rx="3"/><path d="M5 11h14"/><circle cx="9" cy="17.5" r="1.4"/><circle cx="15" cy="17.5" r="1.4"/><path d="m8 21-2 2M16 21l2 2"/></svg>',
  trees: '<svg class="icon" viewBox="0 0 24 24"><path d="M8 3 4 9h2l-3 5h4v6M8 3l4 6h-2l3 5h-4"/><path d="M17 7l-3.5 6H15l-2.5 4.5H18v5.5"/></svg>',
  cog: '<svg class="icon" viewBox="0 0 24 24"><circle cx="12" cy="12" r="3"/><path d="M12 3v2.2M12 18.8V21M21 12h-2.2M5.2 12H3M18.4 5.6l-1.5 1.5M7.1 16.9l-1.5 1.5M18.4 18.4l-1.5-1.5M7.1 7.1 5.6 5.6"/></svg>',
  dome: '<svg class="icon" viewBox="0 0 24 24"><path d="M5 15a7 7 0 0 1 14 0"/><path d="M3 19h18M12 8V4M10 4h4"/><path d="M6 15v4M18 15v4"/></svg>',
  compass: '<svg class="icon" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="m14.5 9.5-1.8 5.2-5.2 1.8 1.8-5.2z"/></svg>',
  ticket: '<svg class="icon" viewBox="0 0 24 24"><path d="M3 8a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v2a2 2 0 0 0 0 4v2a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-2a2 2 0 0 0 0-4Z"/><path d="M10 6v12" stroke-dasharray="2 3"/></svg>',
  alert: '<svg class="icon" viewBox="0 0 24 24"><path d="M12 3 2 20h20L12 3Z"/><path d="M12 10v4M12 17h.01"/></svg>',
  info: '<svg class="icon" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M12 11v5.5M12 7.5h.01"/></svg>',
  data: '<svg class="icon" viewBox="0 0 24 24"><path d="M4 6c0-1.7 3.6-3 8-3s8 1.3 8 3-3.6 3-8 3-8-1.3-8-3Z"/><path d="M4 6v12c0 1.7 3.6 3 8 3s8-1.3 8-3V6"/><path d="M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/></svg>',
};

const BN_PLACES = (window.BJLang && window.BJLang.places) || {};
const BN_PLACE_KEYS = (window.BJLang && window.BJLang.keys) || [];
function pn(s) {
  return (LANG === 'bn' && BN_PLACES[s]) ? BN_PLACES[s] : s;
}
function bnBusName(s) {
  if (window.BJLang) return window.BJLang.translate(s);
  return String(s == null ? '' : s);
}

const PLACE_ICONS = {
  Mukutmanipur: 'waves', Digha: 'waves', Bankura: 'landmark', Kolkata: 'building',
  Asansol: 'factory', Burdwan: 'train', Jhargram: 'trees', Purulia: 'mountain',
  Durgapur: 'cog', Khatra: 'bus', Bishnupur: 'dome', Medinipur: 'pin',
  Tarapith: 'dome', Mayapur: 'dome', Darjeeling: 'mountain',
};
const FEATURED_PLACES = ['Kolkata', 'Digha'];

const TAG_BN = {
  'Sea Beach': 'সমুদ্র সৈকত',
  'Lake & Dam': 'হ্রদ ও ড্যাম',
  'Terracotta Temples': 'টেরাকোটা মন্দির',
  'Forest & Palaces': 'অরণ্য ও প্রাসাদ',
  'Hills & Falls': 'পাহাড় ও ঝরনা',
  'Temple Town': 'তীর্থ শহর',
  Pilgrimage: 'পুণ্যতীর্থ',
  Shantiniketan: 'শান্তিনিকেতন',
  'City of Joy': 'আনন্দের শহর',
  'Beach Resort': 'সৈকত রিসর্ট',
  'Heritage Trails': 'ঐতিহ্য ভ্রমণ',
  'Hill Station': 'শৈলশহর',
};

const POPULAR_PLACES = [
  { name: 'Digha', tag: 'Sea Beach' },
  { name: 'Mukutmanipur', tag: 'Lake & Dam' },
  { name: 'Bishnupur', tag: 'Terracotta Temples' },
  { name: 'Jhargram', tag: 'Forest & Palaces' },
  { name: 'Purulia', tag: 'Hills & Falls' },
  { name: 'Tarapith', tag: 'Temple Town' },
  { name: 'Mayapur', tag: 'Pilgrimage' },
  { name: 'Bolpur', tag: 'Shantiniketan' },
  { name: 'Kolkata', tag: 'City of Joy' },
  { name: 'Mandarmani', tag: 'Beach Resort' },
  { name: 'Bankura', tag: 'Heritage Trails' },
  { name: 'Darjeeling', tag: 'Hill Station' },
];

function icon(name) { return ICONS[name] || ''; }

function renderInitialSkeleton() {
  if (document.querySelector('#app .hero')) return; /* 2026-09-25: static hero in index.html already painted */
  document.getElementById('app').innerHTML = `
  <div class="hero">
    <div class="hero-inner skel-hero">
      <div class="skel skel-line" style="width:40%;height:26px"></div>
      <div class="skel skel-line" style="width:60%"></div>
      <div class="skel" style="height:150px;border-radius:20px;margin-top:20px"></div>
    </div>
  </div>
  <div class="section"><div class="container">
    <div class="skel skel-line" style="width:160px;height:20px;margin:0 0 16px"></div>
    <div class="skel-grid">${Array(8).fill('<div class="skel skel-card"></div>').join('')}</div>
  </div></div>`;
}

async function loadData() {
  renderInitialSkeleton();
  try {
    let home = (typeof window !== 'undefined' && window.__bjHomePromise) ? await window.__bjHomePromise : null;
    if (!home) {
      const res = await fetch('data/home-index.json');
      if (!res.ok) throw new Error('HTTP ' + res.status);
      home = await res.json();
    }
    DATA = { meta: home.meta || {}, lv: home.lv || null };
    SN = home.sn || [];
    TOP_ROUTES = home.top || [];
    BUSES = {}; ROUTES = {}; STOPS = {};
    window.addEventListener('hashchange', render);
    if (typeof window !== 'undefined' && window.__bjPendingSearch) {
      window.__bjPendingSearch = false;
      doSearch();
    } else {
      render();
    }
    var kicked = false;
    var kick = function () {
      if (kicked) return;
      if (document.visibilityState === 'hidden') { setTimeout(kick, 5000); return; }
      kicked = true;
      ensureFullData().then(function () { renderBoard(); }).catch(function () {});
    };
    var conn = navigator && navigator.connection;
    var saveNet = !!(conn && (conn.saveData || /(^2g|slow-2g)/.test(conn.effectiveType || '')));
    if (!saveNet) {
      if (typeof requestIdleCallback === 'function') {
        requestIdleCallback(function () { setTimeout(kick, 3500); }, { timeout: 4500 });
      } else {
        setTimeout(kick, 4000);
      }
    }
    document.addEventListener('input', function () {
      if (DATA && DATA.buses) return;
      kick();
    }, { passive: true });
    document.addEventListener('focusin', function () {
      if (DATA && DATA.buses) return;
      kick();
    }, { passive: true, capture: true });
    document.addEventListener('pointerdown', function (ev) {
      if (DATA && DATA.buses) return;
      if (ev.target && ev.target.closest && ev.target.closest('.search-box, .route-chips, .place-cards, .lv-board, .lv-findbtn, .lv-tabs')) kick();
    }, { passive: true });
  } catch (e) {
    try {
      await ensureFullData();
      window.addEventListener('hashchange', render);
      render();
      return;
    } catch (e2) {}
    document.getElementById('app').innerHTML = `
    <div class="container"><div class="error-panel">
      ${icon('alert')}
      <p><strong>Could not load the timetable.</strong><br>${esc(e.message)}</p>
      <button class="retry-btn" onclick="loadData()">Try again</button>
    </div></div>`;
  }
}

function ensureFullData() {
  if (DATA && DATA.buses) return Promise.resolve();
  if (!FULL_PROMISE) {
    FULL_PROMISE = fetch('data/app-index.json').then(function (res) {
      if (!res.ok) { FULL_PROMISE = null; throw new Error('HTTP ' + res.status); }
      return res.json();
    }).then(function (full) {
      DATA = full;
      BUSES = {};
      DATA.buses.forEach(function (b) {
        if (!b.total_stoppages && b.sx) b.total_stoppages = b.sx.length;
        BUSES[b.id] = b;
      });
      ROUTES = DATA.routes || {};
      STOPS = DATA.stops || {};
      if (DATA.sn && DATA.sn.length) SN = DATA.sn;
      __BJ_STOP_IDX = null;
      if (typeof window !== 'undefined' && typeof requestAnimationFrame === 'function') {
        setTimeout(function () { try { bjBuildStopIdx(); } catch (e) {} }, 50);
      }
    }).catch(function (err) { FULL_PROMISE = null; throw err; });
  }
  return FULL_PROMISE;
}

function setLang(l) {
  if (window.BJLang) return window.BJLang.setLang(l);
  LANG = l === 'bn' ? 'bn' : 'en';
  document.body.classList.toggle('lang-bn', LANG === 'bn');
  render();
}

/* Central language system owns the state; homepage only updates its renderer. */
document.addEventListener('bj:langchange', function (ev) {
  var next = ev && ev.detail && ev.detail.lang === 'bn' ? 'bn' : 'en';
  if (LANG !== next) {
    LANG = next;
    render();
  }
});

function toggleTheme() {
  const cur = document.body.classList.contains('dark') ||
    document.documentElement.getAttribute('data-theme') === 'dark' ? 'dark' : 'light';
  const next = cur === 'dark' ? 'light' : 'dark';
  document.body.classList.toggle('dark', next === 'dark');
  document.documentElement.setAttribute('data-theme', next);
  try {
    localStorage.setItem('bj-theme', next);
    localStorage.setItem('seo-theme', next);
  } catch (e) {}
  updateThemeIcon(next);
}

function updateThemeIcon(theme) {
  const btn = document.getElementById('themeBtn');
  if (btn) btn.innerHTML = theme === 'dark' ? icon('sun') : icon('moon');
}

(function () {
  try {
    const saved = localStorage.getItem('bj-theme') || localStorage.getItem('seo-theme');
    if (saved === 'dark' || saved === 'light') {
      document.documentElement.setAttribute('data-theme', saved);
      document.body.classList.toggle('dark', saved === 'dark');
    }
  } catch (e) {}
})();

function esc(s) {
  return String(s || '').replace(/[<>&"]/g, c => ({ '<': '&lt;', '>': '&gt;', '&': '&amp;', '"': '&quot;' }[c]));
}
function slug(s) {
  return String(s || '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$|/g, '');
}

function parseTime(t) {
  if (!t) return null;
  const m = t.match(/(\d{1,2}):(\d{2})\s*(AM|PM)?/i);
  if (!m) return null;
  let h = parseInt(m[1], 10), min = parseInt(m[2], 10);
  const ap = (m[3] || '').toUpperCase();
  if (ap === 'PM' && h < 12) h += 12;
  if (ap === 'AM' && h === 12) h = 0;
  return h * 60 + min;
}

function minutesNow() {
  const d = new Date();
  return d.getHours() * 60 + d.getMinutes();
}

function busTypeBadge(t) {
  if (!t) return '';
  const g = t.toLowerCase();
  if (g.includes('gov') || g.includes('sbstc') || g.includes('nbstc') || g.includes('wbtc'))
    return '<span class="badge badge-govt">Govt</span>';
  if (g.includes('ac') && !g.includes('non'))
    return '<span class="badge badge-ac">AC</span>';
  return '<span class="badge badge-private">Pvt</span>';
}

function timeOrDash(t) {
  return t ? `<span class="stop-time">${esc(t)}</span>` : `<span class="no-time">—</span>`;
}

/* Time query support (UX audit 2026-09-19): "8:15", "8pm", "20:00" */
function looksLikeTime(q) {
  q = String(q || '').trim().toLowerCase();
  return /^\d{1,2}:\d{2}\s*(am|pm)?$/.test(q) || /^\d{1,2}\s*(am|pm)$/.test(q);
}
function parseClock(q) {
  q = String(q || '').trim().toLowerCase().replace(/\s+/g, '');
  const m = /^(\d{1,2})(?::(\d{2}))?(am|pm)?$/.exec(q);
  if (!m) return null;
  let h = +m[1], mi = m[2] ? +m[2] : 0, ap = m[3];
  if (mi > 59) return null;
  if (ap) { if (h < 1 || h > 12) return null; h %= 12; if (ap === 'pm') h += 12; }
  else if (h > 23) return null;
  return h * 60 + mi;
}
function bjSyncClearBtns() {
  ['fromInput', 'toInput', 'stopInput'].forEach(function (id) {
    var inp = document.getElementById(id);
    if (!inp) return;
    var f = inp.closest && inp.closest('.search-field');
    if (f) f.classList.toggle('has-val', !!(inp.value && inp.value.trim()));
  });
}
function bjClearField(id) {
  var inp = document.getElementById(id);
  if (!inp) return;
  inp.value = '';
  bjSyncClearBtns();
  inp.focus();
}
function bjGetRecents() {
  try { return JSON.parse(localStorage.getItem('bj-recent-searches') || '[]') || []; } catch (e) { return []; }
}
function bjSaveRecent(from, to, stop) {
  if (!from && !to && !stop) return;
  try {
    var cur = bjGetRecents();
    var key = (from + '|' + to + '|' + stop).toLowerCase();
    cur = cur.filter(function (x) { return ((x.from || '') + '|' + (x.to || '') + '|' + (x.stop || '')).toLowerCase() !== key; });
    cur.unshift({ from: from, to: to, stop: stop });
    localStorage.setItem('bj-recent-searches', JSON.stringify(cur.slice(0, 4)));
  } catch (e) {}
}
function bjClearRecents() {
  try { localStorage.removeItem('bj-recent-searches'); } catch (e) {}
  bjRenderRecents();
}
function bjRunRecent(i) {
  var item = bjGetRecents()[i];
  if (!item) return;
  var f = document.getElementById('fromInput'), t = document.getElementById('toInput'), s = document.getElementById('stopInput');
  if (f) f.value = item.from || '';
  if (t) t.value = item.to || '';
  if (s) s.value = item.stop || '';
  bjSyncClearBtns();
  doSearch();
}
function bjRenderRecents() {
  var wrap = document.getElementById('bjRecentWrap');
  if (!wrap) return;
  var list = bjGetRecents();
  if (!list.length) { wrap.innerHTML = ''; if (wrap.style) wrap.style.display = 'none'; return; }
  if (wrap.style) wrap.style.display = '';
  wrap.innerHTML = '<span class="bj-rec-lbl"><span class="label-en">Recent:</span><span class="label-bn">সাম্প্রতিক:</span></span>' +
    list.map(function (r, idx) {
      var lbl = (r.from && r.to) ? (esc(r.from) + ' → ' + esc(r.to)) : esc(r.stop || r.from || r.to);
      return '<button type="button" class="bj-rec-chip" onclick="bjRunRecent(' + idx + ')">' + lbl + '</button>';
    }).join('') +
    '<button type="button" class="bj-rec-clr" onclick="bjClearRecents()" aria-label="Clear recent searches" title="Clear recent">✕</button>';
}
document.addEventListener('input', function (e) {
  if (e.target && (e.target.id === 'fromInput' || e.target.id === 'toInput' || e.target.id === 'stopInput')) bjSyncClearBtns();
}, { passive: true });
function doSearch() {
  if (window.bjAcHide) window.bjAcHide();
  const from = (document.getElementById('fromInput')?.value || '').trim();
  const to = (document.getElementById('toInput')?.value || '').trim();
  const stop = (document.getElementById('stopInput')?.value || '').trim();
  if (!from && !to && !stop) {
    document.querySelectorAll('.search-btn.is-busy').forEach(b => {
      b.classList.remove('is-busy');
      b.removeAttribute('aria-busy');
    });
    const emptyBox = document.querySelector('.empty-search');
    const sb = document.querySelector('.search-box');
    const fi = document.getElementById('fromInput');
    if (sb) { sb.classList.remove('bj-shake'); void sb.offsetWidth; sb.classList.add('bj-shake'); }
    if (emptyBox) { emptyBox.classList.add('show'); }
    if (fi) fi.focus();
    return;
  }
  const emptyBox = document.querySelector('.empty-search');
  if (emptyBox) emptyBox.classList.remove('show');
  document.querySelectorAll('.search-btn').forEach(b => {
    b.classList.add('is-busy');
    b.setAttribute('aria-busy', 'true');
  });
  bjSaveRecent(from, to, stop);
  const q = new URLSearchParams();
  if (from) q.set('from', from);
  if (to) q.set('to', to);
  if (stop) q.set('stop', stop);
  const targetHash = '#/search?' + q.toString();
  if (window.__BJ_SEARCH_CACHE) delete window.__BJ_SEARCH_CACHE[targetHash];
  if (location.hash === targetHash) {
    render();
  } else {
    location.hash = targetHash;
  }
}

function swapFromTo() {
  const f = document.getElementById('fromInput');
  const t = document.getElementById('toInput');
  if (!f || !t) return;
  const tmp = f.value; f.value = t.value; t.value = tmp;
  document.querySelectorAll('.swap-btn').forEach(function (btn) {
    btn.classList.toggle('is-swapped');
  });
  bjSyncClearBtns();
}

function quickSearch(name) {
  const q = new URLSearchParams();
  q.set('from', name);
  location.hash = '#/search?' + q.toString();
}

/* 2026-09-28: same-name-different-place traps. 'Durgapur Bridge' is a
   Kolkata (Behala) landmark on Diamond Harbour Road and 'Dakshin Durgapur'
   is a South 24 Parganas village near Joynagar — neither is Durgapur city
   (Bardhaman district), so both are blocked from matching 'durgapur'. */
const PLACE_TRAPS = {
  'durgapurbridge': ['durgapur'],
  'dakshindurgapur': ['durgapur']
};

/* 2026-10-10: consonant-skeleton collisions. "Bankra" (a Howrah-district
   locality, incl. "Bankra More") and "Bankura" (the district town) both
   reduce to the skeleton "bnkr", so the fuzzy tier below made e.g. WBTC
   AC-2 - which stops at "Bankra More" - show up on the Bankura place page.
   These pairs are genuinely different places and must never cross-match. */
const DISTINCT_PLACE_PAIRS = [
  ['bankra', 'bankura'],
  ['chapra', 'chopra'],
  ['paarashya', 'purusha'], ['parashya', 'purusha'],
  ['paarashya', 'purash'], ['parashya', 'purash'],
  ['kolaghat', 'kalighat'],
  ['baruipur', 'birpara'],
  ['sealdah', 'saldiha'],
  ['kona', 'khanna'],
  ['batanagar', 'bhattanagar'],
  ['shikarpur', 'shikharpur'],
  ['sikarpur', 'shikharpur'],
  ['kandra', 'khandra'],
  ['noapara', 'napara'],
  ['salboni', 'salbani'],
  ['dhantala', 'dhantola'],
  ['boalia', 'balia'],
  ['bhatar', 'batar'],
  ['gajar', 'gojar'],
  ['atghora', 'atghara'],
  ['gobindapur', 'gabindapur'],
  ['phulberia', 'fulberia'],
  ['shyampur', 'syampur'],
  ['panchanantala', 'ponchanantala'],
  ['simulia', 'shimulia']
];
function distinctPlaceBlocked(v, q) {
  for (let i = 0; i < DISTINCT_PLACE_PAIRS.length; i++) {
    const a = DISTINCT_PLACE_PAIRS[i][0], b = DISTINCT_PLACE_PAIRS[i][1];
    const hasA = v.includes(a), hasB = v.includes(b);
    if (hasA && !hasB && q.includes(b) && !q.includes(a)) return true;
    if (hasB && !hasA && q.includes(a) && !q.includes(b)) return true;
  }
  return false;
}
const __STR_META = new Map();
function getStrMeta(s) {
  const raw = String(s || '');
  let m = __STR_META.get(raw);
  if (m) return m;
  const lRaw = raw.toLowerCase().trim();
  const l = lRaw.indexOf('centre') > -1 ? lRaw.replace(/\bcentre\b/g, 'center') : lRaw;
  const tk = l.replace(/[^a-z0-9\u0980-\u09ff]/g, '');
  const c = tk.replace(/ac$/, '');
  const isBn = /[\u0980-\u09ff]/.test(l);
  const w = isBn ? l.split(/[\s,()\[\]\-–—/.]+/).filter(Boolean) : l.split(/[^a-z0-9]+/).filter(Boolean);
  m = { l: l, tk: tk, c: c, isBn: isBn, w: w };
  if (__STR_META.size < 16000) __STR_META.set(raw, m);
  return m;
}
function wordMatchesMeta(vm, qm) {
  const vt = vm.w, qt = qm.w;
  if (!vt.length || !qt.length) return false;
  if (qm.isBn) {
    if (vt.length < qt.length) return false;
    for (let i = 0; i <= vt.length - qt.length; i++) {
      let ok = true;
      for (let k = 0; k < qt.length; k++) {
        if (vt[i + k] !== qt[k]) { ok = false; break; }
      }
      if (ok) return true;
    }
    return false;
  }
  if (qt.length === 1) {
    const w = qt[0];
    if (vm.l.indexOf(w) === -1) return false;
    for (let i = 0; i < vt.length; i++) {
      if (vt[i] === w) return true;
      if (w.length >= 4 && vt[i].startsWith(w)) {
        const rem = vt[i].slice(w.length);
        if (/^(more|stand|busstand|bazar|bazaar|bypass|station|stn|bridge|gate|town|crossing|depot|terminal)$/.test(rem)) return true;
      }
    }
    return false;
  }
  if (vt.length < qt.length || vm.l.indexOf(qt[0]) === -1) return false;
  for (let i = 0; i <= vt.length - qt.length; i++) {
    let ok = true;
    for (let k = 0; k < qt.length; k++) {
      if (vt[i + k] !== qt[k]) { ok = false; break; }
    }
    if (ok) return true;
  }
  return false;
}
function wordMatches(v, q) {
  return wordMatchesMeta(getStrMeta(v), getStrMeta(q));
}
/* Vowel-aware phonetic normalizer for WB Bengali->English transliteration
   variants (Mallarpur/Mollarpur, Tarapith/Tarapeeth, Paarashya/Parashya,
   Borjora/Barjora, Bolgona/Balgona). Memoized at module scope so 6,453-stop
   scans run at O(1) lookup cost (< 20 ms total per search). Keeps first-
   syllable vowels and Roman numerals (i/ii/iii) / digits intact so
   unrelated stops like Tetulia/Tullya or City Centre I/II never collide. */
const __PHON_CACHE = new Map();
function phonNorm(s) {
  const raw = String(s || '');
  const hit = __PHON_CACHE.get(raw);
  if (hit !== undefined) return hit;
  let x = raw.toLowerCase().trim().replace(/\([^)]*\)/g, ' ').replace(/\[[^\]]*\]/g, ' ').replace(/[^a-z0-9]/g, '');
  if (x) {
    x = x
      .replace(/aa/g, 'a').replace(/ee/g, 'i').replace(/oo/g, 'u').replace(/ou/g, 'u')
      .replace(/ae/g, 'e').replace(/ie/g, 'i').replace(/ey/g, 'i').replace(/au/g, 'ou')
      .replace(/bh/g, 'b').replace(/ph/g, 'f').replace(/dh/g, 'd').replace(/kh/g, 'k')
      .replace(/th/g, 't').replace(/gh/g, 'g').replace(/jh/g, 'j').replace(/chh/g, 'ch')
      .replace(/sh/g, 's').replace(/z/g, 'j').replace(/v/g, 'w')
      .replace(/([bcdfghjklmnpqrstvwxyz])e(?=[bcdfghjklmnpqrstvwxyz]|$)/g, function (m, c, off) {
        return off >= 2 ? c : m;
      })
      .replace(/o/g, 'a')
      .replace(/(ia|ya)$/g, 'ia')
      .replace(/([a-hj-z])\1+/g, '$1');
  }
  if (__PHON_CACHE.size < 16000) __PHON_CACHE.set(raw, x);
  return x;
}
if (typeof window !== 'undefined') window.bjPhonNorm = phonNorm;
function placeMatchesCore(value, query) {
  const vm = getStrMeta(value), qm = getStrMeta(query);
  if (!vm.l || !qm.l || !vm.tk || !qm.tk) return false;
  if (PLACE_TRAPS[vm.tk] && PLACE_TRAPS[vm.tk].indexOf(qm.tk) > -1) return false;
  if (vm.l === qm.l) return true;
  if (!vm.c || !qm.c) return false;
  if (wordMatchesMeta(vm, qm)) return !distinctPlaceBlocked(vm.l, qm.l);
  if (vm.c === qm.c) return true;
  if (vm.c.length >= 4 && qm.c.length >= 4 && phonNorm(vm.l) === phonNorm(qm.l)) {
    return !distinctPlaceBlocked(vm.l, qm.l);
  }
  /* 2026-09-29: qualifier tier — query adds a generic suffix to a shorter
     value, e.g. value "Howrah" should match query "howrah station" or
     "howrah bus stand". Reverse of the v.includes(q) tier above. Only
     whitelisted suffix words, value >= 4 chars, so unrelated strings
     can't creep in; PLACE_TRAPS above still apply. */
  if (vm.c.length >= 4 && qm.c.startsWith(vm.c)) {
    const rem = qm.c.slice(vm.c.length);
    if (/^(station|stn|busstand|bustand|junction|jn|terminal|depot|court|airport|road|rd|stand|college|university|stadium)$/.test(rem)) {
      return !distinctPlaceBlocked(vm.l, qm.l);
    }
  }
  /* Allow 1-2 dropped vowel typos on >= 5-char queries (e.g. Durgpr -> Durgapur) */
  if (!vm.isBn && !qm.isBn && qm.w.length === 1 && qm.c.length >= 5) {
    const v0 = vm.w[0] || '', q0 = qm.c;
    const diff = v0.length - q0.length;
    if (diff >= 1 && diff <= 2 && v0.slice(0, 2) === q0.slice(0, 2) && v0[v0.length - 1] === q0[q0.length - 1]) {
      let vi = 0, qi = 0, okSub = true;
      while (vi < v0.length && qi < q0.length) {
        if (v0[vi] === q0[qi]) { vi++; qi++; }
        else if ('aeiou'.indexOf(v0[vi]) > -1) vi++;
        else { okSub = false; break; }
      }
      while (okSub && vi < v0.length) {
        if ('aeiou'.indexOf(v0[vi]) > -1) vi++;
        else okSub = false;
      }
      if (okSub && qi === q0.length) return !distinctPlaceBlocked(vm.l, qm.l);
    }
  }
  return false;
}

/* Place alias groups: same town, different names (Bengali vs English
   spellings). The data mixes these spellings, so expand both sides of
   every comparison through the group table. Covers from/to route
   search, stoppage search and place pages (all use placeMatches). */
const PLACE_ALIAS_GROUPS = [
  ['contai', 'kanthi'],
  ['berhampore', 'baharampur'],
  ['bardhaman', 'burdwan', 'barddhaman'],
  ['kolkata', 'calcutta'],
  /* Central Kolkata Esplanade/Dharmatala refer to the same stand; outer hubs (Karunamoyee,
     Garia, Tollygunge, Kudghat, Santragachi) expand ONLY when user searches the parent city "Kolkata". */
  ['esplanade', 'dharmatala', 'dharmatola'],
  ['nababhat', 'nawabhat'],
  ['suri', 'siuri'],
  ['maugram', 'mougram'],
  ['arambagh', 'arambag'],
  ['chhatna', 'chatna'],
  ['guskara', 'gushkara', 'gukara'],
  ['barasat', 'chapadali', 'champadali'],
  ['siliguri', 'tenzing norgay', 'tncbt siliguri'],
  ['medinipur', 'midnapore', 'midnapur', 'midnapore town'],
  ['krishnanagar', 'krishnagar'],
  ['bolpur', 'santiniketan'],
  ['tarakeswar', 'tarakeshwar'],
  ['malda', 'english bazar', 'malda town'],
  ['cooch behar', 'koch bihar'],
  ['paarashya', 'parashya', 'paarashia', 'parashia'],
  ['jorehira', 'jorhira', 'jorhirah'],
  ['umarpur', 'omarpur'],
  ['bandwan', 'banduan', 'bandowan'],
  ['baroda chowkan', 'borda choukan', 'barda chaukan', 'barda choukan', 'barada chaukan', 'borda choukon'],
  ['natunhat', 'nutanhat'],
  ['natungram', 'nutangram'],
  ['seharabazar', 'seherabazar', 'sehara bazar'],
  ['sinthi', 'sinthee'],
  ['sainthia', 'sainthiya'],
  ['palashi', 'palasi'],
  ['paraj', 'paraz'],
  ['singhee', 'singi', 'singee'],
  ['siddha', 'sidha', 'sidda'],
  ['bolgona', 'balgona', 'balgana'],
  ['norja', 'narja'],
  ['bhowanipore', 'bhowanipor'],
  ['garhbhowanipur', 'garh bhowanipore', 'garh bhowanipur']
];
/* 1-way city->stand expansion: querying "Kolkata" matches Karunamoyee/Garia/Esplanade,
   but querying "Karunamoyee" does NOT bleed into Garia or Esplanade. */
const CITY_HUB_CHILDREN = {
  kolkata: ['esplanade', 'santragachi', 'garia', 'tollygunge', 'kudghat', 'karunamoyee', 'babughat', 'dharmatala', 'dharmatola'],
  calcutta: ['esplanade', 'santragachi', 'garia', 'tollygunge', 'kudghat', 'karunamoyee', 'babughat', 'dharmatala', 'dharmatola'],
  bardhaman: ['nababhat', 'nawabhat', 'alisha', 'tinkonia', 'ullash'],
  burdwan: ['nababhat', 'nawabhat', 'alisha', 'tinkonia', 'ullash'],
  barddhaman: ['nababhat', 'nawabhat', 'alisha', 'tinkonia', 'ullash']
};
const PLACE_ALIAS = {};
PLACE_ALIAS_GROUPS.forEach(function (g) { g.forEach(function (n) { PLACE_ALIAS[n] = g; }); });
if (typeof window !== 'undefined') {
  window.BJ_PLACE_ALIAS = PLACE_ALIAS;
  window.bjDistinctBlocked = distinctPlaceBlocked;
}
/* 2026-09-28: display-only canonical names — multi-stand towns read as one
   family: 'Durgapur Station' -> 'Durgapur (Station)', 'Bankura Bypass' ->
   'Bankura (Bypass)', intercity termini get their city: 'Karunamoyee' ->
   'Kolkata (Karunamoyee)'. Data files stay untouched (3,363 SEO pages safe);
   WBTC/Mini Bus city buses keep their raw locality names. */
const DISPLAY_NAME = {
  'durgapur station': 'Durgapur (Station)',
  'durgapur st.': 'Durgapur (Station)',
  'durgapur st': 'Durgapur (Station)',
  'durgapur city center': 'Durgapur (City Center)',
  'durgapur city centre': 'Durgapur (City Center)',
  'durgapur bus stand': 'Durgapur (Bus Stand)',
  'durgapur expressway': 'Durgapur (Expressway)',
  'bankura bypass': 'Bankura (Bypass)',
  'bankura bus stand': 'Bankura (Bus Stand)',
  'bankura station': 'Bankura (Station)',
  'bankura pump more': 'Bankura (Pump More)',
  'bankura pump': 'Bankura (Pump)',
  'bankura more': 'Bankura (More)',
  'bankura satighat bridge': 'Bankura (Satighat Bridge)',
  'karunamoyee': 'Kolkata (Karunamoyee)',
  'saltlake karunamoyee': 'Kolkata (Karunamoyee)',
  'esplanade': 'Kolkata (Esplanade)',
  'dharmatala': 'Kolkata (Dharmatala)',
  'dharmatola': 'Kolkata (Dharmatala)',
  'babughat': 'Kolkata (Babughat)'
};
function dispName(name, operator) {
  const d = DISPLAY_NAME[String(name || '').toLowerCase().trim()];
  if (!d) return name;
  if (/WBTC|Mini Bus/i.test(String(operator || ''))) return name;
  return d;
}
let __BN_REV = null;
function bnRevMap() {
  if (__BN_REV && __BN_REV.size) return __BN_REV;
  const m = new Map();
  const src = (typeof window !== 'undefined' && window.BJLang && window.BJLang.places) || BN_PLACES || {};
  Object.keys(src).forEach(function (en) {
    const bn = String(src[en] || '').trim();
    if (!bn) return;
    const keys = [bn, bn.replace(/\s+/g, '')];
    keys.forEach(function (k) {
      let arr = m.get(k);
      if (!arr) { arr = []; m.set(k, arr); }
      const el = en.toLowerCase();
      if (arr.indexOf(el) === -1) arr.push(el);
    });
  });
  if (m.size) __BN_REV = m;
  return m;
}
function bnToEnVariants(q) {
  const raw = String(q || '').trim();
  if (!/[\u0980-\u09ff]/.test(raw)) return [];
  const rev = bnRevMap();
  const compactBn = raw.replace(/\s+/g, '');
  const out = [];
  const addAll = arr => { if (arr) arr.forEach(x => { if (out.indexOf(x) === -1) out.push(x); }); };
  addAll(rev.get(raw));
  addAll(rev.get(compactBn));
  if (!out.length && compactBn.length >= 2) {
    rev.forEach(function (ens, bnKey) {
      if (bnKey.indexOf(compactBn) === 0 || (compactBn.length >= 3 && bnKey.indexOf(compactBn) > -1)) addAll(ens);
    });
  }
  return out;
}
if (typeof window !== 'undefined') window.bnToEnVariants = bnToEnVariants;
const __ALIAS_CACHE = new Map();
const __ALIAS_Q_CACHE = new Map();
function aliasVariants(name, expandHubs) {
  const k = String(name || '').toLowerCase().trim();
  const cache = expandHubs ? __ALIAS_Q_CACHE : __ALIAS_CACHE;
  const hit = cache.get(k);
  if (hit !== undefined) return hit;
  let res;
  const kBase = k.indexOf('(') > -1 ? k.replace(/\s*\([^)]*\)/g, '').trim()
    : k.replace(/\s+(?:junction\s+bus\s+stand|bus\s*stand|high\s+road|more|stand)\s*$/g, '').trim();
  const hasDirectAlias = !!(PLACE_ALIAS[k] || (kBase && PLACE_ALIAS[kBase]) || (expandHubs && (CITY_HUB_CHILDREN[k] || (kBase && CITY_HUB_CHILDREN[kBase]))));
  if (!/[\u0980-\u09ff]/.test(k) && !hasDirectAlias) {
    res = [k];
  } else {
    const out = [k];
    const bnEn = bnToEnVariants(k);
    const seeds = bnEn.length ? out.concat(bnEn) : out;
    if (kBase && seeds.indexOf(kBase) === -1) seeds.push(kBase);
    const expanded = seeds.slice();
    seeds.forEach(function (s) {
      const g = PLACE_ALIAS[s];
      if (g) g.forEach(function (a) { if (expanded.indexOf(a) === -1) expanded.push(a); });
      if (expandHubs && CITY_HUB_CHILDREN[s]) {
        CITY_HUB_CHILDREN[s].forEach(function (a) { if (expanded.indexOf(a) === -1) expanded.push(a); });
      }
    });
    res = expanded;
  }
  if (cache.size < 16000) cache.set(k, res);
  return res;
}
const __PM_Q = new Map();
function placeMatches(value, query) {
  const vStr = String(value || ''), qStr = String(query || '');
  if (!vStr || !qStr) return false;
  let qMap = __PM_Q.get(qStr);
  if (!qMap) {
    if (__PM_Q.size >= 80) __PM_Q.clear();
    qMap = new Map();
    __PM_Q.set(qStr, qMap);
  }
  const hit = qMap.get(vStr);
  if (hit !== undefined) return hit;
  let ok = placeMatchesCore(vStr, qStr);
  if (!ok) {
    const aq = aliasVariants(qStr, true);
    for (let i = 1; i < aq.length; i++) {
      if (placeMatchesCore(vStr, aq[i])) { ok = true; break; }
    }
  }
  if (!ok) {
    const av = aliasVariants(vStr, false);
    for (let i = 1; i < av.length; i++) {
      if (placeMatchesCore(av[i], qStr)) { ok = true; break; }
    }
  }
  qMap.set(vStr, ok);
  return ok;
}

/* Precomputed inverted stop/city index: matches query once against unique
   place names (~4,400) and returns only matching bus objects (< 20 ms). */
let __BJ_STOP_IDX = null;
function bjBuildStopIdx() {
  const buses = (typeof DATA !== 'undefined' && DATA && Array.isArray(DATA.buses)) ? DATA.buses : Object.values(BUSES || {});
  if (__BJ_STOP_IDX && __BJ_STOP_IDX.count === buses.length) return __BJ_STOP_IDX;
  const nameMap = new Map();
  const slugMap = new Map();
  const sn = (typeof DATA !== 'undefined' && DATA && DATA.sn) ? DATA.sn : null;
  const add = (name, b) => {
    if (!name) return;
    let s = nameMap.get(name);
    if (!s) { s = new Set(); nameMap.set(name, s); }
    s.add(b);
  };
  for (let i = 0; i < buses.length; i++) {
    const b = buses[i];
    add(b.origin, b);
    add(b.destination, b);
    if (b.stoppages && b.stoppages.length) {
      for (let k = 0; k < b.stoppages.length; k++) add(b.stoppages[k].name, b);
    } else if (b.sx && sn) {
      for (let k = 0; k < b.sx.length; k++) add(sn[b.sx[k]], b);
    }
  }
  const keys = Array.from(nameMap.keys());
  for (let i = 0; i < keys.length; i++) {
    const nm = keys[i];
    const sk = slug(nm);
    let ss = slugMap.get(sk);
    if (!ss) { ss = new Set(); slugMap.set(sk, ss); }
    const bset = nameMap.get(nm);
    if (bset) bset.forEach(b => ss.add(b));
  }
  __BJ_STOP_IDX = { count: buses.length, keys: keys, map: nameMap, slugMap: slugMap, buses: buses };
  return __BJ_STOP_IDX;
}
const __BJ_CAND_CACHE = new Map();
function bjFindCandidateBuses(query) {
  const idx = bjBuildStopIdx();
  const q = String(query || '').trim();
  if (!q) return idx.buses;
  const ck = idx.count + '|' + q.toLowerCase();
  const hit = __BJ_CAND_CACHE.get(ck);
  if (hit) return hit;
  const out = new Set();
  for (let i = 0; i < idx.keys.length; i++) {
    const nm = idx.keys[i];
    if (placeMatches(nm, q)) {
      const set = idx.map.get(nm);
      if (set) set.forEach(b => out.add(b));
    }
  }
  const arr = Array.from(out);
  if (__BJ_CAND_CACHE.size >= 250) __BJ_CAND_CACHE.clear();
  __BJ_CAND_CACHE.set(ck, arr);
  return arr;
}
function bjFindBusesBySlug(slugKey) {
  const idx = bjBuildStopIdx();
  const s = idx.slugMap.get(String(slugKey || ''));
  return s ? Array.from(s) : [];
}
if (typeof window !== 'undefined') {
  window.bjFindCandidateBuses = bjFindCandidateBuses;
  window.bjFindBusesBySlug = bjFindBusesBySlug;
}

function busDetailShard(id) {
  let h = 0x811c9dc5;
  const s = String(id || '');
  const bytes = typeof TextEncoder !== 'undefined' ? new TextEncoder().encode(s) : null;
  const n = bytes ? bytes.length : s.length;
  for (let i = 0; i < n; i++) {
    h = Math.imul(h ^ (bytes ? bytes[i] : (s.charCodeAt(i) & 0xff)), 0x01000193) >>> 0;
  }
  return 's' + (h & 63).toString(16).padStart(2, '0');
}

async function resolveBusIdAlias(id) {
  try {
    if (!window.__bjIdAliases) {
      const res = await fetch('data/id-aliases.json');
      window.__bjIdAliases = res.ok ? await res.json() : {};
    }
    const next = window.__bjIdAliases && window.__bjIdAliases[id];
    if (next && next !== id) return next;
  } catch (e) {}
  return null;
}
function migrateBusCommunityTimes(oldId, newId) {
  try {
    const k = 'busjatri-community-times-v1';
    const raw = localStorage.getItem(k);
    if (!raw || raw.indexOf(oldId + '|') === -1) return;
    const obj = JSON.parse(raw);
    let moved = false;
    Object.keys(obj).forEach(entry => {
      if (entry.indexOf(oldId + '|') === 0) {
        const nk = newId + entry.slice(oldId.length);
        if (!(nk in obj)) obj[nk] = obj[entry];
        delete obj[entry];
        moved = true;
      }
    });
    if (moved) localStorage.setItem(k, JSON.stringify(obj));
  } catch (e) {}
}
async function loadFullBus(id) {
  if (FULL_BUSES && FULL_BUSES[id]) return FULL_BUSES[id];
  try {
    const res = await fetch('data/bus-details/' + busDetailShard(id) + '.json');
    if (res.ok) {
      const shard = await res.json();
      if (!FULL_BUSES) FULL_BUSES = {};
      if (shard && typeof shard === 'object') {
        Object.assign(FULL_BUSES, shard);
        if (FULL_BUSES[id]) return FULL_BUSES[id];
      }
    }
  } catch (e) {}
  const aliased = await resolveBusIdAlias(id);
  if (aliased) {
    migrateBusCommunityTimes(id, aliased);
    try {
      const suffix = location.hash.includes('full=1') ? '?full=1' : '';
      history.replaceState(null, '', '#/bus/' + encodeURIComponent(aliased) + suffix);
    } catch (e) {}
    return await loadFullBus(aliased);
  }
  await loadFullBusData();
  return FULL_BUSES[id];
}
async function loadFullBusData() {
  if (FULL_BUSES) return FULL_BUSES;
  const res = await fetch('data/bus-details.json');
  if (!res.ok) throw new Error('Could not load bus details (HTTP ' + res.status + ')');
  FULL_BUSES = await res.json();
  return FULL_BUSES;
}
function freshnessNote() {
  const updated = DATA?.meta?.last_updated || '—';
  return `<div class="data-trust" role="note">Data last refreshed: <strong>${esc(updated)}</strong> · Schedules may change. Verify with the operator before travel.</div>`;
}
async function render() {
  const hash = location.hash.slice(1) || '/';
  const app = document.getElementById('app');
  /* 2026-09-25: bus pages only need their own ~1.5 KB bus-details file -
     never make them wait for the full 1.9 MB index. Other data pages
     (search/stop/route/place) do need it; show a spinner while it
     downloads instead of a frozen screen. */
  if (hash !== '/' && hash !== '' && !hash.startsWith('/bus/')) {
    if (!(DATA && DATA.buses)) {
      app.innerHTML = '<div class="container" style="padding:48px 16px;text-align:center">' +
        '<style>@keyframes bjspin{to{transform:rotate(360deg)}}.bj-ldr{display:inline-block;width:34px;height:34px;border:3px solid #e8ddc8;border-top-color:#b8791f;border-radius:50%;animation:bjspin .9s linear infinite;margin-bottom:14px}</style>' +
        '<div class="bj-ldr"></div>' +
        '<div style="font-size:15px">Loading all bus timings…</div>' +
        '<div class="label-bn" style="font-size:13px;color:var(--ink-dim);margin-top:4px">সব বাস টাইম টেবিল লোড হচ্ছে…</div>' +
        '</div>';
    }
    try { await ensureFullData(); } catch (e) {}
  }
  try {
    if (hash === '/' || hash === '') { document.title = 'BusJatri — West Bengal Bus Timetable | বাস যাত্রী'; renderHome(app); }
    else if (hash.startsWith('/search')) await renderSearch(app);
    else if (hash.startsWith('/route/')) renderRoute(app, decodeURIComponent(hash.slice(7)));
    else if (hash.startsWith('/bus/')) {
      app.innerHTML = `<div class="container" style="padding:40px"><div class="loading">Loading bus details…</div></div>`;
      try { await renderBus(app, decodeURIComponent(hash.slice(5))); } catch (e) { app.innerHTML = `<div class="container"><div class="error-panel"><p><strong>Could not load bus details.</strong><br>${esc(e.message)}</p></div></div>`; }
    }
    else if (hash.startsWith('/stop/')) renderStop(app, decodeURIComponent(hash.slice(6)));
    else if (hash.startsWith('/place/')) renderPlace(app, decodeURIComponent(hash.slice(7)));
    else if (hash.startsWith('/about')) renderAbout(app);
    else renderHome(app);
  } finally {
    document.querySelectorAll('.search-btn.is-busy').forEach(b => {
      b.classList.remove('is-busy');
      b.removeAttribute('aria-busy');
    });
  }
  window.scrollTo(0, 0);
  animateStats();
}

function animateStats() {
  document.querySelectorAll('.stat .num[data-target]').forEach(el => {
    const target = parseInt(el.dataset.target, 10) || 0;
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) { el.textContent = target.toLocaleString(); return; }
    const start = performance.now();
    const dur = 700;
    function step(now) {
      const p = Math.min(1, (now - start) / dur);
      const eased = 1 - Math.pow(1 - p, 3);
      el.textContent = Math.round(target * eased).toLocaleString();
      if (p < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  });
}

/* ===================== Live Departures Board (geo-aware) ===================== */
const LV_ORIGINS = [
  { name: 'Kolkata', lat: 22.56263, lon: 88.36304 },
  { name: 'Digha', lat: 21.62776, lon: 87.51965 },
  { name: 'Burdwan', lat: 23.2324, lon: 87.8678 },
  { name: 'Siliguri', lat: 26.71004, lon: 88.42851 },
  { name: 'Bankura', lat: 23.23241, lon: 87.0716 },
];
const LV_FALLBACK = ['Kolkata', 'Digha', 'Burdwan'];
let lvOrigin = null;
let lvNear = [];

function lvHaversine(lat1, lon1, lat2, lon2) {
  const R = 6371;
  const dLat = (lat2 - lat1) * Math.PI / 180;
  const dLon = (lon2 - lon1) * Math.PI / 180;
  const a = Math.sin(dLat/2)**2 + Math.cos(lat1*Math.PI/180)*Math.cos(lat2*Math.PI/180)*Math.sin(dLon/2)**2;
  return R * 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1-a));
}

function detectNearestStand() {
  if (!navigator.geolocation || !navigator.permissions || !navigator.permissions.query) return;
  navigator.permissions.query({ name: 'geolocation' }).then(function (p) {
    if (p.state !== 'granted') return;
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        const { latitude: lat, longitude: lon } = pos.coords;
        lvNear = LV_ORIGINS.map(o => ({ ...o, dist: lvHaversine(lat, lon, o.lat, o.lon) }))
          .sort((a, b) => a.dist - b.dist).slice(0, 4);
        if (lvNear.length && !lvOrigin) lvOrigin = lvNear[0].name;
        renderBoard();
      },
      () => {},
      { timeout: 5000, maximumAge: 300000 }
    );
  }).catch(function () {});
}

function lvGetOrigins() {
  if (lvNear.length) return lvNear;
  return LV_FALLBACK.map(n => ({ name: n, dist: null }));
}

function renderBoard() {
  const wrap = document.getElementById('lvBoard');
  if (!wrap) return;
  if (!lvOrigin) lvOrigin = lvGetOrigins()[0].name;
  const origins = lvGetOrigins();
  const now = minutesNow();
  const clockT = new Date().toLocaleTimeString('en-IN', { hour12: false, timeZone: 'Asia/Kolkata', hour: '2-digit', minute: '2-digit', second: '2-digit' });

  const originStop = STOPS[lvOrigin];
  const deps = originStop
    ? stopDepartures(slug(lvOrigin), originStop.bus_ids || Object.keys(BUSES), 10)
    : [];

  let rows = '';
  if (deps.length) {
    const nextIdx = deps.findIndex(d => d.diff > 0);
    const allPast = nextIdx < 0;
    const idx = allPast ? 0 : nextIdx;
    rows = deps.map((n, i) => {
      let cls = '', right = '';
      if (i === idx) {
        cls = 'next';
        right = `<span class="ltag">${allPast ? (LANG==='bn'?'কাল +':'tmrw +') : (LANG==='bn'?'এখন +':'in ')}${countdownText(n.diff)}</span>`;
      } else if (i > idx && !allPast) {
        right = `<span class="lgone">+${countdownText(n.diff)}</span>`;
      } else {
        cls = 'past';
        right = `<span class="lgone">✓ ${LANG==='bn'?'চলে গেছে':'departed'}</span>`;
      }
      return `<div class="lv-row ${cls}" style="animation-delay:${i*0.07}s" onclick="location.hash='#/bus/${encodeURIComponent(n.b.id)}'">` +
        `<span class="lt">${fmtTime(n.t).replace(' ','')}</span>` +
        `<span class="lnm">${esc(bnBusName(n.b.bus_name))}</span>` +
        `<span class="ldst">→ ${esc(pn(n.b.destination))}</span>` +
        `${right}</div>`;
    }).join('');
  } else if (!(DATA && DATA.buses)) {
    rows = `<div class="lv-row"><span class="lnm">Loading departures...</span></div>`;
  } else {
    rows = `<div class="lv-row"><span class="lnm">${LANG==='bn'?'সময়ের তথ্য নেই':'No timed departures listed'}</span></div>`;
  }

  const geoHtml = lvNear.length
    ? `<div class="lv-geo"><span class="label-en">Detected near</span><span class="label-bn">কাছাকাছি শনাক্ত</span><b>${esc(pn(lvNear[0].name))}</b>${lvNear[0].dist != null ? `<span>${Math.round(lvNear[0].dist)} km</span>` : ''}</div>`
    : `<div class="lv-geo"><span class="label-en">Popular stops</span><span class="label-bn">জনপ্রিয় স্টপ</span></div>`;

  wrap.innerHTML = `
    <div class="lv-clock-wrap">
      <div>
        <div class="lv-clock-label"><span class="ldot"></span> <span class="label-en">Live Departures</span><span class="label-bn">লাইভ ছাড়ার তালিকা</span></div>
        <div class="lv-clock-big">${clockT}<small>IST</small></div>
      </div>
      ${geoHtml}
    </div>
    <div class="lv-board">
      <div class="lv-tabs">${origins.map(o => `<button class="lv-tab${o.name === lvOrigin ? ' on' : ''}" onclick="lvOrigin='${o.name}';renderBoard()">${esc(pn(o.name))}${o.dist != null ? `<span class="dist">${Math.round(o.dist)}km</span>` : ''}</button>`).join('')}</div>
      <div id="lvRows">${rows}</div>
    </div>`;
}

/* ===================== Popular Routes ===================== */
function computePopularRoutes() {
  if (TOP_ROUTES && TOP_ROUTES.length) return TOP_ROUTES;
  const pair = {};
  for (const id in BUSES) {
    const b = BUSES[id];
    const o = (b.origin || '').trim(), d = (b.destination || '').trim();
    if (o && d && o !== d) {
      const key = o + '||' + d;
      pair[key] = (pair[key] || 0) + 1;
    }
  }
  return Object.entries(pair).sort((a, b) => b[1] - a[1]).slice(0, 10)
    .map(([k, n]) => { const [o, d] = k.split('||'); return { from: o, to: d, n }; });
}


/* SEO/via pages that exist as real files (homepage chips/cards link to these) */
const __BJ_SEO_SLUGS = new Set(['kolkata-to-bardhaman', 'durgapur-to-kolkata', 'bankura-to-durgapur', 'durgapur-to-bardhaman', 'durgapur-to-asansol', 'raniganj-to-asansol', 'kolkata-to-digha', 'bardhaman-to-asansol', 'bishnupur-to-bankura', 'bardhaman-to-raniganj', 'cooch-behar-to-siliguri', 'siliguri-to-cooch-behar', 'alipurduar-to-siliguri', 'kolkata-to-haldia', 'kolkata-to-durgapur', 'kolkata-to-asansol', 'asansol-to-kolkata', 'asansol-to-karunamoyee', 'bankura-to-kolkata', 'kolkata-to-malda', 'burdwan-to-kolkata', 'digha-to-kolkata-a-c']);
const __BJ_VIA_SLUGS = new Set(['digha', 'mukutmanipur', 'bishnupur', 'jhargram', 'purulia', 'tarapith', 'mayapur', 'bolpur', 'kolkata', 'mandarmani', 'bankura', 'darjeeling']);
const __BJ_PLACE_IMAGES = new Set(['digha', 'mukutmanipur', 'bishnupur', 'jhargram', 'purulia', 'tarapith', 'mayapur', 'bolpur', 'kolkata', 'mandarmani', 'bankura', 'darjeeling']);
function renderHome(el) {
  const placeCards = POPULAR_PLACES.map((p, i) => {
    const iconName = PLACE_ICONS[p.name] || 'pin';
    const featured = FEATURED_PLACES.includes(p.name) ? ' featured' : '';
    const vslug = String(p.name).toLowerCase().trim().replace(/[^a-z0-9]+/g, '-');
    const hasImg = __BJ_PLACE_IMAGES.has(vslug);
    const pTitle = `<span class="label-en">${esc(p.name)}</span><span class="label-bn">${esc(pn(p.name))}</span>`;
    const pTag = `<span class="label-en">${esc(p.tag || 'Explore')}</span><span class="label-bn">${esc(TAG_BN[p.tag] || p.tag || 'ভ্রমণ')}</span>`;
    const cardInner = hasImg
      ? `<img src="img/places/${vslug}.webp" alt="" width="480" height="270" loading="lazy" decoding="async"><div class="place-card-body"><div class="name">${pTitle}</div><div class="place-tag">${pTag}</div></div>`
      : `<div class="icon-badge">${icon(iconName)}</div>
      <div class="name">${pTitle}</div>
      <div class="place-tag">${pTag}</div>`;
    const cls = `place-card${featured}${hasImg ? ' place-card--img' : ''}`;
    /* 2026-09-28: real link to via/ page; click still opens the SPA place view. */
    return __BJ_VIA_SLUGS.has(vslug)
      ? `<a class="${cls}" style="--i:${i}" href="via/${vslug}" onclick="event.preventDefault();location.hash='#/place/${encodeURIComponent(p.name)}'">${cardInner}</a>`
      : `<div class="${cls}" style="--i:${i}" onclick="location.hash='#/place/${encodeURIComponent(p.name)}'">${cardInner}</div>`;
  }).join('');

  const bjSlug = s => String(s).toLowerCase().trim().replace(/[^a-z0-9]+/g, '-');
  const routeChips = computePopularRoutes().map(p => {
    const hashNav = `location.hash='#/search?from=${encodeURIComponent(p.from)}&to=${encodeURIComponent(p.to)}'`;
    const slug = bjSlug(p.from) + '-to-' + bjSlug(p.to);
    const inner = `<span class="rtxt"><span class="label-en">${esc(p.from)} <span class="rarr">→</span> ${esc(p.to)}</span><span class="label-bn">${esc(pn(p.from))} <span class="rarr">→</span> ${esc(pn(p.to))}</span></span><span class="rcnt">${p.n}</span>`;
    /* 2026-09-28: chips are real <a> links to the SEO page for Google, but
       onclick preventDefault keeps the in-app SPA search UX unchanged. */
    return __BJ_SEO_SLUGS.has(slug)
      ? `<a class="route-chip" href="bus-time-table/${slug}" onclick="event.preventDefault();${hashNav}">${inner}</a>`
      : `<span class="route-chip" onclick="${hashNav}">${inner}</span>`;
  }).join('');

  const opCardHtml = (href, brandKey, enName, bnName, enSub, bnSub) => {
    const ic = (typeof window.bjBrandIcon === 'function')
      ? window.bjBrandIcon(brandKey, 42, 'home_' + brandKey.replace(/[^a-z0-9]/g, ''))
      : `<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="4" y="4" width="16" height="14" rx="3"/><path d="M4 11h16"/></svg>`;
    const nameMarkup = bnName
      ? `<span class="label-en">${enName}</span><span class="label-bn">${bnName}</span>`
      : enName;
    return `<a href="${href}" class="hop-card">` +
      `<span class="hop-icon">${ic}</span>` +
      `<span class="hop-info">` +
      `<span class="hop-name">${nameMarkup}</span>` +
      `<span class="hop-sub"><span class="label-en">${enSub}</span><span class="label-bn">${bnSub}</span></span>` +
      `</span>` +
      `<svg class="hop-chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m9 18 6-6-6-6"/></svg>` +
      `</a>`;
  };
  const homeOpsCards = [
    opCardHtml('bus-time-table/sbstc-buses', 'sbstc', 'SBSTC', '', '597 buses &middot; 205 routes', '৫৯৭ বাস &middot; ২০৫ রুট'),
    opCardHtml('bus-time-table/wbtc-buses', 'wbtc', 'WBTC', '', '1,291 buses &middot; 971 routes', '১,২৯১ বাস &middot; ৯৭১ রুট'),
    opCardHtml('bus-time-table/nbstc-buses', 'nbstc', 'NBSTC', '', '493 buses &middot; 227 routes', '৪৯৩ বাস &middot; ২২৭ রুট'),
    opCardHtml('kolkata-city-bus-timetable', 'kolkata-city', 'Kolkata City Bus', 'কলকাতা সিটি বাস', '73 CSTC &middot; 254 pvt routes', '৭৩ CSTC &middot; ২৫৪ প্রাইভেট'),
    opCardHtml('bus-time-table/shyamoli-paribahan-buses', 'shyamoli', 'Shyamoli', 'শ্যামলী', '178 buses &middot; 112 routes', '১৭৮ বাস &middot; ১১২ রুট'),
    opCardHtml('bus-time-table/volvo-ac-buses', 'volvo-ac', 'Volvo AC', 'ভলভো এসি', '631 AC &middot; 410 routes', '৬৩১ এসি &middot; ৪১০ রুট'),
  ].join('');

  var homeHTML = `
  <div class="hero">
    <div class="hero-route-line">${icon('bus')}</div>
    <div class="container hero-inner">
      <h1>Bus<span class="accent">Jatri</span></h1>
      <p class="tagline en">West Bengal's largest bus timetable</p>
      <p class="tagline bn">পশ্চিমবঙ্গের সবচেয়ে বড় বাস টাইম টেবিল</p>
      <form class="search-box" onsubmit="event.preventDefault();doSearch()" novalidate>
        <div class="search-row">
          <div class="search-field">
            <label>${icon('pin')} <span class="label-en">From</span><span class="label-bn">কোথা থেকে</span>
              <button type="button" class="field-geo" onclick="if(window.detectLocation)detectLocation(true)" title="Use my current location" aria-label="Detect current location"><svg viewBox="0 0 24 24" width="12" height="12" fill="none" stroke="currentColor" stroke-width="2.2"><circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3"/></svg> <span class="label-en">Near me</span><span class="label-bn">কাছাকাছি</span></button>
            </label>
            <div class="input-wrap">
              <input id="fromInput" type="search" enterkeyhint="search" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" placeholder="e.g. Bankura">
              <button type="button" class="field-clear" onclick="bjClearField('fromInput')" aria-label="Clear From">✕</button>
            </div>
            <div class="geo-hint">${icon('pin')} <span class="label-en">Detected:</span><span class="label-bn">শনাক্ত:</span> <span class="geo-city"></span></div>
          </div>
          <button type="button" class="swap-btn" onclick="swapFromTo()" title="Swap From & To" aria-label="Swap origin and destination"><svg class="icon" viewBox="0 0 24 24"><path d="M7 16V4m0 0L3 8m4-4 4 4M17 8v12m0 0 4-4m-4 4-4-4"/></svg></button>
          <div class="search-field">
            <label>${icon('compass')} <span class="label-en">To</span><span class="label-bn">কোথায়</span></label>
            <div class="input-wrap">
              <input id="toInput" type="search" enterkeyhint="search" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" placeholder="e.g. Digha">
              <button type="button" class="field-clear" onclick="bjClearField('toInput')" aria-label="Clear To">✕</button>
            </div>
          </div>
          <div class="search-field">
            <label>${icon('stops')} <span class="label-en">Stoppage</span><span class="label-bn">স্টপেজ</span> <span class="via-hint"><span class="label-en">(optional)</span><span class="label-bn">(ঐচ্ছিক)</span></span></label>
            <div class="input-wrap">
              <input id="stopInput" type="search" enterkeyhint="search" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" placeholder="e.g. Kolaghat">
              <button type="button" class="field-clear" onclick="bjClearField('stopInput')" aria-label="Clear Stoppage">✕</button>
            </div>
          </div>
        </div>
        <div class="search-actions">
          <button type="submit" class="search-btn">${icon('search')}<span class="bj-btn-lbl"> <span class="label-en">Search buses</span><span class="label-bn">খুঁজুন</span></span><span class="bj-btn-busy"><span class="label-en">Searching…</span><span class="label-bn">খোঁজা হচ্ছে…</span></span></button>
          <a class="browse-btn" href="bus-time-table/"><span class="label-en">All timetables</span><span class="label-bn">সব টাইমটেবিল</span> →</a>
        </div>
      </form>
      <div id="bjRecentWrap" class="bj-recent-wrap" style="display:none"></div>
      <div class="empty-search"><p>${icon('search')} <span class="label-en">Fill <strong>From</strong> + <strong>To</strong> for routes, or just a <strong>Stoppage</strong> to see every bus that halts there.</span><span class="label-bn"><strong>কোথা থেকে</strong> ও <strong>কোথায়</strong> লিখুন, অথবা শুধু একটি <strong>স্টপেজ</strong> লিখলে সেখানে থামা সব বাস দেখা যাবে।</span></p></div>
      <div class="stats-inline stats-strip" style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4px;background:var(--surface,#fffcf4);border:1px solid var(--line,rgba(33,28,22,.12));border-radius:12px;padding:9px 4px;margin:14px auto 0;max-width:460px;box-shadow:0 1px 4px rgba(0,0,0,.03);text-align:center;align-items:center">
        <div class="stat-col" style="display:flex;flex-direction:column;align-items:center;justify-content:center;padding:0 2px">
          <div class="stat-num">${((DATA && DATA.meta && DATA.meta.total_buses) || 6590).toLocaleString('en-IN')}+</div>
          <div class="stat-lbl" style="font-size:11px;color:var(--ink-dim,#6f6653);margin-top:2px;font-weight:600;white-space:nowrap;letter-spacing:.02em"><span class="label-en">Buses</span><span class="label-bn">টি বাস</span></div>
        </div>
        <div class="stat-col" style="display:flex;flex-direction:column;align-items:center;justify-content:center;padding:0 2px;border-left:1px solid var(--line,rgba(33,28,22,.15));border-right:1px solid var(--line,rgba(33,28,22,.15))">
          <div class="stat-num">${((DATA && DATA.meta && DATA.meta.total_routes) || 3909).toLocaleString('en-IN')}+</div>
          <div class="stat-lbl" style="font-size:11px;color:var(--ink-dim,#6f6653);margin-top:2px;font-weight:600;white-space:nowrap;letter-spacing:.02em"><span class="label-en">Routes</span><span class="label-bn">টি রুট</span></div>
        </div>
        <div class="stat-col" style="display:flex;flex-direction:column;align-items:center;justify-content:center;padding:0 2px">
          <div class="stat-num">${((DATA && DATA.meta && DATA.meta.total_stops) || 6991).toLocaleString('en-IN')}+</div>
          <div class="stat-lbl" style="font-size:11px;color:var(--ink-dim,#6f6653);margin-top:2px;font-weight:600;white-space:nowrap;letter-spacing:.02em"><span class="label-en">Stoppages</span><span class="label-bn">টি স্টপেজ</span></div>
        </div>
      </div>
  </div>
  </div>
    <section class="home-ops" data-keep="1">
    <div class="home-ops-head">
      <h2><svg class="hg-ic" viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="12" rx="2"/><path d="M3 10h18M7 20l2-4m8 4-2-4"/></svg> <span class="label-en">Popular Operators &amp; Services</span><span class="label-bn">জনপ্রিয় বাস ও পরিষেবা</span></h2>
    </div>
    <div class="home-ops-grid">
      ${homeOpsCards}
    </div>
  </section>
  <div class="container home-desk-wrap">
    <div class="section home-desk-board">
      <div id="lvBoard"></div>
    </div>
    <div class="home-desk-side">
      <div class="section">
        <div class="section-title">${icon('map')} <span class="label-en">Popular Routes</span><span class="label-bn">জনপ্রিয় রুট</span></div>
        <div class="route-chips">${routeChips}</div>
      </div>
      <div class="section">
        <div class="section-title">${icon('pin')} <span class="label-en">Popular Destinations</span><span class="label-bn">জনপ্রিয় স্থান</span></div>
        <div class="place-cards">${placeCards}</div>
      </div>
    </div>
  </div>
  <section id="bjHomeGuides" class="home-guides">
    <div class="hg-head">
      <h2><svg class="hg-ic" viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76"/></svg> <span class="label-en">West Bengal Bus &amp; Stand Guides</span><span class="label-bn">বাস স্ট্যান্ড ও ভ্রমণ গাইড</span></h2>
      <a class="hg-all" href="guides/"><span class="label-en">All 32 Guides &rarr;</span><span class="label-bn">সব গাইড (৩২টি) &rarr;</span></a>
    </div>
    <div class="hg-grid">
      <a class="hg-card" href="guides/esplanade-babughat-bus-stand-guide">
        <div class="hg-title"><svg class="hg-ic" viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="3" y1="22" x2="21" y2="22"/><line x1="6" y1="18" x2="6" y2="11"/><line x1="10" y1="18" x2="10" y2="11"/><line x1="14" y1="18" x2="14" y2="11"/><line x1="18" y1="18" x2="18" y2="11"/><polygon points="12 2 20 7 4 7"/></svg> <span class="label-en">Esplanade &amp; Babughat Stand</span><span class="label-bn">এসপ্ল্যানেড ও বাবুঘাট স্ট্যান্ড</span></div>
        <div class="hg-sub"><span class="label-en">Metro gates, SBSTC/NBSTC bays &amp; night boarding tips.</span><span class="label-bn">মেট্রো গেট, সরকারি বাস বে ও বোর্ডিং গাইড।</span></div>
      </a>
      <a class="hg-card" href="guides/karunamoyee-salt-lake-bus-stand-guide">
        <div class="hg-title"><svg class="hg-ic" viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="3" width="16" height="16" rx="2"/><path d="M4 11h16"/><path d="M12 3v8"/><path d="m8 19-2 3"/><path d="m18 22-2-3"/><circle cx="8" cy="15" r="1"/><circle cx="16" cy="15" r="1"/></svg> <span class="label-en">Karunamoyee (Salt Lake) Hub</span><span class="label-bn">করুণাময়ী (সল্টলেক) টার্মিনাস</span></div>
        <div class="hg-sub"><span class="label-en">Green Line Metro, Sector V &amp; Durgapur/Burdwan expresses.</span><span class="label-bn">গ্রিন লাইন মেট্রো ও দুর্গাপুর–বর্ধমান এক্সপ্রেস।</span></div>
      </a>
      <a class="hg-card" href="guides/kolkata-to-digha-bus-travel-guide">
        <div class="hg-title"><svg class="hg-ic" viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 12a10.06 10.06 1 0 0-20 0Z"/><path d="M12 12v8a2 2 0 0 0 4 0"/><path d="M12 2v1"/></svg> <span class="label-en">Kolkata to Digha Travel Guide</span><span class="label-bn">কলকাতা–দীঘা ভ্রমণ গাইড</span></div>
        <div class="hg-sub"><span class="label-en">Kolaghat halts, Mandarmani drops &amp; Sunday return tips.</span><span class="label-bn">কোলাঘাট বিরতি, মন্দারমণি ড্রপ ও ফেরার টিপস।</span></div>
      </a>
      <a class="hg-card" href="guides/siliguri-tenzing-norgay-north-bengal-guide">
        <div class="hg-title"><svg class="hg-ic" viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m8 3 4 8 5-5 5 15H2L8 3z"/></svg> <span class="label-en">Siliguri TNCBT &amp; Hills Guide</span><span class="label-bn">শিলিগুড়ি TNCBT ও পাহাড় গাইড</span></div>
        <div class="hg-sub"><span class="label-en">NJP transfers, Dooars NH-17 &amp; Darjeeling hill buses.</span><span class="label-bn">এনজেপি সংযোগ, ডুয়ার্স ও দার্জিলিং রুট।</span></div>
      </a>
      <a class="hg-card" href="guides/bankura-gobindanagar-bus-stand-guide">
        <div class="hg-title"><svg class="hg-ic" viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 6v6"/><path d="M15 6v6"/><path d="M2 12h19.6"/><path d="M18 18h3s.5-1.7.8-2.8c.1-.4.2-.8.2-1.2 0-.4-.1-.8-.2-1.2l-1.4-5C20.1 6.8 19.1 6 18 6H4a2 2 0 0 0-2 2v10h3"/><circle cx="7" cy="18" r="2"/><path d="M9 18h5"/><circle cx="16" cy="18" r="2"/></svg> <span class="label-en">Bankura Gobindanagar Stand</span><span class="label-bn">বাঁকুড়া গোবিন্দনগর স্ট্যান্ড</span></div>
        <div class="hg-sub"><span class="label-en">Machantala pickups, Durgapur, Digha &amp; Mukutmanipur links.</span><span class="label-bn">মাচানতলা, দুর্গাপুর, দীঘা ও মুকুটমণিপুর রুট।</span></div>
      </a>
      <a class="hg-card" href="guides/durgapur-asansol-burdwan-gt-road-guide">
        <div class="hg-title"><svg class="hg-ic" viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 21h18"/><path d="M5 21V9l7-4 7 4v12"/><path d="M9 21v-6h6v6"/></svg> <span class="label-en">Durgapur, Asansol &amp; Burdwan</span><span class="label-bn">দুর্গাপুর, আসানসোল ও বর্ধমান</span></div>
        <div class="hg-sub"><span class="label-en">City Centre vs Station, Nawabhat vs Alisha NH-19 bays.</span><span class="label-bn">সিটি সেন্টার ও নবাহাট–আলিশা স্ট্যান্ড গাইড।</span></div>
      </a>
    </div>
  </section>
  <section class="home-feedback" id="bjFeedbackSec" aria-label="User Feedback">
    <div class="bj-fb-card">
      <div class="bj-fb-head">
        <div>
          <h2><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="color:var(--amber)" aria-hidden="true"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg> <span class="label-en">Share Feedback</span><span class="label-bn">মতামত ও পরামর্শ দিন</span></h2>
          <p><span class="label-en">Help improve timings, layout, or report a missing route directly.</span><span class="label-bn">সময়সূচি, ডিজাইন বা নতুন রুটের পরামর্শ সরাসরি পাঠান।</span></p>
        </div>
        <div class="bj-fb-rates" role="group" aria-label="Rate BusJatri">
          <button type="button" class="bj-fb-rate" data-rate="1" onclick="bjPickFeedbackRate(this)" title="1 star" aria-label="1 star"><svg class="bj-star-ic" viewBox="0 0 24 24" aria-hidden="true"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg></button>
          <button type="button" class="bj-fb-rate" data-rate="2" onclick="bjPickFeedbackRate(this)" title="2 stars" aria-label="2 stars"><svg class="bj-star-ic" viewBox="0 0 24 24" aria-hidden="true"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg></button>
          <button type="button" class="bj-fb-rate" data-rate="3" onclick="bjPickFeedbackRate(this)" title="3 stars" aria-label="3 stars"><svg class="bj-star-ic" viewBox="0 0 24 24" aria-hidden="true"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg></button>
          <button type="button" class="bj-fb-rate" data-rate="4" onclick="bjPickFeedbackRate(this)" title="4 stars" aria-label="4 stars"><svg class="bj-star-ic" viewBox="0 0 24 24" aria-hidden="true"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg></button>
          <button type="button" class="bj-fb-rate" data-rate="5" onclick="bjPickFeedbackRate(this)" title="5 stars" aria-label="5 stars"><svg class="bj-star-ic" viewBox="0 0 24 24" aria-hidden="true"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg></button>
          <span class="bj-fb-score" id="bjFbScore"><span class="label-en">Tap to rate</span><span class="label-bn">রেটিং দিন</span></span>
        </div>
      </div>
      <div id="bjFbForm">
        <input type="hidden" id="bjFbTag" value="General feedback">
        <input type="hidden" id="bjFbRate" value="0">
        <div class="bj-fb-tags">
          <button type="button" class="bj-fb-tag on" data-tag="General feedback" onclick="bjPickFeedbackTag(this)"><span class="label-en">General</span><span class="label-bn">সাধারণ</span></button>
          <button type="button" class="bj-fb-tag" data-tag="Design & Layout" onclick="bjPickFeedbackTag(this)"><span class="label-en">Design &amp; Layout</span><span class="label-bn">ডিজাইন</span></button>
          <button type="button" class="bj-fb-tag" data-tag="Wrong Timing / Route" onclick="bjPickFeedbackTag(this)"><span class="label-en">Wrong Timing</span><span class="label-bn">ভুল সময়</span></button>
          <button type="button" class="bj-fb-tag" data-tag="Missing Bus" onclick="bjPickFeedbackTag(this)"><span class="label-en">Missing Bus</span><span class="label-bn">নতুন বাস</span></button>
        </div>
        <div class="bj-fb-inputs">
          <input type="text" id="bjFbRoute" placeholder="Route or page (optional, e.g. Bankura - Durgapur)" maxlength="80">
          <input type="text" id="bjFbName" placeholder="Your name (optional)" maxlength="40">
        </div>
        <textarea id="bjFbMsg" placeholder="Write what felt confusing, slow, or what bus we should add next…" maxlength="500"></textarea>
        <div id="bjFbErr" class="bj-fb-err"><span class="label-en">Please pick a rating or write a quick message first.</span><span class="label-bn">দয়া করে একটি রেটিং বা বার্তা দিন।</span></div>
        <div class="bj-fb-foot">
          <span style="font-size:12px;color:var(--ink-dim)"><span class="label-en">Sent straight to the BusJatri team (no login).</span><span class="label-bn">সরাসরি BusJatri টিমের কাছে পৌঁছাবে।</span></span>
          <button type="button" class="bj-fb-send" onclick="sendHomeFeedback()"><span class="label-en">Send Feedback</span><span class="label-bn">মতামত পাঠান</span></button>
        </div>
      </div>
      <div id="bjFbDone" class="bj-fb-done">✓ <span class="label-en">Thank you! Your feedback helps make BusJatri better.</span><span class="label-bn">ধন্যবাদ! আপনার মতামত BusJatri উন্নত করতে সাহায্য করবে।</span></div>
    </div>
  </section>`;
  /* 2026-09-25: keep the already-painted static hero (from index.html)
     instead of re-rendering it - the identical re-paint after data
     arrives was becoming the LCP element in PSI. Nothing is injected:
     the static markup already contains the geo hint (initially empty)
     and the stats numbers, which are only rewritten if they actually
     changed (a needless innerHTML write re-paints the element and
     resets LCP). The native datalist stays off - ux-fixes.js uses a
     custom autocomplete dropdown. */
  var keepHero = document.querySelector('#app > .hero');
  if (keepHero) {
    var tmp = document.createElement('div');
    tmp.innerHTML = homeHTML;
    var freshHero = tmp.querySelector('.hero');
    if (freshHero) {
      var s1 = keepHero.querySelector('.stats-inline');
      var s2 = freshHero.querySelector('.stats-inline');
      if (s1 && s2 && s1.innerHTML !== s2.innerHTML) s1.innerHTML = s2.innerHTML;
      freshHero.remove();
    }
    /* keep the static Popular Operators section (data-keep) when re-rendering home */
    var keepOps = el.querySelector('[data-keep="1"]');
    var freshOps = tmp.querySelector('[data-keep="1"]');
    if (keepOps && freshOps) freshOps.remove();
    var oldGuides = el.querySelector('#bjHomeGuides');
    if (oldGuides) oldGuides.remove();
    var oldFb = el.querySelector('#bjFeedbackSec');
    if (oldFb) oldFb.remove();
    var sib = keepHero.nextElementSibling;
    while (sib) { var nx2 = sib.nextElementSibling; if (sib.getAttribute && sib.getAttribute('data-keep') === '1') break; sib.remove(); sib = nx2; }
    while (tmp.firstChild) el.appendChild(tmp.firstChild);
  } else {
    el.innerHTML = homeHTML;
  }
  bjSyncClearBtns();
  bjRenderRecents();
  renderBoard();
  detectNearestStand();
  if (typeof bjRestoreFeedbackRate === 'function') bjRestoreFeedbackRate();
}

async function renderSearch(el) {
  window.__bjTimeQuery = null;
  const params = new URLSearchParams(location.hash.split('?')[1] || '');
  const from = (params.get('from') || '').toLowerCase().trim();
  const to = (params.get('to') || '').toLowerCase().trim();
  const stop = (params.get('stop') || '').toLowerCase().trim();
  const op = (params.get('op') || '').toLowerCase().trim();
  const opq = op ? op.replace(/-/g, ' ') : '';
  /* compact index (app-index.json) already carries stop names + times:
     search no longer downloads the 5MB detail file */
  let results = Object.values(BUSES);
  if (opq) {
    /* Operator / type filter. 'volvo-ac' is the AC-buses page: show EVERY AC
       bus (Volvo + other AC operators), not just Volvo. */
    var acOnly = (op === 'volvo-ac' || opq === 'volvo ac');
    results = results.filter(b => {
      if (acOnly) {
        var t = (b.bus_type || '').toUpperCase();
        return t.indexOf('AC') > -1 && t.indexOf('NON') === -1;
      }
      return (b.bus_name || '').toLowerCase().includes(opq) ||
        (b.operator || '').toLowerCase().includes(opq) ||
        (b.bus_type || '').toLowerCase().includes(opq) ||
        (b.id || '').toLowerCase().includes(op);
    });
  }

  if (from && to) {
    const posIn = (b, q) => {
      if (placeMatches(b.origin, q)) return 0;
      const sts = b.stoppages || [];
      const idx = sts.findIndex(s => placeMatches(s.name, q));
      if (idx >= 0) return idx + 1;
      if (placeMatches(b.destination, q)) return sts.length + 2;
      return -1;
    };
    results = results.filter(b => {
      const fi = posIn(b, from), ti = posIn(b, to);
      if (!(fi >= 0 && ti >= 0 && fi < ti)) return false;
      if (stop) {
        const si = posIn(b, stop);
        if (si < 0) return false;
      }
      return true;
    });
    if (!results.length && !stop) {
      results = Object.values(BUSES).filter(b => {
        const fi = posIn(b, from), ti = posIn(b, to);
        return fi >= 0 && ti >= 0;
      });
    }
  } else if (stop) {
    results = results.filter(b =>
      (b.stoppages || []).some(s => placeMatches(s.name, stop)) ||
      placeMatches(b.origin, stop) ||
      placeMatches(b.destination, stop)
    );
  } else if ((from || to) && looksLikeTime(from || to) && parseClock(from || to) != null) {
    const q = from || to;
    const target = parseClock(q);
    const cd = t => { const d = Math.abs(t - target) % 1440; return Math.min(d, 1440 - d); };
    results = results.filter(b => parseTime(b.departure_time) != null && cd(parseTime(b.departure_time)) <= 90);
    results.sort((a, b) => cd(parseTime(a.departure_time)) - cd(parseTime(b.departure_time)));
    window.__bjTimeQuery = q;
  } else if (from || to) {
    const q = from || to;
    results = results.filter(b =>
      placeMatches(b.origin, q) ||
      placeMatches(b.destination, q) ||
      (b.bus_name || '').toLowerCase().includes(q) ||
      (b.route || '').toLowerCase().includes(q) ||
      (b.stoppages || []).some(s => placeMatches(s.name, q))
    );
    if (!results.length && q.length >= 3) {
      const partial = q.slice(0, 5);
      results = Object.values(BUSES).filter(b =>
        (b.origin || '').toLowerCase().startsWith(partial) ||
        (b.destination || '').toLowerCase().startsWith(partial) ||
        (b.stoppages || []).some(s => (s.name || '').toLowerCase().startsWith(partial)));
    }
  }

  const now = minutesNow();
  const rel = t => (t == null ? Infinity : (t < now ? t + 1440 : t) - now);
  results.sort((a, b) => rel(parseTime(a.departure_time)) - rel(parseTime(b.departure_time)));

  const near = results.filter(b => {
    const t = parseTime(b.departure_time);
    return t != null && rel(t) <= 180;
  });

  const emptyState = `
    <div class="empty-state">
      ${icon('bus')}
      <p><span class="label-en">No buses found for that route. Try a nearby town instead.</span><span class="label-bn">কোনো বাস পাওয়া যায়নি। কাছাকাছি কোনো শহর চেষ্টা করুন।</span></p>
      <div class="chip-row">
        ${['Bankura', 'Digha', 'Kolkata', 'Durgapur'].map(n => `<span class="sugg-chip" onclick="quickSearch('${n}')">${esc(n)}</span>`).join('')}
      </div>
    </div>`;

  el.innerHTML = `
  <div class="container" style="padding-top:22px;padding-bottom:40px">
    ${freshnessNote()}
    <div class="back-btn" onclick="location.hash='#/'">${icon('chevronLeft')} <span class="label-en">Back</span><span class="label-bn">পিছনে</span></div>
    <h2 class="page-title"><span class="label-en">Search Results</span><span class="label-bn">সার্চ ফলাফল</span> <span style="color:var(--ink-dim);font-family:var(--font-mono);font-size:1rem">(${results.length})</span></h2>
    ${opq ? `<p style="font-size:13.5px;font-weight:600;color:var(--amber);margin:14px 0 4px">${esc(opq.toUpperCase())} buses (operator filter)</p>` : ''}
    <p style="font-size:12px;color:var(--ink-dim);margin:2px 0 4px">Data updated: ${esc(DATA.meta?.last_updated || '')}</p>
    ${window.__bjTimeQuery ? `<p style="color:var(--amber);font-size:13.5px;font-weight:600;margin-bottom:18px">${icon('clock')} Buses departing around ${esc(window.__bjTimeQuery)} (±90 min)</p>` : from || to ? `<p style="color:var(--ink-dim);font-size:13.5px;margin-bottom:18px">${esc(from || '…')} → ${esc(to || '…')}${stop ? ` <span class="badge badge-ac">stop ${esc(stop)}</span>` : ''}</p>` : ''}
    ${stop && !from && !to ? `<p style="color:var(--ink-dim);font-size:13.5px;margin-bottom:18px">${LANG==='bn'?'এই স্টপেজে থামে: ':'Buses halting at '}${esc(stop)}</p>` : ''}
    ${near.length ? `<p class="near-label">${icon('clock')} <span class="label-en">${near.length} buses around current time</span><span class="label-bn">${near.length} বাস বর্তমান সময়ের কাছাকাছি</span></p>` : ''}
    ${results.length ? results.map((b, i) => {
      const t = parseTime(b.departure_time);
      const isNear = t != null && rel(t) <= 180;
      const stopInfo = (() => {
        const q = from || to;
        if (!q) return '';
        const s = (b.stoppages || []).find(x => (x.name || '').toLowerCase().includes(q));
        if (!s || !s.up_time) return '';
        return `<div style="font-size:12.5px;color:var(--amber);font-weight:600;margin-top:2px"><span class="label-en">at your stop (${esc(s.name)}): ${esc(s.up_time)}</span><span class="label-bn">আপনার স্টপ (${esc(pn(s.name))}): ${esc(s.up_time)}</span></div>`;
      })();
      return `<div class="result-item ${isNear ? 'near' : ''}" style="--i:${i}" onclick="location.hash='#/bus/${encodeURIComponent(b.id)}'">
        <div class="ri-main">
          ${isNear ? `<div class="near-label">${icon('clock')} <span class="label-en">Coming up</span><span class="label-bn">আসছে</span></div>` : ''}
          <div class="name">${esc(bnBusName(b.bus_name))} ${b.reg_no ? `<span class="reg">${esc(b.reg_no)}</span>` : ''} ${busTypeBadge(b.bus_type)}</div>
          <div class="route">${esc(pn(b.origin))} → ${esc(pn(b.destination))}</div>
          ${stopInfo}
          <div class="meta">
            <span>${icon('stops')} ${b.total_stoppages || (b.stoppages || []).length} stops</span>
            ${b.operator ? `<span>${esc(b.operator)}</span>` : ''}
            ${b.fare ? `<span>${esc(b.fare)}</span>` : ''}
          </div>
        </div>
        ${b.departure_time ? `<span class="time-pill">${icon('clock')} ${esc(b.departure_time)}</span>` : ''}
      </div>`;
    }).join('') : emptyState}
  </div>`;
}

function renderPlace(el, placeName) {
  document.title = placeName + ' Bus Timetable | BusJatri';
  const q = placeName.toLowerCase();
  const related = Object.values(BUSES).filter(b =>
    /* skip records that carry nothing useful - no timetable and no stops.
       They rendered as a bare card with no time at the bottom of the list. */
    !(!b.departure_time && !(b.total_stoppages > 0)) &&
    (placeMatches(b.origin, q) ||
    placeMatches(b.destination, q) ||
    (b.stoppages || []).some(s => placeMatches(s.name, q)))
  );
  related.sort((a, b) => {
    const ta = parseTime(a.departure_time), tb = parseTime(b.departure_time);
    if (ta == null && tb == null) return 0;
    if (ta == null) return 1;
    if (tb == null) return -1;
    return ta - tb;
  });

  const limit = 20;
  const rem = Math.max(0, related.length - limit);
  const bnDigits = (n) => String(n).replace(/[0-9]/g, (d) => '০১২৩৪৫৬৭৮৯'[+d]);
  el.innerHTML = `
  <div class="container" style="padding-top:22px;padding-bottom:40px">
    ${freshnessNote()}
    <div class="back-btn" onclick="location.hash='#/'">${icon('chevronLeft')} <span class="label-en">Back</span><span class="label-bn">পিছনে</span></div>
    <h2 class="page-title">${esc(placeName)}</h2>
    <p style="color:var(--ink-dim);font-size:14px;margin-bottom:18px">${related.length} <span class="label-en">buses related to this place</span><span class="label-bn">বাস এই স্থানের সাথে যুক্ত</span></p>
    <div id="bjPlaceList">
    ${related.map((b, i) => `
      <div class="result-item${i >= limit ? ' bj-extra-place' : ''}" style="--i:${Math.min(i, 19)}${i >= limit ? ';display:none' : ''}" onclick="location.hash='#/bus/${encodeURIComponent(b.id)}'">
        <div class="ri-main">
          <div class="name">${esc(bnBusName(b.bus_name))} ${busTypeBadge(b.bus_type)}</div>
          <div class="route">${esc(b.origin)} → ${esc(b.destination)}</div>
          <div class="meta"><span>${icon('stops')} ${b.total_stoppages || 0} stops</span></div>
        </div>
        ${b.departure_time ? `<span class="time-pill">${icon('clock')} ${esc(b.departure_time)}</span>` : ((/^(cstc|wbtc|ac-|s-|e-|eb-|c-|v-|d-|m-|[0-9]{1,3}[a-z]?\b)/i.test(b.bus_name || '') || /(city|wbtc|cstc|mini\s*bus)/i.test((b.bus_type || '') + ' ' + (b.operator || ''))) ? `<span class="time-pill" style="opacity:.85;font-weight:500">${icon('clock')} <span class="label-en">Frequent (~10-15m)</span><span class="label-bn">ঘন ঘন (১০-১৫ মি.)</span></span>` : `<span class="time-pill" style="opacity:.55;font-weight:500">${icon('clock')} <span class="label-en">Time not listed</span><span class="label-bn">সময় নেই</span></span>`)}
      </div>`).join('') || `<div class="empty-state">${icon('bus')}<p>No buses found for this place.</p></div>`}
    </div>
    ${rem > 0 ? `<div class="bj-showmore-wrap" id="bjPlaceMoreWrap"><button type="button" class="bj-showmore-btn" id="bjPlaceMoreBtn"><span class="label-en">Show 20 more (${rem} remaining)</span><span class="label-bn">আরও ২০টি বাস দেখুন (বাকি ${bnDigits(rem)}টি)</span></button><span class="bj-showmore-meta"><span class="label-en">Showing ${limit} of ${related.length}</span><span class="label-bn">দেখানো হচ্ছে ${bnDigits(limit)} / ${bnDigits(related.length)}</span></span></div>` : ''}
  </div>`;
  const moreBtn = document.getElementById('bjPlaceMoreBtn');
  if (moreBtn) {
    moreBtn.onclick = () => {
      const hidden = document.querySelectorAll('#bjPlaceList .bj-extra-place');
      for (let i = 0; i < hidden.length && i < 20; i++) {
        hidden[i].style.display = '';
        hidden[i].classList.remove('bj-extra-place');
      }
      const left = document.querySelectorAll('#bjPlaceList .bj-extra-place').length;
      const wrap = document.getElementById('bjPlaceMoreWrap');
      if (!left) { if (wrap) wrap.remove(); return; }
      const vis = related.length - left;
      const bEn = moreBtn.querySelector('.label-en'), bBn = moreBtn.querySelector('.label-bn');
      if (bEn) bEn.textContent = `Show 20 more (${left} remaining)`;
      if (bBn) bBn.textContent = `আরও ২০টি বাস দেখুন (বাকি ${bnDigits(left)}টি)`;
      const mEn = wrap && wrap.querySelector('.bj-showmore-meta .label-en');
      const mBn = wrap && wrap.querySelector('.bj-showmore-meta .label-bn');
      if (mEn) mEn.textContent = `Showing ${vis} of ${related.length}`;
      if (mBn) mBn.textContent = `দেখানো হচ্ছে ${bnDigits(vis)} / ${bnDigits(related.length)}`;
    };
  }
}

function stationBadge(name) {
  const st = (STOPS[name] || {}).nearest_station;
  if (!st) return '';
  const code = st.code ? ` (${esc(st.code)})` : '';
  return `<div style="font-size:11px;color:var(--ink-dim);font-weight:500;margin-top:1px">${icon('train')} Railway: ${esc(st.name)}${code} · ~${st.km} km</div>`;
}

function countdownText(min) {
  if (min <= 0) return 'now';
  const h = Math.floor(min / 60), m = min % 60;
  return h ? `${h}h ${m}m` : `${m}m`;
}

function fmtTime(min) {
  let h = Math.floor(min / 60) % 24;
  const m = min % 60;
  const ap = h >= 12 ? 'PM' : 'AM';
  h = h % 12 || 12;
  return `${h}:${String(m).padStart(2, '0')} ${ap}`;
}

function stopDepartures(slugKey, busIds, limit) {
  const now = minutesNow();
  const out = [];
  for (const id of busIds) {
    const b = BUSES[id];
    if (!b) continue;
    const s = (b.stoppages || []).find(x => slug(x.name) === slugKey);
    let t = s ? parseTime(s.up_time) : null;
    if (t == null && slug(b.origin) === slugKey) t = parseTime(b.departure_time);
    if (t == null) continue;
    let diff = t - now;
    if (diff < 0) diff += 1440;
    out.push({ b, t, diff });
  }
  out.sort((x, y) => x.diff - y.diff);
  return out.slice(0, limit);
}

let nbTicker = null;
function startNextBusTicker() {
  clearInterval(nbTicker);
  nbTicker = setInterval(() => {
    document.querySelectorAll('[data-nbdep]').forEach(el => {
      let d = parseInt(el.dataset.nbdep, 10) - minutesNow();
      if (d < 0) d += 1440;
      el.textContent = countdownText(d);
    });
  }, 30000);
}

async function renderBus(el, id) {
  id = id.split('?')[0];  // strip query (?full=1) so the bus ID resolves
  const b = await loadFullBus(id);
  if (!b) {
    el.innerHTML = `<div class="container" style="padding:40px"><div class="empty-state">${icon('alert')}<p>Bus not found.</p></div><div class="back-btn" onclick="location.hash='#/'">${icon('chevronLeft')} <span class="label-en">Back</span><span class="label-bn">পিছনে</span></div></div>`;
    return;
  }
  const stops = b.stoppages || [];
  const INITIAL = 8;
  const showAll = location.hash.includes('full=1');
  const visible = showAll ? stops : stops.slice(0, INITIAL);

  const stopNames = stops.map(s => s.name).filter(Boolean);
  let mapUrl = '';
  if (stopNames.length >= 2) {
    const origin = encodeURIComponent(stopNames[0] + ', West Bengal');
    const dest = encodeURIComponent(stopNames[stopNames.length - 1] + ', West Bengal');
    const inters = stopNames.slice(1, -1);
    const wsel = [];
    const WN = Math.min(3, inters.length);
    for (let i = 0; i < WN; i++) {
      const n = inters[Math.round(i * (inters.length - 1) / Math.max(1, WN - 1))];
      if (wsel.indexOf(n) === -1) wsel.push(n);
    }
    const waypoints = wsel.map(n => encodeURIComponent(n + ', West Bengal')).join('%7C');
    mapUrl = `https://www.google.com/maps/dir/?api=1&origin=${origin}&destination=${dest}` + (waypoints ? `&waypoints=${waypoints}` : '') + '&travelmode=driving';
  } else if (b.origin && b.destination) {
    mapUrl = `https://www.google.com/maps/dir/?api=1&origin=${encodeURIComponent(b.origin + ', West Bengal')}&destination=${encodeURIComponent(b.destination + ', West Bengal')}&travelmode=driving`;
  }

  el.innerHTML = `
  <div class="container" style="padding-top:22px;padding-bottom:40px">
    ${freshnessNote()}
    <div class="back-btn" onclick="history.length>1?history.back():location.hash='#/'">${icon('chevronLeft')} <span class="label-en">Back</span><span class="label-bn">পিছনে</span></div>
    <div class="bus-detail">
      <h2>${esc(bnBusName(b.bus_name))}</h2>
      <div class="route-line">${esc(pn(b.origin))} → ${esc(pn(b.destination))} ${busTypeBadge(b.bus_type)}</div>
      <div class="info-grid">
        ${b.departure_time ? `<div class="info-item"><div class="lbl"><span class="label-en">Departure</span><span class="label-bn">ছাড়ার সময়</span></div><div class="val">${esc(b.departure_time)}</div></div>` : ''}
        ${b.arrival_time ? `<div class="info-item"><div class="lbl"><span class="label-en">Arrival</span><span class="label-bn">পৌঁছানোর সময়</span></div><div class="val">${b.is_estimated_arrival ? '~' : ''}${esc(b.arrival_time)} ${b.is_estimated_arrival ? '<span style="font-size:11px;color:var(--amber-ink);font-weight:600"><span class="label-en">(Est.)</span><span class="label-bn">(আনুমানিক)</span></span>' : ''}</div></div>` : ''}
        ${b.reg_no ? `<div class="info-item"><div class="lbl"><span class="label-en">Bus Number</span><span class="label-bn">বাস নম্বর</span></div><div class="val" style="font-family:var(--font-mono)">${esc(b.reg_no)}</div></div>` : ''}
        ${b.operator ? `<div class="info-item"><div class="lbl"><span class="label-en">Operator</span><span class="label-bn">অপারেটর</span></div><div class="val">${esc(b.operator)}</div></div>` : ''}
        ${b.depot_name ? `<div class="info-item"><div class="lbl"><span class="label-en">Depot</span><span class="label-bn">ডিপো</span></div><div class="val">${esc(b.depot_name)}</div></div>` : ''}
        ${b.contact_number && b.contact_number !== 'Not Available !' ? `<div class="info-item"><div class="lbl"><span class="label-en">Contact</span><span class="label-bn">যোগাযোগ</span></div><div class="val"><a href="tel:${esc(b.contact_number)}">${esc(b.contact_number)}</a></div></div>` : ''}
        <div class="info-item"><div class="lbl"><span class="label-en">Stops</span><span class="label-bn">স্টপ</span></div><div class="val">${stops.length || b.total_stoppages || 0}</div></div>
        ${b.fare ? `<div class="info-item"><div class="lbl"><span class="label-en">Fare</span><span class="label-bn">ভাড়া</span></div><div class="val">${esc(b.fare)}</div></div>` : ''}
      </div>
      <p style="font-size:12px;color:var(--ink-dim);margin:10px 0 0">Data updated: ${esc(DATA.meta?.last_updated || '')}</p>
      ${mapUrl ? `<a class="map-btn" href="${mapUrl}" target="_blank" rel="noopener">${icon('map')} <span class="label-en">View route on Google Maps</span><span class="label-bn">গুগল ম্যাপে রুট দেখুন</span></a>` : ''}
      <a class="map-btn btn-whatsapp" href="javascript:void(0)" data-bus="${esc(bnBusName(b.bus_name))}" data-org="${esc(pn(b.origin))}" data-dest="${esc(pn(b.destination))}" data-dep="${esc(b.departure_time || '')}" data-stops="${stops.length || b.total_stoppages || 0}" onclick="shareWhatsApp(this.dataset.bus,this.dataset.org,this.dataset.dest,this.dataset.dep,this.dataset.stops)">${icon('info')} <span class="label-en">Share on WhatsApp</span><span class="label-bn">শেয়ার করুন</span></a>
      ${b.destination && b.destination !== '—' ? `<div class="info-item" id="weatherCard" data-dest="${esc(b.destination)}" style="margin-top:12px"><div class="lbl">Weather in ${esc(b.destination)} (now)</div><div class="val" id="weatherVal">Loading…</div></div>` : ''}
      ${stops.length ? `
        <h3 class="timetable-title">${icon('ticket')} <span class="label-en">Route Timetable</span><span class="label-bn">রুট টাইমটেবিল</span></h3>
        <div class="timetable-head"><span>#</span><span><span class="label-en">Stoppage</span><span class="label-bn">স্টপ</span></span><span style="text-align:right">→ ${esc(pn(b.destination))}</span><span style="text-align:right">← ${esc(pn(b.origin))}</span></div>
        <div class="stops-list">
          ${visible.map(s => `<div class="stop-row">
            <span class="stop-dot"></span>
            <span class="stop-name"><a href="#/stop/${slug(s.name)}">${esc(pn(s.name))}</a></span>
            ${timeOrDash(s.up_time)}
            ${timeOrDash(s.down_time)}
          </div>`).join('')}
        </div>
        ${!showAll && stops.length > INITIAL ? `<button class="show-more-btn" onclick="location.hash='#/bus/${encodeURIComponent(id)}?full=1'">Show all ${stops.length} stops ↓</button>` : ''}
        ${showAll && stops.length > INITIAL ? `<button class="show-more-btn" onclick="location.hash='#/bus/${encodeURIComponent(id)}'">Show less ↑</button>` : ''}
      ` : '<p style="color:var(--ink-dim);margin-top:12px">Stoppage details not available for this bus.</p>'}
    </div>
  </div>`;
  loadWeather();
}

const WMO_CODES = { 0: 'Clear sky', 1: 'Mainly clear', 2: 'Partly cloudy', 3: 'Overcast',
  45: 'Fog', 48: 'Fog', 51: 'Light drizzle', 53: 'Drizzle', 55: 'Heavy drizzle',
  61: 'Light rain', 63: 'Rain', 65: 'Heavy rain', 66: 'Freezing rain', 67: 'Freezing rain',
  71: 'Light snow', 73: 'Snow', 75: 'Heavy snow', 77: 'Snow', 80: 'Light showers',
  81: 'Showers', 82: 'Heavy showers', 85: 'Snow showers', 86: 'Snow showers',
  95: 'Thunderstorm', 96: 'Thunderstorm', 99: 'Thunderstorm' };

async function loadWeather() {
  const card = document.getElementById('weatherCard');
  if (!card) return;
  const dest = card.dataset.dest;
  try {
    const g = await fetch('https://geocoding-api.open-meteo.com/v1/search?count=1&language=en&format=json&name=' +
      encodeURIComponent(dest + ', West Bengal, India')).then(r => r.json());
    if (!g.results || !g.results.length) { card.style.display = 'none'; return; }
    const r = g.results[0];
    const w = await fetch('https://api.open-meteo.com/v1/forecast?latitude=' + r.latitude +
      '&longitude=' + r.longitude + '&current=temperature_2m,relative_humidity_2m,weather_code&timezone=auto')
      .then(x => x.json());
    const c = w.current || {};
    card.innerHTML = '<div class="lbl">Weather in ' + esc(dest) + ' (now)</div><div class="val">' +
      Math.round(c.temperature_2m) + '°C · ' + (WMO_CODES[c.weather_code] || '—') +
      ' · Humidity ' + c.relative_humidity_2m + '%</div>';
  } catch (e) { card.style.display = 'none'; }
}

async function renderRoute(el, key) {
  if (!Object.keys(ROUTES).length) {
    try {
      const rres = await fetch('data/routes-index.json');
      if (rres.ok) ROUTES = await rres.json();
    } catch (e) {}
  }
  const r = ROUTES[key];
  if (!r) {
    el.innerHTML = `<div class="container" style="padding:40px"><div class="empty-state">${icon('alert')}<p>Route not found.</p></div></div>`;
    return;
  }
  document.title = r.from + ' → ' + r.to + ' Bus Timetable | BusJatri';
  const buses = (r.bus_ids || []).map(id => BUSES[id]).filter(Boolean);
  el.innerHTML = `
  <div class="container" style="padding-top:22px;padding-bottom:40px">
    <div class="back-btn" onclick="location.hash='#/'">${icon('chevronLeft')} <span class="label-en">Back</span><span class="label-bn">পিছনে</span></div>
    <h2 class="page-title">${esc(r.from)} → ${esc(r.to)}</h2>
    <p style="color:var(--ink-dim);margin-bottom:18px">${buses.length} buses</p>
    ${buses.map((b, i) => `
      <div class="result-item" style="--i:${i}" onclick="location.hash='#/bus/${encodeURIComponent(b.id)}'">
        <div class="ri-main">
          <div class="name">${esc(bnBusName(b.bus_name))} ${busTypeBadge(b.bus_type)}</div>
          <div class="meta"><span>${icon('stops')} ${b.total_stoppages || 0} stops</span></div>
        </div>
        ${b.departure_time ? `<span class="time-pill">${icon('clock')} ${esc(b.departure_time)}</span>` : ''}
      </div>`).join('')}
  </div>`;
}

function renderStop(el, slugKey) {
  const stop = Object.values(STOPS).find(s => slug(s.name) === slugKey);
  if (!stop) {
    el.innerHTML = `<div class="container" style="padding:40px"><div class="empty-state">${icon('alert')}<p>Stop not found.</p></div></div>`;
    return;
  }
  document.title = (stop.name || 'Bus Stop') + ' Bus Timings | BusJatri';
  const buses = (stop.bus_ids || []).map(id => BUSES[id]).filter(Boolean);
  const stn = stop.nearest_station;
  const next = stopDepartures(slugKey, stop.bus_ids || [], 6);
  el.innerHTML = `
  <div class="container" style="padding-top:22px;padding-bottom:40px">
    <div class="back-btn" onclick="location.hash='#/'">${icon('chevronLeft')} <span class="label-en">Back</span><span class="label-bn">পিছনে</span></div>
    <h2 class="page-title">${esc(LANG === 'bn' ? (pn(stop.name)) : stop.name)}</h2>
    <p style="color:var(--ink-dim);margin-bottom:14px">${buses.length} buses pass through</p>
    ${stn ? `<div class="info-item" style="margin:0 0 16px"><div class="lbl">${icon('train')} <span class="label-en">Nearest railway station</span><span class="label-bn">নিকটতম রেলওয়ে স্টেশন</span></div><div class="val">${esc(stn.name)}${stn.code ? ' (' + esc(stn.code) + ')' : ''} · ~${stn.km} km</div></div>` : ''}
    ${next.length ? `<h3 class="timetable-title" style="margin-top:8px">${icon('clock')} <span class="label-en">Next buses from ${esc(stop.name)}</span><span class="label-bn">${esc(stop.name)} থেকে পরবর্তী বাস</span></h3>
      ${next.map(n => `<div class="result-item" onclick="location.hash='#/bus/${encodeURIComponent(n.b.id)}'">
        <div class="ri-main">
          <div class="name">${esc(bnBusName(n.b.bus_name))}</div>
          <div class="route">${esc(pn(n.b.origin))} → ${esc(pn(n.b.destination))}</div>
        </div>
        <span class="time-pill">${icon('clock')} ${fmtTime(n.t)} · <span style="color:var(--amber);font-weight:700" data-nbdep="${n.t}">${countdownText(n.diff)}</span></span>
      </div>`).join('')}` : ''}
    <a class="map-btn" href="https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(stop.name + ', West Bengal, India')}" target="_blank" rel="noopener">${icon('map')} View on Google Maps</a>
    ${buses.map((b, i) => `
      <div class="result-item" style="--i:${i}" onclick="location.hash='#/bus/${encodeURIComponent(b.id)}'">
        <div class="ri-main">
          <div class="name">${esc(bnBusName(b.bus_name))}</div>
          <div class="route">${esc(b.origin)} → ${esc(b.destination)}</div>
        </div>
        ${b.departure_time ? `<span class="time-pill">${icon('clock')} ${esc(b.departure_time)}</span>` : ''}
      </div>`).join('')}
  </div>`;
  startNextBusTicker();
}

function renderAbout(el) {
  const sources = [
    'WB Transport Dept (transport.wb.gov.in)',
    'SBSTC (Govt)',
    'WBTC (Govt)',
    'NBSTC (Govt)',
    'Depot Stand Boards',
    'Passenger Reports',
    'Datameet Railways',
    'Open-Meteo',
    'Nominatim OSM',
  ];
  const busesCount = (DATA.meta?.total_buses || 6368).toLocaleString('en-IN');
  const routesCount = (DATA.meta?.total_routes || 3778).toLocaleString('en-IN');
  el.innerHTML = `
  <div class="container" style="padding-top:26px;padding-bottom:40px">
    <div class="back-btn" onclick="location.hash='#/'">${icon('chevronLeft')} <span class="label-en">Back</span><span class="label-bn">পিছনে</span></div>
    <div class="about-card">
      <h3>${icon('bus')} <span class="label-en">About BusJatri</span><span class="label-bn">BusJatri সম্পর্কে</span></h3>
      <p>
        <span class="label-en">BusJatri is an independent, community-built bus timetable for West Bengal (${busesCount}+ services across ${routesCount}+ routes), created in West Bengal by Suvash M. Not affiliated with any government or transport corporation.</span>
        <span class="label-bn">BusJatri পশ্চিমবঙ্গের যাত্রীদের জন্য সুভাষ এম নির্মিত একটি বিনামূল্যের বাস টাইমটেবিল (${busesCount}+ বাস, ${routesCount}+ রুট)। এটি কোনো সরকারি বা পরিবহণ সংস্থার অফিসিয়াল সাইট নয়।</span>
      </p>
      <p style="margin-top:10px"><a href="about" style="color:var(--amber-ink);font-weight:700"><span class="label-en">Full About, Methodology &amp; Founder →</span><span class="label-bn">সম্পূর্ণ তথ্য, যাচাই পদ্ধতি ও নির্মাতা →</span></a></p>
    </div>
    <div class="about-card">
      <h3>${icon('data')} <span class="label-en">Data Sources &amp; Open Credits</span><span class="label-bn">তথ্যসূত্র ও কৃতজ্ঞতা</span></h3>
      <div class="source-list">
        ${sources.map(s => `<span class="source-chip">${esc(s)}</span>`).join('')}
      </div>
      <p style="margin-top:14px;font-size:13px">
        <span class="label-en">Last updated:</span><span class="label-bn">সর্বশেষ হালনাগাদ:</span> ${esc(DATA.meta?.last_updated || '—')} · <a href="about#credits" style="color:var(--amber-ink);font-weight:600"><span class="label-en">Full credits</span><span class="label-bn">সব কৃতজ্ঞতা</span></a> · <a href="contact" style="color:var(--amber-ink);font-weight:600"><span class="label-en">Contact</span><span class="label-bn">যোগাযোগ</span></a>
      </p>
    </div>
  </div>`;
}

loadData();
