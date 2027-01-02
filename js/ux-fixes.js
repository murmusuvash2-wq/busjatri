/* ============================================================
   BusJatri UX fixes overlay (2026-09-16) — loaded LAST.
   DOM-level patches that survive SPA re-renders:
   1. "Live Departures" wording -> "Bus Stand Departure Times"
      (pulsing dot removed too — no live-tracking impression)
   2. "Browse all timetables" link removed from under search
   3. Custom stop autocomplete replaces the native datalist
      overlay that blocked the fields below
   4. Show-all-stops uses history.replaceState so the browser
      BACK button always leaves the page (no history pollution)
   5. Rebuilds stoppages (names + up/down times) from the compact
      app-index tables (complete results without the 5MB download)
   6. Search v2: matches BOTH directions of every service — a bus
      running Bankura->Jorehira in the morning also serves the
      Jorehira->Bankura return trip (down times). Evening/return
      services now appear, sorted by time at the user's stop.
      5s budget for the full-data upgrade, then instant compact.
   7. Departures know directions too: stop pages and the departure
      board list return (down) services, not just outbound ones —
      and stop pages work again (they relied on removed bus_ids).
   8. ONE TIME PER ROW, SERIALLY: no side-by-side up+down pairs.
      Stop searches / stop pages show a single chronological
      departure list — every service in time order, each row one
      departure (up or down), like a real bus-stand board.
   9. Compact share row (Map / WhatsApp / X) and a better route
      map link: waypoints are spread EVENLY across the whole bus
      route (not just the first stops), so Google Maps follows the
      actual road route even for 60+ stop services.
  10. Compact bus page: Stops/Operator/Depot boxes removed (route
      timetable already shows all that), "Via ..." line under the
      route, return journey moved below the timetable, smaller
      weather card, perfect-fit timetable rows, and "Show all
      stops" expands in place (no scroll jump). "+ Add time" is
      now a tiny + that opens a mini box right there — with AM/PM
      defaulting to the OPPOSITE of the other direction's saved
      time (and 0:00 is rejected).
  11. Bus page round 2: schedule legend (From/Return) removed,
      railway badge compact (train icon + name/code/km, no
      "Railway:" word), weather card small with a per-condition
      inline SVG icon (sun/cloud/rain/storm — no image files),
      X button replaced by Facebook share, and same-route buses
      listed right under the return journey box. ux-fixes.css now
      loads AFTER bus-page.css so its overrides actually win.
  12. Place pages (destination cards): proper centered title with
      (total), times run through parseTime+fmtTime (raw "12:65 AM"
      style data garbage can no longer appear), rows sorted from now,
      and the data-refresh line lives at the BOTTOM (was a box on top).
  13. Home page board v4: a compact stand bar replaces the old
      search line — bus stand NAME on the left (always visible,
      shows which stand the board is for), a small round search
      button on the right that opens a dropdown to change the
      stand. Popular Routes wrap onto multiple lines so ALL chips
      are visible — no horizontal scrolling on mobile.
  14. User-submitted times are now EDITABLE: tapping a "User updated"
      time opens the mini box pre-filled, with a delete option — a wrong
      entry can be fixed or removed, nothing is permanent.
   ============================================================ */
(function () {
  'use strict';

  function escHtml(s) {
    var A = String.fromCharCode(38);
    var M = {};
    M[A] = A + 'amp;';
    M['<'] = A + 'lt;';
    M['>'] = A + 'gt;';
    M['"'] = A + 'quot;';
    M["'"] = A + '#39;';
    return String(s).replace(/[&<>"']/g, function (c) {
      return M[c];
    });
  }

  /* ---- 1. Wording: no "live" impression ---- */
  function fixWording() {
    document.querySelectorAll('.label-en').forEach(function (el) {
      if (el.textContent.trim() === 'Live Departures') el.textContent = 'Bus Stand Departure Times';
    });
    document.querySelectorAll('.label-bn').forEach(function (el) {
      if (el.textContent.trim() === 'লাইভ ছাড়ার তালিকা') el.textContent = 'বাস স্ট্যান্ডের ছাড়ার সময়';
    });
    document.querySelectorAll('.lv-clock-label .ldot').forEach(function (d) { d.remove(); });
  }

  /* ---- 2. Keep "Browse all timetables" link stable (no post-paint DOM removal / CLS) ---- */
  function removeBrowseBtn() {
    /* intentionally left as a no-op to prevent layout shift (CLS) */
  }

  /* ---- 3. Autocomplete ownership moved to stop-search-all.js ----
     This file no longer installs a second autocomplete listener. Keeping a
     single owner prevents duplicate dropdown handlers and race conditions. */
  /* ---- 4. Show-all-stops without history pollution ---- */
  function fixShowAll() {
    document.querySelectorAll('.show-all, .show-more-btn').forEach(function (b) {
      if (b.dataset.uxFixed) return;
      var h = b.getAttribute('onclick') || '';
      var i = h.indexOf("location.hash='");
      if (i === -1) return;
      var rest = h.slice(i + 15);
      var j = rest.indexOf("'");
      if (j === -1) return;
      var target = rest.slice(0, j);
      b.removeAttribute('onclick');
      b.dataset.uxFixed = '1';
      b.addEventListener('click', function () {
        var y = window.scrollY || window.pageYOffset || 0;
        try {
          history.replaceState(null, '', target);
          window.dispatchEvent(new HashChangeEvent('hashchange'));
        } catch (err) {
          location.hash = target;
          return;
        }
        var n = 0;
        var restore = function () { window.scrollTo(0, y); if (++n < 8) setTimeout(restore, 40); };
        restore();
      });
    });
  }

  /* ---- 5. Compact search completeness: rebuild stoppages from index ---- */
  function rebuildCompactStops() {
    if (window.__bjStopsRebuilt) return;
    if (typeof DATA === 'undefined' || !DATA || !DATA.buses || !DATA.sn) return;
    window.__bjStopsRebuilt = true;
    DATA.buses.forEach(function (b) {
      if (b.sx && !b.stoppages) {
        b.stoppages = b.sx.map(function (i, k) {
          return { name: DATA.sn[i] || '', um: (b.ux && b.ux[k]) || 0, dm: (b.dx && b.dx[k]) || 0 };
        });
        delete b.sx;
        delete b.ux;
        delete b.dx;
      }
    });
  }

  /* ---- 6. Search v2: both directions of every service ---- */
  function bjTimedLoad() {
    return new Promise(function (resolve, reject) {
      var settled = false;
      var to = setTimeout(function () {
        if (!settled) { settled = true; reject(new Error('full data slow, using compact index')); }
      }, 5000);
      loadFullBusData().then(
        function (j) { if (!settled) { settled = true; clearTimeout(to); resolve(j); } },
        function (e) { if (!settled) { settled = true; clearTimeout(to); reject(e); } }
      );
    });
  }
  function canonName(q) {
    var best = null;
    Object.values(STOPS || {}).forEach(function (s) {
      if (!best && slug(s.name) === slug(q)) best = s.name;
    });
    if (!best) {
      Object.values(BUSES).forEach(function (b) {
        if (!best) {
          if (slug(b.origin) === slug(q)) best = b.origin;
          else if (slug(b.destination) === slug(q)) best = b.destination;
        }
      });
    }
    return best || q;
  }
  function bjPosIn(b, q) {
    if (placeMatches(b.origin, q)) return 0;
    var sts = b.stoppages || [];
    for (var i = 0; i < sts.length; i++) {
      if (placeMatches(sts[i].name, q)) return i + 1;
    }
    if (placeMatches(b.destination, q)) return sts.length + 2;
    return -1;
  }
  function bjFromStop(s, dir) {
    if (!s) return null;
    if (dir === 'up') {
      if (s.um != null) return s.um || null;
      return parseTime(s.up_time);
    }
    if (s.dm != null) return s.dm || null;
    return parseTime(s.down_time);
  }

  /* Route-aware stop-time estimator (delegates to bjBuildEstArray so Stop pages
     & Home Live Board match the Bus Detail page instead of dumb linear stop-index division). */
  var __bjEstStopCache = {};
  var __bjEstCacheHasPts = false;
  function bjEstimatedStop(b, stopIndex, dir) {
    if (!b || !Array.isArray(b.stoppages) || stopIndex < 0 || stopIndex >= b.stoppages.length) return null;
    dir = dir || 'up';
    var sts = b.stoppages;
    if (dir === 'down') {
      var dnFirst = -1, dnLast = -1, dnCnt = 0;
      for (var di = 0; di < sts.length; di++) {
        if (bjFromStop(sts[di], 'down') != null) {
          if (dnFirst < 0) dnFirst = di;
          dnLast = di;
          dnCnt++;
        }
      }
      if (dnCnt < 2 || stopIndex <= dnFirst || stopIndex >= dnLast) return null;
    }
    var hasPts = !!(typeof window !== 'undefined' && window.__bjStopPoints);
    if (hasPts && !__bjEstCacheHasPts) { __bjEstStopCache = {}; __bjEstCacheHasPts = true; }
    if (typeof window !== 'undefined' && typeof window.bjBuildEstArray === 'function') {
      var ck = (b.id || b.bus_name || '') + '|' + dir;
      if (!__bjEstStopCache[ck]) {
        __bjEstStopCache[ck] = window.bjBuildEstArray(
          sts,
          hasPts ? window.__bjStopPoints : null,
          dir === 'down' ? 'down_time' : 'up_time',
          dir === 'up' ? b.departure_time : null,
          dir === 'up' ? b.arrival_time : null
        );
      }
      var estStr = __bjEstStopCache[ck][stopIndex];
      return estStr ? parseTime(estStr) : null;
    }
    // Fallback before bus-page.js: neighbor-anchored interpolation for both directions
    var prev = null, next = null;
    for (var i = stopIndex - 1; i >= 0; i--) {
      var tp = bjFromStop(sts[i], dir);
      if (tp == null && dir === 'up' && i === 0) tp = parseTime(b.departure_time);
      if (tp != null) { prev = { i: i, t: tp }; break; }
    }
    for (var j = stopIndex + 1; j < sts.length; j++) {
      var tn = bjFromStop(sts[j], dir);
      if (tn == null && dir === 'up' && j === sts.length - 1) tn = parseTime(b.arrival_time);
      if (tn != null) { next = { i: j, t: tn }; break; }
    }
    if (!prev || !next) return null;
    var spanFwd = (next.t - prev.t + 1440) % 1440;
    var spanRev = (prev.t - next.t + 1440) % 1440;
    if (dir === 'down' && spanRev > 0 && spanRev <= 780 && (spanFwd === 0 || spanRev < spanFwd)) {
      return Math.round(prev.t - spanRev * ((stopIndex - prev.i) / (next.i - prev.i)) + 1440) % 1440;
    }
    if (spanFwd <= 0 || spanFwd > 780) return null;
    return Math.round(prev.t + spanFwd * ((stopIndex - prev.i) / (next.i - prev.i))) % 1440;
  }

  function bjStopTime(b, stopIndex, dir) {
    var s = b && b.stoppages ? b.stoppages[stopIndex] : null;
    var exact = bjFromStop(s, dir);
    if (exact != null) return { t: exact, approx: false };
    var est = bjEstimatedStop(b, stopIndex, dir);
    return est == null ? null : { t: est, approx: true };
  }
  if (typeof window !== 'undefined') window.bjEstimatedStop = bjEstimatedStop;
  function bjStopMin(b, posIdx, dir) {
    var sts = b.stoppages || [];
    if (posIdx === 0) {
      if (dir === 'up') return parseTime(b.departure_time);
      return sts.length ? bjFromStop(sts[0], 'down') : null;
    }
    if (posIdx >= 1 && posIdx <= sts.length) return bjFromStop(sts[posIdx - 1], dir);
    if (dir === 'down') return sts.length ? bjFromStop(sts[sts.length - 1], 'down') : null;
    return sts.length ? bjFromStop(sts[sts.length - 1], 'up') : parseTime(b.arrival_time);
  }
  function bjStopName(b, posIdx) {
    var sts = b.stoppages || [];
    if (posIdx === 0) return b.origin;
    if (posIdx >= 1 && posIdx <= sts.length) return sts[posIdx - 1].name;
    return b.destination;
  }

  /* renderSearch is implemented cleanly by stop-search-all.js (v3) */

  /* ---- 6b. Place pages (destination cards): clean header, safe times ---- */
  if (typeof renderPlace === 'function' && !window.__bjPlaceV2) {
    window.__bjPlaceV2 = true;
    renderPlace = function (el, placeName) {
      rebuildCompactStops();
      var q = placeName.toLowerCase();
      var related = Object.values(BUSES).filter(function (b) {
        return (b.origin || '').toLowerCase().includes(q) ||
               (b.destination || '').toLowerCase().includes(q) ||
               (b.stoppages || []).some(function (s) { return placeMatches(s.name, q); });
      });
      var nowM = minutesNow();
      related.sort(function (x, y) {
        var tx = parseTime(x.departure_time), ty = parseTime(y.departure_time);
        if (tx == null && ty == null) return 0;
        if (tx == null) return 1;
        if (ty == null) return -1;
        var ax = tx < nowM ? tx + 1440 : tx;
        var ay = ty < nowM ? ty + 1440 : ty;
        return ax - ay;
      });
      var near2 = related.filter(function (b) {
        var t = parseTime(b.departure_time);
        return t != null && (t < nowM ? t + 1440 : t) - nowM <= 180;
      }).length;
      var limit = 20;
      var rem = Math.max(0, related.length - limit);
      var bnDigits = function (n) { return String(n).replace(/[0-9]/g, function (d) { return '০১২৩৪৫৬৭৮৯'[+d]; }); };
      var emptySug = (!related.length && typeof window.bjBuildSuggestHtml === 'function')
        ? window.bjBuildSuggestHtml({ route: placeName })
        : '';
      el.innerHTML =
        '<div class="container" style="padding-top:22px;padding-bottom:40px">' +
        '<div class="back-btn" onclick="location.hash=' + String.fromCharCode(39) + '#/' + String.fromCharCode(39) + '">' + icon('chevronLeft') + ' <span class="label-en">Back</span><span class="label-bn">পিছনে</span></div>' +
        '<h2 class="page-title" style="text-align:center;margin-bottom:2px">' + esc(String(placeName || '') === String(placeName || '').toLowerCase() ? String(placeName || '').replace(/\b([a-z])/g, function (_, c) { return c.toUpperCase(); }) : placeName) + ' <span style="color:var(--ink-dim);font-family:var(--font-mono);font-size:1rem">(' + related.length + ')</span></h2>' +
        '<p style="text-align:center;font-size:12px;color:var(--ink-dim);margin:2px 0 0">' + related.length + ' <span class="label-en">buses · </span><span class="label-bn">বাস · </span>' + near2 + ' <span class="label-en">around current time</span><span class="label-bn">বর্তমান সময়ের কাছাকাছি</span></p>' +
        (near2 ? '<p class="near-label">' + icon('clock') + ' <span class="label-en">' + near2 + ' buses around current time</span><span class="label-bn">' + near2 + ' বাস বর্তমান সময়ের কাছাকাছি</span></p>' : '') +
        '<div id="bjPlaceList">' +
        (related.length ? related.map(function (b, i) {
          var t = parseTime(b.departure_time);
          var dd = t == null ? null : (t < nowM ? t + 1440 : t) - nowM;
          var tPill = t != null ? '<span class="time-pill">' + icon('clock') + ' ' + fmtTime(t) + (dd != null && dd <= 180 ? ' · <b style="color:var(--amber)">' + countdownText(dd) + '</b>' : '') + '</span>' : '';
          return '<div class="result-item' + (dd != null && dd <= 180 ? ' near' : '') + (i >= limit ? ' bj-extra-place' : '') + '" style="--i:' + Math.min(i, 19) + (i >= limit ? ';display:none' : '') + '" onclick="location.hash=' + String.fromCharCode(39) + '#/bus/' + encodeURIComponent(b.id) + String.fromCharCode(39) + '">' +
            '<div class="ri-main">' +
            (dd != null && dd <= 180 ? '<div class="near-label">' + icon('clock') + ' <span class="label-en">Coming up</span><span class="label-bn">আসছে</span></div>' : '') +
            '<div class="name">' + esc(b.bus_name) + ' ' + busTypeBadge(b.bus_type) + '</div>' +
            '<div class="route">' + esc(pn(b.origin)) + ' <span class="rarr">→</span> ' + esc(pn(b.destination)) + '</div>' +
            '<div class="meta"><span>' + icon('stops') + ' ' + (b.total_stoppages || (b.stoppages || []).length || 0) + ' stops</span></div>' +
            '</div>' + tPill + '</div>';
        }).join('') : ('<div class="empty-state">' + icon('bus') + '<p><span class="label-en">No buses found for this place.</span><span class="label-bn">এই স্থানের কোনো বাস পাওয়া যায়নি।</span></p>' + emptySug + '</div>')) +
        '</div>' +
        (rem > 0 ? '<div class="bj-showmore-wrap" id="bjPlaceMoreWrap"><button type="button" class="bj-showmore-btn" id="bjPlaceMoreBtn"><span class="label-en">Show 20 more (' + rem + ' remaining)</span><span class="label-bn">আরও ২০টি বাস দেখুন (বাকি ' + bnDigits(rem) + 'টি)</span></button><span class="bj-showmore-meta"><span class="label-en">Showing ' + limit + ' of ' + related.length + '</span><span class="label-bn">দেখানো হচ্ছে ' + bnDigits(limit) + ' / ' + bnDigits(related.length) + '</span></span></div>' : '') +
        '<p style="text-align:center;font-size:11px;color:var(--ink-dim);margin:18px 0 0;border-top:1px solid var(--line,rgba(33,28,22,.13));padding-top:10px"><span class="label-en">Data last refreshed: </span><span class="label-bn">শেষ হালনাগাদ: </span><strong>' + esc((DATA.meta || {}).last_updated || '—') + '</strong> · <span class="label-en">Schedules may change. Verify with the operator before travel.</span><span class="label-bn">সময়সূচি বদলাতে পারে। যাত্রার আগে যাচাই করে নিন।</span></p>' +
        '</div>';
      var moreBtn = document.getElementById('bjPlaceMoreBtn');
      if (moreBtn) {
        moreBtn.onclick = function () {
          var hidden = document.querySelectorAll('#bjPlaceList .bj-extra-place');
          for (var j = 0; j < hidden.length && j < 20; j++) {
            hidden[j].style.display = '';
            hidden[j].classList.remove('bj-extra-place');
          }
          var left = document.querySelectorAll('#bjPlaceList .bj-extra-place').length;
          var wrap = document.getElementById('bjPlaceMoreWrap');
          if (!left) { if (wrap) wrap.remove(); return; }
          var vis = related.length - left;
          var bEn = moreBtn.querySelector('.label-en'), bBn = moreBtn.querySelector('.label-bn');
          if (bEn) bEn.textContent = 'Show 20 more (' + left + ' remaining)';
          if (bBn) bBn.textContent = 'আরও ২০টি বাস দেখুন (বাকি ' + bnDigits(left) + 'টি)';
          var mEn = wrap && wrap.querySelector('.bj-showmore-meta .label-en');
          var mBn = wrap && wrap.querySelector('.bj-showmore-meta .label-bn');
          if (mEn) mEn.textContent = 'Showing ' + vis + ' of ' + related.length;
          if (mBn) mBn.textContent = 'দেখানো হচ্ছে ' + bnDigits(vis) + ' / ' + bnDigits(related.length);
        };
      }
      if (typeof window.bjBindSuggestForms === 'function') window.bjBindSuggestForms(el);
    };
  }

  /* ---- 7. Direction-aware departures: board + stop pages ---- */
  function bjBusesAt(slugKey, stopNameHint) {
    if (stopNameHint && typeof bjFindCandidateBuses === 'function') {
      return bjFindCandidateBuses(stopNameHint);
    }
    if (typeof bjFindBusesBySlug === 'function') return bjFindBusesBySlug(slugKey);
    var out = [];
    Object.values(BUSES).forEach(function (b) {
      var sts = b.stoppages || [];
      for (var k = 0; k < sts.length; k++) {
        if (slug(sts[k].name) === slugKey) { out.push(b); return; }
      }
      if (slug(b.origin) === slugKey || slug(b.destination) === slugKey) out.push(b);
    });
    return out;
  }
  function bjDepsAt(slugKey, limit, stopNameHint) {
    var now = minutesNow();
    var out = [];
    var list = bjBusesAt(slugKey, stopNameHint);
    list.forEach(function (b) {
      var sts = b.stoppages || [];
      var addedUp = false;
      for (var k = 0; k < sts.length; k++) {
        var matchSt = stopNameHint ? placeMatches(sts[k].name, stopNameHint) : (slug(sts[k].name) === slugKey);
        if (!matchSt) continue;
        var tuObj = bjStopTime(b, k, 'up');
        var tu = tuObj ? tuObj.t : null;
        var td = bjFromStop(sts[k], 'down');
        var isTermOnly = (k === sts.length - 1) && !placeMatches(b.origin, stopNameHint || sts[k].name) && placeMatches(b.destination, stopNameHint || sts[k].name) && td == null;
        if (tu != null && !isTermOnly) { var d = (tu % 1440) - now; if (d < -20) d += 1440; out.push({ b: b, t: tu, diff: d, dir: 'up', approx: !!(tuObj && tuObj.approx) }); addedUp = true; }
        if (td != null) { var d2 = (td % 1440) - now; if (d2 < -20) d2 += 1440; out.push({ b: b, t: td, diff: d2, dir: 'down' }); }
        break;
      }
      var matchOrig = stopNameHint ? placeMatches(b.origin, stopNameHint) : (slug(b.origin) === slugKey);
      if (!addedUp && matchOrig) {
        var tu2 = parseTime(b.departure_time);
        if (tu2 != null) { var d3 = (tu2 % 1440) - now; if (d3 < -20) d3 += 1440; out.push({ b: b, t: tu2, diff: d3, dir: 'up' }); }
      }
    });
    out.sort(function (x, y) { return x.diff - y.diff; });
    var seenDep = new Set(), uniq = [];
    for (var ui = 0; ui < out.length; ui++) {
      var item = out[ui];
      var headNm = item.dir === 'down' ? item.b.origin : item.b.destination;
      var dk = item.t + '|' + String(item.b.bus_name || '').toLowerCase().trim() + '|' + String(headNm || '').toLowerCase().trim() + '|' + item.dir;
      if (!seenDep.has(dk)) { seenDep.add(dk); uniq.push(item); }
    }
    return uniq.slice(0, limit || 10);
  }

  if (typeof stopDepartures === 'function' && !window.__bjDepsV2) {
    window.__bjDepsV2 = true;
    stopDepartures = function (slugKey, busIds, limit) {
      return bjDepsAt(slugKey, limit);
    };
  }

  if (typeof renderBoard === 'function' && !window.__bjBoardV2) {
    window.__bjBoardV2 = true;
    renderBoard = function () {
      rebuildCompactStops();
      var wrap = document.getElementById('lvBoard');
      if (!wrap) return;
      if (!lvOrigin) lvOrigin = lvGetOrigins()[0].name;
      var origins = lvGetOrigins();
      var now = minutesNow();
      var clockT = new Date().toLocaleTimeString('en-IN', { hour12: false, timeZone: 'Asia/Kolkata', hour: '2-digit', minute: '2-digit', second: '2-digit' });
      var oSlug = slug(lvOrigin);
      var hasFull = !!(typeof DATA !== 'undefined' && DATA && DATA.buses);
      var deps = [];
      if (hasFull) {
        deps = bjDepsAt(oSlug, 10);
      } else if (typeof DATA !== 'undefined' && DATA && DATA.lv && DATA.lv[oSlug]) {
        var snArr = (typeof SN !== 'undefined' && SN) ? SN : [];
        deps = DATA.lv[oSlug].map(function (r) {
          var t = r[3], d = t - now;
          if (d < -20) d += 1440;
          var headNm = snArr[r[2]] || '';
          var isDown = r[4] === 1;
          return {
            b: { id: r[0], bus_name: r[1], origin: isDown ? headNm : '', destination: isDown ? '' : headNm },
            t: t,
            diff: d,
            dir: isDown ? 'down' : 'up'
          };
        }).sort(function (x, y) { return x.diff - y.diff; }).slice(0, 10);
      }
      var rows = '';
      if (deps.length) {
        var nextIdx = -1;
        for (var z = 0; z < deps.length; z++) { if (deps[z].diff > 0) { nextIdx = z; break; } }
        var allPast = nextIdx < 0;
        var idx = allPast ? 0 : nextIdx;
        rows = deps.map(function (n, i) {
          var cls = '', right = '';
          if (i === idx) {
            cls = 'next';
            right = '<span class="ltag">' + (allPast ? (LANG === 'bn' ? 'কাল +' : 'tmrw +') : (LANG === 'bn' ? 'এখন +' : 'in ')) + countdownText(n.diff) + '</span>';
          } else if (i > idx && !allPast) {
            right = '<span class="lgone">+' + countdownText(n.diff) + '</span>';
          } else {
            cls = 'past';
            right = '<span class="lgone">✓ ' + (n.diff < 0 ? (-n.diff) + 'm ago' : 'now') + '</span>';
          }
          var head = n.dir === 'down' ? n.b.origin : n.b.destination;
          var ret = n.dir === 'down' ? ' <span style="color:var(--maroon);font-weight:700">⇙</span>' : '';
          return '<div class="lv-row ' + cls + '" style="animation-delay:' + (i * 0.07) + 's" onclick="location.hash=' + String.fromCharCode(39) + '#/bus/' + encodeURIComponent(n.b.id) + String.fromCharCode(39) + '">' +
            '<span class="lt">' + fmtTime(n.t).replace(' ', '') + '</span>' +
            '<span class="lnm">' + esc(n.b.bus_name) + ret + '</span>' +
            '<span class="ldst">→ ' + esc(pn(head)) + '</span>' +
            right + '</div>';
        }).join('');
      } else if (!hasFull) {
        rows = '<div class="lv-row"><span class="lnm">' + (LANG === 'bn' ? 'বাস সময়সূচি লোড হচ্ছে…' : 'Loading departures…') + '</span></div>';
        if (typeof ensureFullData === 'function') ensureFullData().then(renderBoard).catch(function () {});
      } else {
        rows = '<div class="lv-row"><span class="lnm">' + (LANG === 'bn' ? 'সময়ের তথ্য নেই' : 'No timed departures listed') + '</span></div>';
      }
      var geoHtml = lvNear.length
        ? '<div class="lv-geo"><span class="label-en">Detected near</span><span class="label-bn">কাছাকাছি শনাক্ত</span><b>' + esc(lvNear[0].name) + '</b>' + (lvNear[0].dist != null ? '<span>' + Math.round(lvNear[0].dist) + ' km</span>' : '') + '</div>'
        : '';
      wrap.innerHTML =
        '<div class="lv-clock-wrap">' +
        '<div><div class="lv-clock-label"><span class="label-en">Bus Stand Departure Times</span><span class="label-bn">বাস স্ট্যান্ডের ছাড়ার সময়</span></div>' +
        '<div class="lv-clock-big">' + clockT + '<small>IST</small></div></div>' + geoHtml + '</div>' +
        '<div class="lv-board">' +
        '<div class="lv-standbar"><span class="lv-standname">' + esc(lvOrigin) + '</span>' +
        '<button class="lv-findbtn" type="button" aria-label="Change bus stand">' + FIND_SVG + '</button></div>' +
        '<div id="lvRows">' + rows + '</div></div>';
    };
  }

  if (typeof renderStop === 'function' && !window.__bjStopV2) {
    window.__bjStopV2 = true;
    renderStop = function (el, slugKey) {
      rebuildCompactStops();
      var stop = null;
      Object.values(STOPS).forEach(function (s) {
        if (!stop && slug(s.name) === slugKey) stop = s;
      });
      if (!stop) {
        Object.values(STOPS).forEach(function (s) {
          if (!stop && s && s.name && placeMatches(s.name, slugKey.replace(/-/g, ' '))) stop = s;
        });
      }
      if (!stop) {
        el.innerHTML = '<div class="container" style="padding:40px"><div class="empty-state">' + icon('alert') + '<p>Stop not found.</p></div></div>';
        return;
      }
      var sHint = stop.name;
      var buses = bjBusesAt(slugKey, sHint);
      var stn = stop.nearest_station;
      var next = bjDepsAt(slugKey, 6, sHint);
      el.innerHTML =
        '<div class="container" style="padding-top:22px;padding-bottom:40px">' +
        '<div class="back-btn" onclick="location.hash=' + String.fromCharCode(39) + '#/' + String.fromCharCode(39) + '">' + icon('chevronLeft') + ' <span class="label-en">Back</span><span class="label-bn">পিছনে</span></div>' +
        '<h2 class="page-title">' + esc(LANG === 'bn' ? pn(stop.name) : stop.name) + '</h2>' +
        '<p style="color:var(--ink-dim);margin-bottom:14px">' + buses.length + ' <span class="label-en">buses pass through</span><span class="label-bn">বাস চলাচল করে</span></p>' +
        (stn ? '<div class="info-item" style="margin:0 0 16px"><div class="lbl">' + icon('train') + ' <span class="label-en">Nearest railway station</span><span class="label-bn">নিকটতম রেলওয়ে স্টেশন</span></div><div class="val">' + esc(stn.name) + (stn.code ? ' (' + esc(stn.code) + ')' : '') + (stn.km != null ? ' · ~' + stn.km + ' km' : '') + '</div></div>' : '') +
        (next.length ? '<h3 class="timetable-title" style="margin-top:8px">' + icon('clock') + ' <span class="label-en">Next buses from ' + esc(stop.name) + '</span><span class="label-bn">' + esc(stop.name) + ' থেকে পরবর্তী বাস</span></h3>' +
          '<p style="font-size:11.5px;color:var(--ink-dim);margin:0 0 10px"><b style="color:var(--amber)">⇗</b> <span class="label-en">outward · </span><span class="label-bn">যাত্রা · </span><b style="color:var(--maroon)">⇙</b> <span class="label-en">return</span><span class="label-bn">ফেরার বাস</span></p>' +
          next.map(function (n) {
            var head = n.dir === 'down' ? n.b.origin : n.b.destination;
            var ret = n.dir === 'down' ? ' <span style="color:var(--maroon);font-weight:700">⇙</span>' : ' <span style="color:var(--amber);font-weight:700">⇗</span>';
            return '<div class="result-item" onclick="location.hash=' + String.fromCharCode(39) + '#/bus/' + encodeURIComponent(n.b.id) + String.fromCharCode(39) + '">' +
              '<div class="ri-main"><div class="name">' + esc(n.b.bus_name) + ret + '</div>' +
              '<div class="route">' + esc(pn(head)) + '</div></div>' +
              '<span class="time-pill">' + icon('clock') + ' ' + fmtTime(n.t) + ' · <span style="color:var(--amber);font-weight:700" data-nbdep="' + n.t + '">' + countdownText(n.diff) + '</span></span></div>';
          }).join('') : '') +
        '<a class="map-btn" href="https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(stop.name + ', West Bengal, India') + '" target="_blank" rel="noopener">' + icon('map') + ' View on Google Maps</a>' +
        (function () {
          var allDeps = [];
          buses.forEach(function (b) {
            var sts = b.stoppages || [];
            var m = null, mIdx = -1;
            sts.forEach(function (s, k) { if (!m && placeMatches(s.name, sHint)) { m = s; mIdx = k; } });
            var isO = placeMatches(b.origin, sHint);
            var isD = placeMatches(b.destination, sHint);
            var tuObj = mIdx >= 0 ? bjStopTime(b, mIdx, 'up') : null;
            var tU = tuObj ? tuObj.t : null;
            var tD = m ? bjFromStop(m, 'down') : null;
            if (isO && mIdx <= 0) {
              var dO = parseTime(b.departure_time);
              if (dO != null) { tU = dO; tuObj = null; }
            }
            var isTerm = !!(isD && !isO && tD == null && (!m || mIdx === sts.length - 1));
            if (tU == null && isTerm) tU = parseTime(b.arrival_time);
            if (tU != null) allDeps.push({ b: b, t: tU, fwd: true, arriving: isTerm, approx: !!(tuObj && tuObj.approx) });
            if (tD != null) allDeps.push({ b: b, t: tD, fwd: false, arriving: false });
            if (tU == null && tD == null) allDeps.push({ b: b, t: null, fwd: true, arriving: false });
          });
          var nowM = minutesNow(), GRACE = 20;
          function relM(t) {
            if (t == null) return Infinity;
            var a = (nowM - (t % 1440) + 1440) % 1440;
            if (a > 0 && a <= GRACE) return -a;
            var tm = t % 1440;
            return (tm < nowM ? tm + 1440 : tm) - nowM;
          }
          // Deduplicate colliding stop departures across duplicate scrapes/stands
          var seenStop = new Map(), dedupDeps = [];
          allDeps.forEach(function (item) {
            var b = item.b || {};
            var reg = String(b.reg_no || '').toUpperCase().replace(/[^A-Z0-9]/g, '');
            var nmKey = String(b.bus_name || '').toLowerCase().replace(/\([^)]*\)/g, '').replace(/[^a-z0-9]+/g, ' ').trim().split(/\s+/)[0] || '';
            var headNm = String(!item.fwd ? b.origin : b.destination).toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim().split(/\s+/)[0] || '';
            var dk = (item.t != null ? item.t : 'nt') + '|' + (reg || nmKey) + '|' + headNm + '|' + (item.fwd ? '1' : '0');
            if (!seenStop.has(dk)) { seenStop.set(dk, dedupDeps.length); dedupDeps.push(item); }
            else {
              var prevI = seenStop.get(dk);
              if (item.t != null && !item.approx && dedupDeps[prevI].approx) dedupDeps[prevI] = item;
            }
          });
          dedupDeps.sort(function (x, y) {
            var gx = x.t == null ? 3 : (x.arriving ? 2 : 0);
            var gy = y.t == null ? 3 : (y.arriving ? 2 : 0);
            if (gx !== gy) return gx - gy;
            if (gx === 3) return String((x.b && x.b.bus_name) || '').localeCompare(String((y.b && y.b.bus_name) || ''));
            var rx = relM(x.t), ry = relM(y.t);
            if (rx !== ry) return rx - ry;
            return String((x.b && x.b.bus_name) || '').localeCompare(String((y.b && y.b.bus_name) || ''));
          });
          var winStart = (nowM - GRACE + 1440) % 1440;
          var hdr = dedupDeps.length ? '<h3 class="timetable-title" style="margin-top:14px">' + icon('clock') + ' <span class="label-en">Departures from ' + fmtTime(winStart) + ' (' + dedupDeps.length + ')</span><span class="label-bn">' + fmtTime(winStart) + ' থেকে বাস (' + dedupDeps.length + ')</span></h3>' : '';
          return hdr + dedupDeps.map(function (n, i) {
            var isRet = !n.fwd;
            var head = isRet ? n.b.origin : n.b.destination;
            var tail = isRet ? n.b.destination : n.b.origin;
            var agoM = n.t != null ? ((nowM - (n.t % 1440) + 1440) % 1440) : null;
            var isRec = agoM != null && agoM > 0 && agoM <= GRACE;
            var rm = n.t != null ? relM(n.t) : null;
            var liveDot = (rm != null && rm >= 0 && rm <= 60) ? '<span class="bj-live-dot" aria-hidden="true"></span>' : '';
            var status = n.arriving ? '' : (isRec ? ' · <span style="color:var(--ink-dim)">' + agoM + 'm ago</span>' : (rm != null && rm >= 0 && rm <= 180 ? ' · ' + liveDot + '<b style="color:var(--amber)">' + countdownText(rm) + '</b>' : ''));
            var btStr = String(((n.b && n.b.bus_type) || '') + ' ' + ((n.b && n.b.operator) || '') + ' ' + ((n.b && n.b.bus_name) || '')).toLowerCase();
            var isGovt = btStr.indexOf('gov') > -1 || btStr.indexOf('sbstc') > -1 || btStr.indexOf('nbstc') > -1 || btStr.indexOf('wbtc') > -1 || btStr.indexOf('cstc') > -1;
            var cTag = isGovt
              ? '<span class="bj-ctag bj-ctag-govt"><span class="label-en">Govt</span><span class="label-bn">সরকারি</span></span>'
              : '<span class="bj-ctag bj-ctag-pvt"><span class="label-en">Pvt</span><span class="label-bn">বেসরকারি</span></span>';
            var retTag = isRet ? '<span class="bj-ctag bj-ctag-ret"><span class="label-en">RETURN</span><span class="label-bn">ফেরত</span></span>' : '';
            var cornerTags = retTag ? '<span class="bj-ctags">' + cTag + retTag + '</span>' : cTag;
            var tShow = n.t == null ? '<span class="label-en">Time not listed</span><span class="label-bn">সময় জানা নেই</span>' : ((n.arriving ? 'Arrives ' : '') + (n.approx ? '~' : '') + fmtTime(n.t) + (n.approx ? ' (Est.)' : ''));
            return '<div class="result-item rc bj-c ' + (isGovt ? 'bj-c-govt' : 'bj-c-pvt') + '" style="--i:' + i + '" onclick="location.hash=' + String.fromCharCode(39) + '#/bus/' + encodeURIComponent(n.b.id) + String.fromCharCode(39) + '">' +
              cornerTags +
              '<div class="ri-main"><div class="name">' + esc(n.b.bus_name) + '</div>' +
              '<div class="route">' + esc(pn(tail)) + ' <span class="rarr">→</span> ' + esc(pn(head)) + '</div>' +
              '<div class="meta"><span>' + icon('stops') + ' ' + ((n.b.stoppages || []).length || n.b.total_stoppages || 0) + ' stops</span></div></div>' +
              '<span class="time-pill">' + icon('clock') + ' ' + tShow + status + '</span></div>';
          }).join('');
        })() +
        '</div>';
      startNextBusTicker();
      if (typeof window !== 'undefined' && !window.__bjStopPoints && typeof window.bjNearStop === 'object') {
        var stopHash = location.hash;
        window.bjNearStop.loadStopPoints().then(function (pts) {
          if (pts && !window.__bjStopPoints) {
            window.__bjStopPoints = pts;
            if (location.hash === stopHash && typeof render === 'function') render();
          }
        }).catch(function () {});
      }
    };
  }

  /* ---- 8b. Compact share row + full-route map link ---- */
  var BJ_ROW_LABELS = {
    'map-btn': ['Map', 'ম্যাপ'],
    'wa-btn': ['WhatsApp', 'WhatsApp'],
    'fb-btn': ['Facebook', 'ফেসবুক'],
    'share-x-btn': ['Facebook', 'ফেসবুক'],
    'report-btn': ['Report', 'রিপোর্ট']
  };
  var FB_SVG = '<svg viewBox="0 0 24 24" style="width:14px;height:14px" fill="currentColor" aria-hidden="true"><path d="M13.5 21v-8h2.7l.4-3.1h-3.1V7.9c0-.9.25-1.5 1.55-1.5h1.65V3.6c-.3-.04-1.3-.13-2.45-.13-2.4 0-4.05 1.47-4.05 4.15v2.3H7.4V13h2.75v8h3.35z"/></svg>';
  var FIND_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.8-3.8"/></svg>';
  function compactShareRow() {
    document.querySelectorAll('.wa-row .map-btn, .wa-row .wa-btn, .wa-row .fb-btn, .wa-row .share-x-btn, .wa-row .report-btn').forEach(function (btn) {
      if (btn.classList.contains('share-x-btn') && !btn.dataset.bjFb) {
        btn.dataset.bjFb = '1';
        btn.removeAttribute('onclick');
        btn.addEventListener('click', function () {
          window.open('https://www.facebook.com/sharer/sharer.php?u=' + encodeURIComponent(location.href), '_blank', 'noopener');
        });
      }
      var lab = null;
      for (var cls in BJ_ROW_LABELS) { if (btn.classList.contains(cls)) { lab = BJ_ROW_LABELS[cls]; break; } }
      if (!lab) return;
      var spE = btn.querySelector('.label-en'), spB = btn.querySelector('.label-bn');
      if (spE && spB && (spE.textContent || '').trim() === lab[0] && (spB.textContent || '').trim() === lab[1]) { btn.style.whiteSpace = 'nowrap'; return; }
      var svg = btn.querySelector('svg');
      btn.innerHTML = (svg ? svg.outerHTML + ' ' : '') + '<span class="label-en">' + lab[0] + '</span><span class="label-bn">' + lab[1] + '</span>';
      btn.style.whiteSpace = 'nowrap';
    });
  }
  /* Curated map waypoint hubs - big/well-known places that geocode
     reliably with ", West Bengal" appended. Village names that Google
     resolves to the wrong district are deliberately absent. */
  var MAP_HUBS = {
    esplanade: 1, kolkata: 1, 'howrah station': 1, howrah: 1, santragachi: 1,
    'bbd bag': 1, sealdah: 1, babughat: 1, ultadanga: 1, 'rabindra sadan': 1,
    'science city': 1, rashbehari: 1, 'park street': 1, maidan: 1, moulali: 1,
    shyambazar: 1, 'chandni chowk': 1, 'college street': 1, kalighat: 1,
    garia: 1, gariahat: 1, 'park circus': 1, karunamoyee: 1, dakshineswar: 1,
    bally: 1, barasat: 1, basirhat: 1, habra: 1, madhyamgram: 1, dunlop: 1,
    baguiati: 1, newtown: 1, 'diamond harbour': 1, kakdwip: 1, namkhana: 1,
    canning: 1, baruipur: 1, sonarpur: 1, bagnan: 1, uluberia: 1, amta: 1,
    digha: 1, 'new digha': 1, contai: 1, egra: 1, ramnagar: 1, tamluk: 1,
    haldia: 1, mecheda: 1, kolaghat: 1, nandakumar: 1, kharagpur: 1,
    medinipur: 1, midnapur: 1, jhargram: 1, ghatal: 1, belda: 1, daspur: 1,
    'chandrakona town': 1, 'chandrakona road': 1, khirpai: 1, arambagh: 1,
    champadanga: 1, tarakeswar: 1, tarkeshwar: 1, singur: 1, durgapur: 1,
    asansol: 1, raniganj: 1, andal: 1, panagarh: 1, benachity: 1, barakar: 1,
    kulti: 1, chittaranjan: 1, burnpur: 1, budbud: 1, galsi: 1,
    shaktigarh: 1, kalna: 1, guskara: 1, katwa: 1, 'katwa station': 1,
    memari: 1, bardhaman: 1, barddhaman: 1, 'barddhaman station': 1,
    burdwan: 1, bankura: 1, sonamukhi: 1, beliatore: 1, bishnupur: 1,
    onda: 1, chhatna: 1, indpur: 1, khatra: 1, ranibandh: 1, sarenga: 1,
    taldangra: 1, simlapal: 1, barjora: 1, mejia: 1, saltora: 1,
    garhbeta: 1, goaltore: 1, kamarpukur: 1, purulia: 1, manbazar: 1,
    raghunathpur: 1, adra: 1, jhalda: 1, bolpur: 1, santiniketan: 1,
    suri: 1, sainthia: 1, rampurhat: 1, nalhati: 1, ahmadpur: 1,
    berhampore: 1, baharampur: 1, beldanga: 1, kandi: 1, jangipur: 1,
    dhulian: 1, krishnanagar: 1, ranaghat: 1, kalyani: 1, nabadwip: 1,
    santipur: 1, mayapur: 1, chakdaha: 1, siliguri: 1, malda: 1,
    raiganj: 1, balurghat: 1, 'cooch behar': 1, alipurduar: 1,
    mathabhanga: 1, falakata: 1, jalpaiguri: 1, agra: 1, prayagraj: 1,
    varanasi: 1, patna: 1, gaya: 1, dhanbad: 1, bokaro: 1, ranchi: 1,
    jamshedpur: 1, deoghar: 1, dumka: 1, balasore: 1, baleswar: 1,
    baripada: 1, cuttack: 1, bhubaneswar: 1, puri: 1
  };
  var MAP_HUB_FREQ = null;
  function mapHubFreq(name) {
    if (!MAP_HUB_FREQ) {
      MAP_HUB_FREQ = {};
      var src = (typeof FULL_BUSES !== 'undefined' && FULL_BUSES && Object.keys(FULL_BUSES).length) ? FULL_BUSES : BUSES;
      Object.keys(src).forEach(function (k) {
        var b = src[k];
        if (!b) return;
        var seen = {};
        (b.stoppages || []).forEach(function (s) {
          var n = (s && s.name) ? String(s.name).toLowerCase() : '';
          if (n && !seen[n]) { seen[n] = 1; MAP_HUB_FREQ[n] = (MAP_HUB_FREQ[n] || 0) + 1; }
        });
        [b.origin, b.destination].forEach(function (o) {
          var n = o ? String(o).toLowerCase() : '';
          if (n && !seen[n]) { seen[n] = 1; MAP_HUB_FREQ[n] = (MAP_HUB_FREQ[n] || 0) + 1; }
        });
      });
    }
    return MAP_HUB_FREQ[String(name).toLowerCase()] || 0;
  }

  function fixMapLink() {
    if (location.hash.indexOf('#/bus/') !== 0) return;
    var links = document.querySelectorAll('.wa-row a.map-btn[href*="google.com/maps/dir"]');
    if (!links.length) return;
    var id = decodeURIComponent(location.hash.split('?')[0].slice(6));
    var b = (typeof FULL_BUSES !== 'undefined' && FULL_BUSES && FULL_BUSES[id]) || BUSES[id];
    if (!b) return;
    var seq = [];
    function push(n) { if (n && seq[seq.length - 1] !== n) seq.push(n); }
    push(b.origin);
    (b.stoppages || []).forEach(function (s) { if (s && s.name) push(s.name); });
    push(b.destination);
    if (seq.length < 3) return;
    var inter = seq.slice(1, -1);
    var wp = [];
    if (inter.length <= 3) {
      wp = inter;
    } else {
      /* 2026-09-25 hub-only waypoints: evenly-spread village names
         geocode to wrong places and sent the blue line far off the bus
         route (Bardhaman-Manbazar drew a 678 km loop). Only curated
         big-town names are used now; segments without a known town
         add no waypoint, and origin+destination alone still gives a
         sane direct route. */
      var t3 = Math.floor(inter.length / 3);
      var segs = [[0, t3], [t3, t3 * 2], [t3 * 2, inter.length]];
      segs.forEach(function (sg) {
        var best = null, bf = -1;
        for (var i = sg[0]; i < sg[1]; i++) {
          var nm = inter[i];
          if (!MAP_HUBS[nm.toLowerCase()]) continue;
          if (nm === seq[0] || nm === seq[seq.length - 1]) continue;
          var f = mapHubFreq(nm);
          if (f > bf) { bf = f; best = nm; }
        }
        if (best && wp.indexOf(best) === -1) wp.push(best);
      });
    }
    var url = 'https://www.google.com/maps/dir/?api=1&origin=' +
      encodeURIComponent(seq[0] + ', West Bengal') +
      '&destination=' + encodeURIComponent(seq[seq.length - 1] + ', West Bengal') +
      (wp.length ? '&waypoints=' + wp.map(function (n2) { return encodeURIComponent(n2 + ', West Bengal'); }).join('%7C') : '') +
      '&travelmode=driving';
    links.forEach(function (a) {
      a.href = url;
      a.dataset.mapFixed = '1';
    });
  }

  /* ---- 10. Compact bus page + mini add-time box ---- */
  function compactBusPage() {
    if (location.hash.indexOf('#/bus/') !== 0) return;
    var head = document.querySelector('.bus-head');
    if (!head) return;
    head.querySelectorAll('.info-item').forEach(function (it) {
      var lbl = ((it.querySelector('.lbl') || {}).textContent || '').trim().toLowerCase();
      if (lbl === 'stops' || lbl === 'operator' || lbl === 'depot') it.remove();
    });
    var grid = head.querySelector('.info-grid');
    if (grid && !grid.querySelector('.info-item')) grid.remove();
    var rl = head.querySelector('.route-line');
    if (rl && !head.querySelector('.via-line')) {
      var id = decodeURIComponent(location.hash.split('?')[0].slice(6));
      var b = (typeof FULL_BUSES !== 'undefined' && FULL_BUSES && FULL_BUSES[id]) || BUSES[id];
      var sts = (b && b.stoppages) || [];
      var via = [];
      for (var i = 1; i < sts.length - 1 && via.length < 3; i++) {
        var nm = sts[i] && sts[i].name;
        if (nm && via.indexOf(nm) === -1) via.push(nm);
      }
      if (via.length) {
        var extra = sts.length - 2 > via.length ? ' …' : '';
        var d = document.createElement('div');
        d.className = 'via-line';
        d.innerHTML = '<span class="label-en">Via: </span><span class="label-bn">হয়ে: </span>' + escHtml(via.join(' · ')) + extra;
        rl.parentNode.insertBefore(d, rl.nextSibling);
      }
    }
    var rj = head.querySelector('.return-journey');
    var table = document.querySelector('.schedule-table');
    if (rj && table && rj.parentNode !== table.parentNode) {
      table.parentNode.insertBefore(rj, table.nextSibling);
    }
    document.querySelectorAll('.add-time-btn').forEach(function (btn) {
      if (btn.textContent.indexOf('+ Add time') === 0) {
        btn.textContent = '+';
        btn.title = 'Add time';
      }
    });
    document.querySelectorAll('.schedule-legend').forEach(function (lg) { lg.remove(); });
    document.querySelectorAll('.rail').forEach(function (el) {
      if (el.dataset.bjRail) return;
      el.dataset.bjRail = '1';
      var t = el.textContent.replace('Railway:', '').replace('~', '').replace(/ +/g, ' ').trim();
      el.innerHTML = icon('train') + ' ' + escHtml(t);
    });
    fixWeatherIcon();
    document.querySelectorAll('.community-time').forEach(function (ct) {
      if (ct.dataset.bjEdit) return;
      ct.dataset.bjEdit = '1';
      ct.title = (typeof LANG !== 'undefined' && LANG === 'bn') ? 'সম্পাদনা বা মুছুন' : 'Edit or delete this time';
      var sm = ct.querySelector('small');
      if (sm) sm.textContent = (typeof LANG !== 'undefined' && LANG === 'bn') ? '✎ আপনার সময় — ছুঁয়ে সম্পাদনা' : '✎ your time — tap to edit';
    });
    if (rj && !document.querySelector('.bj-relbuses')) {
      var rid = decodeURIComponent(location.hash.split('?')[0].slice(6));
      var rb = (typeof FULL_BUSES !== 'undefined' && FULL_BUSES && FULL_BUSES[rid]) || BUSES[rid];
      if (rb) {
        var rel = [];
        Object.values(BUSES).forEach(function (o) {
          if (o.id === rb.id || rel.length >= 4) return;
          if ((o.origin === rb.origin && o.destination === rb.destination) ||
              (o.origin === rb.destination && o.destination === rb.origin)) {
            rel.push({ o: o, t: parseTime(o.departure_time) });
          }
        });
        rel.sort(function (x, y) { return (x.t == null ? 9999 : x.t) - (y.t == null ? 9999 : y.t); });
        if (rel.length) {
          var sec = document.createElement('div');
          sec.className = 'bj-relbuses';
          sec.innerHTML = '<div class="bj-rel-title">' + icon('bus') + ' <span class="label-en">More buses on this route</span><span class="label-bn">এই রুটের আরও বাস</span></div>' +
            rel.map(function (r) {
              var tt = r.t != null ? '<b>' + fmtTime(r.t) + '</b>' : '<span class="bj-rel-notime"><span class="label-en">Time not listed</span><span class="label-bn">সময় জানা নেই</span></span>';
              return '<a class="bj-rel-item" href="#/bus/' + encodeURIComponent(r.o.id) + '">' + tt + '<span class="bj-rel-name">' + escHtml(r.o.bus_name || '') + '</span><svg viewBox="0 0 24 24" class="bj-rel-arrow" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m9 6 6 6-6 6"/></svg></a>';
            }).join('');
          rj.parentNode.insertBefore(sec, rj.nextSibling);
        }
      }
    }
  }

  var WX_ICONS = {
    thunder: '<svg viewBox="0 0 24 24" style="width:20px;height:20px;flex:0 0 auto" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M17.5 13a4.5 4.5 0 0 0-1-8.9 6 6 0 0 0-11.4 2A3.5 3.5 0 0 0 6 13h11.5z" fill="rgba(122,34,48,.15)"/><path d="m12.5 13-2.2 4h3l-2.2 4.5" stroke="#7a2230"/></svg>',
    rain: '<svg viewBox="0 0 24 24" style="width:20px;height:20px;flex:0 0 auto" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M17.5 14a4.5 4.5 0 0 0-1-8.9 6 6 0 0 0-11.4 2A3.5 3.5 0 0 0 6 14h11.5z" fill="rgba(60,90,150,.15)"/><path d="M8 17.5v2.5M12 16.5v3M16 17.5v2.5"/></svg>',
    snow: '<svg viewBox="0 0 24 24" style="width:20px;height:20px;flex:0 0 auto" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M17.5 14a4.5 4.5 0 0 0-1-8.9 6 6 0 0 0-11.4 2A3.5 3.5 0 0 0 6 14h11.5z" fill="rgba(120,140,160,.18)"/><path d="M8 17v3M12 16.5v3.5M16 17v3"/></svg>',
    cloud: '<svg viewBox="0 0 24 24" style="width:20px;height:20px;flex:0 0 auto" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M17.5 15a4.5 4.5 0 0 0-1-8.9 6 6 0 0 0-11.4 2A3.5 3.5 0 0 0 6 15h11.5z" fill="rgba(120,120,120,.15)"/></svg>',
    sun: '<svg viewBox="0 0 24 24" style="width:20px;height:20px;flex:0 0 auto" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4" fill="rgba(230,160,30,.25)"/><path d="M12 2v2.5M12 19.5V22M2 12h2.5M19.5 12H22M4.6 4.6l1.8 1.8M17.6 17.6l1.8 1.8M19.4 4.6l-1.8 1.8M6.4 17.6l-1.8 1.8"/></svg>',
    fog: '<svg viewBox="0 0 24 24" style="width:20px;height:20px;flex:0 0 auto" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M17.5 11a4.5 4.5 0 0 0-1-8.9 6 6 0 0 0-11.4 2A3.5 3.5 0 0 0 6 11h11.5z" fill="rgba(120,120,120,.12)"/><path d="M5 15h14M7 18.5h10"/></svg>'
  };
  function fixWeatherIcon() {
    var card = document.getElementById('weatherCard');
    if (!card) return;
    var val = card.querySelector('.val');
    if (!val || val.dataset.bjWx) return;
    var txt = (val.textContent || '').toLowerCase();
    var key = null;
    if (txt.indexOf('thunder') > -1) key = 'thunder';
    else if (txt.indexOf('drizzle') > -1 || txt.indexOf('rain') > -1 || txt.indexOf('shower') > -1) key = 'rain';
    else if (txt.indexOf('snow') > -1) key = 'snow';
    else if (txt.indexOf('fog') > -1 || txt.indexOf('mist') > -1) key = 'fog';
    else if (txt.indexOf('clear') > -1) key = 'sun';
    else if (txt.indexOf('cloud') > -1 || txt.indexOf('overcast') > -1) key = 'cloud';
    if (!key) return;
    val.dataset.bjWx = '1';
    val.innerHTML = WX_ICONS[key] + '<span>' + escHtml(val.textContent.trim()) + '</span>';
  }

  /* ---- 12b. Community times: add, EDIT and DELETE ---- */
  var TRASH_SVG = '<svg viewBox="0 0 24 24" style="width:15px;height:15px" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16"/><path d="M9 7V5a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2"/><path d="M6.5 7l.8 12a2 2 0 0 0 2 1.9h5.4a2 2 0 0 0 2-1.9l.8-12"/><path d="M10 11v6M14 11v6"/></svg>';
  window.bjToast = function (msg) {
    var d = document.createElement('div');
    d.textContent = msg;
    d.style.cssText = 'position:fixed;left:50%;bottom:84px;transform:translate(-50%,10px);background:#1c2333;color:#fff;padding:10px 18px;border-radius:12px;font-size:13.5px;font-weight:600;box-shadow:0 8px 22px rgba(0,0,0,.28);opacity:0;transition:opacity .25s,transform .25s;z-index:99999;max-width:88vw;text-align:center;pointer-events:none';
    document.body.appendChild(d);
    requestAnimationFrame(function () { d.style.opacity = '1'; d.style.transform = 'translate(-50%,0)'; });
    setTimeout(function () { d.style.opacity = '0'; setTimeout(function () { d.remove(); }, 350); }, 2600);
  };

  function openBjTimeBox(busId, stopIndex, direction, existing) {
    document.querySelectorAll('.bj-timebox').forEach(function (x) { x.remove(); });
    document.querySelectorAll('.stop-row.bj-editing').forEach(function (r) { r.classList.remove('bj-editing'); });
    var allRows = document.querySelectorAll('.schedule-table .stop-row');
    var anchorRow = (stopIndex >= 0 && stopIndex < allRows.length) ? allRows[stopIndex] : null;
    if (anchorRow) anchorRow.classList.add('bj-editing');

    var bb = (typeof FULL_BUSES !== 'undefined' && FULL_BUSES && FULL_BUSES[busId]) || (typeof BUSES !== 'undefined' && BUSES && BUSES[busId]) || null;
    var stopArr = (bb && (bb.stoppage_pages || bb.stoppages)) || [];
    var stopObj = stopArr[stopIndex] || null;
    var stopLabel = (stopObj && stopObj.name) || (anchorRow && anchorRow.querySelector('.stop-name') ? anchorRow.querySelector('.stop-name').textContent.trim() : '');

    var other = communityTimes()[communityTimeKey(busId, stopIndex, direction === 'up' ? 'down' : 'up')];
    var otherMer = other ? (other.indexOf('PM') > -1 ? 'PM' : 'AM') : null;
    var existingMer = existing ? (existing.indexOf('PM') > -1 ? 'PM' : 'AM') : null;
    var mer = existingMer || (otherMer === 'AM' ? 'PM' : (direction === 'down' ? 'PM' : 'AM'));

    var box = document.createElement('div');
    box.className = 'bj-timebox' + (anchorRow ? ' bj-timebox-inline' : '');
    var dirLbl = direction === 'down'
      ? (typeof LANG !== 'undefined' && LANG === 'bn' ? 'ফেরার সময়' : 'Return time')
      : (typeof LANG !== 'undefined' && LANG === 'bn' ? 'যাত্রার সময়' : 'Outbound time');
    box.innerHTML =
      '<div class="bj-tb-head"><span><b>' + escHtml(dirLbl) + '</b>' + (stopLabel ? ' · ' + escHtml(stopLabel) : '') + '</span>' +
        '<button type="button" class="bj-no" title="Close">✕</button></div>' +
      '<div class="bj-tb-row">' +
        '<input type="text" inputmode="numeric" class="bj-time-in" placeholder="5:30" maxlength="8" aria-label="time" value="' + escHtml(existing ? existing.split(' ')[0] : '') + '">' +
        '<button type="button" class="bj-mer" title="AM/PM"></button>' +
        '<input type="text" class="bj-name" placeholder="' + (typeof LANG !== 'undefined' && LANG === 'bn' ? '\u09a8\u09be\u09ae (\u0990\u099a\u09cd\u099b\u09bf\u0995)' : 'Name (optional)') + '" maxlength="30" aria-label="name">' +
        '<button type="button" class="bj-ok" title="Save">Save ✓</button>' +
        (existing ? '<button type="button" class="bj-del" title="Delete">' + TRASH_SVG + '</button>' : '') +
      '</div>' +
      '<div class="bj-tb-err" style="display:none"></div>';

    var input = box.querySelector('.bj-time-in');
    var errEl = box.querySelector('.bj-tb-err');
    var merBtn = box.querySelector('.bj-mer');
    try {
      var nmEl = box.querySelector('.bj-name');
      var savedNm = localStorage.getItem('bj-name') || '';
      if (nmEl && savedNm) nmEl.value = savedNm;
    } catch (eNm) {}

    function paint() {
      merBtn.textContent = mer;
      merBtn.className = 'bj-mer' + (mer === 'PM' ? ' pm' : '') + (otherMer && mer === otherMer ? ' warn' : '');
    }
    paint();
    merBtn.addEventListener('click', function () { mer = mer === 'AM' ? 'PM' : 'AM'; paint(); input.focus(); });

    function closeBox() {
      if (anchorRow) anchorRow.classList.remove('bj-editing');
      box.remove();
    }

    function save() {
      var raw = String(input.value || '').trim();
      var hasMer = /\b(am|pm)\b/i.test(raw);
      var is24 = /^(\d{1,2})[:.](\d{2})$/.test(raw) && Number(raw.split(/[:.]/)[0]) >= 13;
      var combined = (hasMer || is24) ? raw : (raw + ' ' + mer);
      var v = normalizeCommunityTime(combined);
      if (!v) {
        if (errEl) {
          errEl.textContent = (typeof LANG !== 'undefined' && LANG === 'bn')
            ? 'সঠিক সময় লিখুন, যেমন 5:30 বা 17:30'
            : 'Enter valid time like 5:30, 530, or 17:30';
          errEl.style.display = 'block';
        }
        input.focus();
        return;
      }
      if (errEl) errEl.style.display = 'none';
      var times = communityTimes();
      times[communityTimeKey(busId, stopIndex, direction)] = v;
      try { localStorage.setItem(COMMUNITY_TIME_KEY, JSON.stringify(times)); } catch (e) {}
      /* also send to the review queue - approved ones go live for everyone */
      try {
        var nmI = box.querySelector('.bj-name');
        var nm = nmI ? nmI.value.trim() : '';
        if (nm) { try { localStorage.setItem('bj-name', nm); } catch (e2) {} }
        var curBus = (typeof FULL_BUSES !== 'undefined' && FULL_BUSES && FULL_BUSES[busId]) || (typeof BUSES !== 'undefined' && BUSES && BUSES[busId]) || null;
        var stArr = (curBus && (curBus.stoppage_pages || curBus.stoppages)) || [];
        var stn = stArr[stopIndex] ? stArr[stopIndex].name : stopLabel;
        if (typeof sendReport === 'function') {
          sendReport({ type: 'add-time', bus: curBus ? curBus.bus_name : '', bus_id: busId,
            stop: stn || '', dir: direction, time: v, note: '',
            page: location.href, name: nm, reg: curBus ? (curBus.reg_no || '') : '',
            route: curBus ? ((curBus.origin || '') + ' \u21c4 ' + (curBus.destination || '')) : '', current: '' });
        }
      } catch (e3) { /* never block saving */ }
      var keepY = window.scrollY || window.pageYOffset || 0;
      closeBox();
      var p = render();
      Promise.resolve(p).then(function () {
        setTimeout(function () { window.scrollTo(0, keepY); }, 30);
      });
      try { bjToast((typeof LANG !== 'undefined' && LANG === 'bn') ? '\u0985\u09ac\u09a6\u09be\u09a8\u09c7\u09b0 \u099c\u09a8\u09cd\u09af \u09a7\u09a8\u09cd\u09af\u09ac\u09be\u09a6!' : 'Time saved! Thank you for contributing.'); } catch (e4) {}
    }

    box.querySelector('.bj-ok').addEventListener('click', save);
    box.querySelector('.bj-no').addEventListener('click', closeBox);
    var delBtn = box.querySelector('.bj-del');
    if (delBtn) delBtn.addEventListener('click', function () {
      var times = communityTimes();
      delete times[communityTimeKey(busId, stopIndex, direction)];
      try { localStorage.setItem(COMMUNITY_TIME_KEY, JSON.stringify(times)); } catch (e) {}
      var keepY = window.scrollY || window.pageYOffset || 0;
      closeBox();
      Promise.resolve(render()).then(function () { setTimeout(function () { window.scrollTo(0, keepY); }, 30); });
    });
    input.addEventListener('keydown', function (e) { if (e.key === 'Enter') save(); });

    if (anchorRow && anchorRow.parentNode) {
      anchorRow.parentNode.insertBefore(box, anchorRow.nextSibling);
      try { box.scrollIntoView({ behavior: 'smooth', block: 'nearest' }); } catch (eSc) {}
    } else {
      document.body.appendChild(box);
    }
    setTimeout(function () { input.focus(); input.select(); }, 60);
  }
  if (typeof addCommunityTime === 'function' && !window.__bjAddTimeV3) {
    window.__bjAddTimeV3 = true;
    addCommunityTime = function (busId, stopIndex, direction) {
      openBjTimeBox(busId, stopIndex, direction, null);
    };
  }
  if (!window.__bjTimeEditV1) {
    window.__bjTimeEditV1 = true;
    document.addEventListener('click', function (e) {
      var ct = e.target.closest ? e.target.closest('.community-time') : null;
      if (!ct || location.hash.indexOf('#/bus/') !== 0) return;
      var row = ct.closest('.stop-row');
      if (!row) return;
      var all = Array.prototype.slice.call(document.querySelectorAll('.schedule-table .stop-row'));
      var stopIndex = all.indexOf(row);
      if (stopIndex < 0) return;
      var dir = ct.closest('.time-in') ? 'down' : 'up';
      var busId = decodeURIComponent(location.hash.split('?')[0].slice(6));
      var cur = communityTimes()[communityTimeKey(busId, stopIndex, dir)] || '';
      if (!cur) return;
      openBjTimeBox(busId, stopIndex, dir, cur);
    });
  }

  /* ---- 13b. Board stand bar: name + find button, dropdown search ---- */
  var POPULAR_STANDS = ['Kolkata', 'Digha', 'Durgapur', 'Bankura', 'Burdwan', 'Siliguri', 'Purulia', 'Medinipur', 'Asansol', 'Bolpur', 'Barasat', 'Howrah'];
  function findMatches(q) {
    if (typeof window.acFind === 'function') {
      try {
        var m = window.acFind(q);
        if (m && m.length) return m;
      } catch (err) {}
    }
    var t = (q || '').toLowerCase().trim();
    if (!t) return POPULAR_STANDS;
    var pool = [];
    if (typeof DATA !== 'undefined' && DATA && DATA.sn && DATA.sn.length) pool = DATA.sn;
    else if (typeof STOPS !== 'undefined' && STOPS) pool = Object.keys(STOPS);
    else pool = POPULAR_STANDS;
    var t1 = [], t2 = [];
    for (var i = 0; i < pool.length; i++) {
      var s = String(pool[i] || '');
      var ls = s.toLowerCase();
      if (ls.indexOf(t) === 0) t1.push(s);
      else if (ls.indexOf(t) > 0) t2.push(s);
    }
    return t1.concat(t2).slice(0, 8);
  }

  document.addEventListener('input', function (e) {
    if (e.target.id !== 'lvSearchInput') return;
    var q = e.target.value;
    var dr = document.querySelector('.lv-mdrop');
    if (!dr) return;
    dr.querySelectorAll('.lv-m-item, .lv-m-head').forEach(function (x) { x.remove(); });
    var m = findMatches(q).slice(0, 7);
    if (!m.length) {
      var none = document.createElement('div');
      none.className = 'lv-m-item';
      none.style.color = 'var(--ink-dim,#777)';
      none.style.fontStyle = 'italic';
      none.textContent = typeof LANG !== 'undefined' && LANG === 'bn' ? 'কোনো স্ট্যান্ড পাওয়া যায়নি' : 'No bus stands found';
      dr.appendChild(none);
      return;
    }
    m.forEach(function (n) {
      var it = document.createElement('div');
      it.className = 'lv-m-item';
      it.textContent = n;
      dr.appendChild(it);
    });
  });
  document.addEventListener('click', function (e) {
    var btn = e.target.closest ? e.target.closest('.lv-findbtn') : null;
    if (btn) {
      var ex = document.querySelector('.lv-mdrop');
      if (ex) { ex.remove(); return; }
      var bar = btn.closest('.lv-standbar');
      if (bar) {
        var dr = document.createElement('div');
        dr.className = 'lv-mdrop';
        var popItems = POPULAR_STANDS.slice(0, 6).map(function (n) {
          return '<div class="lv-m-item">' + escHtml(n) + '</div>';
        }).join('');
        dr.innerHTML = '<div class="lv-msearch"><input id="lvSearchInput" type="text" autocomplete="off" placeholder="' +
          (typeof LANG !== 'undefined' && LANG === 'bn' ? 'বাস স্ট্যান্ড খুঁজুন…' : 'Search bus stand…') +
          '" aria-label="Search bus stand"></div>' +
          '<div class="lv-m-head" style="font-size:11px;font-weight:700;color:var(--ink-dim,#777);padding:6px 14px 2px;text-transform:uppercase;letter-spacing:.05em"><span class="label-en">Popular Bus Stands</span><span class="label-bn">জনপ্রিয় বাস স্ট্যান্ড</span></div>' +
          popItems;
        bar.appendChild(dr);
        setTimeout(function () { var ip = dr.querySelector('input'); if (ip) ip.focus(); }, 30);
      }
      return;
    }
    var it = e.target.closest ? e.target.closest('.lv-m-item') : null;
    if (it) {
      lvOrigin = it.textContent;
      var dr0 = document.querySelector('.lv-mdrop');
      if (dr0) dr0.remove();
      renderBoard();
      return;
    }
    var dr2 = document.querySelector('.lv-mdrop');
    if (dr2 && !(e.target.closest && e.target.closest('.lv-standbar'))) dr2.remove();
  });

  /* ---- 13c. More popular routes (14) ---- */
  if (typeof computePopularRoutes === 'function' && !window.__bjPopRoutesV2) {
    window.__bjPopRoutesV2 = true;
    computePopularRoutes = function () {
      if (typeof TOP_ROUTES !== 'undefined' && TOP_ROUTES && TOP_ROUTES.length) return TOP_ROUTES;
      var pair = {};
      Object.values(BUSES).forEach(function (b) {
        var o = (b.origin || '').trim(), d = (b.destination || '').trim();
        if (o && d && o !== d) {
          var key = o + '||' + d;
          pair[key] = (pair[key] || 0) + 1;
        }
      });
      return Object.entries(pair).sort(function (a, b) { return b[1] - a[1]; }).slice(0, 14)
        .map(function (e2) { var p2 = e2[0].split('||'); return { from: p2[0], to: p2[1], n: e2[1] }; });
    };
  }

  function runAll() {
    fixWording();
    removeBrowseBtn();
    /* stripDatalist() removed 2026-10-07: the function no longer exists; the
       stale call threw and aborted runAll(), so compactBusPage()/the "+ Add time"
       -> "+" transform never ran. */
    fixShowAll();
    rebuildCompactStops();
    compactShareRow();
    fixMapLink();
    compactBusPage();
    var hasToolbar = !!document.querySelector('.bj-tt-tools');
    document.querySelectorAll('.section-title').forEach(function (t) {
      var x = t.textContent || '';
      if (x.indexOf('Bus Stand Departure Times') > -1 || x.indexOf('বাস স্ট্যান্ডের ছাড়ার সময়') > -1) t.remove();
    });
    if (!hasToolbar) {
      /* keep legacy fallback harmless when already rendered cleanly */
    }
    document.querySelectorAll('.container .data-trust').forEach(function (dt) {
      var c = dt.closest('.container');
      if (c && c.lastElementChild !== dt) c.appendChild(dt);
    });
  }

  /* app.js renders async (7MB data fetch) + on every hashchange —
     observe DOM and patch after each render, debounced */
  var t = null;
  var mo = new MutationObserver(function () {
    clearTimeout(t);
    t = setTimeout(runAll, 60);
  });
  mo.observe(document.body, { childList: true, subtree: true });
  runAll();
})();
