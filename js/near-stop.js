/* BusJatri — Nearest Highway Stop (GPS + Unknown Stoppage Fallback + <=25km Corridor Pass-Through + User Stop Suggestions)
   Lazy-loads data/stop-points.json (~38 KB) strictly on demand. */
(function () {
  'use strict';
  if (window.bjNearStop) return;

  var WB_MIN_LAT = 21.3, WB_MAX_LAT = 27.4, WB_MIN_LON = 85.7, WB_MAX_LON = 90.0;
  var PRIMARY_KM = 4.0;
  var FALLBACK_KM = 10.0;
  var SEG_MAX_KM = 25.0;
  var PERP_MAX_KM = 2.5;
  var CORRIDOR_SLICE = 15;
  var POINTS_PROMISE = null;
  var POINTS_DATA = null;
  var RURAL_PROMISE = null;
  var RURAL_DATA = null;
  var GEO_PREFIX = 'bj-geo-v2:';

  function escHtml(s) {
    return String(s == null ? '' : s)
      .split('&').join('&amp;')
      .split('<').join('&lt;')
      .split('>').join('&gt;')
      .split('"').join('&quot;');
  }

  function inWB(lat, lon) {
    return lat >= WB_MIN_LAT && lat <= WB_MAX_LAT && lon >= WB_MIN_LON && lon <= WB_MAX_LON;
  }

  function haversineKm(la1, lo1, la2, lo2) {
    var R = 6371;
    var p1 = la1 * Math.PI / 180, p2 = la2 * Math.PI / 180;
    var dp = (la2 - la1) * Math.PI / 180, dl = (lo2 - lo1) * Math.PI / 180;
    var a = Math.sin(dp / 2) * Math.sin(dp / 2) +
      Math.cos(p1) * Math.cos(p2) * Math.sin(dl / 2) * Math.sin(dl / 2);
    return R * 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
  }

  function distToSegKm(plat, plon, la1, lo1, la2, lo2) {
    var midLat = ((la1 + la2 + plat) / 3) * Math.PI / 180;
    var kx = 111.32 * Math.cos(midLat);
    var ky = 110.574;
    var ax = (lo1 - plon) * kx, ay = (la1 - plat) * ky;
    var bx = (lo2 - plon) * kx, by = (la2 - plat) * ky;
    var dx = bx - ax, dy = by - ay;
    var len2 = dx * dx + dy * dy;
    var segKm = Math.sqrt(len2);
    if (len2 < 0.01) return { km: Math.sqrt(ax * ax + ay * ay), t: 0, segKm: segKm };
    var t = -(ax * dx + ay * dy) / len2;
    var tc = Math.max(0, Math.min(1, t));
    var px = ax + tc * dx, py = ay + tc * dy;
    return { km: Math.sqrt(px * px + py * py), t: t, segKm: segKm };
  }

  function skelKey(s) {
    return String(s || '').toLowerCase().replace(/[^a-z0-9]+/g, '')
      .replace(/ee/g, 'i').replace(/oo/g, 'u').replace(/aa/g, 'a')
      .replace(/bh/g, 'b').replace(/chh/g, 'ch').replace(/dh/g, 'd')
      .replace(/gh/g, 'g').replace(/jh/g, 'j').replace(/kh/g, 'k')
      .replace(/ph/g, 'f').replace(/th/g, 't').replace(/sh/g, 's')
      .replace(/w/g, 'v').replace(/(.)\1+/g, '$1');
  }

  function editDist(a, b, maxD) {
    var la = a.length, lb = b.length, i, j, dp = [];
    if (Math.abs(la - lb) > maxD) return 99;
    for (j = 0; j <= lb; j++) dp[j] = j;
    for (i = 1; i <= la; i++) {
      var prev = dp[0], minR = (dp[0] = i);
      for (j = 1; j <= lb; j++) {
        var tmp = dp[j];
        dp[j] = Math.min(dp[j] + 1, dp[j - 1] + 1, prev + (a[i - 1] === b[j - 1] ? 0 : 1));
        if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) {
          dp[j] = Math.min(dp[j], dp[j - 2] + 1);
        }
        prev = tmp;
        if (dp[j] < minR) minR = dp[j];
      }
      if (minR > maxD) return 99;
    }
    return dp[lb];
  }

  function loadStopPoints() {
    if (POINTS_DATA) return Promise.resolve(POINTS_DATA);
    if (POINTS_PROMISE) return POINTS_PROMISE;
    var url = (typeof location !== 'undefined' && /\/(bus-time-table|guides|via|operators)\//.test(location.pathname))
      ? '../data/stop-points.json' : 'data/stop-points.json';
    POINTS_PROMISE = fetch(url)
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (raw) {
        var rows = (raw && Array.isArray(raw.s)) ? raw.s : [];
        var list = [];
        var byKey = Object.create(null);
        for (var i = 0; i < rows.length; i++) {
          var row = rows[i];
          var pt = { name: row[0], lat: row[1], lon: row[2], count: row[3] || 1, key: String(row[0] || '').toLowerCase() };
          list.push(pt);
          if (!byKey[pt.key]) byKey[pt.key] = pt;
        }
        POINTS_DATA = { list: list, byKey: byKey };
        return POINTS_DATA;
      })
      .catch(function () { return { list: [], byKey: Object.create(null) }; });
    return POINTS_PROMISE;
  }

  function loadRuralPoints() {
    if (RURAL_DATA) return Promise.resolve(RURAL_DATA);
    if (RURAL_PROMISE) return RURAL_PROMISE;
    var url = (typeof location !== 'undefined' && /\/(bus-time-table|guides|via|operators)\//.test(location.pathname))
      ? '../data/rural-points.json' : 'data/rural-points.json';
    RURAL_PROMISE = fetch(url)
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (raw) {
        var rows = (raw && Array.isArray(raw.r)) ? raw.r : [];
        var list = [];
        for (var i = 0; i < rows.length; i++) {
          var row = rows[i];
          var nm = String(row[0] || '');
          var key = nm.toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
          var bn = row[4] ? String(row[4]).replace(/\s+/g, '').trim() : '';
          list.push({ name: nm, lat: row[1], lon: row[2], label: row[3] || 'WB Highway', key: key, ns: key.replace(/\s+/g, ''), bn: bn });
        }
        RURAL_DATA = list;
        return RURAL_DATA;
      })
      .catch(function () { return []; });
    return RURAL_PROMISE;
  }

  function lookupRuralPoints(query, list) {
    if (!list || !list.length) return [];
    var rawQ = String(query || '').trim();
    var qBn = /[\u0980-\u09FF]/.test(rawQ) ? rawQ.replace(/[\s\u09F7।,.-]+/g, '') : '';
    var qk = rawQ.toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
    var qns = qk.replace(/\s+/g, '');
    if ((!qns || qns.length < 3) && (!qBn || qBn.length < 2)) return [];
    var exact = [], fuzzy = [];
    for (var i = 0; i < list.length; i++) {
      var p = list[i];
      if ((qBn && p.bn && (p.bn === qBn || (qBn.length >= 3 && p.bn.indexOf(qBn) !== -1))) || (qns && (p.ns === qns || p.key === qk))) {
        exact.push({ lat: p.lat, lon: p.lon, label: p.label, address: p.name, score: 98 });
      } else if (!exact.length && qns.length >= 5 && p.ns && Math.abs(p.ns.length - qns.length) <= 1 && editDist(qns, p.ns, 1) <= 1) {
        fuzzy.push({ lat: p.lat, lon: p.lon, label: p.label, address: p.name, score: 94 });
      }
    }
    return dedupePlaces(exact.length ? exact : fuzzy);
  }

  function pickTopStops(lat, lon, store, limit, maxKm) {
    var cands = [];
    for (var i = 0; i < store.list.length; i++) {
      var p = store.list[i];
      if (Math.abs(p.lat - lat) > 0.25 || Math.abs(p.lon - lon) > 0.25) continue;
      var km = haversineKm(lat, lon, p.lat, p.lon);
      if (km > maxKm) continue;
      var penalty = p.count < 3 ? 1.4 : (p.count < 8 ? 0.5 : 0);
      cands.push({ name: p.name, lat: p.lat, lon: p.lon, count: p.count, km: km, eff: km + penalty });
    }
    cands.sort(function (a, b) {
      if (Math.abs(a.eff - b.eff) > 0.15) return a.eff - b.eff;
      return b.count - a.count;
    });
    var picked = [];
    for (var j = 0; j < cands.length && picked.length < limit; j++) {
      var c = cands[j], dup = false;
      for (var k = 0; k < picked.length; k++) {
        if (haversineKm(c.lat, c.lon, picked[k].lat, picked[k].lon) < 1.0) { dup = true; break; }
      }
      if (!dup) picked.push(c);
    }
    return picked;
  }

  /* Strict <= 4 km primary search; only falls back to <= 10 km when 0 stops lie inside 4 km. */
  function findNearestStops(lat, lon, store, limit, maxKm) {
    limit = limit || 4;
    if (!store || !store.list || !store.list.length) return { stops: [], within4: true };
    if (typeof maxKm === 'number' && maxKm > PRIMARY_KM) {
      var custom = pickTopStops(lat, lon, store, limit, maxKm);
      return { stops: custom, within4: custom.some(function (s) { return s.km <= PRIMARY_KM; }) };
    }
    var near4 = pickTopStops(lat, lon, store, limit, PRIMARY_KM);
    if (near4.length) return { stops: near4, within4: true };
    var fb = pickTopStops(lat, lon, store, Math.min(limit, 3), FALLBACK_KM);
    return { stops: fb, within4: false };
  }

  function getSeqForBus(b) {
    var sn = (typeof DATA !== 'undefined' && DATA && DATA.sn) ? DATA.sn : [];
    var seq = [];
    var pDep = (typeof parseTime === 'function') ? parseTime(b.departure_time) : null;
    var pArr = (typeof parseTime === 'function') ? parseTime(b.arrival_time) : null;
    seq.push({ name: b.origin || '', up: pDep, down: null });
    if (Array.isArray(b.stoppages) && b.stoppages.length) {
      for (var i = 0; i < b.stoppages.length; i++) {
        var st = b.stoppages[i];
        var um = st.um ? st.um : ((typeof parseTime === 'function') ? parseTime(st.up_time) : null);
        var dm = st.dm ? st.dm : ((typeof parseTime === 'function') ? parseTime(st.down_time) : null);
        seq.push({ name: st.name || '', up: um || null, down: dm || null });
      }
    } else if (Array.isArray(b.sx) && sn.length) {
      for (var j = 0; j < b.sx.length; j++) {
        var sname = sn[b.sx[j]] || '';
        var ux = b.ux && b.ux[j] ? b.ux[j] : null;
        var dx = b.dx && b.dx[j] ? b.dx[j] : null;
        if (sname) seq.push({ name: sname, up: ux, down: dx });
      }
    }
    seq.push({ name: b.destination || '', up: pArr, down: null });
    return seq;
  }

  /* Street/highway corridor check: bridges up to 3 un-geocoded stops if bridged segment <= 25 km
     and perpendicular road offset <= 2.5 km. Returns ALL deduplicated corridor buses. */
  function findCorridorBuses(plat, plon, store, mode, optOther) {
    if (!store || !store.byKey || typeof BUSES === 'undefined') return [];
    var all = Object.values(BUSES);
    var out = [];
    var seen = Object.create(null);
    var byKey = store.byKey;
    var hasMatcher = typeof placeMatches === 'function';

    for (var bi = 0; bi < all.length; bi++) {
      var b = all[bi];
      if (!b || !b.id) continue;
      var seq = getSeqForBus(b);
      if (seq.length < 2) continue;
      var bestHit = null;

      for (var i = 0; i < seq.length - 1; i++) {
        var s1 = seq[i];
        var c1 = byKey[String(s1.name || '').toLowerCase()];
        if (!c1) continue;
        if (Math.abs(c1.lat - plat) > 0.28 || Math.abs(c1.lon - plon) > 0.28) continue;

        var s2 = null, c2 = null, jEnd = -1;
        for (var k = i + 1; k <= Math.min(seq.length - 1, i + 4); k++) {
          var cand2 = byKey[String(seq[k].name || '').toLowerCase()];
          if (cand2) { s2 = seq[k]; c2 = cand2; jEnd = k; break; }
        }
        if (!c2) continue;

        var d = distToSegKm(plat, plon, c1.lat, c1.lon, c2.lat, c2.lon);
        if (d.segKm > SEG_MAX_KM || d.segKm < 0.3 || d.km > PERP_MAX_KM || d.t < -0.05 || d.t > 1.05) continue;

        var rev = false, otherOk = true, depMin = s1.up;
        if (mode !== 'single' && optOther && hasMatcher) {
          otherOk = false;
          var wantAfter = (mode === 'from');
          for (var j = 0; j < seq.length; j++) {
            if (!placeMatches(seq[j].name, optOther)) continue;
            if (wantAfter && j >= jEnd) { otherOk = true; rev = false; break; }
            if (!wantAfter && j <= i) { otherOk = true; rev = false; break; }
            if (wantAfter && j <= i && (s2.down != null || s1.down != null)) {
              otherOk = true; rev = true; depMin = s2.down != null ? s2.down : s1.down; break;
            }
            if (!wantAfter && j >= jEnd && (s2.down != null || s1.down != null)) {
              otherOk = true; rev = true; depMin = seq[j].down != null ? seq[j].down : s2.down; break;
            }
          }
        }
        if (!otherOk) continue;

        if (!rev && depMin != null && s2.up != null && s2.up > depMin && d.t > 0 && d.t < 1) {
          depMin = Math.round(depMin + d.t * (s2.up - depMin));
        }
        if (!bestHit || d.km < bestHit.km) {
          bestHit = {
            b: b,
            s1: rev ? s2.name : s1.name,
            s2: rev ? s1.name : s2.name,
            km: d.km,
            depMin: depMin,
            rev: rev
          };
        }
      }
      if (bestHit && !seen[b.id]) {
        seen[b.id] = 1;
        out.push(bestHit);
      }
    }

    out.sort(function (a, b) {
      if (a.depMin == null && b.depMin == null) return a.km - b.km;
      if (a.depMin == null) return 1;
      if (b.depMin == null) return -1;
      return a.depMin - b.depMin;
    });
    var deduped = [], nameSeen = Object.create(null);
    for (var di = 0; di < out.length; di++) {
      var r = out[di], b2 = r.b;
      var tok = String(b2.bus_name || '').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim().split(/\s+/)[0] || '';
      var dk = tok + '|' + (r.depMin != null ? r.depMin : ('nt:' + r.s1));
      if (tok && r.depMin != null && nameSeen[dk]) {
        var prevIdx = nameSeen[dk] - 1;
        if (b2.reg_no && !deduped[prevIdx].b.reg_no) deduped[prevIdx] = r;
        continue;
      }
      deduped.push(r);
      if (tok && r.depMin != null) nameSeen[dk] = deduped.length;
    }
    return deduped;
  }

  /* Strict typo auto-suggest: requires 1-char typo OR phonetic skeleton agreement so e.g. "Kanksa"
     never suggests an unrelated town like "Bankra". */
  function didYouMeanStops(query, store) {
    var q = String(query || '').trim().toLowerCase().replace(/[^a-z0-9\s]/g, '');
    if (q.length < 4) return [];
    var qSkel = skelKey(q);
    var pool = [];
    if (store && store.list) pool = store.list;
    else if (typeof DATA !== 'undefined' && DATA && Array.isArray(DATA.sn)) {
      pool = DATA.sn.map(function (n) { return { name: n, count: 1 }; });
    }
    var hits = [], seen = Object.create(null);
    for (var i = 0; i < pool.length; i++) {
      var nm = String(pool[i].name || '');
      var ln = nm.toLowerCase().replace(/\([^)]*\)/g, '').trim();
      if (!ln || ln === q || Math.abs(ln.length - q.length) > 2) continue;
      var sameSkel = qSkel.length >= 4 && skelKey(ln) === qSkel;
      var ed = editDist(q, ln, 2);
      if (sameSkel || ed === 1 || (ed === 2 && q[0] === ln[0])) {
        var k = ln;
        if (!seen[k]) {
          seen[k] = 1;
          hits.push({ name: nm, ed: sameSkel ? 0.5 : ed, count: pool[i].count || 1 });
        }
      }
    }
    hits.sort(function (a, b) { return a.ed - b.ed || b.count - a.count; });
    return hits.slice(0, 3).map(function (h) { return h.name; });
  }

  function dedupePlaces(list) {
    var out = [];
    for (var i = 0; i < list.length; i++) {
      var x = list[i], keep = true;
      for (var j = 0; j < out.length; j++) {
        if (haversineKm(x.lat, x.lon, out[j].lat, out[j].lon) < 15) { keep = false; break; }
      }
      if (keep && out.length < 3) out.push(x);
    }
    return out;
  }

  function geocodeWB(query) {
    var q = String(query || '').trim();
    if (!q || q.length < 2) return Promise.resolve([]);
    var cacheKey = GEO_PREFIX + q.toLowerCase();
    try {
      var raw = localStorage.getItem(cacheKey);
      if (raw) {
        var obj = JSON.parse(raw);
        if (obj && obj.ts && (Date.now() - obj.ts < 7 * 86400 * 1000) && Array.isArray(obj.hits)) {
          return Promise.resolve(obj.hits);
        }
      }
    } catch (e) {}

    var tryOpenMeteo = function () {
      return fetch('https://geocoding-api.open-meteo.com/v1/search?name=' + encodeURIComponent(q) + '&count=5&countryCode=IN&format=json')
        .then(function (r2) { return r2.ok ? r2.json() : null; })
        .then(function (d2) {
          var res = (d2 && Array.isArray(d2.results)) ? d2.results : [];
          var om = [];
          for (var j = 0; j < res.length; j++) {
            var r = res[j];
            if (!inWB(r.latitude, r.longitude)) continue;
            if (r.admin1 && !/west\s*bengal|bengal/i.test(r.admin1)) continue;
            om.push({ lat: r.latitude, lon: r.longitude, label: r.admin2 || 'West Bengal', address: r.name || q, score: 90 });
          }
          om = dedupePlaces(om);
          if (om.length) {
            try { localStorage.setItem(cacheKey, JSON.stringify({ ts: Date.now(), hits: om })); } catch (e) {}
          }
          return om;
        }).catch(function () { return []; });
    };

    var fetchRemote = function () {
      var arcUrl = 'https://geocode.arcgis.com/arcgis/rest/services/World/GeocodeServer/findAddressCandidates?SingleLine=' +
        encodeURIComponent(q + ', West Bengal, India') +
        '&f=json&countryCode=IND&maxLocations=5&outFields=Match_addr,Region,Subregion,City';

      var ctrl = (typeof AbortController !== 'undefined') ? new AbortController() : null;
      var tm = ctrl ? setTimeout(function () { ctrl.abort(); }, 8500) : null;

      return fetch(arcUrl, ctrl ? { signal: ctrl.signal } : undefined)
        .then(function (r) { return r.ok ? r.json() : null; })
        .then(function (d) {
          if (tm) clearTimeout(tm);
          var hits = [];
          var cands = (d && Array.isArray(d.candidates)) ? d.candidates : [];
          for (var i = 0; i < cands.length; i++) {
            var c = cands[i];
            var loc = c.location || {}, attr = c.attributes || {};
            var lat = Number(loc.y), lon = Number(loc.x), sc = Number(c.score || 0);
            var reg = String(attr.Region || c.address || '');
            if (sc < 93 || !inWB(lat, lon)) continue;
            if (attr.Region && !/west\s*bengal|bengal/i.test(reg)) continue;
            var dist = String(attr.Subregion || attr.City || '');
            hits.push({ lat: lat, lon: lon, label: dist || 'West Bengal', address: c.address || q, score: sc });
          }
          hits = dedupePlaces(hits);
          if (hits.length) {
            try { localStorage.setItem(cacheKey, JSON.stringify({ ts: Date.now(), hits: hits })); } catch (e) {}
            return hits;
          }
          return tryOpenMeteo();
        })
        .catch(function () {
          if (tm) clearTimeout(tm);
          return tryOpenMeteo();
        });
    };

    return loadRuralPoints().then(function (rList) {
      var localHits = lookupRuralPoints(q, rList);
      if (localHits.length) return localHits;
      return fetchRemote();
    }).catch(fetchRemote);
  }

  function fmtDist(km) {
    return km < 1 ? (Math.round(km * 100) * 10) + 'm' : km.toFixed(1) + ' km';
  }

  function applyGeoPick(stopName, stops, hintEl) {
    var inp = document.getElementById('fromInput') || document.querySelector('.search-field input');
    if (inp) {
      inp.value = stopName;
      if (typeof bjSyncClearBtns === 'function') bjSyncClearBtns();
    }
    if (!hintEl) return;
    var chips = stops.map(function (st) {
      var on = st.name === stopName ? ' on' : '';
      return '<button type="button" class="bj-geo-chip' + on + '" data-stop="' + escHtml(st.name) + '">' +
        escHtml(st.name) + ' <span>(' + escHtml(fmtDist(st.km)) + ' · ' + st.count + ')</span></button>';
    }).join('');
    hintEl.innerHTML = '<span class="bj-geo-lbl"><span class="label-en">Nearest bus stands:</span><span class="label-bn">কাছের বাস স্ট্যান্ড:</span></span> ' +
      '<span class="bj-geo-chips">' + chips + '</span>';
    hintEl.classList.add('show');
    hintEl.querySelectorAll('.bj-geo-chip').forEach(function (btn) {
      btn.onclick = function () { applyGeoPick(btn.getAttribute('data-stop'), stops, hintEl); };
    });
  }

  function detectGps(geoBtn, nominatimFallback) {
    if (!navigator.geolocation) return;
    if (geoBtn) geoBtn.classList.add('is-locating');
    navigator.geolocation.getCurrentPosition(function (pos) {
      var lat = pos.coords.latitude, lon = pos.coords.longitude;
      if (!inWB(lat, lon)) {
        if (nominatimFallback) nominatimFallback(lat, lon);
        else if (geoBtn) geoBtn.classList.remove('is-locating');
        return;
      }
      loadStopPoints().then(function (store) {
        var res = findNearestStops(lat, lon, store, 3);
        if (res.stops.length) {
          applyGeoPick(res.stops[0].name, res.stops, document.querySelector('.geo-hint'));
          if (geoBtn) geoBtn.classList.remove('is-locating');
        } else if (nominatimFallback) {
          nominatimFallback(lat, lon);
        } else if (geoBtn) {
          geoBtn.classList.remove('is-locating');
        }
      }).catch(function () {
        if (nominatimFallback) nominatimFallback(lat, lon);
        else if (geoBtn) geoBtn.classList.remove('is-locating');
      });
    }, function () {
      if (geoBtn) geoBtn.classList.remove('is-locating');
    }, { timeout: 8000 });
  }

  function busUrlForStop(stopName, mode, otherQ) {
    if (mode === 'from' && otherQ) return '#/search?from=' + encodeURIComponent(stopName) + '&to=' + encodeURIComponent(otherQ);
    if (mode === 'to' && otherQ) return '#/search?from=' + encodeURIComponent(otherQ) + '&to=' + encodeURIComponent(stopName);
    return '#/search?stop=' + encodeURIComponent(stopName);
  }

  function suggestFormHtml(targetQ) {
    return '<button type="button" class="bj-suggest-btn" id="bjOpenSuggestStop">+ <span class="label-en">Suggest missing stoppage</span><span class="label-bn">মিসিং স্টপেজ যোগ করুন</span></button>' +
      '<div id="bjSuggestStopBox" class="bj-suggest-form" style="display:none">' +
        '<div class="bj-sf-grid">' +
          '<input id="bjSsName" type="text" value="' + escHtml(targetQ) + '" placeholder="Stoppage name" maxlength="60">' +
          '<input id="bjSsRoad" type="text" placeholder="Nearest highway / town (e.g. NH-19 near Panagarh)" maxlength="80">' +
          '<input id="bjSsBus" type="text" placeholder="Bus name / time (optional)" maxlength="70">' +
          '<button type="button" class="bj-sf-send" id="bjSendSuggestStop">Submit</button>' +
        '</div>' +
        '<div id="bjSsDone" class="bj-sf-done" style="display:none"></div>' +
      '</div>';
  }

  function wireSuggestForm(scopeEl) {
    var openBtn = scopeEl.querySelector('#bjOpenSuggestStop');
    var formBox = scopeEl.querySelector('#bjSuggestStopBox');
    var sendBtn = scopeEl.querySelector('#bjSendSuggestStop');
    if (openBtn && formBox) {
      openBtn.onclick = function () {
        var show = formBox.style.display === 'none';
        formBox.style.display = show ? 'block' : 'none';
        if (show) {
          var r = formBox.querySelector('#bjSsRoad');
          if (r) r.focus();
        }
      };
    }
    if (sendBtn && formBox) {
      sendBtn.onclick = function () {
        var nm = (formBox.querySelector('#bjSsName') || {}).value || '';
        var rd = (formBox.querySelector('#bjSsRoad') || {}).value || '';
        var bs = (formBox.querySelector('#bjSsBus') || {}).value || '';
        var done = formBox.querySelector('#bjSsDone');
        if (!nm.trim() || !rd.trim()) {
          if (done) {
            done.style.display = 'block';
            done.style.color = 'var(--maroon,#a13b2e)';
            done.textContent = 'Please enter stoppage name and nearest highway/town.';
          }
          return;
        }
        if (typeof sendReport === 'function') {
          sendReport({
            type: 'add-stop',
            bus: bs.trim(),
            route: rd.trim(),
            note: 'Missing stop: ' + nm.trim() + ' | Near: ' + rd.trim() + (bs.trim() ? ' | Bus: ' + bs.trim() : ''),
            page: location.href
          });
        }
        if (done) {
          done.style.display = 'block';
          done.style.color = 'var(--green,#3f6b42)';
          done.textContent = '\u2713 Submitted for team review! Thank you.';
        }
      };
    }
  }

  function sortHitsByOther(hits, store, otherQ) {
    if (!otherQ || !store || !store.byKey || hits.length <= 1) return hits;
    var ok = store.byKey[String(otherQ).toLowerCase()];
    if (!ok) return hits;
    return hits.slice().sort(function (a, b) {
      return haversineKm(a.lat, a.lon, ok.lat, ok.lon) - haversineKm(b.lat, b.lon, ok.lat, ok.lon);
    });
  }

  function renderCorridorCards(list, pName, fTime, bType, clk) {
    return list.map(function (r, idx) {
      var b = r.b;
      var tPill = r.depMin != null
        ? '<span class="time-pill">' + clk + ' ~' + escHtml(fTime(r.depMin)) + '</span>'
        : '<span class="time-pill" style="opacity:.7;font-weight:500">' + clk + ' <span class="label-en">Time N/A</span><span class="label-bn">সময় নেই</span></span>';
      var viaSeg = escHtml(pName(r.s1)) + ' → ' + escHtml(pName(r.s2));
      return '<div class="result-item rc" style="--i:' + (idx % 10) + '" onclick="location.hash=\'#/bus/' + encodeURIComponent(b.id) + '\'">' +
        '<div class="ri-main">' +
          '<div class="name">' + escHtml(b.bus_name) + ' ' + bType(b.bus_type) + '</div>' +
          '<div class="route">' + escHtml(pName(b.origin)) + ' <span class="rarr">→</span> ' + escHtml(pName(b.destination)) + '</div>' +
          '<div class="meta"><span class="bj-corr-tag"><span class="label-en">Passes between ' + viaSeg + ' (~' + escHtml(fmtDist(r.km)) + ' off road)</span><span class="label-bn">' + viaSeg + '-এর মাঝে রাস্তা দিয়ে যায়</span></span></div>' +
        '</div><div class="rc-right">' + tPill + '</div></div>';
    }).join('');
  }

  function renderFallbackBox(slot, targetQ, hitIdx, hits, store, mode, otherQ, dym) {
    var pt = hits && hits[hitIdx] ? hits[hitIdx] : null;
    var nearRes = pt ? findNearestStops(pt.lat, pt.lon, store, 4) : { stops: [], within4: true };
    var near = nearRes.stops;
    var corr = pt ? findCorridorBuses(pt.lat, pt.lon, store, mode, otherQ) : [];
    var pName = (typeof pn === 'function') ? pn : function (x) { return x; };
    var fTime = (typeof fmtTime === 'function') ? fmtTime : function (m) { return String(m); };
    var bType = (typeof busTypeBadge === 'function') ? busTypeBadge : function () { return ''; };
    var clk = (typeof icon === 'function') ? icon('clock') : '';

    var dymHtml = (dym && dym.length)
      ? '<div class="bj-didyou"><div class="bj-didyou-lbl"><span class="label-en">Did you mean:</span><span class="label-bn">আপনি কি খুঁজছিলেন:</span></div>' +
        '<div class="bj-near-stops">' + dym.map(function (name) {
          return '<a class="bj-near-chip" href="' + busUrlForStop(name, mode, otherQ) + '"><b>' + escHtml(pName(name)) + '</b></a>';
        }).join('') + '</div></div>'
      : '';

    var emptyEl = slot.parentElement && slot.parentElement.querySelector('.empty-state');
    if (!near.length && !corr.length) {
      if (dymHtml && emptyEl) emptyEl.style.display = 'none';
      slot.innerHTML = '<div class="bj-near-box">' + dymHtml + suggestFormHtml(targetQ) + '</div>';
      wireSuggestForm(slot);
      return;
    }

    if (emptyEl) emptyEl.style.display = 'none';

    var distBar = (hits && hits.length > 1)
      ? '<div class="bj-near-dists">' + hits.map(function (h, i) {
          return '<button type="button" class="bj-near-dchip' + (i === hitIdx ? ' on' : '') + '" data-hi="' + i + '">' + escHtml(h.label) + '</button>';
        }).join('') + '</div>'
      : '';

    var farNote = !nearRes.within4
      ? '<p class="bj-near-note"><span class="label-en">No mapped bus stand within 4 km — showing closest within 10 km:</span><span class="label-bn">৪ কিমির মধ্যে কোনো ম্যাপড স্ট্যান্ড নেই — ১০ কিমির মধ্যে কাছের স্ট্যান্ড:</span></p>'
      : '';

    var stopsHtml = near.length
      ? '<div class="bj-near-sec"><div class="bj-near-sub"><span class="label-en">Nearest bus stands (&le; ' + (nearRes.within4 ? '4' : '10') + ' km) to <strong>' + escHtml(targetQ) + '</strong> (' + escHtml(pt.label) + '):</span><span class="label-bn"><strong>' + escHtml(targetQ) + '</strong>-এর কাছের বাস স্ট্যান্ড:</span></div>' +
        farNote +
        '<div class="bj-near-stops">' + near.map(function (st) {
          return '<a class="bj-near-chip" href="' + busUrlForStop(st.name, mode, otherQ) + '">' +
            '<b>' + escHtml(pName(st.name)) + '</b> <span class="bj-near-meta">' + escHtml(fmtDist(st.km)) + ' · ' + st.count + ' <span class="label-en">buses</span><span class="label-bn">বাস</span></span></a>';
        }).join('') + '</div></div>'
      : '';

    var shownCorr = corr.slice(0, CORRIDOR_SLICE);
    var moreCorrBtn = corr.length > CORRIDOR_SLICE
      ? '<div style="text-align:center;margin:8px 0 4px"><button type="button" class="see-more-btn" id="bjNearMoreBtn"><span class="label-en">Show all ' + corr.length + ' highway buses</span><span class="label-bn">সব ' + corr.length + 'টি হাইওয়ে বাস দেখুন</span></button></div>'
      : '';
    var corrHtml = corr.length
      ? '<div class="bj-near-sec"><div class="bj-near-sub"><span class="label-en">Buses whose highway corridor passes within 2.5 km of <strong>' + escHtml(targetQ) + '</strong> (' + corr.length + '):</span><span class="label-bn"><strong>' + escHtml(targetQ) + '</strong>-এর ২.৫ কিমির মধ্যে রাস্তা দিয়ে যাওয়া বাস (' + corr.length + '):</span></div>' +
        '<div id="bjNearCorrList">' + renderCorridorCards(shownCorr, pName, fTime, bType, clk) + '</div>' + moreCorrBtn + '</div>'
      : '';

    slot.innerHTML =
      '<div class="bj-near-box">' +
        dymHtml +
        '<div class="bj-near-banner">' +
          '<strong><span class="label-en">No exact stop listed for “' + escHtml(targetQ) + '”</span><span class="label-bn">“' + escHtml(targetQ) + '” নামে সরাসরি স্টপেজ তথ্য নেই</span></strong>' +
          '<p><span class="label-en">Showing nearby bus stands (&le; 4 km) and highway corridor buses. Confirm small halts with the conductor (AC/Express may skip small stops).</span>' +
          '<span class="label-bn">কাছের বাস স্ট্যান্ড ও ওই হাইওয়ে দিয়ে যাওয়া বাস দেখানো হচ্ছে। ছোট স্টপে থামবে কিনা কন্ডাক্টরের সাথে যাচাই করুন।</span></p>' +
          distBar +
          suggestFormHtml(targetQ) +
        '</div>' +
        stopsHtml + corrHtml +
      '</div>';

    wireSuggestForm(slot);
    var moreBtn = slot.querySelector('#bjNearMoreBtn');
    if (moreBtn) {
      moreBtn.onclick = function () {
        var wrap = slot.querySelector('#bjNearCorrList');
        if (wrap) wrap.innerHTML = renderCorridorCards(corr, pName, fTime, bType, clk);
        moreBtn.parentNode.removeChild(moreBtn);
      };
    }
    slot.querySelectorAll('.bj-near-dchip').forEach(function (btn) {
      btn.onclick = function () {
        renderFallbackBox(slot, targetQ, Number(btn.getAttribute('data-hi') || 0), hits, store, mode, otherQ, dym);
      };
    });
    var altEl = document.getElementById('bj-alt-route');
    if (altEl && !altEl.querySelector('.bj-suggest-card') && (altEl.getAttribute('data-empty-fallback') === '1' || /No 1-change route found|No listed route/.test(altEl.textContent || ''))) altEl.remove();
    if (window.__BJ_SEARCH_CACHE && location.hash.indexOf('#/search') === 0) {
      var pg = slot.closest && slot.closest('#app, main, body');
      if (pg) window.__BJ_SEARCH_CACHE[location.hash] = pg.innerHTML;
    }
  }

  function resolveEmpty(container, q) {
    var slot = container && container.querySelector ? container.querySelector('#bjNearFallback') : null;
    if (!slot) return;
    var f = String(q.from || '').trim(), t = String(q.to || '').trim(), s = String(q.stop || '').trim();
    if (!f && !t && !s) return;

    var candCount = typeof bjFindCandidateBuses === 'function'
      ? bjFindCandidateBuses
      : function () { return [1]; };

    var targetQ = '', mode = 'single', otherQ = '';
    if (f && t) {
      var fC = candCount(f).length, tC = candCount(t).length;
      if (fC === 0 && tC > 0) { targetQ = f; mode = 'from'; otherQ = t; }
      else if (tC === 0 && fC > 0) { targetQ = t; mode = 'to'; otherQ = f; }
      else if (fC === 0 && tC === 0) { targetQ = f; mode = 'single'; otherQ = ''; }
      else return;
    } else {
      targetQ = s || f || t;
      mode = 'single';
    }
    if (!targetQ || targetQ.length < 2) return;

    slot.innerHTML = '<div class="bj-near-loading"><span class="label-en">Checking nearest bus stands (&le; 4 km) for “' + escHtml(targetQ) + '”…</span><span class="label-bn">“' + escHtml(targetQ) + '”-এর কাছের বাস স্ট্যান্ড খোঁজা হচ্ছে…</span></div>';

    loadStopPoints().then(function (store) {
      var dym = didYouMeanStops(targetQ, store);
      if (dym.length) {
        if (!document.body.contains(slot)) return;
        renderFallbackBox(slot, targetQ, 0, [], store, mode, otherQ, dym);
        return;
      }
      return geocodeWB(targetQ).then(function (hits) {
        if (!document.body.contains(slot)) return;
        var sortedHits = sortHitsByOther(hits || [], store, otherQ);
        renderFallbackBox(slot, targetQ, 0, sortedHits, store, mode, otherQ, []);
      });
    }).catch(function () {
      if (slot) slot.innerHTML = '';
    });
  }

  window.bjNearStop = {
    loadStopPoints: loadStopPoints,
    findNearestStops: findNearestStops,
    findCorridorBuses: findCorridorBuses,
    didYouMeanStops: didYouMeanStops,
    geocodeWB: geocodeWB,
    detectGps: detectGps,
    resolveEmpty: resolveEmpty
  };
})();
