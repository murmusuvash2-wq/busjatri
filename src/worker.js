/**
 * BusJatri Cloudflare Worker (missed-route resolver & canonical 301 handler).
 * Runs ONLY when a request does not match a static asset or _redirects rule
 * (run_worker_first defaults to false, so normal static hits incur 0 Worker calls).
 */

const STOP_ALIASES = {
  shilda: ['silda'],
  midnapore: ['medinipur'],
  midnapur: ['medinipur'],
  newtown: ['new-town'],
  'new-town': ['newtown'],
  ecospace: ['eco-space'],
  'eco-space': ['ecospace'],
  coochbehar: ['cooch-behar'],
  'coochbehar-bus-stand': ['cooch-behar'],
  'cooch-behar-bus-stand': ['cooch-behar'],
  burdwan: ['bardhaman'],
  bardhaman: ['burdwan'],
  barddhaman: ['bardhaman', 'burdwan'],
  alisha: ['bardhaman', 'burdwan', 'alisha-bus-stand'],
  'burdwan-alisha': ['bardhaman', 'burdwan'],
  esplanade: ['kolkata'],
  kolkata: ['esplanade', 'karunamoyee', 'dharmatala', 'howrah', 'barasat'],
  dharmatala: ['kolkata'],
  'dharmatala-kolkata': ['kolkata'],
  'kolkata-esplanade': ['kolkata'],
  'esplanade-kolkata': ['kolkata'],
  barabazar: ['kolkata'],
  'howrah-station': ['howrah'],
  'howrah-fire': ['howrah'],
  'durgapur-station': ['durgapur'],
  'durgapur-city-center': ['durgapur'],
  'bankura-bus-stand': ['bankura'],
  'panskura-station': ['panskura'],
  'habra-station': ['habra'],
  'contai-kanthi': ['contai'],
  'hijli-sharif': ['hijli'],
  'hijli-sorif': ['hijli'],
  amlasuli: ['amlashuli'],
  amlashuli: ['amlasuli'],
  krishnagar: ['krishnanagar'],
  'karunamoyee-salt-lake': ['karunamoyee'],
  'saltlake-karunamoyee': ['karunamoyee'],
  'siliguri-junction': ['siliguri'],
  'barasat-chapadali': ['barasat'],
  'barasat-kazipara': ['barasat'],
  kazipara: ['barasat'],
  'alipore-zoo': ['alipore'],
  'kolkata-airport': ['airport', 'kolkata'],
  'airport-gate-no-3': ['airport'],
  'airport-gate-1': ['airport'],
  'airport-gate-3': ['airport'],
  'nawabhat-bus-stand': ['nababhat'],
  'nababhat-mor': ['nababhat'],
  nababahat: ['nababhat'],
  baharampur: ['berhampore'],
  serampore: ['srirampur', 'serampore'],
  'garia-6': ['garia'],
  'jadavpur-8b': ['jadavpur'],
  'behala-3a-stand': ['behala'],
  'behala-14-no-stand': ['behala'],
  'behala-chowrasta': ['behala'],
  'behala-airport': ['behala'],
  'hari-mohan-ghosh-college': ['hmg-college'],
  'madhayamgram-kali-bari': ['madhyamgram'],
  'park-circus-xing': ['park-circus'],
  'kolkata-station': ['kolkata'],
  dumdum: ['dum-dum'],
  goyespur: ['gayeshpur'],
  diamond: ['diamond-harbour'],
  amlai: ['amlai-bazar'],
  'bardhaman-alisha': ['barddhaman-alisha-bus-stand', 'burdwan-alisha-bus-stand', 'bardhaman'],
  'chandrakona-road-central-bus-stand': ['chandrakona-road'],
  padmashree: ['padmashree-cinema-hall'],
  'ramjibanpur-central-bus-stand': ['ramjibanpur'],
  'state-university': ['barasat-state-university'],
  'alisa-bus-stand': ['alisha', 'bardhaman', 'burdwan'],
  alisa: ['alisha', 'bardhaman', 'burdwan'],
};

const STAND_EXACT_ROUTES = {
  madansole: '/bus-time-table/madansole-to-esplanade',
  hetiya: '/bus-time-table/hetiya-to-alisha',
  keshargarh: '/bus-time-table/keshargarh-to-santaldih',
  madanmohanpur: '/bus-time-table/madanmohanpur-to-asansol',
  mango: '/bus-time-table/mango-to-bankura',
  mangrol: '/bus-time-table/mangrol-to-digha',
  ramharipur: '/bus-time-table/ramharipur-to-purulia',
  runakuraghat: '/bus-time-table/runakuraghat-to-bankura',
};

const TOP_LEVEL_SLUGS = new Set([
  'about', 'contact', 'contribute', 'disclaimer', 'privacy-policy',
  'terms', 'kolkata-city-bus-timetable', 'kolkata-city-routes',
]);

const CSTC_RE = /^((?:ac|s|c|e|k|t|v|vs|kb|dn)-\d+[a-z]?|\d+[a-z]?)-.+-to-.+$/;

function expandStand(s) {
  return s ? [s, ...(STOP_ALIASES[s] || [])] : [];
}

/** Build ordered, deduplicated candidate clean asset paths for a missed pathname. */
function buildCandidates(pathname) {
  const out = [];
  const seen = new Set();
  const add = (p) => {
    if (p && p.startsWith('/') && !seen.has(p)) {
      seen.add(p);
      out.push(p);
    }
  };

  let clean = decodeURIComponent(pathname).toLowerCase().replace(/\/+/g, '/');
  if (clean.length > 1 && clean.endsWith('/')) clean = clean.slice(0, -1);
  if (clean.endsWith('.html')) clean = clean.slice(0, -5);
  if (!clean) clean = '/';

  // Legacy .html / case / trailing-slash normalization
  if (clean !== pathname) {
    add(clean);
    if (['/bus-time-table', '/via', '/guides'].includes(clean)) add(clean + '/');
  }

  // Retired /blog/... paths
  if (clean === '/blog' || clean.startsWith('/blog/')) {
    const rest = clean.slice(5).replace(/^\/+/, '');
    if (rest) {
      add('/guides/' + rest);
      add('/bus-time-table/' + rest);
    }
    add('/bus-time-table/');
    return out;
  }

  // Broken / retired /via/<stop> variants & .html legacy paths
  if (clean.startsWith('/via/') && clean.length > 5) {
    const vs = clean.slice(5);
    const viaVariants = [vs];
    const noVia = vs.replace(/-via-.+$/, '');
    const noSuffix = noVia.replace(/-(?:a-c|ac|non-ac|rocket|rkt)$/, '');
    const stripCity = noSuffix.replace(/-(?:siliguri|kolkata|howrah|durgapur|asansol)$/, '');
    viaVariants.push(noVia, noSuffix, stripCity);
    for (const v of viaVariants) {
      if (!v) continue;
      for (const c of expandStand(v)) {
        add('/via/' + c);
        add('/bus-time-table/buses-from-' + c);
      }
    }
    return out;
  }
  if (clean.startsWith('/guides/') && clean.length > 8) {
    const gs = clean.slice(8);
    if (TOP_LEVEL_SLUGS.has(gs)) add('/' + gs);
    return out;
  }

  // Only handle intelligent fallbacks under /bus-time-table/*
  if (!clean.startsWith('/bus-time-table/')) return out;
  const slug = clean.slice('/bus-time-table/'.length);
  if (!slug || slug.includes('/')) {
    const tail = slug.replace(/\/+$/, '');
    if (TOP_LEVEL_SLUGS.has(tail)) add('/' + tail);
    else if (tail === 'blog') add('/guides/');
    else if (tail === 'bus-time-table') add('/bus-time-table/');
    else if (tail === 'via') add('/via/');
    return out;
  }

  if (TOP_LEVEL_SLUGS.has(slug)) {
    add('/' + slug);
    return out;
  }

  if (slug === '-to-' || slug === 'demo-about-route') {
    add('/bus-time-table/');
    return out;
  }

  // Strip -via-... and stale election pick-up suffixes
  let baseSlug = slug.replace(/-via-.+$/, '');
  const pgeMatch = baseSlug.match(/^(.+)-to-pick-up-bus-route-for-pge-\d+$/);
  if (pgeMatch) {
    for (const s of expandStand(pgeMatch[1])) {
      add('/bus-time-table/buses-from-' + s);
      add('/via/' + s);
    }
    add('/bus-time-table/');
    return out;
  }
  add('/bus-time-table/' + baseSlug);

  // CSTC / Kolkata city route prefix -> /bus-time-table/cstc-<code>
  const cstcMatch = baseSlug.match(CSTC_RE);
  if (cstcMatch) {
    add('/bus-time-table/cstc-' + cstcMatch[1]);
    add('/kolkata-city-bus-timetable');
    return out;
  }

  // Retired buses-from-<stand>
  if (baseSlug.startsWith('buses-from-')) {
    const st = baseSlug.slice('buses-from-'.length);
    for (const c of expandStand(st)) {
      add('/bus-time-table/buses-from-' + c);
      add('/via/' + c);
      if (STAND_EXACT_ROUTES[c]) add(STAND_EXACT_ROUTES[c]);
    }
    return out;
  }

  // Route suffix stripping (-rocket, -rkt, -non-ac, -ac) + alias + reverse route
  const variants = [baseSlug];
  if (baseSlug.endsWith('-rocket')) variants.push(baseSlug.slice(0, -7) + '-rkt', baseSlug.slice(0, -7));
  else if (baseSlug.endsWith('-non-ac')) variants.push(baseSlug.slice(0, -7));
  else if (baseSlug.endsWith('-ac')) variants.push(baseSlug.slice(0, -3));
  else if (baseSlug.endsWith('-rkt')) variants.push(baseSlug.slice(0, -4));

  for (const v of variants) {
    add('/bus-time-table/' + v);
    const toIdx = v.indexOf('-to-');
    if (toIdx > 0) {
      const a = v.slice(0, toIdx);
      const b = v.slice(toIdx + 4);
      const aCands = expandStand(a);
      const bCands = expandStand(b);
      for (const ac of aCands) {
        for (const bc of bCands) add(`/bus-time-table/${ac}-to-${bc}`);
      }
      for (const ac of aCands) {
        for (const bc of bCands) add(`/bus-time-table/${bc}-to-${ac}`);
      }
    }
  }

  // Stand hub fallback for retired origin/destination corridors
  const toIdx = baseSlug.indexOf('-to-');
  if (toIdx > 0) {
    const a = baseSlug.slice(0, toIdx);
    const b = baseSlug.slice(toIdx + 4);
    for (const st of [...expandStand(a), ...expandStand(b)]) {
      add('/bus-time-table/buses-from-' + st);
      add('/via/' + st);
    }
  } else {
    add('/bus-time-table/buses-from-' + baseSlug);
    add('/via/' + baseSlug);
  }

  return out;
}

async function resolveAssetTarget(env, origin, path) {
  const res = await env.ASSETS.fetch(
    new Request(origin + path, { method: 'HEAD', redirect: 'manual' })
  );
  if (res.status === 200) return path;
  if (res.status === 301 || res.status === 307 || res.status === 308) {
    const loc = res.headers.get('Location');
    if (loc && loc !== path) return loc.startsWith('http') ? new URL(loc).pathname : loc;
  }
  return null;
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const method = request.method.toUpperCase();

    if (method === 'GET' || method === 'HEAD') {
      const candidates = buildCandidates(url.pathname).slice(0, 32);
      for (const cand of candidates) {
        if (cand === url.pathname) continue;
        try {
          const target = await resolveAssetTarget(env, url.origin, cand);
          if (target && target !== url.pathname) {
            return new Response(null, {
              status: 301,
              headers: {
                Location: target,
                'Cache-Control': 'public, max-age=86400',
              },
            });
          }
        } catch {
          // ignore transient subrequest error and try next candidate
        }
      }
    }

    // Genuine 404: render custom 404.html with HTTP 404 + noindex
    try {
      const nf = await env.ASSETS.fetch(
        new Request(url.origin + '/404.html', { method: 'GET' })
      );
      if (nf.status === 200) {
        return new Response(method === 'HEAD' ? null : nf.body, {
          status: 404,
          headers: {
            'Content-Type': 'text/html; charset=utf-8',
            'X-Robots-Tag': 'noindex',
            'Cache-Control': 'public, max-age=300',
          },
        });
      }
    } catch {
      // fallback plain 404
    }

    return new Response('404 Not Found', {
      status: 404,
      headers: { 'Content-Type': 'text/plain; charset=utf-8', 'X-Robots-Tag': 'noindex' },
    });
  },
};
