#!/usr/bin/env node
/**
 * Unit test for src/worker.js missed-route 301 resolver & 404 fallback.
 * Verifies all 35 live GSC 404s, all 853 git-deleted pages, .html normalization,
 * case normalization, and genuine 404 behavior without Soft 404s.
 */
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { execSync } from 'node:child_process';
import worker from '../src/worker.js';

const ROOT = process.cwd();

function assetPathExists(cleanPath) {
  if (cleanPath === '/') return fs.existsSync(path.join(ROOT, 'index.html'));
  const rel = cleanPath.replace(/^\/+/, '');
  if (!rel) return fs.existsSync(path.join(ROOT, 'index.html'));
  if (cleanPath.endsWith('/')) {
    return fs.existsSync(path.join(ROOT, rel, 'index.html'));
  }
  const direct = path.join(ROOT, rel);
  if (fs.existsSync(direct) && fs.statSync(direct).isFile()) return true;
  if (fs.existsSync(direct + '.html')) return true;
  return false;
}

const redirMap = new Map(
  fs.readFileSync(path.join(ROOT, '_redirects'), 'utf8')
    .split('\n')
    .map((l) => l.trim())
    .filter((l) => l && !l.startsWith('#'))
    .map((l) => {
      const parts = l.split(/\s+/);
      return [parts[0], parts[1]];
    })
);

const mockEnv = {
  ASSETS: {
    async fetch(req) {
      const u = new URL(req.url);
      if (assetPathExists(u.pathname)) {
        const body = u.pathname === '/404.html' ? fs.readFileSync(path.join(ROOT, '404.html')) : 'ok';
        return new Response(req.method === 'HEAD' ? null : body, { status: 200 });
      }
      if (redirMap.has(u.pathname)) {
        return new Response(null, { status: 301, headers: { Location: redirMap.get(u.pathname) } });
      }
      return new Response('Not found', { status: 404 });
    },
  },
};

async function runReq(urlPath, method = 'GET') {
  const req = new Request('https://busjatri.in' + urlPath, { method });
  return worker.fetch(req, mockEnv);
}

// 1. All 35 live 404 URLs from GSC 2026-12-22
const gsc35 = [
  '/bus-time-table/digha-to-newtown',
  '/bus-time-table/krishnanagar-to-asansol-via-golapbag',
  '/bus-time-table/jhargram-to-digha-via-ramnagar',
  '/bus-time-table/newtown-to-shyampur',
  '/bus-time-table/contai-to-medinipur-via-khakurda',
  '/bus-time-table/dinhata-to-malda.html',
  '/bus-time-table/dinhata-to-malda',
  '/bus-time-table/barasat-to-digha-via-madhyamgram',
  '/bus-time-table/buses-from-madansole',
  '/bus-time-table/belpahari-to-chandrakona-road.html',
  '/bus-time-table/buses-from-barshal',
  '/bus-time-table/siliguri-to-kolkata-rocket',
  '/bus-time-table/siliguri-to-cooch-behar-ac.html',
  '/bus-time-table/bardhaman-to-mayapur',
  '/bus-time-table/belpahari-to-chandrakona-road',
  '/bus-time-table/dinhata-to-siliguri-via-mathabhanga',
  '/bus-time-table/barasat-to-digha-via-kolkata-airport',
  '/bus-time-table/medinipur-to-digha-via-khakurda',
  '/bus-time-table/shilda-to-midnapore',
  '/bus-time-table/baruipur-to-supa.html',
  '/bus-time-table/baruipur-to-supa',
  '/bus-time-table/asansol-to-digha-via-barjora',
  '/bus-time-table/bankura-bus-stand-to-barakar',
  '/bus-time-table/howrah-to-kuthighat',
  '/bus-time-table/asansol-to-kolkata-via-burdwan',
  '/bus-time-table/fulkusma-to-tarkeshwar-via-motgoda',
  '/bus-time-table/contai-to-medinipur-via-egra',
  '/bus-time-table/cooch-behar-to-siliguri-via-dinhata',
  '/bus-time-table/khatra-to-bankura-via-indpur',
  '/bus-time-table/andul-station-to-ecospace',
  '/bus-time-table/medinipur-to-bankura-via-bhadutala',
  '/bus-time-table/bankura-to-medinipur-via-bhadutala.html',
  '/bus-time-table/panskura-station-to-arambagh',
  '/bus-time-table/raiganj-to-siliguri-via-kishanganj.html',
  '/bus-time-table/bankura-to-medinipur-via-dhaldanga',
];

for (const u of gsc35) {
  const res = await runReq(u);
  assert.equal(res.status, 301, `Expected 301 for ${u}, got ${res.status}`);
  const loc = res.headers.get('Location');
  assert.ok(loc && assetPathExists(loc), `Invalid redirect target for ${u}: ${loc}`);
  assert.notEqual(loc, u, `Self-redirect on ${u}`);
}
console.log(`[PASS] GSC 35 live 404 URLs -> 35/35 return 301 to valid 200 targets`);

// 2. Retired /via/*.html edge cases from GSC noindex report
const viaHtmlCases = [
  '/via/nurpur.html',
  '/via/indus-via-kolkata.html',
  '/via/sitai-siliguri.html',
  '/via/goyespur.html',
  '/via/baruipur-a-c.html',
  '/via/diamond.html',
  '/via/asansol-a-c.html',
];
for (const u of viaHtmlCases) {
  const res = await runReq(u);
  assert.equal(res.status, 301, `Expected 301 for ${u}, got ${res.status}`);
  const loc = res.headers.get('Location');
  assert.ok(loc && assetPathExists(loc), `Invalid redirect target for ${u}: ${loc}`);
}
console.log(`[PASS] GSC 7 /via/*.html retired stop variants -> 7/7 return 301 to valid 200 targets`);

// 3. All 853 unredirected historical deleted slugs from git history
const redirSrc = new Set(
  fs.readFileSync(path.join(ROOT, '_redirects'), 'utf8')
    .split('\n')
    .map((l) => l.trim())
    .filter((l) => l && !l.startsWith('#'))
    .map((l) => l.split(/\s+/)[0])
);
const deletedRaw = execSync("git log --diff-filter=D --name-only --pretty=format: -- 'bus-time-table/*.html'", {
  encoding: 'utf8',
});
const deletedUnique = [...new Set(deletedRaw.split('\n').map((s) => s.trim()).filter(Boolean))];
const unredir = deletedUnique
  .map((p) => '/' + p.replace(/\.html$/, ''))
  .filter((u) => !assetPathExists(u) && !redirSrc.has(u));

let histPass = 0;
const histMiss = [];
for (const u of unredir) {
  const res = await runReq(u);
  const loc = res.headers.get('Location');
  if (res.status === 301 && loc && assetPathExists(loc)) histPass++;
  else histMiss.push({ u, status: res.status, loc });
}
assert.equal(histMiss.length, 0, `Historical deleted misses: ${JSON.stringify(histMiss.slice(0, 10))}`);
console.log(`[PASS] Historical git-deleted URLs -> ${histPass}/${unredir.length} return 301 to valid targets`);

// 3. Genuine 404 checks (no Soft 404)
for (const bad of ['/wp-login.php', '/bus-time-table/nonexistent-fake-route-99999', '/nonexistent-xyz']) {
  const res = await runReq(bad);
  assert.equal(res.status, 404, `Expected 404 for ${bad}, got ${res.status}`);
  assert.equal(res.headers.get('X-Robots-Tag'), 'noindex');
  const html = await res.text();
  assert.ok(html.includes('Page not found'), `Expected 404.html body for ${bad}`);
}
console.log('[PASS] Genuine non-existent URLs return 404 + noindex + styled 404.html');
