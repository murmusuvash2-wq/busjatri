/* ============================================================
   BusJatri search overlay (2026-09-18) - loaded LAST, after ux-fixes.js
   Search v3 + Autocomplete v2.
   1. Stop searches list ALL buses serving the stop - untimed services
      render after the timed ones with a "Time not listed" pill
      (ux-fixes v2 showed only timed rows: Mallarpur said "10 buses"
      but rendered 2).
   2. Header reads "N buses - M with timings"; times already past
      today get an explicit "tomorrow" tag.
   3. Autocomplete v2: ranked prefix -> substring -> fuzzy/alias
      (placeMatches), sourced from STOPS + sn + origins/destinations,
      so typos like "mollarpur" and aliases like "kanthi" suggest
      results instead of an empty box (374 names were never suggested).
   4. canonName resolves titles through the same fuzzy tiers, so the
      page title shows "Mallarpur" even when the query was misspelled.
   Helpers below are copies of closure-local functions from ux-fixes.js.
   ============================================================ */
(function () {
  'use strict';
  if (typeof renderSearch !== 'function' || window.__bjSearchV3) return;
  window.__bjSearchV3 = true;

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

  var __BJ_CANON_SLUG_MAP = null;
  var __BJ_CANON_MAP_CNT = -1;
  var __BJ_CANON_CACHE = new Map();
  var __BJ_NORM_ALIAS_CACHE = new Map();
  function bjCanonSlugMap() {
    var busArr = (typeof DATA !== 'undefined' && DATA && Array.isArray(DATA.buses)) ? DATA.buses : null;
    var snArr = (typeof DATA !== 'undefined' && DATA && Array.isArray(DATA.sn)) ? DATA.sn : null;
    var curCnt = (busArr ? busArr.length : 0) + (snArr ? snArr.length : 0);
    if (__BJ_CANON_SLUG_MAP && __BJ_CANON_MAP_CNT === curCnt && curCnt > 0) return __BJ_CANON_SLUG_MAP;
    var m = new Map();
    if (typeof STOPS !== 'undefined' && STOPS) {
      for (var k in STOPS) {
        if (STOPS[k] && STOPS[k].name) {
          var sk = slug(STOPS[k].name);
          if (sk && !m.has(sk)) m.set(sk, STOPS[k].name);
        }
      }
    }
    var bList = busArr || Object.values(BUSES || {});
    for (var bi = 0; bi < bList.length; bi++) {
      var b = bList[bi];
      if (!b) continue;
      if (b.origin) {
        var so = slug(b.origin);
        if (so && !m.has(so)) m.set(so, b.origin);
      }
      if (b.destination) {
        var sd = slug(b.destination);
        if (sd && !m.has(sd)) m.set(sd, b.destination);
      }
    }
    if (snArr) {
      for (var si = 0; si < snArr.length; si++) {
        var nm = snArr[si];
        if (!nm) continue;
        var snk = slug(nm);
        if (snk && !m.has(snk)) m.set(snk, nm);
      }
    }
    __BJ_CANON_SLUG_MAP = m;
    __BJ_CANON_MAP_CNT = curCnt;
    __BJ_CANON_CACHE.clear();
    return m;
  }
  function canonName(q) {
    var rawKey = String(q || '');
    if (!rawKey) return '';
    if (__BJ_CANON_CACHE.has(rawKey)) return __BJ_CANON_CACHE.get(rawKey);
    var map = bjCanonSlugMap();
    if (__BJ_CANON_CACHE.has(rawKey)) return __BJ_CANON_CACHE.get(rawKey);
    var qNorm = rawKey.trim();
    if (/[\u0980-\u09ff]/.test(qNorm) && typeof bnToEnVariants === 'function') {
      var bnList = bnToEnVariants(qNorm);
      if (bnList.length) qNorm = bnList[0];
    }
    var qSlug = slug(qNorm);
    var best = (qSlug && map.get(qSlug)) || null;
    if (!best && typeof window !== 'undefined' && window.BJ_PLACE_ALIAS) {
      var alList = window.BJ_PLACE_ALIAS[qNorm.toLowerCase()];
      if (alList) {
        for (var ai = 0; ai < alList.length; ai++) {
          var hit = map.get(slug(alList[ai]));
          if (hit) { best = hit; break; }
        }
      }
    }
    if (!best && qNorm.length >= 2) {
      var t = qNorm.toLowerCase();
      var names = acNames();
      for (var i = 0; i < names.length; i++) {
        var n = names[i];
        if (n.toLowerCase().indexOf(t) === 0) {
          if (!best || n.length < best.length) best = n;
        }
      }
      if (!best && t.length >= 4) {
        var bestEd = 99;
        for (var j = 0; j < names.length; j++) {
          if (placeMatches(names[j], t)) {
            var ed = editDistMax(t, names[j].toLowerCase(), 3);
            if (!best || ed < bestEd || (ed === bestEd && names[j].length < best.length)) {
              best = names[j];
              bestEd = ed;
            }
          }
        }
      }
    }
    var out = best || qNorm || rawKey;
    if (__BJ_CANON_CACHE.size > 4000) __BJ_CANON_CACHE.clear();
    __BJ_CANON_CACHE.set(rawKey, out);
    return out;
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
  function bjStopTimeRes(b, posIdx, dir) {
    var exact = bjStopMin(b, posIdx, dir);
    if (exact != null) return { min: exact, approx: false };
    if (typeof window !== 'undefined' && typeof window.bjEstimatedStop === 'function') {
      var sts = b.stoppages || [];
      if (sts.length) {
        var est = null;
        if (posIdx === 0) est = window.bjEstimatedStop(b, 0, dir);
        else if (posIdx >= 1 && posIdx <= sts.length) est = window.bjEstimatedStop(b, posIdx - 1, dir);
        else est = (dir === 'up' ? parseTime(b.arrival_time) : null) || window.bjEstimatedStop(b, sts.length - 1, dir);
        if (est != null) return { min: est, approx: true };
      }
    }
    return { min: null, approx: false };
  }

    /* ---- 4. Autocomplete v2: fuzzy + alias aware, full name coverage ----
     ux-fixes.js autocomplete does prefix/substring only and reads just the
     STOPS dict (2,740 names; 374 real names are never suggested, and any
     typo or alias input gets an empty box). This replacement ranks:
       tier 1 - prefix matches
       tier 2 - substring matches
       tier 3 - placeMatches (compact + consonant-skeleton typo tolerance
                + alias groups), only when the query has 4+ letters
     and sources names from STOPS + DATA.sn + all origins/destinations.
     Registered after ux-fixes.js, so its dropdown wins (last write). */
  var AC_LIMIT = 8;
  var AC_NAMES = null;
  var __AC_CNT = -1;
  /* Collapse duplicate place spellings & bracket/station variants cleanly in dropdown
     while searching any variant continues to match all buses via placeMatches. */
  function placeKey(s) {
    var k = String(s).toLowerCase()
      .replace(/['’.\-]+/g, '')
      .replace(/\bbustand\b/g, 'busstand')
      .replace(/\bbus\s+stand\b/g, 'busstand')
      .replace(/\bmor\b/g, 'more')
      .replace(/\bcolleg\b/g, 'college')
      .replace(/[^a-z0-9\u0980-\u09ff]+/g, '')
      .replace(/centre|center/g, 'center')
      .replace(/bustand|busstand/g, 'busstand')
      .replace(/bazaar/g, 'bazar')
      .replace(/choukan|chaukan|choukon|chowkan/g, 'choukan')
      .replace(/chauk|chawk|chowk/g, 'chowk')
      .replace(/bhawan|bhavan|bhaban/g, 'bhawan')
      .replace(/bardh?haman|barddhaman|bardhaman|bardhman|burdwan/g, 'bardhaman')
      .replace(/midnapore|midnapur|medinipore|medinipur/g, 'medinipur')
      .replace(/krishnagar|krishnanagar/g, 'krishnanagar')
      .replace(/tarakeswar|tarkeswar|tarkeshwar|tarakeshwar/g, 'tarakeswar')
      .replace(/paarashya|parashya|paarashia|parashia|parasia/g, 'paarashya')
      .replace(/jorehira|jorhirah|jorhira/g, 'jorehira')
      .replace(/barodachoukan|baradachoukan|bordachoukan|bardachoukan/g, 'barodachoukan')
      .replace(/natunhat|nutanhat|natunhut|nutanhut/g, 'natunhat')
      .replace(/natungram|nutangram/g, 'natungram')
      .replace(/seharabazar|seherabazar/g, 'seharabazar')
      .replace(/nawabhat|nababahat/g, 'nababhat')
      .replace(/barrabazar/g, 'barabazar')
      .replace(/cossipur/g, 'cossipore')
      .replace(/bolgona|balgona|balgana/g, 'bolgona')
      .replace(/palashi|palasi/g, 'palashi')
      .replace(/paraj|paraz/g, 'paraj')
      .replace(/garhbhowanipore|garhbhowanipur/g, 'garhbhowanipur')
      .replace(/bhowanipore|bhowanipor/g, 'bhowanipore')
      .replace(/alisha|alisa/g, 'alisha')
      .replace(/sainthiya|sainthia/g, 'sainthia')
      .replace(/singhee|singee|singi/g, 'singhee')
      .replace(/siddha|sidda|sidha/g, 'siddha')
      .replace(/norja|narja/g, 'norja')
      .replace(/shantiniketan|santiniketan/g, 'shantiniketan')
      .replace(/usthi|usti/g, 'usthi')
      .replace(/pheko|feko/g, 'feko')
      .replace(/arambagh|arambag$/g, 'arambagh');
    return k;
  }
  function placeScore(n, freqMap) {
    var s = 0;
    if (n.indexOf('(') === -1 && n.indexOf('[') === -1) s += 4;
    if (n !== n.toUpperCase() && /^[A-Z]/.test(n) && !/[A-Z]{2}[a-z]/.test(n)) s += 2;
    if (!/\bbustand\b|\bcolleg\b/i.test(n) && !/CIty/.test(n)) s += 2;
    if (/center/i.test(n) && !/CIty/.test(n)) s += 1;
    if (/bardhaman|medinipur|krishnanagar|nababhat|barabazar|tarakeswar|paarashya|jorehira|natunhat|palashi|bolgona/i.test(n)) s += 2;
    if (freqMap && freqMap[n]) s += Math.min(freqMap[n], 250) * 0.02;
    return s - n.length * 0.001;
  }
  function isCleanStopName(n) {
    var t = String(n || '').trim();
    if (!t || t.length < 2) return false;
    if (/[\[\]]/.test(t)) return false;
    if (/[A-Za-z]/.test(t) && /[\u0980-\u09ff]/.test(t)) return false;
    if (/:\s*$/.test(t) || /^(p|t|jn|nr|nh|ne|sr|\d+)$/i.test(t) || /\d{6,}/.test(t)) return false;
    if (/^(contact\s*no|registration\s*no|main\s*route|bus\s*type|bus\s*agency)/i.test(t)) return false;
    if (/\b(community development block|shared jeep|rupees|covers all \w+ gates)\b/i.test(t)) return false;
    return true;
  }
  function dedupePlaces(arr, freqMap) {
    var best = {}, order = [];
    arr.forEach(function (n) {
      if (!isCleanStopName(n)) return;
      var k = placeKey(n);
      if (!k) return;
      if (!(k in best)) { best[k] = n; order.push(k); }
      else if (placeScore(n, freqMap) > placeScore(best[k], freqMap)) best[k] = n;
    });
    var stage1 = order.map(function (k) { return best[k]; });
    var phonFn = typeof window !== 'undefined' && typeof window.bjPhonNorm === 'function' ? window.bjPhonNorm : null;
    if (!phonFn) return stage1;
    var blkFn = typeof window !== 'undefined' && typeof window.bjDistinctBlocked === 'function' ? window.bjDistinctBlocked : null;
    var byPhon = {}, out = [];
    for (var i = 0; i < stage1.length; i++) {
      var nm = stage1[i];
      if (/[\(\)]/.test(nm)) { out.push(nm); continue; }
      var pk = phonFn(nm);
      if (!pk || pk.length < 5) { out.push(nm); continue; }
      var bucket = byPhon[pk];
      if (!bucket) {
        byPhon[pk] = [out.length];
        out.push(nm);
      } else {
        var merged = false;
        for (var bi = 0; bi < bucket.length; bi++) {
          var idx = bucket[bi], prev = out[idx];
          if (blkFn && blkFn(prev, nm)) continue;
          if (placeScore(nm, freqMap) > placeScore(prev, freqMap)) out[idx] = nm;
          merged = true;
          break;
        }
        if (!merged) {
          bucket.push(out.length);
          out.push(nm);
        }
      }
    }
    return out;
  }
  function editDistMax(a, b, maxD) {
    var la = a.length, lb = b.length;
    if (Math.abs(la - lb) > maxD) return 99;
    var dp = [], i, j;
    for (j = 0; j <= lb; j++) dp[j] = j;
    for (i = 1; i <= la; i++) {
      var prev = dp[0], minRow = (dp[0] = i);
      for (j = 1; j <= lb; j++) {
        var tmp = dp[j];
        var cost = a[i - 1] === b[j - 1] ? 0 : 1;
        dp[j] = Math.min(dp[j] + 1, dp[j - 1] + 1, prev + cost);
        if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) {
          dp[j] = Math.min(dp[j], dp[j - 2] + 1);
        }
        prev = tmp;
        if (dp[j] < minRow) minRow = dp[j];
      }
      if (minRow > maxD) return 99;
    }
    return dp[lb];
  }
  function acNames() {
    var busVals = Object.values(BUSES || {});
    var snArr = (typeof DATA !== 'undefined' && DATA && DATA.sn) ? DATA.sn : ((typeof SN !== 'undefined' && SN) ? SN : null);
    var hasIdxStops = busVals.length && busVals[0] && ((busVals[0].stoppages && busVals[0].stoppages.length) || (busVals[0].sx && busVals[0].sx.length)) ? 1 : 0;
    var curCnt = (snArr ? snArr.length : 0) + busVals.length * (hasIdxStops ? 2 : 1);
    if (AC_NAMES && __AC_CNT === curCnt) return AC_NAMES;
    var out = [], freqMap = Object.create(null);
    function add(n, w) {
      if (!n) return;
      var s = String(n);
      out.push(s);
      if (w) freqMap[s] = (freqMap[s] || 0) + w;
    }
    Object.values(STOPS || {}).forEach(function (s) { if (s && s.name) add(s.name, 2); });
    if (snArr) snArr.forEach(function (n) { add(n, 1); });
    busVals.forEach(function (b) {
      add(b.origin, 3);
      add(b.destination, 3);
      if (b.stoppages && b.stoppages.length) {
        for (var si = 0; si < b.stoppages.length; si++) {
          var st = b.stoppages[si];
          if (st && st.name) freqMap[st.name] = (freqMap[st.name] || 0) + 1;
        }
      } else if (b.sx && snArr) {
        for (var xi = 0; xi < b.sx.length; xi++) {
          var nm = snArr[b.sx[xi]];
          if (nm) freqMap[nm] = (freqMap[nm] || 0) + 1;
        }
      }
    });
    AC_NAMES = dedupePlaces(out, freqMap);
    __AC_CNT = curCnt;
    if (typeof window !== 'undefined') window.__bjAcNames = AC_NAMES;
    return AC_NAMES;
  }
  function acFind(q) {
    var t = (q || '').toLowerCase().trim();
    if (!t) return [];
    var hasBn = /[\u0980-\u09ff]/.test(t);
    var tComp = t.replace(/\s+/g, '');
    var bnMap = (typeof window !== 'undefined' && window.BJLang && window.BJLang.places) ||
      (typeof BN_PLACES !== 'undefined' ? BN_PLACES : {});
    var phonFn = (!hasBn && t.length >= 4 && typeof window !== 'undefined' && typeof window.bjPhonNorm === 'function')
      ? window.bjPhonNorm : null;
    var pt = phonFn ? phonFn(t) : '';
    if (pt.length < 4) pt = '';
    var blkFn = typeof window !== 'undefined' && typeof window.bjDistinctBlocked === 'function' ? window.bjDistinctBlocked : null;
    var t1 = [], t2 = [], t2p = [], t3 = [], t4 = [];
    var names = acNames();
    for (var i = 0; i < names.length; i++) {
      var n = names[i], ln = n.toLowerCase();
      if (hasBn) {
        var bLbl = String(bnMap[n] || '').toLowerCase();
        var bComp = bLbl.replace(/\s+/g, '');
        if (ln.indexOf(t) === 0 || (bLbl && (bLbl.indexOf(t) === 0 || bComp.indexOf(tComp) === 0))) t1.push(n);
        else if (ln.indexOf(t) !== -1 || (bLbl && (bLbl.indexOf(t) !== -1 || bComp.indexOf(tComp) !== -1))) t2.push(n);
        else if (tComp.length >= 2 && placeMatches(n, t)) t3.push(n);
      } else {
        var alGroup = (typeof window !== 'undefined' && window.BJ_PLACE_ALIAS && window.BJ_PLACE_ALIAS[t]) || null;
        if (ln.indexOf(t) === 0) t1.push(n);
        else if (alGroup && alGroup.indexOf(ln) !== -1) t1.push(n);
        else if (ln.indexOf(t) !== -1) t2.push(n);
        else if (pt && phonFn(n).indexOf(pt) === 0 && !(blkFn && blkFn(n, t))) t2p.push(n);
        else if (t.length >= 3 && placeMatches(n, t)) t3.push(n);
        else if (t.length >= 4 && Math.abs(ln.length - t.length) <= 2) {
          var ed = editDistMax(t, ln, t.length >= 6 ? 2 : 1);
          if (ed <= 2) t4.push({ n: n, ed: ed });
        }
      }
    }
    var rank = function (a, b) {
      var la = a.toLowerCase(), lb = b.toLowerCase();
      if (la === t && lb !== t) return -1;
      if (lb === t && la !== t) return 1;
      if (a.length !== b.length) return a.length - b.length;
      return la < lb ? -1 : (la > lb ? 1 : 0);
    };
    var res = t1.sort(rank).concat(t2.sort(rank)).concat(t2p.sort(rank));
    if (res.length < AC_LIMIT && t3.length) {
      t3.sort(function (a, b) {
        var ea = editDistMax(t, a.toLowerCase(), 3);
        var eb = editDistMax(t, b.toLowerCase(), 3);
        return ea - eb || rank(a, b);
      });
      res = res.concat(t3);
    }
    if (res.length < AC_LIMIT && t4.length) {
      t4.sort(function (a, b) { return a.ed - b.ed || a.n.length - b.n.length; });
      for (var ti = 0; ti < t4.length && res.length < AC_LIMIT; ti++) res.push(t4[ti].n);
    }
    return res.slice(0, AC_LIMIT);
  }
  window.acFind = acFind;
  function acHtml(s) {
    var A = String.fromCharCode(38);
    var M = {};
    M[A] = A + 'amp;';
    M[String.fromCharCode(60)] = A + 'lt;';
    M[String.fromCharCode(62)] = A + 'gt;';
    M['"'] = A + 'quot;';
    M["'"] = A + '#39;';
    return String(s).replace(/[&<>"']/g, function (c) { return M[c]; });
  }
  function acHide() {
    document.querySelectorAll('.ac-drop').forEach(function (d) { d.remove(); });
    if (document.body) document.body.classList.remove('has-ac-open');
  }
  window.bjAcHide = acHide;
  function acShow(input) {
    acHide();
    var m = acFind(input.value);
    if (!m.length) return;
    var field = input.closest('.search-field');
    if (!field) return;
    var d = document.createElement('div');
    d.className = 'ac-drop';
    d.innerHTML = m.map(function (n, idx) {
      return '<div class="ac-item" data-ac-idx="' + idx + '">' + acHtml(n) + '</div>';
    }).join('');
    field.appendChild(d);
    if (document.body) document.body.classList.add('has-ac-open');
  }
  function acIsInput(el) {
    return !!(el && (el.id === 'fromInput' || el.id === 'toInput' || el.id === 'stopInput'));
  }
  var acTimer = null;
  document.addEventListener('input', function (e) {
    if (!acIsInput(e.target)) return;
    if (acTimer) clearTimeout(acTimer);
    acTimer = setTimeout(function () { acShow(e.target); }, 65);
  });
  document.addEventListener('keydown', function (e) {
    if (!acIsInput(e.target)) return;
    var drop = e.target.closest('.search-field') && e.target.closest('.search-field').querySelector('.ac-drop');
    if (e.key === 'Escape' || e.key === 'Tab') { acHide(); return; }
    if (!drop) return;
    var items = drop.querySelectorAll('.ac-item');
    if (!items.length) return;
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault();
      var cur = drop.querySelector('.ac-item.on');
      var idx = cur ? Array.prototype.indexOf.call(items, cur) : -1;
      if (cur) cur.classList.remove('on');
      idx = e.key === 'ArrowDown' ? (idx + 1) % items.length : (idx <= 0 ? items.length - 1 : idx - 1);
      items[idx].classList.add('on');
      items[idx].scrollIntoView({ block: 'nearest' });
    } else if (e.key === 'Enter') {
      var act = drop.querySelector('.ac-item.on');
      if (act) {
        e.preventDefault();
        e.stopPropagation();
        e.target.value = act.textContent;
        if (typeof bjSyncClearBtns === 'function') bjSyncClearBtns();
        acHide();
      } else {
        acHide();
      }
    }
  }, true);
  /* Desktop (>=641px, absolute .ac-drop): dismiss on pointerdown so it doesn't cover Search.
     Mobile (<=640px, in-flow .ac-drop): keep until click/doSearch so buttons don't shift mid-tap. */
  document.addEventListener('pointerdown', function (e) {
    if (window.innerWidth <= 640) return;
    if (e.target && e.target.closest && (e.target.closest('.ac-drop') || acIsInput(e.target))) return;
    acHide();
  }, { capture: true, passive: true });
  document.addEventListener('click', function (e) {
    var item = e.target.closest ? e.target.closest('.ac-item') : null;
    if (item) {
      var field = item.closest('.search-field');
      var input = field && field.querySelector('input');
      if (input) {
        input.value = item.textContent;
        if (typeof bjSyncClearBtns === 'function') bjSyncClearBtns();
        acHide();
      }
      return;
    }
    if (acIsInput(e.target)) { acShow(e.target); return; }
    acHide();
  });

  renderSearch = async function (el) {
      rebuildCompactStops();
      function looksLikeTime(q) {
        q = String(q || '').trim().toLowerCase();
        return /^\d{1,2}:\d{2}\s*(am|pm)?$/.test(q) || /^\d{1,2}\s*(am|pm)$/.test(q);
      }
      function parseClock(q) {
        q = String(q || '').trim().toLowerCase().replace(/\s+/g, '');
        var m = /^(\d{1,2})(?::(\d{2}))?(am|pm)?$/.exec(q);
        if (!m) return null;
        var h = +m[1], mi = m[2] ? +m[2] : 0, ap = m[3];
        if (mi > 59) return null;
        if (ap) { if (h < 1 || h > 12) return null; h %= 12; if (ap === 'pm') h += 12; }
        else if (h > 23) return null;
        return h * 60 + mi;
      }
      window.__bjTimeQuery = null;
      var params = new URLSearchParams(location.hash.split('?')[1] || '');
      var rawFrom = (params.get('from') || '').trim();
      var rawTo = (params.get('to') || '').trim();
      var rawStop = (params.get('stop') || '').trim();
      var from = rawFrom.toLowerCase();
      var to = rawTo.toLowerCase();
      var stop = rawStop.toLowerCase();
      var opRaw = (params.get('op') || '').toLowerCase().trim();
      var opq = opRaw ? opRaw.replace(/-/g, ' ') : '';
      var fromRaw = from, toRaw = to, stopRaw = stop;
      function bjResolveNoAc(qLow) {
        if (!qLow || qLow.length < 4 || /[\u0980-\u09ff]/.test(qLow) || looksLikeTime(qLow)) return '';
        if (typeof bjFindCandidateBuses === 'function' && bjFindCandidateBuses(qLow).length) return '';
        var cands = acFind(qLow);
        for (var ci = 0; ci < cands.length; ci++) {
          var cn = cands[ci], lc = cn.toLowerCase();
          if (typeof window.bjDistinctBlocked === 'function' && window.bjDistinctBlocked(lc, qLow)) continue;
          var cleanLc = lc.replace(/\([^)]*\)/g, '').trim();
          var okPrefix = lc.indexOf(qLow) === 0 && qLow.length >= 4;
          var okTypo = qLow.length >= 5 && editDistMax(qLow, cleanLc, 1) <= 1;
          if (okPrefix || okTypo || placeMatches(cn, qLow)) {
            if (typeof bjFindCandidateBuses === 'function' && bjFindCandidateBuses(cn).length) return cn;
          }
        }
        return '';
      }
      var autoFixed = [];
      if (from && !looksLikeTime(from)) {
        var rFrom = bjResolveNoAc(from);
        if (rFrom) { autoFixed.push(rawFrom + ' → ' + rFrom); rawFrom = rFrom; from = rFrom.toLowerCase(); }
      }
      if (to && !looksLikeTime(to)) {
        var rTo = bjResolveNoAc(to);
        if (rTo) { autoFixed.push(rawTo + ' → ' + rTo); rawTo = rTo; to = rTo.toLowerCase(); }
      }
      if (stop) {
        var rStop = bjResolveNoAc(stop);
        if (rStop) { autoFixed.push(rawStop + ' → ' + rStop); rawStop = rStop; stop = rStop.toLowerCase(); }
      }
      var routeMode = !!(from && to);

      var all = (FULL_BUSES && Object.keys(FULL_BUSES).length >= Object.keys(BUSES).length) ? Object.values(FULL_BUSES) : ((typeof DATA !== 'undefined' && DATA && Array.isArray(DATA.buses)) ? DATA.buses : Object.values(BUSES));
      var rows = [];

      var STAND_ALIAS = {
        alisha: 'bardhaman', 'alisha bus stand': 'bardhaman', 'alisha stand': 'bardhaman',
        nababhat: 'bardhaman', 'nababhat bus stand': 'bardhaman',
        barddhaman: 'bardhaman', burdwan: 'bardhaman', 'burdwan alisha': 'bardhaman', alisha: 'bardhaman',
        tinkonia: 'bardhaman', 'tinkonia bus stand': 'bardhaman',
        ullash: 'bardhaman', ulla: 'bardhaman', 'bardhaman alisha': 'bardhaman',
        esplanade: 'kolkata', dharmatala: 'kolkata', babughat: 'kolkata',
        mango: 'tatanagar',
        'panskura station': 'panskura', 'panskura bus stand': 'panskura',
        'kharagpur station': 'kharagpur',
        medinipur: 'midnapore', midnapur: 'midnapore',
        tarakeswar: 'tarkeshwar', tarakeshwar: 'tarkeshwar', arambag: 'arambagh',
        banduan: 'bandwan', mougram: 'maugram', siuri: 'suri',
        'durgapur station': 'durgapur', 'durgapur city center': 'durgapur',
        'durgapur city centre': 'durgapur', prantika: 'durgapur',
        'tncbt siliguri': 'siliguri', 'siliguri tncbt': 'siliguri'
      };
      function normPlaceAlias(name) {
        var k = String(name || '');
        if (!k) return '';
        if (__BJ_NORM_ALIAS_CACHE.has(k)) return __BJ_NORM_ALIAS_CACHE.get(k);
        var raw = String(canonName(k) || '').toLowerCase().trim();
        var res = '';
        if (raw) {
          var full = raw.replace(/[^a-z0-9]+/g, ' ').trim();
          if (STAND_ALIAS[full]) res = slug(STAND_ALIAS[full]);
          else {
            var s = raw.replace(/\([^)]*\)/g, ' ')
              .replace(/\b(bus\s*stand|bus\s*terminus|terminus|stand|more|station|crossing)\b/g, ' ')
              .replace(/[^a-z0-9]+/g, ' ').trim();
            res = slug(STAND_ALIAS[s] || s);
          }
        }
        if (__BJ_NORM_ALIAS_CACHE.size > 4000) __BJ_NORM_ALIAS_CACHE.clear();
        __BJ_NORM_ALIAS_CACHE.set(k, res);
        return res;
      }
      var __BJ_REG_CACHE = new Map();
      var __BJ_KEY_CACHE = new Map();
      function normRegKey(b) {
        var bid = b && b.id;
        if (bid && __BJ_REG_CACHE.has(bid)) return __BJ_REG_CACHE.get(bid);
        var r = String((b && b.reg_no) || '');
        var res = '';
        if (r && !/[&\/]|\bor\b/i.test(r)) {
          var s = r.toUpperCase().replace(/[^A-Z0-9]/g, '').replace(/TYPE$/, '');
          if (/^\d{4}$/.test(s) || (s.length >= 6 && s.length <= 12 && /\d/.test(s))) res = s;
        }
        if (bid) __BJ_REG_CACHE.set(bid, res);
        return res;
      }
      function sameReg(a, b) {
        if (!a || !b) return true;
        if (a === b) return true;
        if (a.length === 4 && b.length > 4 && b.slice(-4) === a) return true;
        if (b.length === 4 && a.length > 4 && a.slice(-4) === b) return true;
        var ma = a.match(/^([A-Z]{2}\d{2})[A-Z]*(\d{4})$/), mb = b.match(/^([A-Z]{2}\d{2})[A-Z]*(\d{4})$/);
        if (ma && mb && ma[1] === mb[1] && ma[2] === mb[2]) return true;
        return false;
      }
      function isAcBus(b) {
        var txt = ((b && b.bus_name) || '') + ' ' + ((b && b.bus_type) || '');
        return /\bac\b|\ba\.c\./i.test(txt) && !/non[\s-]*ac/i.test(txt);
      }
      function phonToken(tok) {
        return String(tok || '').replace(/[^a-z0-9]/g, '')
          .replace(/ee/g, 'i').replace(/oo/g, 'u')
          .replace(/bh/g, 'b').replace(/chh/g, 'ch').replace(/dh/g, 'd')
          .replace(/gh/g, 'g').replace(/jh/g, 'j').replace(/kh/g, 'k')
          .replace(/ph/g, 'p').replace(/th/g, 't').replace(/sh/g, 's').replace(/w/g, 'v')
          .replace(/(.)\1+/g, '$1');
      }
      function routeBusKey(b) {
        var bid = b && b.id;
        if (bid && __BJ_KEY_CACHE.has(bid)) return __BJ_KEY_CACHE.get(bid);
        var raw = String((b && b.bus_name) || '');
        var up = raw.toUpperCase().trim();
        var s = raw.toLowerCase()
          .replace(/\([^)]*\)/g, ' ')
          .replace(/\bwb[-\s]?\d{1,2}[a-z]{0,2}[-\s]?\d{3,4}\b/gi, ' ')
          .replace(/\b(?:or|and)\b.*$/i, ' ')
          .replace(/\b(ac|non\s*ac|sleeper|seater|express|super\s*fast|travels|travel|bus|service|private|govt|gov|paribahan|coach|new|mail|special|deluxe|volvo)\b/g, ' ')
          .replace(/[^a-z0-9]+/g, ' ').trim();
        var toks = s ? s.split(/\s+/) : [];
        var tok = toks[0] || '';
        var keyOut = '';
        if (tok === 'sbstc' || tok === 'nbstc' || tok === 'wbtc' || tok === 'cstc') {
          var rc = up.match(/\b((?:AC|VS|MW|MX|DN|EB|JM|KB|KT|ST|SD|C|E|M|S|T)[-\s]?\d+[A-Z]?(?:\/\d+)?|\d+[A-Z]{0,2})\b/);
          if (rc && /\d/.test(rc[1])) {
            var code = rc[1].replace(/[^A-Z0-9]/g, '').toLowerCase();
            keyOut = tok === 'wbtc' ? ('rte:' + code) : (tok + '-' + code);
          } else {
            keyOut = tok + (isAcBus(b) ? ':ac' : '');
          }
        } else {
          var cityCode = up.match(/^(?:ROUTE\s*)?((?:AC|VS|MW|MX|DN|EB|JM|KB|KT|ST|SD|L|C|E|M|S|T)[-\s]?\d+[A-Z]?(?:\/\d+)?|\d+[A-Z]{1,2}(?:\/\d+)?)$/);
          if (cityCode) {
            keyOut = 'rte:' + cityCode[1].replace(/[^A-Z0-9]/g, '').toLowerCase();
          } else {
            var roFirst = normPlaceAlias((b && b.origin) || '').split(/\s+/)[0] || '';
            var rdFirst = normPlaceAlias((b && b.destination) || '').split(/\s+/)[0] || '';
            var clean = [];
            for (var i = 0; i < toks.length; i++) {
              var w = toks[i];
              if (/^\d{3,}$/.test(w)) continue;
              if (clean.length >= 1 && (w === 'to' || w === 'from' || (roFirst && w.indexOf(roFirst) === 0 && roFirst.length >= 4) || (rdFirst && w.indexOf(rdFirst) === 0 && rdFirst.length >= 4))) break;
              clean.push(w);
            }
            var kept = (clean.length ? clean : toks).slice(0, 2);
            var ph = kept.map(phonToken).join('');
            keyOut = ph || s || raw.toLowerCase();
          }
        }
        if (bid) __BJ_KEY_CACHE.set(bid, keyOut);
        return keyOut;
      }
      function rowScore(x) {
        var b = x.b || {};
        var id = String(b.id || '');
        var nm = String(b.bus_name || '');
        var isStub = id.indexOf('wbbustimecom') === 0 ? -50 : 0;
        var isBusClone = /\sBus$/i.test(nm) ? -25 : 0;
        var hasParenTrunc = /\([^)]*$/.test(nm) ? -15 : 0;
        return (normRegKey(b) ? 5000 : 0) + (x.fwd ? 1000 : 0) + (x.depMin != null && !x.approx ? 150 : 0) + (x.fi === 0 ? 100 : 0) + ((b.stoppages || []).length * 2) + isStub + isBusClone + hasParenTrunc;
      }
      function dedupRows(list, isRoute) {
        var out = [], byRegTimed = new Map(), byRegUntimed = new Map(), byName = new Map(), byNameTimed = new Map(), byUntimed = new Map();
        var timed = [], untimed = [];
        for (var li = 0; li < list.length; li++) {
          if (list[li].depMin != null) timed.push(list[li]);
          else untimed.push(list[li]);
        }
        function addTimedIndex(idx, reg, sk, rd, ro) {
          if (reg) {
            byRegTimed.set(reg + '|' + out[idx].depMin, idx);
            byRegTimed.set(reg + '|' + rd, idx);
          }
          if (sk && rd) {
            var ntk = sk + '|' + rd + '|' + ro;
            var ntArr = byNameTimed.get(ntk) || [];
            ntArr.push(idx);
            byNameTimed.set(ntk, ntArr);
          }
        }
        for (var ti = 0; ti < timed.length; ti++) {
          var r = timed[ti];
          var reg = normRegKey(r.b);
          var rd = normPlaceAlias((r.fwd ? r.b.destination : r.b.origin) || (isRoute ? to : ''));
          var ro = normPlaceAlias((r.fwd ? r.b.origin : r.b.destination) || '');
          var corKey = rd + '|' + ro;
          if (reg) {
            var rk = reg + '|' + r.depMin;
            if (byRegTimed.has(rk)) {
              var ri = byRegTimed.get(rk);
              if (rowScore(r) > rowScore(out[ri])) out[ri] = r;
              continue;
            }
          }
          var sk = routeBusKey(r.b);
          var nk = sk + '|' + r.depMin + '|' + corKey;
          var candIdxs = byName.get(nk) || [];
          var hitIdx = -1;
          for (var i = 0; i < candIdxs.length; i++) {
            var idx = candIdxs[i];
            if (sameReg(reg, normRegKey(out[idx].b))) { hitIdx = idx; break; }
          }
          if (hitIdx >= 0) {
            if (rowScore(r) > rowScore(out[hitIdx])) out[hitIdx] = r;
            addTimedIndex(hitIdx, normRegKey(out[hitIdx].b) || reg, sk, rd, ro);
            continue;
          }
          var newIdx = out.length;
          out.push(r);
          addTimedIndex(newIdx, reg, sk, rd, ro);
          candIdxs.push(newIdx);
          byName.set(nk, candIdxs);
        }
        for (var uj = 0; uj < untimed.length; uj++) {
          var ur = untimed[uj];
          var ureg = normRegKey(ur.b);
          var urd = normPlaceAlias((ur.fwd ? ur.b.destination : ur.b.origin) || (isRoute ? to : ''));
          var uro = normPlaceAlias((ur.fwd ? ur.b.origin : ur.b.destination) || '');
          var ucor = urd + (isRoute ? '' : '|' + uro);
          var origDep = ur.fwd ? parseTime(ur.b && ur.b.departure_time) : null;
          var clk = origDep != null ? String(origDep) : 'nt';
          if (clk === 'nt' && ureg && byRegTimed.has(ureg + '|' + urd)) continue;
          var usk = routeBusKey(ur.b);
          if (clk === 'nt' && usk && urd) {
            var ntHits = byNameTimed.get(usk + '|' + urd + '|' + uro) || [];
            var skipUntimed = false;
            for (var nti = 0; nti < ntHits.length; nti++) {
              if (sameReg(ureg, normRegKey(out[ntHits[nti]].b))) { skipUntimed = true; break; }
            }
            if (skipUntimed) continue;
          }
          if (ureg) {
            var urk = ureg + '|' + clk + '|' + ucor;
            if (byRegUntimed.has(urk)) {
              var uri = byRegUntimed.get(urk);
              if (rowScore(ur) > rowScore(out[uri])) out[uri] = ur;
              continue;
            }
          }
          var usk = routeBusKey(ur.b);
          var uk = usk + '|' + clk + '|' + (isAcBus(ur.b) ? '1' : '0') + '|' + ucor;
          var uCands = byUntimed.get(uk) || [];
          var uHit = -1;
          for (var ui = 0; ui < uCands.length; ui++) {
            var idxU = uCands[ui];
            if (sameReg(ureg, normRegKey(out[idxU].b))) { uHit = idxU; break; }
          }
          if (uHit >= 0) {
            if (rowScore(ur) > rowScore(out[uHit])) out[uHit] = ur;
            continue;
          }
          var newU = out.length;
          out.push(ur);
          if (ureg) byRegUntimed.set(ureg + '|' + clk + '|' + ucor, newU);
          uCands.push(newU);
          byUntimed.set(uk, uCands);
        }
        return out;
      }

      if (routeMode) {
        /* compact index has full stop coverage — intersect inverted candidates first */
        var cands = all;
        if (typeof bjFindCandidateBuses === 'function') {
          var fc = bjFindCandidateBuses(from);
          var tcSet = new Set(bjFindCandidateBuses(to));
          cands = fc.filter(function (b) { return tcSet.has(b); });
        }
        var rawRows = [];
        cands.forEach(function (b) {
          var fi = bjPosIn(b, from), ti = bjPosIn(b, to);
          if (fi < 0 || ti < 0 || fi === ti) return;
          var fwd = fi < ti;
          if (stop) {
            var lo = Math.min(fi, ti), hi = Math.max(fi, ti);
            var stsS = b.stoppages || [];
            var stopHit = false;
            if (lo <= 0 && hi >= 0 && placeMatches(b.origin, stop)) stopHit = true;
            if (!stopHit) {
              for (var si0 = Math.max(0, lo - 1); si0 < Math.min(stsS.length, hi); si0++) {
                if (placeMatches(stsS[si0].name, stop)) { stopHit = true; break; }
              }
            }
            if (!stopHit && lo <= stsS.length + 2 && hi >= stsS.length + 2 && placeMatches(b.destination, stop)) stopHit = true;
            if (!stopHit) return;
          }
          var depRes = bjStopTimeRes(b, fi, fwd ? 'up' : 'down');
          var stsArr = b.stoppages || [];
          var boardName = (fi >= 1 && fi <= stsArr.length && stsArr[fi - 1] && stsArr[fi - 1].name) ? stsArr[fi - 1].name : canonName(from);
          rawRows.push({ b: b, fwd: fwd, depMin: depRes.min, approx: depRes.approx, fi: fi, ti: ti, atStop: boardName });
        });
        rows = dedupRows(rawRows, true);
      } else if (stop) {
        var rawStopRows = [];
        var sCands = (typeof bjFindCandidateBuses === 'function') ? bjFindCandidateBuses(stop) : all;
        sCands.forEach(function (b) {
          var sts = b.stoppages || [];
          var mIdx = -1;
          for (var si = 0; si < sts.length; si++) {
            if (placeMatches(sts[si].name, stop)) { mIdx = si; break; }
          }
          var mS = mIdx >= 0 ? sts[mIdx] : null;
          var isO = placeMatches(b.origin, stop);
          var isD = placeMatches(b.destination, stop);
          if (!mS && !isO && !isD) return;
          var tU = mS ? bjFromStop(mS, 'up') : null;
          var uApprox = false;
          if (isO && mIdx <= 0) {
            var dO = parseTime(b.departure_time);
            if (dO != null) tU = dO;
          }
          if (tU == null && typeof window !== 'undefined' && typeof window.bjEstimatedStop === 'function' && sts.length) {
            if (mIdx >= 0) tU = window.bjEstimatedStop(b, mIdx, 'up');
            else if (isO) tU = window.bjEstimatedStop(b, 0, 'up');
            if (tU != null) uApprox = true;
          }
          var tD = mS ? bjFromStop(mS, 'down') : null;
          var dApprox = false;
          if (tD == null && mIdx >= 0 && typeof window !== 'undefined' && typeof window.bjEstimatedStop === 'function' && sts.length) {
            tD = window.bjEstimatedStop(b, mIdx, 'down');
            if (tD != null) dApprox = true;
          }
          var isTermOnly = !!(isD && !isO && tD == null && (!mS || mIdx === sts.length - 1));
          if (tU == null && isTermOnly) {
            var arrT = parseTime(b.arrival_time);
            if (arrT != null) tU = arrT;
          }
          var sLbl = (mS && mS.name) ? mS.name : canonName(stop);
          if (tU != null) rawStopRows.push({ b: b, fwd: true, depMin: tU, approx: uApprox, arriving: isTermOnly, atStop: sLbl });
          if (tD != null) rawStopRows.push({ b: b, fwd: false, depMin: tD, approx: dApprox, atStop: sLbl });
          if (tU == null && tD == null) rawStopRows.push({ b: b, fwd: true, depMin: null, approx: false, untimed: true, atStop: sLbl });
        });
        rows = dedupRows(rawStopRows, false);
        var seenStopIds = {};
        rows.forEach(function (r) { if (r.b && r.b.id) seenStopIds[r.b.id] = 1; });
        window.__bjStopCount = Object.keys(seenStopIds).length;
        window.__bjDepCount = rows.filter(function (r) { return r.depMin != null; }).length;
      } else if ((from || to) && looksLikeTime(from || to) && parseClock(from || to) != null) {
        var q = from || to;
        var target = parseClock(q);
        function bjDist(t) { var d = Math.abs(t - target) % 1440; return Math.min(d, 1440 - d); }
        rows = all.filter(function (b) { return parseTime(b.departure_time) != null && bjDist(parseTime(b.departure_time)) <= 90; })
          .map(function (b) { return { b: b, fwd: true, depMin: parseTime(b.departure_time) }; });
        rows.sort(function (x, y) { return bjDist(x.depMin) - bjDist(y.depMin); });
        rows = dedupRows(rows, false);
        window.__bjTimeQuery = q;
      } else {
        var q = from || to;
        var fromOnly = !!(from && !to);
        var matched;
        if (!q && opq) {
          matched = all.filter(function (b) {
            if (opRaw === 'volvo-ac' || opq === 'volvo ac' || opq === 'ac') {
              var bt = (b.bus_type || '').toUpperCase();
              return bt.indexOf('AC') > -1 && bt.indexOf('NON') === -1;
            }
            var hay = ((b.operator || '') + ' ' + (b.bus_name || '') + ' ' + (b.bus_type || '') + ' ' + (b.source || '') + ' ' + (b.id || '')).toLowerCase();
            return hay.indexOf(opq) > -1 || (opRaw !== opq && hay.indexOf(opRaw) > -1);
          });
        } else {
          var candSet = (q && typeof bjFindCandidateBuses === 'function') ? new Set(bjFindCandidateBuses(q)) : null;
          matched = all.filter(function (b) {
            if (candSet && candSet.has(b)) return true;
            return (b.bus_name || '').toLowerCase().includes(q) ||
                   (b.route || '').toLowerCase().includes(q);
          });
        }
        if (!matched.length && q.length >= 3) {
          var partial = q.slice(0, 5);
          matched = all.filter(function (b) {
            return (b.origin || '').toLowerCase().startsWith(partial) ||
                    (b.destination || '').toLowerCase().startsWith(partial) ||
                    (b.stoppages || []).some(function (s) { return (s.name || '').toLowerCase().startsWith(partial); });
          });
        }
        var rawSingleRows = [];
        matched.forEach(function (b) {
          if (fromOnly) {
            var pos = bjPosIn(b, q);
            var stsLen = (b.stoppages || []).length;
            if (pos === 0) {
              var dep0 = bjStopTimeRes(b, 0, 'up');
              rawSingleRows.push({ b: b, fwd: true, depMin: dep0.min, approx: dep0.approx });
              return;
            }
            if (pos > 0) {
              var td = bjStopMin(b, pos, 'down');
              var tuRes = pos <= stsLen ? bjStopTimeRes(b, pos, 'up') : { min: null, approx: false };
              var sLblF = (pos <= stsLen && b.stoppages && b.stoppages[pos - 1] && b.stoppages[pos - 1].name) ? b.stoppages[pos - 1].name : canonName(q);
              if (td != null) rawSingleRows.push({ b: b, fwd: false, depMin: td, approx: false, atStop: sLblF });
              var isEndOnly = (pos > stsLen && !placeMatches(b.origin, q) && td == null);
              if (tuRes.min != null) rawSingleRows.push({ b: b, fwd: true, depMin: tuRes.min, approx: tuRes.approx, arriving: isEndOnly, atStop: sLblF });
              else if (isEndOnly && parseTime(b.arrival_time) != null) rawSingleRows.push({ b: b, fwd: true, depMin: parseTime(b.arrival_time), approx: false, arriving: true, atStop: sLblF });
              if (td == null && tuRes.min == null && !(isEndOnly && parseTime(b.arrival_time) != null)) rawSingleRows.push({ b: b, fwd: pos <= stsLen, depMin: null, approx: false, atStop: sLblF });
              return;
            }
          }
          rawSingleRows.push({ b: b, fwd: true, depMin: parseTime(b.departure_time) });
        });
        rows = dedupRows(rawSingleRows, false);
      }

      if (opq) {
        rows = rows.filter(function (r) {
          var bb = r.b || {};
          if (opRaw === 'volvo-ac' || opq === 'volvo ac' || opq === 'ac') {
            var bt = (bb.bus_type || '').toUpperCase();
            return bt.indexOf('AC') > -1 && bt.indexOf('NON') === -1;
          }
          var hay = ((bb.operator || '') + ' ' + (bb.bus_name || '') + ' ' + (bb.bus_type || '') + ' ' + (bb.source || '') + ' ' + (bb.id || '')).toLowerCase();
          return hay.indexOf(opq) > -1 || (opRaw !== opq && hay.indexOf(opRaw) > -1);
        });
      }
      var now = minutesNow();
      var GRACE_MIN = 20;
      function minsSince(t) { return (now - (t % 1440) + 1440) % 1440; }
      function isRecentPast(t) {
        if (t == null) return false;
        var a = minsSince(t);
        return a > 0 && a <= GRACE_MIN;
      }
      function isTodayDep(t) {
        return t != null && (t >= now || isRecentPast(t));
      }
      function isFreqBus(b) {
        var nm = (b && b.bus_name) || '';
        var meta = ((b && b.bus_type) || '') + ' ' + ((b && b.operator) || '');
        var routeTxt = ((b && b.origin) || '') + ' ' + ((b && b.destination) || '') + ' ' + nm;
        if (/\b(digha|purulia|asansol|siliguri|durgapur|bankura|haldia|malda|bakkhali|gangasagar|krishnanagar|tarapith|mayapur|bolpur|suri|rampurhat|midnapore|medinipur|kharagpur|bardhaman|burdwan|jhargram|balurghat|cooch\s*behar|alipurduar|jalpaiguri|kalna|katwa|arambagh|arambag|ghatal|tamluk|contai|kanthi|berhampore|baharampur|nabadwip|ranaghat|bongaon|basirhat|taki|hasnabad|kakdwip|namkhana|canning|diamond\s*harbour|raidighi|farakka|mandarmani)\b/i.test(routeTxt)) {
          return false;
        }
        return /^(cstc\b|wbtc\s+(?:ac|c|d|e|eb|kb|kt|m|mw|mx|s|st|t|v|vs)\b|ac-|s-|e-|eb-|c-|v-|d-|m-|kb-|st-|kt-|[0-9]{1,3}[a-z]?(?:\/[0-9]+)?\b)/i.test(nm) ||
          /(city|mini\s*bus)/i.test(meta);
      }
      var rel = function (t) {
        if (t == null) return Infinity;
        var a = minsSince(t);
        if (a > 0 && a <= GRACE_MIN) return -a;
        var tm = t % 1440;
        return (tm < now ? tm + 1440 : tm) - now;
      };
      var windowStart = (now - GRACE_MIN + 1440) % 1440;
      if (!window.__bjTimeQuery) {
        rows.sort(function (x, y) {
          var tx = x.depMin != null ? (x.arriving ? 3 : (isTodayDep(x.depMin) ? 0 : 2)) : (isFreqBus(x.b) ? 1 : 4);
          var ty = y.depMin != null ? (y.arriving ? 3 : (isTodayDep(y.depMin) ? 0 : 2)) : (isFreqBus(y.b) ? 1 : 4);
          if (tx !== ty) return tx - ty;
          if (tx === 1 || tx === 4) return String((x.b && x.b.bus_name) || '').localeCompare(String((y.b && y.b.bus_name) || ''));
          var rd = rel(x.depMin) - rel(y.depMin);
          return rd !== 0 ? rd : String((x.b && x.b.bus_name) || '').localeCompare(String((y.b && y.b.bus_name) || ''));
        });
      }
      var near = rows.filter(function (r) { return r.depMin != null && !r.arriving && !isRecentPast(r.depMin) && rel(r.depMin) <= 180; });
      var nextUpRow = null;
      var todayLeftCount = 0;
      if (!routeMode && !window.__bjTimeQuery) {
        var bestRel = Infinity;
        rows.forEach(function (r) {
          if (r.depMin == null || r.arriving) return;
          if (r.depMin >= now) todayLeftCount++;
          var rv = rel(r.depMin);
          if (rv < bestRel) { bestRel = rv; nextUpRow = r; }
        });
      }

      var titleTxt = routeMode ? canonName(from) + ' → ' + canonName(to)
        : (stop ? canonName(stop) : (from ? canonName(from) : (to ? canonName(to) : (opq ? opq.toUpperCase() : ''))));
      if (titleTxt) document.title = titleTxt + ' Bus Timetable | BusJatri';
      var emptySuggest = (!routeMode && typeof window.bjBuildSuggestHtml === 'function')
        ? window.bjBuildSuggestHtml({ route: titleTxt || '', stop: stop || '' })
        : '';
      var emptyState = '<div class="empty-state">' + icon('bus') +
        '<p><span class="label-en">No buses found for that route. Try a nearby town instead.</span><span class="label-bn">কোনো বাস পাওয়া যায়নি। কাছাকাছি কোনো শহর চেষ্টা করুন।</span></p>' +
        '<div class="chip-row">' +
        ['Bankura', 'Digha', 'Kolkata', 'Durgapur'].map(function (n) {
          return '<span class="sugg-chip" onclick="quickSearch(' + String.fromCharCode(39) + n + String.fromCharCode(39) + ')">' + esc(n) + '</span>';
        }).join('') + '</div>' + emptySuggest + '</div>';
      var viaHtml = '';
      if (routeMode) {
        var viaCount = {};
        rows.forEach(function (r) {
          var fi2 = r.fi != null ? r.fi : bjPosIn(r.b, from);
          var ti2 = r.ti != null ? r.ti : bjPosIn(r.b, to);
          if (fi2 < 0 || ti2 < 0) return;
          var lo = Math.min(fi2, ti2), hi = Math.max(fi2, ti2);
          var sts2 = r.b.stoppages || [];
          for (var vi = 0; vi < sts2.length; vi++) {
            if (vi + 1 > lo && vi + 1 < hi && sts2[vi].name) {
              var vn = String(sts2[vi].name).replace(/([A-Za-z0-9])\(/g, '$1 (');
              viaCount[vn] = (viaCount[vn] || 0) + 1;
            }
          }
        });
        var viaTop = Object.keys(viaCount).sort(function (a, b) { return viaCount[b] - viaCount[a]; })
          .filter(function (n) { return slug(n) !== slug(from) && slug(n) !== slug(to) && !placeMatches(n, from) && !placeMatches(n, to); }).slice(0, 4);
        if (viaTop.length) {
          viaHtml = '<p style="text-align:center;font-size:12px;color:var(--ink-dim);margin:2px 0 0"><span class="label-en">via </span><span class="label-bn">হয়ে </span>' + esc(viaTop.join(' · ')) + '</p>';
        }
      }
      var timeHtml = window.__bjTimeQuery ? '<p style="text-align:center;font-size:12.5px;color:var(--amber-ink);font-weight:600;margin:2px 0 10px">Buses departing around ' + esc(window.__bjTimeQuery) + ' (±90 min)</p>' : '';
      window.bjOpChipClear = function () {
        var h = location.hash.split('?');
        var p = new URLSearchParams(h[1] || '');
        p.delete('op');
        location.hash = h[0] + (p.toString() ? '?' + p.toString() : '');
      };
      function rbSlug(s) { return String(s || '').toLowerCase().replace(new RegExp('[^a-z0-9]+', 'g'), '-').replace(new RegExp('^-+|-+$', 'g'), ''); }
      var redbHtml = '';
      var RB_CITY = {
        'Kolkata': ['Kolkata', 'kolkata'], 'Kolkata A.C': ['Kolkata', 'kolkata'], 'Kolkata (Esplanade)': ['Kolkata', 'kolkata'],
        'Garia': ['Kolkata', 'kolkata'], 'Garia A.C': ['Kolkata', 'kolkata'], 'Belghoria': ['Kolkata', 'kolkata'],
        'Thakurpukur': ['Kolkata', 'kolkata'], 'Baruipur': ['Kolkata', 'kolkata'], 'Baruipur A.C': ['Kolkata', 'kolkata'], 'Dumdum': ['Kolkata', 'kolkata'],
        'Digha': ['Digha', 'digha'], 'New Digha': ['Digha', 'digha'],
        'Burdwan': ['Burdwan', 'burdwan'], 'Bardhaman': ['Burdwan', 'burdwan'],
        'Kolkata (Karunamoyee)': ['Kolkata', 'kolkata'], 'Karunamoyee': ['Kolkata', 'kolkata'], 'Haldia': ['Haldia', 'haldia'], 'Haldia Township': ['Haldia', 'haldia'], 'Haldia Via-Kolkata': ['Haldia', 'haldia'],
        'Asansol': ['Asansol', 'asansol'], 'Asansol A.C.': ['Asansol', 'asansol'],
        'Durgapur': ['Durgapur', 'durgapur'], 'Durgapur (City Center)': ['Durgapur', 'durgapur'], 'Durgapur City Centre': ['Durgapur', 'durgapur'], 'Durgapur (Station)': ['Durgapur', 'durgapur'],
        'Midnapur': ['Midnapore', 'midnapore'], 'Midnapore': ['Midnapore', 'midnapore'], 'Medinipur': ['Midnapore', 'midnapore'],
        'Bankura': ['Bankura', 'bankura'], 'Purulia': ['Purulia', 'purulia'], 'Arambag': ['Arambagh', 'arambagh'],
        'Suri': ['Suri', 'suri'], 'Jhargram': ['Jhargram', 'jhargram'],
        'Barasat': ['Barasat', 'barasat'], 'Barasat A.C': ['Barasat', 'barasat'], 'Habra': ['Habra', 'habra'], 'Naihati': ['Naihati', 'naihati'],
        'Malda': ['Malda', 'malda'], 'Tatanagar': ['Jamshedpur', 'jamshedpur']
      };
      function bookChip(b, ro, rd, tmr) {
        if (!b) return '';
        var _op = String(b.operator || '').toUpperCase();
        var _bt = String(b.bus_type || '').toUpperCase();
        if (_op !== 'SBSTC' && _bt.indexOf('SBSTC') === -1 && String(b.bus_name || '').toUpperCase().indexOf('SBSTC') !== 0) return '';
        var F = RB_CITY[ro], T = RB_CITY[rd];
        if (!F || !T) return '';
        var d = new Date();
        if (tmr) d.setDate(d.getDate() + 1);
        var MN = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
        var onw = d.getDate() + '-' + MN[d.getMonth()] + '-' + d.getFullYear();
        var u = 'https://www.redbus.in/bus-tickets/' + F[1] + '-to-' + T[1] + '?fromCityName=' + encodeURIComponent(F[0]) + '&toCityName=' + encodeURIComponent(T[0]) + '&onward=' + onw + '&srcCountry=IND&destCountry=IND';
        return '<a class="rc-seat-btn" href="' + u + '" target="_blank" rel="noopener nofollow" onclick="event.stopPropagation()" title="Check seat availability on redBus">' + icon('ticket') + ' <span class="label-en">Check Seat</span><span class="label-bn">' + '\u09b8\u09bf\u099f \u09a6\u09c7\u0996\u09c1\u09a8' + '</span></a>';
      }
      var opHtml = opq ? ('<p style="text-align:center;font-size:13px;margin:4px 0 12px"><span onclick="bjOpChipClear()" ' +
        'style="display:inline-flex;align-items:center;gap:8px;background:var(--amber-soft,#f6e7c6);border:1.5px solid var(--amber,#b8791f);border-radius:999px;padding:8px 14px;font-weight:700;cursor:pointer">' +
        icon('bus') + ' ' + esc(opq.toUpperCase()) + ' <span style="font-weight:800;color:var(--ink-dim,#665)">' + String.fromCharCode(10005) + '</span></span></p>') : '';
      /* 2026-09-28: compact rows + See More (10 at a time) + origin-first
           grouping, so the content below the list stays reachable. */
      var RC_BATCH = 10;
      function bnD(n) { return String(n).replace(/[0-9]/g, function (d) { return '০১২৩৪৫৬৭৮৯'[+d]; }); }
      function isGovtRow(b) {
        var t = String((b.bus_type || '') + ' ' + (b.operator || '') + ' ' + (b.bus_name || '')).toLowerCase();
        return t.indexOf('gov') > -1 || t.indexOf('sbstc') > -1 || t.indexOf('nbstc') > -1 || t.indexOf('wbtc') > -1 || t.indexOf('cstc') > -1;
      }
      function isAcRow(b) {
        var t = String(b.bus_type || '').toUpperCase();
        return t.indexOf('AC') > -1 && t.indexOf('NON') === -1;
      }
      function cardBusName(b) {
        var bn = String(b && b.bus_name || '');
        var op = String(b && b.operator || '').trim();
        var o = String(b && b.origin || '').trim(), d = String(b && b.destination || '').trim();
        if (bn.length <= 26 || !op || !o || !d || /^(private|government|local|bus)$/i.test(op)) return bn;
        if (bn.toLowerCase().indexOf(op.toLowerCase()) !== 0) return bn;
        var escRe = function (s) { return s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); };
        var re = new RegExp('\\s+(?:' + escRe(o) + '\\s*(?:-|–|—|\\bto\\b)\\s*' + escRe(d) + '|' + escRe(d) + '\\s*(?:-|–|—|\\bto\\b)\\s*' + escRe(o) + ')(?:\\s*A\\.?C\\.?)?', 'i');
        var stripped = bn.replace(re, '').replace(/\s{2,}/g, ' ').trim();
        return (stripped.length >= op.length && stripped.length < bn.length) ? stripped : bn;
      }
      function rowCard(r, i) {
          var b = r.b;
          var agoMin = r.depMin != null ? minsSince(r.depMin) : null;
          var isRecent = agoMin != null && agoMin > 0 && agoMin <= GRACE_MIN;
          var isNear = r.depMin != null && !isRecent && rel(r.depMin) <= 180;
          var isRet = !r.fwd;
          var ro = isRet ? b.destination : b.origin;
          var rd = isRet ? b.origin : b.destination;
          var govt = isGovtRow(b);
          var cTag = govt
            ? '<span class="bj-ctag bj-ctag-govt"><span class="label-en">Govt</span><span class="label-bn">সরকারি</span></span>'
            : '<span class="bj-ctag bj-ctag-pvt"><span class="label-en">Pvt</span><span class="label-bn">বেসরকারি</span></span>';
          var retTag = isRet ? '<span class="bj-ctag bj-ctag-ret"><span class="label-en">RETURN</span><span class="label-bn">ফেরত</span></span>' : '';
          var cornerTags = retTag ? '<span class="bj-ctags">' + cTag + retTag + '</span>' : cTag;
          var stopTag = (r.atStop && r.depMin != null && (!routeMode || !rowStart(r))) ? (' <span class="bj-tstop">@ ' + esc(pn(dispName(r.atStop, b.operator))) + '</span>') : '';
          var isFreq = isFreqBus(b);
          var startHint = (!isFreq && b && b.departure_time && !placeMatches(b.origin, r.atStop || stop || '')) ? (' · <span class="label-en">Starts ' + esc(b.departure_time) + '</span><span class="label-bn">' + esc(b.departure_time) + ' শুরু</span>') : '';
          var noTimeText = isFreq ? '<span class="label-en">Frequent (~10-15m)</span><span class="label-bn">ঘন ঘন (১০-১৫ মি.)</span>' : '<span class="label-en">Time not listed</span><span class="label-bn">সময় জানা নেই</span>' + startHint;
          var arrPrefix = r.arriving ? '<span style="font-size:11px;font-weight:700;color:var(--ink-dim);margin-right:3px"><span class="label-en">Arrives</span><span class="label-bn">পৌঁছায়</span></span> ' : '';
          var tMain = r.depMin != null ? (arrPrefix + (r.approx ? '~' : '') + fmtTime(r.depMin) + (r.approx ? ' <span class="est-badge" style="font-size:11px;opacity:.85;font-weight:700">(Est.)</span>' : '')) : '';
          var liveDot = (r.depMin != null && isTodayDep(r.depMin) && rel(r.depMin) <= 60 && !r.arriving) ? '<span class="bj-live-dot" aria-hidden="true"></span>' : '';
          var tSubStatus = isRecent
            ? ' · <span style="color:var(--ink-dim);font-weight:600"><span class="label-en">' + agoMin + 'm ago</span><span class="label-bn">' + bnD(agoMin) + ' মি. আগে</span></span>'
            : ((!isTodayDep(r.depMin) && !r.arriving) ? ' · <span class="label-en">tomorrow</span><span class="label-bn">আগামীকাল</span>' : ((isNear && !r.arriving) ? ' · ' + liveDot + '<b style="color:var(--amber-ink)">' + countdownText(rel(r.depMin)) + '</b>' : ''));
          var tPill = r.depMin != null ? '<span class="time-pill">' + icon('clock') + ' ' + tMain + tSubStatus + '</span>' + stopTag : '<span class="time-pill" style="opacity:' + (isFreq ? '.85' : '.55') + ';font-weight:500">' + icon('clock') + ' ' + noTimeText + '</span>';
          var seatBtn = bookChip(b, ro, rd, r.depMin != null && !isTodayDep(r.depMin));
          return '<div class="result-item rc bj-c ' + (govt ? 'bj-c-govt' : 'bj-c-pvt') + (isNear ? ' near' : '') + '" style="--i:' + (i % RC_BATCH) + '" onclick="location.hash=' + String.fromCharCode(39) + '#/bus/' + encodeURIComponent(b.id) + String.fromCharCode(39) + '">' +
            cornerTags +
            '<div class="ri-main">' +
            '<div class="name">' + esc(cardBusName(b)) + '</div>' +
            '<div class="route">' + esc(pn(dispName(ro, b.operator))) + ' <span class="rarr">→</span> ' + esc(pn(dispName(rd, b.operator))) + '</div>' +
            '</div><div class="rc-right">' + tPill + seatBtn + '</div></div>';
      }
      function rowStart(r) {
        var fi = r.fi != null ? r.fi : bjPosIn(r.b, from);
        var stsLen = (r.b && r.b.stoppages) ? r.b.stoppages.length : 0;
        return r.fwd ? (fi === 0) : (fi >= stsLen && stsLen > 0 || (r.b && placeMatches(r.b.destination, from)));
      }
      var fromCity = routeMode ? canonName(from) : '';
      function buildCards(subset, opts) {
        var out = [];
        if (routeMode && !(opts && opts.full)) {
          var rToday = [], rUn = [], rTmr = [];
          subset.forEach(function (r) {
            if (isTodayDep(r.depMin)) rToday.push(r);
            else if (r.depMin == null) rUn.push(r);
            else rTmr.push(r);
          });
          if (rToday.length) {
            out.push('<div class="rc-glabel"><span class="label-en">Today · from ' + fmtTime(windowStart) + ' (' + rToday.length + ')</span><span class="label-bn">আজ · ' + fmtTime(windowStart) + ' থেকে (' + bnD(rToday.length) + ')</span></div>');
            rToday.forEach(function (r, i) { out.push(rowCard(r, i)); });
          }
          var freqUn = [], noTimeUn = [];
          rUn.forEach(function (r) { (isFreqBus(r.b) ? freqUn : noTimeUn).push(r); });
          if (freqUn.length) {
            out.push('<div class="rc-glabel"><span class="label-en">Frequent city services (' + freqUn.length + ')</span><span class="label-bn">নিয়মিত সিটি বাস (' + bnD(freqUn.length) + ')</span></div>');
            freqUn.forEach(function (r, i) { out.push(rowCard(r, i)); });
          }
          if (rTmr.length) {
            out.push('<div class="rc-glabel"><span class="label-en">Earlier today / Tomorrow (' + rTmr.length + ')</span><span class="label-bn">আজ আগেই ছেড়েছে / আগামীকাল (' + bnD(rTmr.length) + ')</span></div>');
            rTmr.forEach(function (r, i) { out.push(rowCard(r, i)); });
          }
          if (noTimeUn.length) {
            out.push('<div class="rc-glabel"><span class="label-en">Time not listed (' + noTimeUn.length + ')</span><span class="label-bn">সময় অজানা (' + bnD(noTimeUn.length) + ')</span></div>');
            noTimeUn.forEach(function (r, i) { out.push(rowCard(r, i)); });
          }
        } else if (opts && opts.full) {
          var sTimed = [], sFreq = [], sArr = [], sUntimed = [];
          subset.forEach(function (r) {
            if (r.depMin != null) (r.arriving ? sArr : sTimed).push(r);
            else if (isFreqBus(r.b)) sFreq.push(r);
            else sUntimed.push(r);
          });
          if (sTimed.length) {
            out.push('<div class="rc-glabel"><span class="label-en">Full Day · Morning to Night (' + sTimed.length + ')</span><span class="label-bn">সারাদিন · সকাল থেকে রাত (' + bnD(sTimed.length) + ')</span></div>');
          }
          sTimed.forEach(function (r, i) { out.push(rowCard(r, i)); });
          if (sFreq.length) {
            out.push('<div class="rc-glabel"><span class="label-en">Frequent city services (' + sFreq.length + ')</span><span class="label-bn">নিয়মিত সিটি বাস (' + bnD(sFreq.length) + ')</span></div>');
            sFreq.forEach(function (r, i) { out.push(rowCard(r, i)); });
          }
          if (sArr.length) {
            out.push('<div class="rc-glabel"><span class="label-en">Arriving / Terminating here (' + sArr.length + ')</span><span class="label-bn">এখানে এসে থামে (' + bnD(sArr.length) + ')</span></div>');
            sArr.forEach(function (r, i) { out.push(rowCard(r, i)); });
          }
          if (sUntimed.length) {
            out.push('<div class="rc-glabel"><span class="label-en">Time not listed (' + sUntimed.length + ')</span><span class="label-bn">সময় জানা নেই (' + bnD(sUntimed.length) + ')</span></div>');
            sUntimed.forEach(function (r, i) { out.push(rowCard(r, i)); });
          }
        } else {
          var sToday = [], sFreq = [], sTmr = [], sArr = [], sUntimed = [];
          subset.forEach(function (r) {
            if (r.depMin != null) {
              if (r.arriving) sArr.push(r);
              else if (isTodayDep(r.depMin)) sToday.push(r);
              else sTmr.push(r);
            } else if (isFreqBus(r.b)) sFreq.push(r);
            else sUntimed.push(r);
          });
          if (sToday.length) {
            out.push('<div class="rc-glabel"><span class="label-en">Today · from ' + fmtTime(windowStart) + ' (' + sToday.length + ')</span><span class="label-bn">আজ · ' + fmtTime(windowStart) + ' থেকে (' + bnD(sToday.length) + ')</span></div>');
            sToday.forEach(function (r, i) { out.push(rowCard(r, i)); });
          }
          if (sFreq.length) {
            out.push('<div class="rc-glabel"><span class="label-en">Frequent city services (' + sFreq.length + ')</span><span class="label-bn">নিয়মিত সিটি বাস (' + bnD(sFreq.length) + ')</span></div>');
            sFreq.forEach(function (r, i) { out.push(rowCard(r, i)); });
          }
          if (sTmr.length) {
            out.push('<div class="rc-glabel"><span class="label-en">Earlier today / Tomorrow (' + sTmr.length + ')</span><span class="label-bn">আজ আগেই ছেড়েছে / আগামীকাল (' + bnD(sTmr.length) + ')</span></div>');
            sTmr.forEach(function (r, i) { out.push(rowCard(r, i)); });
          }
          if (sArr.length) {
            out.push('<div class="rc-glabel"><span class="label-en">Arriving / Terminating here (' + sArr.length + ')</span><span class="label-bn">এখানে এসে থামে (' + bnD(sArr.length) + ')</span></div>');
            sArr.forEach(function (r, i) { out.push(rowCard(r, i)); });
          }
          if (sUntimed.length) {
            out.push('<div class="rc-glabel"><span class="label-en">Time not listed (' + sUntimed.length + ')</span><span class="label-bn">সময় জানা নেই (' + bnD(sUntimed.length) + ')</span></div>');
            sUntimed.forEach(function (r, i) { out.push(rowCard(r, i)); });
          }
        }
        return out;
      }
      var cards = buildCards(rows);
      var shownCount = Math.min(cards.length, RC_BATCH);
      var listHtml = cards.slice(0, shownCount).join('');
      window.bjSeeMore = function () {
        var w = document.getElementById('bj-see-more-wrap');
        if (!w || !window.__bjCards) return;
        w.insertAdjacentHTML('beforebegin', window.__bjCards.slice(window.__bjShown, window.__bjShown + RC_BATCH).join(''));
        window.__bjShown += RC_BATCH;
        var left = window.__bjCards.length - window.__bjShown;
        if (left <= 0) { w.parentNode.removeChild(w); return; }
        var btn = document.getElementById('bj-see-more');
        if (btn) btn.innerHTML = '<span class="label-en">See 10 more · ' + left + ' left</span><span class="label-bn">আরও ১০টি · ' + bnD(left) + ' বাকি</span>';
        if (window.__BJ_SEARCH_CACHE && location.hash.indexOf('#/search') === 0 && el) {
          window.__BJ_SEARCH_CACHE[location.hash] = el.innerHTML;
        }
      };
      if (cards.length > shownCount) {
        window.__bjCards = cards;
        window.__bjShown = shownCount;
        listHtml += '<div id="bj-see-more-wrap" style="text-align:center;margin:4px 0 12px"><button class="see-more-btn" id="bj-see-more" onclick="bjSeeMore()"><span class="label-en">See 10 more · ' + (cards.length - shownCount) + ' left</span><span class="label-bn">আরও ১০টি · ' + bnD(cards.length - shownCount) + ' বাকি</span></button></div>';
      }
      /* Optional compact filter bar (hidden by default; opened via Filter button) */
      var filterHtml = '', filterBtn = '';
      if (rows.length >= 3) {
        var hasG = rows.some(function (r) { return isGovtRow(r.b); });
        var hasA = rows.some(function (r) { return isAcRow(r.b); });
        var hasM = rows.some(function (r) { return r.depMin != null && r.depMin < 720; });
        var hasE = rows.some(function (r) { return r.depMin != null && r.depMin >= 720; });
        var hasTdy = rows.some(function (r) { return !r.arriving && isTodayDep(r.depMin); });
        var hasPast = rows.some(function (r) { return !r.arriving && r.depMin != null && !isTodayDep(r.depMin); });
        var hasDirect = routeMode && rows.some(function (r) { return rowStart(r); });
        var hasPass = routeMode && rows.some(function (r) { return !rowStart(r); });
        var fOpts = [['all', 'All (' + rows.length + ')', 'সব (' + bnD(rows.length) + ')']];
        if (hasTdy && hasPast) fOpts.push(['full', 'Full day (AM–PM)', 'সারাদিন (সকাল–রাত)']);
        if (hasDirect && hasPass) fOpts.push(['direct', 'Direct start', 'এখান থেকে ছাড়ে']);
        if (hasTdy && hasPast) fOpts.push(['today', 'Today only', 'শুধু আজ']);
        if (hasG) fOpts.push(['govt', 'Govt', 'সরকারি']);
        if (hasA) fOpts.push(['ac', 'AC', 'এসি']);
        if (hasM && hasE) { fOpts.push(['morn', 'Morning', 'সকাল']); fOpts.push(['eve', 'Evening', 'বিকাল / রাত']); }
        if (fOpts.length > 1) {
          filterBtn = '<button type="button" class="bj-rev-btn" id="bjFilterBtn" onclick="bjToggleFilters()" title="Filter results"><svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M4 6h16M7 12h10M10 18h4"/></svg> <span class="label-en">Filter</span><span class="label-bn">ফিল্টার</span></button>';
          filterHtml = '<div id="bjFilterBar" class="bj-filter-bar bj-search-filters">' + fOpts.map(function (fo, idx) {
            return '<button type="button" class="bj-fchip' + (idx === 0 ? ' on' : '') + '" data-f="' + fo[0] + '" onclick="bjSearchFilter(\'' + fo[0] + '\', this)"><span class="label-en">' + fo[1] + '</span><span class="label-bn">' + fo[2] + '</span></button>';
          }).join('') + '</div>';
        }
      }
      window.bjToggleFilters = function () {
        var bar = document.getElementById('bjFilterBar');
        var btn = document.getElementById('bjFilterBtn');
        if (!bar) return;
        var open = bar.classList.toggle('open');
        if (btn) btn.setAttribute('aria-expanded', open ? 'true' : 'false');
      };
      window.bjSearchFilter = function (mode, btn) {
        var bar = btn && btn.closest && btn.closest('.bj-search-filters');
        if (bar) bar.querySelectorAll('.bj-fchip').forEach(function (x) { x.classList.remove('on'); });
        if (btn) btn.classList.add('on');
        var fbtn = document.getElementById('bjFilterBtn');
        if (fbtn) fbtn.classList.toggle('active', mode !== 'all');
        var sub = rows.filter(function (r) {
          if (mode === 'today') return !r.arriving && isTodayDep(r.depMin);
          if (mode === 'notime') return r.depMin == null;
          if (mode === 'direct') return rowStart(r);
          if (mode === 'govt') return isGovtRow(r.b);
          if (mode === 'ac') return isAcRow(r.b);
          if (mode === 'morn') return r.depMin != null && r.depMin < 720;
          if (mode === 'eve') return r.depMin != null && r.depMin >= 720;
          return true;
        });
        if (mode === 'full') {
          sub = sub.slice().sort(function (x, y) {
            var sx = x.depMin != null ? (x.arriving ? 3 : 0) : (isFreqBus(x.b) ? 1 : 2);
            var sy = y.depMin != null ? (y.arriving ? 3 : 0) : (isFreqBus(y.b) ? 1 : 2);
            if (sx !== sy) return sx - sy;
            if (x.depMin != null && y.depMin != null && x.depMin !== y.depMin) return x.depMin - y.depMin;
            return String((x.b && x.b.bus_name) || '').localeCompare(String((y.b && y.b.bus_name) || ''));
          });
        }
        var fCards = buildCards(sub, { full: mode === 'full' });
        var fShown = Math.min(fCards.length, RC_BATCH);
        window.__bjCards = fCards;
        window.__bjShown = fShown;
        var wrap = document.getElementById('bj-search-list');
        if (!wrap) return;
        var outHtml = fCards.slice(0, fShown).join('');
        if (fCards.length > fShown) {
          outHtml += '<div id="bj-see-more-wrap" style="text-align:center;margin:4px 0 12px"><button class="see-more-btn" id="bj-see-more" onclick="bjSeeMore()"><span class="label-en">See 10 more · ' + (fCards.length - fShown) + ' left</span><span class="label-bn">আরও ১০টি · ' + bnD(fCards.length - fShown) + ' বাকি</span></button></div>';
        }
        wrap.innerHTML = outHtml || '<p style="text-align:center;color:var(--ink-dim);padding:18px 0;font-size:13px"><span class="label-en">No buses match this filter.</span><span class="label-bn">এই ফিল্টারে কোনো বাস পাওয়া যায়নি।</span></p>';
      };
      window.bjSearchReverse = function () {
        var p = new URLSearchParams(location.hash.split('?')[1] || '');
        var f0 = p.get('from') || '', t0 = p.get('to') || '';
        if (!f0 || !t0) return;
        p.set('from', t0); p.set('to', f0);
        location.hash = '#/search?' + p.toString();
      };
      window.bjToggleModBox = function () {
        var box = document.getElementById('bjModBox');
        if (!box) return;
        var open = box.classList.toggle('open');
        if (open) {
          if (typeof bjSyncClearBtns === 'function') bjSyncClearBtns();
          var fi = document.getElementById('fromInput');
          if (fi) fi.focus();
        }
      };
      var revRouteBtn = routeMode ? '<button type="button" class="bj-rev-btn" onclick="bjSearchReverse()" title="Reverse direction"><svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M7 16V4m0 0L3 8m4-4 4 4M17 8v12m0 0 4-4m-4 4-4-4"/></svg> <span class="label-en">Reverse</span><span class="label-bn">উল্টো রুট</span></button>' : '';
      var editBtn = '<button type="button" class="bj-rev-btn" onclick="bjToggleModBox()" title="Modify search"><svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2.2"><circle cx="10.5" cy="10.5" r="6.5"/><path d="m20 20-4.3-4.3"/></svg> <span class="label-en">Edit</span><span class="label-bn">বদলান</span></button>';
      var modBoxHtml = '<div id="bjModBox" class="bj-mod-box">' +
        '<form class="search-box bj-mod-card" onsubmit="event.preventDefault();doSearch()" novalidate>' +
        '<div class="search-row">' +
        '<div class="search-field"><label><span class="label-en">From</span><span class="label-bn">কোথা থেকে</span></label><div class="input-wrap"><input id="fromInput" type="search" enterkeyhint="search" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" value="' + esc(rawFrom) + '" placeholder="e.g. Bankura"><button type="button" class="field-clear" onclick="if(window.bjClearField)bjClearField(\'fromInput\')" aria-label="Clear From">✕</button></div></div>' +
        '<button type="button" class="swap-btn" onclick="if(window.swapFromTo)swapFromTo()" title="Swap" aria-label="Swap"><svg class="icon" viewBox="0 0 24 24"><path d="M7 16V4m0 0L3 8m4-4 4 4M17 8v12m0 0 4-4m-4 4-4-4"/></svg></button>' +
        '<div class="search-field"><label><span class="label-en">To</span><span class="label-bn">কোথায়</span></label><div class="input-wrap"><input id="toInput" type="search" enterkeyhint="search" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" value="' + esc(rawTo) + '" placeholder="e.g. Digha"><button type="button" class="field-clear" onclick="if(window.bjClearField)bjClearField(\'toInput\')" aria-label="Clear To">✕</button></div></div>' +
        '<div class="search-field"><label><span class="label-en">Stoppage</span><span class="label-bn">স্টপেজ</span></label><div class="input-wrap"><input id="stopInput" type="search" enterkeyhint="search" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" value="' + esc(rawStop) + '" placeholder="optional"><button type="button" class="field-clear" onclick="if(window.bjClearField)bjClearField(\'stopInput\')" aria-label="Clear Stoppage">✕</button></div></div>' +
        '</div>' +
        '<div class="search-actions"><button type="submit" class="search-btn">' + icon('search') + '<span class="bj-btn-lbl"> <span class="label-en">Search buses</span><span class="label-bn">খুঁজুন</span></span><span class="bj-btn-busy"><span class="label-en">Searching…</span><span class="label-bn">খোঁজা হচ্ছে…</span></span></button></div>' +
        '</form></div>';
      var autoNoteHtml = autoFixed.length ? '<p style="text-align:center;font-size:12px;color:var(--ink-dim);margin:2px 0 8px"><span class="label-en">Showing results for </span><span class="label-bn">দেখানো হচ্ছে: </span><strong>' + esc(autoFixed.join(' · ')) + '</strong></p>' : '';
      el.innerHTML =
        '<div class="container" style="padding-top:18px;padding-bottom:40px">' +
        '<div class="bj-search-top"><div class="back-btn" style="margin-bottom:0" onclick="location.hash=' + String.fromCharCode(39) + '#/' + String.fromCharCode(39) + '">' + icon('chevronLeft') + ' <span class="label-en">Back</span><span class="label-bn">পিছনে</span></div><div class="bj-top-actions">' + filterBtn + editBtn + revRouteBtn + '</div></div>' +
        modBoxHtml +
        '<h2 class="page-title" style="text-align:center;margin:10px 0 2px">' + esc(titleTxt) + ' <span style="color:var(--ink-dim);font-family:var(--font-mono);font-size:1rem">(' + rows.length + ')</span></h2>' +
        autoNoteHtml +
        viaHtml + timeHtml + opHtml + redbHtml + filterHtml +
        (stop && !from && !to && window.__bjStopCount ? '<p style="text-align:center;font-size:12px;color:var(--ink-dim);margin:2px 0 0">' + window.__bjStopCount + ' <span class="label-en">buses · </span><span class="label-bn">বাস · </span>' + window.__bjDepCount + ' <span class="label-en">with timings</span><span class="label-bn">সময় সহ</span></p>' : '') +
        (stop && !from && !to && window.__bjStopCount ? '<p style="text-align:center;font-size:11px;color:var(--ink-dim);margin:2px 0 8px"><span class="label-en">starting from ' + fmtTime(windowStart) + ' (includes 20m recent) · earlier buses below</span><span class="label-bn">' + fmtTime(windowStart) + ' থেকে শুরু (২০ মি. আগের সহ) · সকালের বাস নিচে</span></p>' : '') +
        (!routeMode && !window.__bjTimeQuery && nextUpRow ? '<p class="near-label">' + icon('clock') + ' <span class="label-en">Next: <strong>' + fmtTime(nextUpRow.depMin) + '</strong>' + (isRecentPast(nextUpRow.depMin) ? ' (' + minsSince(nextUpRow.depMin) + 'm ago)' : (!isTodayDep(nextUpRow.depMin) ? ' tomorrow' : ' · in ' + countdownText(rel(nextUpRow.depMin)))) + ' · ' + esc(nextUpRow.b.bus_name) + (todayLeftCount > 0 ? ' · ' + todayLeftCount + ' left today' : '') + '</span><span class="label-bn">পরবর্তী: <strong>' + fmtTime(nextUpRow.depMin) + '</strong>' + (isRecentPast(nextUpRow.depMin) ? ' (' + bnD(minsSince(nextUpRow.depMin)) + ' মি. আগে)' : (!isTodayDep(nextUpRow.depMin) ? ' আগামীকাল' : ' · ' + countdownText(rel(nextUpRow.depMin)) + ' পরে')) + ' · ' + esc(nextUpRow.b.bus_name) + (todayLeftCount > 0 ? ' · আজ আরও ' + bnD(todayLeftCount) + 'টি' : '') + '</span></p>' : (near.length ? '<p class="near-label">' + icon('clock') + ' <span class="label-en">' + near.length + ' buses around current time</span><span class="label-bn">' + near.length + ' বাস বর্তমান সময়ের কাছাকাছি</span></p>' : '')) +
        '<div id="bj-search-list">' + (cards.length ? listHtml : ('<div id="bjNearFallback"></div>' + emptyState)) + '</div>' +
        '<p style="text-align:center;font-size:11px;color:var(--ink-dim);margin:18px 0 0;border-top:1px solid var(--line,rgba(33,28,22,.13));padding-top:10px"><span class="label-en">Data last refreshed: </span><span class="label-bn">শেষ হালনাগাদ: </span><strong>' + esc((DATA.meta || {}).last_updated || '—') + '</strong> · <span class="label-en">Schedules may change. Verify with the operator before travel.</span><span class="label-bn">সময়সূচি বদলাতে পারে। যাত্রার আগে যাচাই করে নিন।</span></p>' +
        '</div>';
      if (!cards.length && !opq && !window.__bjTimeQuery && window.bjNearStop && typeof window.bjNearStop.resolveEmpty === 'function') {
        window.bjNearStop.resolveEmpty(el, { from: rawFrom, to: rawTo, stop: rawStop });
      }
    };
})();
