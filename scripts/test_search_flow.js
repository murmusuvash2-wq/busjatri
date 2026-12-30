// scripts/test_search_flow.js
// Comprehensive test suite for search flow in BusJatri

const fs = require('fs');
const path = require('path');

// Set up browser-like environment
global.window = {
  addEventListener: () => {},
  scrollTo: () => {},
  location: { hash: '#/' },
  localStorage: { getItem: () => null, setItem: () => {} },
  matchMedia: () => ({ matches: false }),
  __BJ_SEARCH_CACHE: {},
  __BJ_SEARCH_SCROLL: {}
};
global.MutationObserver = class {
  constructor() {}
  observe() {}
  disconnect() {}
};
global.NodeFilter = { SHOW_TEXT: 4, FILTER_ACCEPT: 1, FILTER_REJECT: 2 };
global.document = {
  addEventListener: () => {},
  dispatchEvent: () => {},
  querySelectorAll: () => [],
  querySelector: () => null,
  createTreeWalker: () => ({ nextNode: () => null }),
  getElementById: (id) => ({
    id,
    value: '',
    innerHTML: '',
    style: {},
    appendChild: () => {},
    setAttribute: () => {},
    classList: { add: () => {}, remove: () => {}, toggle: () => {}, contains: () => false },
    scrollIntoView: () => {}
  }),
  documentElement: { setAttribute: () => {}, classList: { add: () => {}, remove: () => {}, toggle: () => {}, contains: () => false } },
  body: { classList: { add: () => {}, remove: () => {}, toggle: () => {}, contains: () => false } }
};
global.CustomEvent = function () {};
global.location = global.window.location;
global.localStorage = global.window.localStorage;
global.navigator = { serviceWorker: { register: () => Promise.resolve() } };

// Mock fetch to load local JSON files
global.fetch = async (url) => {
  const cleanUrl = url.replace(/^\//, '');
  const filePath = path.join(__dirname, '..', cleanUrl);
  if (fs.existsSync(filePath)) {
    const data = fs.readFileSync(filePath, 'utf8');
    return {
      ok: true,
      status: 200,
      json: async () => JSON.parse(data),
      text: async () => data
    };
  }
  throw new Error(`File not found: ${url} (${filePath})`);
};

// Evaluate scripts in order (matching app.bundle.js)
const rootDir = path.join(__dirname, '..');
const langJs = fs.readFileSync(path.join(rootDir, 'js', 'lang.js'), 'utf8');
const appJs = fs.readFileSync(path.join(rootDir, 'js', 'app.js'), 'utf8');
const uxFixesJs = fs.readFileSync(path.join(rootDir, 'js', 'ux-fixes.js'), 'utf8');
const stopSearchJs = fs.readFileSync(path.join(rootDir, 'js', 'stop-search-all.js'), 'utf8');
const altRouteJs = fs.readFileSync(path.join(rootDir, 'js', 'alt-route.js'), 'utf8');

const vm = require('vm');
const patchVars = (code) => code.replace(/^let (DATA|BUSES|ROUTES|STOPS|FULL_BUSES|LANG|SN|TOP_ROUTES|FULL_PROMISE)/m, 'var $1');
vm.runInThisContext(langJs);
vm.runInThisContext(patchVars(appJs));
vm.runInThisContext(uxFixesJs);
vm.runInThisContext(stopSearchJs);
vm.runInThisContext(altRouteJs);

async function runTests() {
  console.log('Loading app data...');
  await ensureFullData();
  console.log(`Loaded ${Object.keys(BUSES).length} buses.`);

  const testCases = [
    { name: 'Route search: Bankura to Digha', hash: '#/search?from=Bankura&to=Digha', minResults: 1 },
    { name: 'Route search: Kolkata to Durgapur', hash: '#/search?from=Kolkata&to=Durgapur', minResults: 1 },
    { name: 'Route search: Siliguri to Cooch Behar', hash: '#/search?from=Siliguri&to=Cooch+Behar', minResults: 1 },
    { name: 'Stop search: Kolaghat', hash: '#/search?stop=Kolaghat', minResults: 1 },
    { name: 'Stop search: Santuri', hash: '#/search?stop=Santuri', minResults: 1, maxResults: 50 },
    { name: 'Single place search: Bankura', hash: '#/search?from=Bankura', minResults: 1 },
    { name: 'Time query: 8:00 AM', hash: '#/search?from=8:00+AM', minResults: 1 },
    { name: 'Operator filter: SBSTC', hash: '#/search?op=sbstc', minResults: 1 },
    { name: 'Operator filter: Shyamoli Paribahan (hyphenated)', hash: '#/search?op=shyamoli-paribahan', minResults: 100 },
    { name: 'Bengali route: Kolkata to Digha', hash: '#/search?from=' + encodeURIComponent('কলকাতা') + '&to=' + encodeURIComponent('দীঘা'), minResults: 100 },
    { name: 'Bengali single place: Digha (not all 5887 buses)', hash: '#/search?from=' + encodeURIComponent('দীঘা'), minResults: 50, maxResults: 1000 },
    { name: 'Bengali stop: Kolaghat (not 7628 buses)', hash: '#/search?stop=' + encodeURIComponent('কোলাঘাট'), minResults: 50, maxResults: 2000 },
    { name: 'Word boundary: Suri stop excludes Desuria (Bankura -> Asansol)', hash: '#/search?stop=Suri', minResults: 100, forbidText: 'Bankura → Asansol' },
    { name: 'Empty / No route', hash: '#/search?from=Nowhere1234&to=Somewhere9999', minResults: 0, maxResults: 0 },
    { name: 'Alt route query: Khatra to Durgapur (1-change)', hash: '#/search?from=Khatra&to=Durgapur', checkAlt: true },
    { name: 'Phonetic variant route: Bankura to Parashya excludes Purusha', hash: '#/search?from=Bankura&to=Parashya', minResults: 20, maxResults: 40, requireHeading: 'Bankura → Paarashya', forbidText: 'Purusha' },
    { name: 'Phonetic stop search: Parashya excludes Purusha & Purash', hash: '#/search?stop=Parashya', minResults: 40, maxResults: 60, requireHeading: 'Paarashya', forbidText: 'Purash' },
    { name: 'No cross-skeleton bleed: Kolaghat excludes Kalighat', hash: '#/search?stop=Kolaghat', minResults: 500, maxResults: 900, forbidText: 'Kalighat' },
    { name: 'No-autocomplete typo search: Bankura to Bishnpur', hash: '#/search?from=Bankura&to=Bishnpur', minResults: 20 },
    { name: 'Vowel-drop typo search: Bankura to Durgpr', hash: '#/search?from=Bankura&to=Durgpr', minResults: 100 },
    { name: 'Transliterated Bengali route: Barakar to Bankura', hash: '#/search?from=Barakar&to=Bankura', minResults: 1 }
  ];

  let passed = 0;
  let failed = 0;

  for (const tc of testCases) {
    location.hash = tc.hash;
    let containerObj = {
      innerHTML: '',
      insertAdjacentHTML: function (pos, str) {
        mockEl.innerHTML += str;
      },
      querySelector: function (sel) {
        if (sel === '.empty-state' && mockEl.innerHTML.includes('empty-state')) {
          return {
            insertAdjacentHTML: (pos, str) => { mockEl.innerHTML += str; }
          };
        }
        return null;
      }
    };
    let mockEl = {
      _html: '',
      get innerHTML() { return this._html; },
      set innerHTML(v) { this._html = v; },
      querySelector: (sel) => {
        if (sel === '.container') return containerObj;
        return null;
      },
      querySelectorAll: () => []
    };
    try {
      await renderSearch(mockEl);
      const html = mockEl.innerHTML;
      // Extract count from "(X)" in title or result cards
      const countMatch = html.match(/page-title[^>]*>.*?\((\d+)\)/);
      const count = countMatch ? parseInt(countMatch[1], 10) : 0;
      
      const hasError = html.includes('Could not load') || html.includes('NaN');
      let ok = true;
      let reason = '';

      if (hasError) {
        ok = false;
        reason = 'Rendered error or NaN';
      } else if (tc.checkAlt) {
        // Direct routes or alternative routes should appear
        if (count === 0 && !html.includes('Alternative route') && !html.includes('bj-alt-route')) {
          ok = false;
          reason = 'Neither direct nor alternative route found';
        }
      } else if (tc.minResults !== undefined && count < tc.minResults) {
        ok = false;
        reason = `Expected >= ${tc.minResults} results, got ${count}`;
      } else if (tc.maxResults !== undefined && count > tc.maxResults) {
        ok = false;
        reason = `Expected <= ${tc.maxResults} results, got ${count}`;
      } else if (tc.requireHeading && !html.includes(tc.requireHeading)) {
        ok = false;
        reason = `Missing expected heading "${tc.requireHeading}"`;
      } else if (tc.forbidText) {
        const allCardsHtml = (global.__bjCards || [html]).join('');
        if (allCardsHtml.includes(tc.forbidText) || html.includes(tc.forbidText)) {
          ok = false;
          reason = `Unexpected substring match found: ${tc.forbidText}`;
        }
      }

      if (ok) {
        console.log(`[PASS] ${tc.name} -> ${count} results`);
        passed++;
      } else {
        console.error(`[FAIL] ${tc.name} -> ${reason}`);
        failed++;
      }
    } catch (err) {
      console.error(`[ERROR] ${tc.name} threw exception:`, err);
      failed++;
    }
  }

  // Duplicate regression guard across route, stop, single-place, and operator searches
  console.log('\nTesting Duplicate Prevention...');
  const dupCases = [
    { name: 'No dupes: Asansol to Raniganj', hash: '#/search?from=Asansol&to=Raniganj', min: 200 },
    { name: 'No dupes: Raniganj to Asansol', hash: '#/search?from=Raniganj&to=Asansol', min: 200 },
    { name: 'No dupes: Stop Raniganj', hash: '#/search?stop=Raniganj', min: 350 },
    { name: 'No dupes: From Bankura', hash: '#/search?from=Bankura', min: 800 },
    { name: 'No dupes: Operator SBSTC', hash: '#/search?op=sbstc', min: 500 },
  ];
  for (const dc of dupCases) {
    location.hash = dc.hash;
    window.__bjCards = null;
    const mockEl = { _html: '', get innerHTML() { return this._html; }, set innerHTML(v) { this._html = v; }, querySelector: () => null, querySelectorAll: () => [] };
    await renderSearch(mockEl);
    const allCards = window.__bjCards || (mockEl.innerHTML.match(/<(?:a|div)[^>]+class="bus-card[\s\S]*?(?:<\/a>|<\/div>)/g) || []);
    const seen = new Map();
    let dupCount = 0;
    for (const c of allCards) {
      const nm = ((c.match(/class="bus-name"[^>]*>([\s\S]*?)<\/div>/) || [])[1] || '').replace(/<[^>]+>/g, '').replace(/\s+/g, ' ').trim();
      const tm = ((c.match(/class="bus-time"[^>]*>([\s\S]*?)<\/div>/) || [])[1] || '').replace(/<[^>]+>/g, '').replace(/\s+/g, ' ').trim();
      if (!tm) continue;
      const sk = nm.toLowerCase().replace(/\([^)]*\)/g, ' ').replace(/\b(ac|non\s*ac|sleeper|express|travels|bus|service|private|govt|paribahan|\d{4})\b/g, ' ').replace(/[^a-z]+/g, ' ').trim().split(/\s+/)[0] || '';
      const k = sk + '|' + tm;
      if (seen.has(k)) dupCount++;
      else seen.set(k, true);
    }
    if (allCards.length >= dc.min && dupCount === 0) {
      console.log(`[PASS] ${dc.name} -> ${allCards.length} cards, 0 duplicates`);
      passed++;
    } else {
      console.error(`[FAIL] ${dc.name} -> cards=${allCards.length} (min ${dc.min}), dupes=${dupCount}`);
      failed++;
    }
  }

  // Test Autocomplete
  console.log('\nTesting Autocomplete (acFind)...');
  const acTests = ['Kol', 'Bank', 'Digh', 'Silig', 'Sant'];
  for (const q of acTests) {
    const results = window.acFind ? window.acFind(q) : [];
    if (results && results.length > 0) {
      console.log(`[PASS] acFind("${q}") -> ${results.length} suggestions: ${results.slice(0, 3).join(', ')}...`);
      passed++;
    } else {
      console.error(`[FAIL] acFind("${q}") returned 0 suggestions`);
      failed++;
    }
  }
  const bnAc = window.acFind ? window.acFind('দীঘা') : [];
  if (bnAc && bnAc.includes('Digha')) {
    console.log(`[PASS] acFind("দীঘা") includes Digha: ${bnAc.slice(0, 3).join(', ')}`);
    passed++;
  } else {
    console.error(`[FAIL] acFind("দীঘা") returned wrong suggestions: ${JSON.stringify(bnAc)}`);
    failed++;
  }
  const pAc = window.acFind ? window.acFind('Parashya') : [];
  if (pAc && pAc[0] === 'Paarashya' && !pAc.includes('Purusha') && !pAc.includes('Purash')) {
    console.log(`[PASS] acFind("Parashya") puts Paarashya first without Purusha/Purash: ${pAc.join(', ')}`);
    passed++;
  } else {
    console.error(`[FAIL] acFind("Parashya") returned: ${JSON.stringify(pAc)}`);
    failed++;
  }

  // Autocomplete deduplication & dirty-string regression checks
  console.log('\nTesting Autocomplete Dedup & Canonical Names...');
  const dedupChecks = [
    { q: 'Parash', mustInclude: ['Paarashya'], mustExclude: ['Palasi', 'Paraz'] },
    { q: 'Jorh', mustInclude: ['Jorehira'], mustExclude: ['Jorhira', 'Jorhirah'] },
    { q: 'Krish', mustInclude: ['Krishnanagar'], mustExclude: ['Krishnagar'] },
    { q: 'Natun', mustInclude: ['Natunhat'], mustExclude: ['Natunhut'] },
    { q: 'Fulk', mustInclude: ['Fulkusma'], mustExclude: ['Phulkusma', 'Fulkushma', 'Phulkushma'] }
  ];
  for (const dc of dedupChecks) {
    const res = window.acFind ? window.acFind(dc.q) : [];
    const miss = dc.mustInclude.filter(x => !res.includes(x));
    const bad = dc.mustExclude.filter(x => res.includes(x));
    if (!miss.length && !bad.length) {
      console.log(`[PASS] acFind("${dc.q}") canonical only: ${res.slice(0, 4).join(', ')}`);
      passed++;
    } else {
      console.error(`[FAIL] acFind("${dc.q}") miss=${JSON.stringify(miss)} dupes=${JSON.stringify(bad)} got=${JSON.stringify(res)}`);
      failed++;
    }
  }
  const acAll = window.__bjAcNames || [];
  const dirtyAc = acAll.filter(n => /[\[\]]/.test(n) || (/[A-Za-z]/.test(n) && /[\u0980-\u09ff]/.test(n)) || /\b(community development block|shared jeep|covers all \w+ gates)\b/i.test(n) || /\d{6,}/.test(n));
  if (acAll.length > 5000 && dirtyAc.length === 0) {
    console.log(`[PASS] AC_NAMES (${acAll.length}) has 0 dirty bracket/mixed/junk entries`);
    passed++;
  } else {
    console.error(`[FAIL] AC_NAMES (${acAll.length}) dirty entries (${dirtyAc.length}): ${JSON.stringify(dirtyAc.slice(0, 10))}`);
    failed++;
  }

  // Search Latency Budget Test across 40 deterministic routes/stops
  console.log('\nTesting Search Latency Budget (40 queries)...');
  let rngState = 1337;
  const nextRand = () => { rngState = (rngState * 1664525 + 1013904223) >>> 0; return rngState / 4294967296; };
  const benchHashes = [
    '#/search?from=Bankura&to=Paarashya',
    '#/search?from=Purulia&to=Chandankiyari',
    '#/search?from=Asansol&to=Raniganj',
    '#/search?from=Kolkata&to=Digha',
    '#/search?stop=Jorehira',
    '#/search?stop=Suri'
  ];
  while (benchHashes.length < 40) {
    const a = acAll[Math.floor(nextRand() * acAll.length)];
    const b = acAll[Math.floor(nextRand() * acAll.length)];
    benchHashes.push(benchHashes.length % 2 === 0
      ? `#/search?from=${encodeURIComponent(a)}&to=${encodeURIComponent(b)}`
      : `#/search?stop=${encodeURIComponent(a)}`);
  }
  const benchEl = { _h: '', get innerHTML() { return this._h; }, set innerHTML(v) { this._h = v; }, querySelector: () => null, querySelectorAll: () => [] };
  // Warm index once before timing per-search latency budget
  location.hash = '#/search?stop=Bankura';
  await renderSearch(benchEl);
  const latencies = [];
  for (const h of benchHashes) {
    location.hash = h;
    const t0 = Date.now();
    await renderSearch(benchEl);
    latencies.push({ h, ms: Date.now() - t0 });
  }
  const sortedMs = latencies.map(x => x.ms).sort((a, b) => a - b);
  const medMs = sortedMs[Math.floor(sortedMs.length * 0.5)];
  const p95Ms = sortedMs[Math.floor(sortedMs.length * 0.95)];
  const maxMs = sortedMs[sortedMs.length - 1];
  if (medMs <= 120 && p95Ms <= 200 && maxMs <= 350) {
    console.log(`[PASS] Search latency budget -> median=${medMs}ms, p95=${p95Ms}ms, max=${maxMs}ms`);
    passed++;
  } else {
    const topSlow = latencies.sort((a, b) => b.ms - a.ms).slice(0, 3).map(x => `${x.ms}ms(${x.h})`).join(', ');
    console.error(`[FAIL] Search latency exceeded budget -> median=${medMs}ms, p95=${p95Ms}ms, max=${maxMs}ms | slowest: ${topSlow}`);
    failed++;
  }

  // Route-Line Data Integrity & Rural Points Check
  console.log('\nTesting Route-Line Data Integrity & Return-Bus Ordering...');
  const fullData = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'data', 'busjatri_data.json'), 'utf8'));
  const ruralRaw = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'data', 'rural-points.json'), 'utf8'));
  const ruralPts = Array.isArray(ruralRaw) ? ruralRaw : (ruralRaw.r || []);
  let cdArtifacts = 0, badRuralCoords = 0, infStopsRemaining = 0;
  for (const b of (fullData.buses || [])) {
    for (const s of (b.stoppages || [])) {
      if (s && s.inferred) infStopsRemaining++;
      if (s && s.name && /\b(?:CD|C\.D\.)\s*Block\b|\b[IVX]+\s+Block\b/i.test(s.name)) cdArtifacts++;
    }
  }
  const aayan = (fullData.buses || []).find(b => b.id === 'aayan-bankura-ramchandrapur');
  const aayanNames = (aayan && aayan.stoppages || []).map(s => s.name);
  const aayanOk = aayan && aayan.departure_time === '8:05 AM' &&
    aayanNames.includes('Katjuridanga') && aayanNames.includes('Lohagarh') && aayanNames.includes('Saluni') && aayanNames.includes('Sonpura') &&
    !aayanNames.includes('Dalipur') && !aayanNames.includes('Bahara') && !aayanNames.includes('Kamalpur');
  if (aayanOk && infStopsRemaining === 0) {
    console.log(`[PASS] AAYAN corridor clean (${aayanNames.length} stops, dep=${aayan.departure_time}) & 0 unsafe inferred stops`);
    passed++;
  } else {
    console.error(`[FAIL] AAYAN/inferred check -> aayanOk=${Boolean(aayanOk)}, infStopsRemaining=${infStopsRemaining}`);
    failed++;
  }
  // Check Est. interpolation using real { byKey } stop-points store (outbound, return revChrono, single-known down_time, speed/outlier guard)
  const vm = require('vm');
  const spJson = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'data', 'stop-points.json'), 'utf8'));
  const spByKey = {};
  (spJson.s || []).forEach(r => {
    const pt = { name: r[0], lat: r[1], lon: r[2], count: r[3] || 1, key: String(r[0] || '').toLowerCase() };
    if (!spByKey[pt.key]) spByKey[pt.key] = pt;
  });
  const spStore = { list: spJson.s || [], byKey: spByKey };
  const estCtx = { window: {}, document: undefined, console, DATA: fullData, BUSES: {}, STOPS: {}, esc: s => s, pn: s => s, icon: () => '', busTypeBadge: () => '', fmtRegNo: s => s, Map, Set, Array, Object, Math, String, Number, JSON, RegExp };
  estCtx.window = estCtx;
  vm.runInNewContext(fs.readFileSync(path.join(__dirname, '..', 'js', 'bus-page.js'), 'utf8'), estCtx);
  const dnEst = estCtx.bjBuildEstArray(aayan.stoppages, spStore, 'down_time', null);
  const upEst = estCtx.bjBuildEstArray(aayan.stoppages, spStore, 'up_time', aayan.departure_time);
  const busById = new Map((fullData.buses || []).map(b => [b.id, b]));
  const kamakhya = busById.get('maa-kamakhya-0');
  const barnali = busById.get('barnali-neradeul-garhbeta-1266');
  const gobindaK = busById.get('gobinda-midnapore-central-bus-stand-kanthi-central-bus-stand');
  const kamakhyaDn = estCtx.bjBuildEstArray(kamakhya.stoppages, spStore, 'down_time', null, null);
  const barnaliDn = estCtx.bjBuildEstArray(barnali.stoppages, spStore, 'down_time', null, null);
  const gobindaUp = estCtx.bjBuildEstArray(gobindaK.stoppages, spStore, 'up_time', gobindaK.departure_time, gobindaK.arrival_time);
  const ac39 = busById.get('wbtc-gov-wbtc-ac-39-1044');
  const ac5 = busById.get('ac-5-garia-bus-stand-howrah-station-5');
  const ac39Up = estCtx.bjBuildEstArray(ac39.stoppages, spStore, 'up_time', ac39.departure_time, ac39.arrival_time);
  const ac5Up = estCtx.bjBuildEstArray(ac5.stoppages, spStore, 'up_time', ac5.departure_time, ac5.arrival_time);
  const shyamoli150 = busById.get('shyamoli-kolkata-siliguri-150');
  const joyGanesh = busById.get('joy-ganesh-bankura-hijli-sorif-4147');
  if (upEst[1] === '8:13 AM' && dnEst[1] === '4:53 PM' && dnEst[12] === '3:31 PM' &&
      kamakhyaDn[4] === '4:31 PM' && barnaliDn[0] === '7:27 PM' && gobindaUp[3] === '11:51 AM' &&
      ac39Up[14] === '8:27 AM' && ac39Up[8] === '7:53 AM' &&
      ac5Up[24] === '6:50 AM' && !shyamoli150.arrival_time && !joyGanesh.arrival_time) {
    console.log(`[PASS] Est. outbound/return/city & arrival guards accurate: Katjuridanga=${upEst[1]}/${dnEst[1]}; Kamakhya=${kamakhyaDn[4]}; Barnali=${barnaliDn[0]}; AC39[Manicktala=${ac39Up[8]}, end=${ac39Up[14]}]; AC5[end=${ac5Up[24]}]`);
    passed++;
  } else {
    console.error(`[FAIL] Est. interpolation mismatch -> up1=${upEst[1]}, dn1=${dnEst[1]}, dn12=${dnEst[12]}, kam4=${kamakhyaDn[4]}, bar0=${barnaliDn[0]}, gob3=${gobindaUp[3]}, ac39=${ac39Up[8]}/${ac39Up[14]}, ac5=${ac5Up[24]}`);
    failed++;
  }
  // Ensure return-origin buses (e.g. Chirkunda/Manihara/Raghunathpur -> Bankura return trips) rank inside Today serial window & Direct filter works
  location.hash = '#/search?from=Bankura&to=Paarashya';
  window.__bjCards = null;
  await renderSearch(benchEl);
  const bpHtml = (window.__bjCards || []).join('\n');
  const bpCards = (window.__bjCards || []).filter(c => c.includes('result-item') || c.includes('rc-glabel')).map(c => c.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim());
  const sulochonaRetIdx = bpCards.findIndex(t => /(?:RETURN.*SULOCHONA|SULOCHONA.*RETURN).*Bankura/i.test(t));
  const tmrHdrIdx = bpCards.findIndex(t => /Earlier today \/ Tomorrow/i.test(t));
  // Test Direct start filter
  if (typeof window.bjSearchFilter === 'function') window.bjSearchFilter('direct');
  const dirCards = (window.__bjCards || []).filter(c => c.includes('result-item')).map(c => c.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim());
  const dirHasRet = dirCards.some(t => /(?:RETURN.*SULOCHONA|SULOCHONA.*RETURN)/i.test(t));
  if (sulochonaRetIdx >= 0 && (tmrHdrIdx === -1 || sulochonaRetIdx > 0) && dirCards.length > 0 && dirHasRet) {
    console.log(`[PASS] Unified live serial + Direct start filter: SULOCHONA RETURN at #${sulochonaRetIdx + 1}, Direct filter=${dirCards.length} cards`);
    passed++;
  } else {
    console.error(`[FAIL] Unified live serial / Direct start -> retIdx=${sulochonaRetIdx}, tmrHdrIdx=${tmrHdrIdx}, dir=${dirCards.length}, dirHasRet=${dirHasRet}`);
    failed++;
  }
  for (const pt of ruralPts) {
    const nm = Array.isArray(pt) ? pt[0] : (pt && pt.name);
    const la = Array.isArray(pt) ? pt[1] : (pt && pt.lat);
    const ln = Array.isArray(pt) ? pt[2] : (pt && pt.lng);
    if (nm && (/community development block|\b(?:CD|C\.D\.)\s*Block\b|\b[IVX]+\s+Block\b/i.test(nm))) cdArtifacts++;
    if (!(la >= 21.0 && la <= 27.6 && ln >= 85.4 && ln <= 90.2)) badRuralCoords++;
  }
  if ((fullData.buses || []).length >= 5800 && Object.keys(fullData.stops || {}).length >= 6000 && ruralPts.length >= 4000 && cdArtifacts === 0 && badRuralCoords === 0) {
    console.log(`[PASS] Data integrity -> buses=${fullData.buses.length}, stops=${Object.keys(fullData.stops).length}, rural=${ruralPts.length}, cdArtifacts=0, badRuralCoords=0`);
    passed++;
  } else {
    console.error(`[FAIL] Data integrity -> buses=${(fullData.buses||[]).length}, rural=${ruralPts.length}, cdArtifacts=${cdArtifacts}, badRuralCoords=${badRuralCoords}`);
    failed++;
  }

  // Regression guards: timing cleanliness, messy names, internal dup stops, untimed dedup, non-collision, affiliate URLs
  let bad24h = 0, badParen = 0, badDep0AmPm = 0, badUp = 0, badIntDup = 0;
  function pMin(t) {
    if (!t || typeof t !== 'string') return null;
    const m = t.trim().toUpperCase().replace('.', ':').match(/^(\d{1,2}):(\d{2})\s*(AM|PM)$/);
    if (!m) return null;
    let h = +m[1], mn = +m[2], ap = m[3];
    if (h < 1 || h > 12 || mn < 0 || mn > 59) return null;
    if (ap === 'AM') h = h === 12 ? 0 : h;
    else h = h === 12 ? 12 : h + 12;
    return h * 60 + mn;
  }
  for (const b of (fullData.buses || [])) {
    const bn = String(b.bus_name || '');
    if (bn.includes('(') && !bn.includes(')')) badParen++;
    const sts = b.stoppages || [];
    const depM = pMin(b.departure_time);
    if (b.departure_time && depM == null) bad24h++;
    if (b.arrival_time && pMin(b.arrival_time) == null) bad24h++;
    if (sts.length) {
      const s0M = pMin(sts[0].up_time);
      if (depM != null && s0M != null && Math.abs(depM - s0M) === 720) badDep0AmPm++;
    }
    let prevU = null, wraps = 0;
    const seenSt = new Set();
    for (let si = 0; si < sts.length; si++) {
      const st = sts[si];
      if (st.up_time && pMin(st.up_time) == null) bad24h++;
      if (st.down_time && pMin(st.down_time) == null) bad24h++;
      const sk = String(st.name || '').trim().toLowerCase();
      if (seenSt.has(sk) && !(si === sts.length - 1 && sk === String((sts[0] || {}).name || '').trim().toLowerCase())) badIntDup++;
      seenSt.add(sk);
      const uM = pMin(st.up_time);
      if (uM != null) {
        if (prevU != null && uM < prevU) {
          if (prevU >= 18 * 60 && uM <= 9 * 60 && wraps === 0) wraps++;
          else { badUp++; break; }
        }
        prevU = uM;
      }
    }
  }
  if (bad24h === 0 && badParen === 0 && badDep0AmPm === 0 && badUp === 0 && badIntDup === 0) {
    console.log(`[PASS] Timing & schema gate -> 24h=0, unclosedParen=0, dep0AmPm=0, upBackwards=0, internalDupStops=0`);
    passed++;
  } else {
    console.error(`[FAIL] Timing & schema gate -> 24h=${bad24h}, paren=${badParen}, dep0AmPm=${badDep0AmPm}, upBack=${badUp}, intDup=${badIntDup}`);
    failed++;
  }

  // Verify untimed dedup (Barasat->Howrah), clean Bankura->Ramchandrapur, redBus Karunamoyee->Kolkata, and S-12D/S-47 non-collision
  location.hash = '#/search?from=Barasat&to=Howrah';
  window.__bjCards = null;
  await renderSearch(benchEl);
  const bhCards = (window.__bjCards || benchEl.innerHTML.match(/<div class="result-item rc[\s\S]*?<\/div><\/div>/g) || []).filter(c => c.includes('result-item rc'));
  const bhNames = bhCards.map(c => ((c.match(/<div class="name">([\s\S]*?)<(?:span|div)/) || [])[1] || '').trim()).filter(Boolean);
  const bhUnique = new Set(bhNames.map(n => n.toLowerCase()));
  location.hash = '#/search?from=Bankura&to=Ramchandrapur';
  window.__bjCards = null;
  await renderSearch(benchEl);
  const brCards = (window.__bjCards || benchEl.innerHTML.match(/<div class="result-item rc[\s\S]*?<\/div><\/div>/g) || []).filter(c => c.includes('result-item rc'));
  location.hash = '#/search?from=Bankura&to=Karunamoyee';
  window.__bjCards = null;
  await renderSearch(benchEl);
  const bkHtml = (window.__bjCards || [benchEl.innerHTML]).join('');
  const karunamoyeeOk = bkHtml.includes('redbus.in/bus-tickets/bankura-to-kolkata') && !bkHtml.includes('bankura-to-haldia');
  location.hash = '#/search?stop=Howrah';
  window.__bjCards = null;
  await renderSearch(benchEl);
  const hwText = (window.__bjCards || []).join(' ');
  const noCodeCollision = hwText.includes('S-12D') && hwText.includes('S-47');
  const sbVolvoOk = (fullData.buses || []).some(b => b.id === 'sbstc-karunamoyee-bankura-volvo-415pm');
  const sbAsansol0 = (fullData.buses || []).find(b => b.id === 'sbstc-kolkata-asansol-0');
  const sbDurOk = sbAsansol0 && pMin(sbAsansol0.arrival_time) - pMin(sbAsansol0.departure_time) >= 240;
  if (bhNames.length > 0 && bhNames.length === bhUnique.size && brCards.length === 1 && karunamoyeeOk && noCodeCollision && sbVolvoOk && sbDurOk) {
    console.log(`[PASS] Dedup & Affiliate gate -> Barasat->Howrah(${bhNames.length} unique), Bankura->Ramchandrapur(1), Karunamoyee->kolkata, S-12D & S-47 distinct, SBSTC Volvo+Asansol dur OK`);
    passed++;
  } else {
    console.error(`[FAIL] Dedup & Affiliate gate -> bh=${bhNames.length}/${bhUnique.size}, br=${brCards.length}, kar=${karunamoyeeOk}, s12d/47=${noCodeCollision}, volvo=${sbVolvoOk}, sbDur=${sbDurOk}`);
    failed++;
  }

  // Chronological 20m-window ordering on Stoppage Search (0 jumps per section) & Madan Mohan alias check
  location.hash = '#/search?stop=Kharbona';
  window.__bjCards = null;
  await renderSearch(benchEl);
  const khHtmlAll = (window.__bjCards || []).join('\n');
  const khCards = (window.__bjCards || []).filter(c => c.includes('result-item'));
  const tmrStart = khHtmlAll.indexOf('Earlier today / Tomorrow');
  const khTodayHtml = tmrStart > -1 ? khHtmlAll.slice(0, tmrStart) : khHtmlAll;
  const khTmrHtml = tmrStart > -1 ? khHtmlAll.slice(tmrStart) : '';
  const extractMins = (chunk) => (chunk.match(/<div class="result-item[\s\S]*?<div class="rc-right">([\s\S]*?)<\/div>(?:<\/div>)?/g) || [])
    .map(c => pMin(((c.match(/<div class="rc-right">([\s\S]*?)<\/div>/) || [])[1] || '').replace(/<[^>]+>/g, ' ')));
  const countJumps = (arr) => {
    let j = 0, seenN = false, wrapped = false;
    for (let i = 0; i < arr.length; i++) {
      if (arr[i] == null) { seenN = true; continue; }
      if (seenN) j++;
      else if (i > 0 && arr[i - 1] != null && arr[i] < arr[i - 1]) {
        if (!wrapped && arr[i - 1] >= 22 * 60 && arr[i] <= 60) wrapped = true;
        else j++;
      }
    }
    return j;
  };
  const khJumps = countJumps(extractMins(khTodayHtml)) + countJumps(extractMins(khTmrHtml));
  // Verify Karunamoyee stand isolation & 3-field (From+To+Stop) segment order
  location.hash = '#/search?stop=Karunamoyee';
  window.__bjCards = null;
  await renderSearch(benchEl);
  const karCards = (window.__bjCards || []).filter(c => c.includes('result-item'));
  location.hash = '#/search?from=Bankura&to=Durgapur&stop=Asansol';
  window.__bjCards = null;
  await renderSearch(benchEl);
  const segWrong = (window.__bjCards || []).filter(c => c.includes('result-item')).length;
  location.hash = '#/search?from=Bankura&to=Durgapur&stop=Barjora';
  window.__bjCards = null;
  await renderSearch(benchEl);
  const segRight = (window.__bjCards || []).filter(c => c.includes('result-item')).length;

  const mmBus = busById.get('madan-mohan-genubala-sutaboi-dishergarh');
  const idAliases = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'data', 'id-aliases.json'), 'utf8'));
  if (khCards.length >= 140 && khJumps === 0 && karCards.length < 900 && karCards.length >= 200 && segWrong === 0 && segRight > 0 && mmBus && mmBus.stoppages.length === 16 && mmBus.total_stoppages === 16 && idAliases['bussathi-madan-mohan-897'] === 'madan-mohan-genubala-sutaboi-dishergarh') {
    console.log(`[PASS] Stoppage 20m-window, Karunamoyee stand (${karCards.length}), 3-field seg & Madan Mohan gate -> Kharbona(${khCards.length} cards, 0 jumps) OK`);
    passed++;
  } else {
    console.error(`[FAIL] Stoppage gate -> cards=${khCards.length}, jumps=${khJumps}, kar=${karCards.length}, segWrong=${segWrong}, segRight=${segRight}`);
    failed++;
  }

  // Search-miss regression guard: Bardhaman stands, Suri/Siuri, Durgapur Centre/Center, distinct-origin Kolkata->Digha
  location.hash = '#/search?from=Bardhaman&to=Nabadwip';
  window.__bjCards = null;
  await renderSearch(benchEl);
  const bdnNabHtml = (window.__bjCards || [benchEl.innerHTML]).join('');
  location.hash = '#/search?stop=Suri';
  window.__bjCards = null;
  await renderSearch(benchEl);
  const suriHtml = (window.__bjCards || [benchEl.innerHTML]).join('');
  location.hash = '#/search?from=Kolkata&to=Digha';
  window.__bjCards = null;
  await renderSearch(benchEl);
  const kdHtml = (window.__bjCards || [benchEl.innerHTML]).join('');
  if (bdnNabHtml.includes('jitdip-wb431839') && suriHtml.includes('sbstc-fb-bankura-siliguri-500pm') &&
      kdHtml.includes('wbtc-official-tollygunge-digha-1') && kdHtml.includes('wbtc-official-karunamoyee-digha-1')) {
    console.log(`[PASS] Search-miss regression gate -> Bardhaman->Nabadwip(Nababhat), Suri(Siuri), and distinct-origin Kolkata->Digha OK`);
    passed++;
  } else {
    console.error(`[FAIL] Search-miss regression gate -> bdn=${bdnNabHtml.includes('jitdip-wb431839')}, siuri=${suriHtml.includes('sbstc-fb-bankura-siliguri-500pm')}, tolly=${kdHtml.includes('wbtc-official-tollygunge-digha-1')}, kar=${kdHtml.includes('wbtc-official-karunamoyee-digha-1')}`);
    failed++;
  }

  console.log(`\nResults: ${passed} passed, ${failed} failed.`);
  if (failed > 0) process.exit(1);
}

runTests().catch(e => {
  console.error('Test runner fatal error:', e);
  process.exit(1);
});
