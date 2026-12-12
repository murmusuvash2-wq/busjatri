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
    { name: 'No-autocomplete typo search: Bankura to Bishnpur', hash: '#/search?from=Bankura&to=Bishnpur', minResults: 20 }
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

  console.log(`\nResults: ${passed} passed, ${failed} failed.`);
  if (failed > 0) process.exit(1);
}

runTests().catch(e => {
  console.error('Test runner fatal error:', e);
  process.exit(1);
});
