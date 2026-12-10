/* BusJatri — Nearest Highway Stop (GPS + Unknown Stoppage Fallback + Corridor Pass-Through)
   Lazy-loads data/stop-points.json (~38 KB) strictly on demand:
   1. When user taps "Near me" GPS button on homepage
   2. When a search yields 0 direct buses AND at least one queried place is unlisted in BUSES
   Always labels approximate/nearby results honestly so commuters verify AC/Express halts. */
(function () {
  'use strict';
  if (window.bjNearStop) return;

  var WB_MIN_LAT = 21.3, WB_MAX_LAT = 27.4, WB_MIN_LON = 85.7, WB_MAX_LON = 90.0;
  var POINTS_PROMISE = null;
  var POINTS_DATA = null;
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
    if (len2 < 0.01) {
      return { km: Math.sqrt(ax * ax + ay * ay), t: 0, segKm: segKm };
    }
    var t = -(ax * dx + ay * dy) / len2;
    var tc = Math.max(0, Math.min(1, t));
    var px = ax + tc * dx, py = ay + tc * dy;
    return { km: Math.sqrt(px * px + py * py), t: t, segKm: segKm };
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

  /* Prefer nearby highway/town hubs (higher bus count) while keeping ultra-close stops on top,
     and collapse duplicate stand spellings within 1.2 km so suggestions stay distinct. */
  function findNearestStops(lat, lon, store, limit, maxKm) {
    limit = limit || 3;
    maxKm = maxKm || 35;
    if (!store || !store.list || !store.list.length) return [];
    var cands = [];
    for (var i = 0; i < store.list.length; i++) {
      var p = store.list[i];
      if (Math.abs(p.lat - lat) > 0.4 || Math.abs(p.lon - lon) > 0.4) continue;
      var km = haversineKm(lat, lon, p.lat, p.lon);
      if (km > maxKm) continue;
      var penalty = p.count < 3 ? 2.5 : (p.count < 8 ? 1.0 : 0);
      cands.push({ name: p.name, lat: p.lat, lon: p.lon, count: p.count, km: km, eff: km + penalty });
    }
    cands.sort(function (a, b) {
      if (Math.abs(a.eff - b.eff) > 0.15) return a.eff - b.eff;
      return b.count - a.count;
    });
    var picked = [];
    for (var j = 0; j < cands.length && picked.length < limit; j++) {
      var c = cands[j];
      var dup = false;
      for (var k = 0; k < picked.length; k++) {
        if (haversineKm(c.lat, c.lon, picked[k].lat, picked[k].lon) < 1.2) { dup = true; break; }
      }
      if (!dup) picked.push(c);
    }
    return picked;
  }

  function getSeqForBus(b) {
    var sn = (typeof DATA !== 'undefined' && DATA && DATA.sn) ? DATA.sn : [];
    var seq = [];
    var pDep = (typeof parseTime === 'function') ? parseTime(b.departure_time) : null;
    var pArr = (typeof parseTime === 'undefined') ? null : parseTime(b.arrival_time);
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

  /* Detect buses whose consecutive mapped stop segment passes within <= 3.0 km of (plat, plon).
     mode: 'single' (only point), 'from' (point is unmapped origin -> optOther is destination),
           'to' (optOther is origin -> point is unmapped destination). */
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
        var s1 = seq[i], s2 = seq[i + 1];
        var c1 = byKey[String(s1.name || '').toLowerCase()];
        var c2 = byKey[String(s2.name || '').toLowerCase()];
        if (!c1 || !c2) continue;
        if (Math.abs(c1.lat - plat) > 0.45 && Math.abs(c2.lat - plat) > 0.45) continue;
        if (Math.abs(c1.lon - plon) > 0.45 && Math.abs(c2.lon - plon) > 0.45) continue;
        var d = distToSegKm(plat, plon, c1.lat, c1.lon, c2.lat, c2.lon);
        if (d.segKm > 45 || d.segKm < 0.3 || d.km > 3.0 || d.t < -0.05 || d.t > 1.05) continue;

        var rev = false, otherOk = true, depMin = s1.up;
        if (mode !== 'single' && optOther && hasMatcher) {
          otherOk = false;
          var wantAfter = (mode === 'from');
          for (var j = 0; j < seq.length; j++) {
            if (!placeMatches(seq[j].name, optOther)) continue;
            if (wantAfter && j >= i + 1) { otherOk = true; rev = false; break; }
            if (!wantAfter && j <= i) { otherOk = true; rev = false; break; }
            if (wantAfter && j <= i && (s2.down != null || s1.down != null)) {
              otherOk = true; rev = true; depMin = s2.down != null ? s2.down : s1.down; break;
            }
            if (!wantAfter && j >= i + 1 && (s2.down != null || s1.down != null)) {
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
    return deduped.slice(0, 25);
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

    var arcUrl = 'https://geocode.arcgis.com/arcgis/rest/services/World/GeocodeServer/findAddressCandidates?SingleLine=' +
      encodeURIComponent(q + ', West Bengal, India') +
      '&f=json&countryCode=IND&maxLocations=5&outFields=Match_addr,Region,Subregion,City';

    var ctrl = (typeof AbortController !== 'undefined') ? new AbortController() : null;
    var tm = ctrl ? setTimeout(function () { ctrl.abort(); }, 5500) : null;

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
        /* Secondary free fallback: Open-Meteo geocoding */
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
      })
      .catch(function () {
        if (tm) clearTimeout(tm);
        return [];
      });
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
        var near = findNearestStops(lat, lon, store, 3, 35);
        if (near.length) {
          applyGeoPick(near[0].name, near, document.querySelector('.geo-hint'));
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

  function renderFallbackBox(slot, targetQ, hitIdx, hits, store, mode, otherQ) {
    var pt = hits[hitIdx];
    var near = findNearestStops(pt.lat, pt.lon, store, 4, 35);
    var corr = findCorridorBuses(pt.lat, pt.lon, store, mode, otherQ);
    if (!near.length && !corr.length) { slot.innerHTML = ''; return; }

    var emptyEl = slot.parentElement && slot.parentElement.querySelector('.empty-state');
    if (emptyEl) emptyEl.style.display = 'none';

    var pName = (typeof pn === 'function') ? pn : function (x) { return x; };
    var fTime = (typeof fmtTime === 'function') ? fmtTime : function (m) { return String(m); };
    var bType = (typeof busTypeBadge === 'function') ? busTypeBadge : function () { return ''; };
    var clk = (typeof icon === 'function') ? icon('clock') : '';

    var distBar = hits.length > 1
      ? '<div class="bj-near-dists">' + hits.map(function (h, i) {
          return '<button type="button" class="bj-near-dchip' + (i === hitIdx ? ' on' : '') + '" data-hi="' + i + '">' + escHtml(h.label) + '</button>';
        }).join('') + '</div>'
      : '';

    var stopsHtml = near.length
      ? '<div class="bj-near-sec"><div class="bj-near-sub"><span class="label-en">Nearest highway &amp; main stops to <strong>' + escHtml(targetQ) + '</strong> (' + escHtml(pt.label) + '):</span><span class="label-bn"><strong>' + escHtml(targetQ) + '</strong>-এর কাছের হাইওয়ে বাস স্ট্যান্ড:</span></div>' +
        '<div class="bj-near-stops">' + near.map(function (st) {
          return '<a class="bj-near-chip" href="' + busUrlForStop(st.name, mode, otherQ) + '">' +
            '<b>' + escHtml(pName(st.name)) + '</b> <span class="bj-near-meta">' + escHtml(fmtDist(st.km)) + ' · ' + st.count + ' <span class="label-en">buses</span><span class="label-bn">বাস</span></span></a>';
        }).join('') + '</div></div>'
      : '';

    var corrHtml = corr.length
      ? '<div class="bj-near-sec"><div class="bj-near-sub"><span class="label-en">Buses whose route corridor passes near <strong>' + escHtml(targetQ) + '</strong> (' + corr.length + '):</span><span class="label-bn"><strong>' + escHtml(targetQ) + '</strong>-এর পাশের রাস্তা দিয়ে যাওয়া সম্ভাব্য বাস (' + corr.length + '):</span></div>' +
        corr.map(function (r, idx) {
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
        }).join('') + '</div>'
      : '';

    slot.innerHTML =
      '<div class="bj-near-box">' +
        '<div class="bj-near-banner">' +
          '<strong><span class="label-en">No exact stop listed for “' + escHtml(targetQ) + '”</span><span class="label-bn">“' + escHtml(targetQ) + '” নামে সরাসরি স্টপেজ তথ্য নেই</span></strong>' +
          '<p><span class="label-en">Showing nearest main bus stands and highway corridor buses nearby. Confirm small halts with the conductor (AC/Express may skip small stops).</span>' +
          '<span class="label-bn">কাছের প্রধান বাস স্ট্যান্ড ও ওই হাইওয়ে দিয়ে যাওয়া বাস দেখানো হচ্ছে। ছোট স্টপে থামবে কিনা কন্ডাক্টরের সাথে যাচাই করুন।</span></p>' +
          distBar +
        '</div>' +
        stopsHtml + corrHtml +
      '</div>';

    slot.querySelectorAll('.bj-near-dchip').forEach(function (btn) {
      btn.onclick = function () {
        renderFallbackBox(slot, targetQ, Number(btn.getAttribute('data-hi') || 0), hits, store, mode, otherQ);
      };
    });
    var altEl = document.getElementById('bj-alt-route');
    if (altEl && /No 1-change route found/.test(altEl.textContent || '')) altEl.remove();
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
      else return; /* both mapped cleanly; let alt-route handle 1-change */
    } else {
      targetQ = s || f || t;
      mode = 'single';
    }
    if (!targetQ || targetQ.length < 2) return;

    slot.innerHTML = '<div class="bj-near-loading"><span class="label-en">Checking nearest highway bus stands for “' + escHtml(targetQ) + '”…</span><span class="label-bn">“' + escHtml(targetQ) + '”-এর কাছের বাস স্ট্যান্ড খোঁজা হচ্ছে…</span></div>';

    Promise.all([loadStopPoints(), geocodeWB(targetQ)]).then(function (res) {
      var store = res[0], hits = res[1];
      if (!hits || !hits.length || !document.body.contains(slot)) {
        if (slot) slot.innerHTML = '';
        return;
      }
      renderFallbackBox(slot, targetQ, 0, hits, store, mode, otherQ);
    }).catch(function () {
      if (slot) slot.innerHTML = '';
    });
  }

  window.bjNearStop = {
    loadStopPoints: loadStopPoints,
    findNearestStops: findNearestStops,
    findCorridorBuses: findCorridorBuses,
    geocodeWB: geocodeWB,
    detectGps: detectGps,
    resolveEmpty: resolveEmpty
  };
})();
