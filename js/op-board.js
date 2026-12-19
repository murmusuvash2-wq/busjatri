/* BusJatri operator & service pages: instant on-page search, time/date filters + depot departure board.
   Page config and bus data are injected inline by scripts/gen_operator_pages.py
   (window.bjOpCfg / window.bjOpData).
   Honest wording: daily schedule data, not live GPS tracking. */
(function () {
  'use strict';
  var Q = String.fromCharCode(39);

  function esc(s) {
    return String(s == null ? '' : s)
      .split('&').join('&amp;')
      .split('<').join('&lt;')
      .split('>').join('&gt;')
      .split('"').join('&quot;');
  }

  function parseTime(s) {
    s = String(s || '').trim().toLowerCase();
    if (!s) return null;
    var ap = '';
    if (s.length > 2) {
      var l2 = s.slice(-2);
      if (l2 === 'am' || l2 === 'pm') { ap = l2; s = s.slice(0, -2).trim(); }
    }
    var parts = s.split(':');
    if (parts.length !== 2) return null;
    var h = parseInt(parts[0], 10);
    var mi = parseInt(parts[1], 10);
    if (isNaN(h) || isNaN(mi) || mi > 59 || mi < 0) return null;
    if (ap) {
      if (h < 1 || h > 12) return null;
      h %= 12;
      if (ap === 'pm') h += 12;
    } else if (h > 23) return null;
    return h * 60 + mi;
  }

  function minutesNow() { var d = new Date(); return d.getHours() * 60 + d.getMinutes(); }

  function fmtTime(t) {
    var h = Math.floor(t / 60) % 24, m = t % 60, ap = h >= 12 ? 'PM' : 'AM';
    h = h % 12 || 12;
    return h + ':' + String(m).padStart(2, '0') + ' ' + ap;
  }

  function slug(s) {
    return String(s || '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
  }

  var cfg = window.bjOpCfg || {};
  var RAW = window.bjOpData || [];
  var PLACES = Array.isArray(cfg.places) ? cfg.places : null;
  function tokStr(s) {
    return String(s || '').toLowerCase().split(/[^a-z0-9\u0980-\u09ff]+/).filter(Boolean);
  }
  var OP_DATA = RAW.map(function (r) {
    var orig = PLACES && typeof r[2] === 'number' ? (PLACES[r[2]] || '') : (r[2] || '');
    var dest = PLACES && typeof r[3] === 'number' ? (PLACES[r[3]] || '') : (r[3] || '');
    var stops = Array.isArray(r[5])
      ? r[5].map(function (idx) { return PLACES && typeof idx === 'number' ? (PLACES[idx] || '') : String(idx || ''); }).filter(Boolean)
      : [];
    var oLow = orig.toLowerCase(), dLow = dest.toLowerCase();
    return {
      id: r[0] || '',
      nm: r[1] || '',
      o: orig,
      d: dest,
      dep: r[4] || '',
      tm: parseTime(r[4]),
      st: stops,
      hasPage: r[6] === 1,
      oL: oLow,
      dL: dLow,
      oT: tokStr(oLow),
      dT: tokStr(dLow),
      ux: null,
      dx: null,
      sT: stops.map(function (x) { return { l: x.toLowerCase(), t: tokStr(x) }; })
    };
  });

  function stopTimeAt(b, pos, isRev) {
    if (pos < 0) return isRev ? null : b.tm;
    if (pos === 0) return isRev ? (b.dx && b.dx[0] ? b.dx[0] : null) : b.tm;
    var si = pos - 1;
    if (b.st && si < b.st.length) {
      var arr = isRev ? b.dx : b.ux;
      if (arr && arr[si]) return arr[si];
      if (!isRev && pos === b.st.length + 1) return null;
      return isRev ? null : b.tm;
    }
    if (!isRev && b.ux && b.ux.length) return b.ux[b.ux.length - 1] || null;
    if (isRev && b.dx && b.dx.length) return b.dx[b.dx.length - 1] || null;
    return null;
  }

  var STOPS = window.bjStops || null;
  var BJ_LANG = window.BJLang || null;
  var STKEYS = STOPS ? Object.keys(STOPS).sort(function (a, b) { return b.length - a.length; }) : [];
  var RSTOPS = {};
  function addRevStop(en, bn) {
    var bk = String(bn || '').trim().toLowerCase();
    var ek = String(en || '').trim().toLowerCase();
    if (!bk || !ek) return;
    if (!RSTOPS[bk]) RSTOPS[bk] = [];
    if (RSTOPS[bk].indexOf(ek) === -1) RSTOPS[bk].push(ek);
    var bkNoSp = bk.replace(/\s+/g, '');
    if (bkNoSp && bkNoSp !== bk) {
      if (!RSTOPS[bkNoSp]) RSTOPS[bkNoSp] = [];
      if (RSTOPS[bkNoSp].indexOf(ek) === -1) RSTOPS[bkNoSp].push(ek);
    }
  }
  if (STOPS) {
    for (var sk in STOPS) {
      if (Object.prototype.hasOwnProperty.call(STOPS, sk)) addRevStop(sk, STOPS[sk]);
    }
  }
  if (BJ_LANG && BJ_LANG.places) {
    for (var pk in BJ_LANG.places) {
      if (Object.prototype.hasOwnProperty.call(BJ_LANG.places, pk)) addRevStop(pk, BJ_LANG.places[pk]);
    }
  }

  var ALIASES = {
    burdwan: ['bardhaman', 'barddhaman', 'nawabhat', 'alisha'],
    bardhaman: ['burdwan', 'barddhaman'],
    barddhaman: ['burdwan', 'bardhaman'],
    midnapore: ['medinipur', 'midnapur'],
    medinipur: ['midnapore', 'midnapur'],
    midnapur: ['midnapore', 'medinipur'],
    berhampore: ['baharampur'],
    baharampur: ['berhampore'],
    kolkata: ['esplanade', 'babughat', 'karunamoyee', 'dumdum', 'garia', 'santragachi', 'howrah', 'barasat'],
    esplanade: ['kolkata', 'dharmatala'],
    contai: ['kanthi'],
    kanthi: ['contai'],
    arambag: ['arambagh'],
    arambagh: ['arambag'],
    tarakeswar: ['tarkeshwar'],
    tarkeshwar: ['tarakeswar'],
    krishnagar: ['krishnanagar'],
    krishnanagar: ['krishnagar'],
    bolpur: ['santiniketan'],
    santiniketan: ['bolpur']
  };

  function expandQuery(q) {
    q = String(q || '').trim().toLowerCase();
    if (!q) return [];
    var seeds = [q];
    var rev = RSTOPS[q] || RSTOPS[q.replace(/\s+/g, '')];
    if (rev && rev.length) seeds = rev.slice();
    else if (/[\u0980-\u09ff]/.test(q)) {
      var qc = q.replace(/\s+/g, '');
      if (qc.length >= 2) {
        Object.keys(RSTOPS).forEach(function (bk) {
          if (bk.indexOf(qc) === 0 || (qc.length >= 3 && bk.indexOf(qc) > -1)) {
            RSTOPS[bk].forEach(function (en) { if (seeds.indexOf(en) === -1) seeds.push(en); });
          }
        });
      }
    }
    var out = seeds.slice();
    seeds.forEach(function (s) {
      if (ALIASES[s]) {
        ALIASES[s].forEach(function (a) { if (out.indexOf(a) === -1) out.push(a); });
      }
    });
    return out;
  }

  function wordMatchFast(low, vt, qt) {
    if (!vt.length || !qt.length) return false;
    if (qt.length === 1) {
      var w = qt[0];
      for (var j = 0; j < vt.length; j++) {
        if (vt[j] === w) return true;
        if (w.length >= 4 && vt[j].indexOf(w) === 0) {
          var rem = vt[j].slice(w.length);
          if (/^(more|stand|busstand|bazar|bazaar|bypass|station|stn|bridge|gate|town|crossing|depot|terminal)$/.test(rem)) return true;
        }
      }
      return false;
    }
    for (var i = 0; i <= vt.length - qt.length; i++) {
      var ok = true;
      for (var k = 0; k < qt.length; k++) { if (vt[i + k] !== qt[k]) { ok = false; break; } }
      if (ok) return true;
    }
    return false;
  }

  function prepTerms(terms) {
    return terms.map(function (t) { return { raw: t, tok: tokStr(t) }; }).filter(function (x) { return x.tok.length; });
  }

  function matchFieldFast(low, vt, pTerms) {
    for (var i = 0; i < pTerms.length; i++) {
      if (low === pTerms[i].raw || wordMatchFast(low, vt, pTerms[i].tok)) return true;
    }
    return false;
  }

  function posInOp(b, pTerms) {
    if (!pTerms.length) return -1;
    if (matchFieldFast(b.oL, b.oT, pTerms)) return 0;
    var sT = b.sT;
    for (var i = 0; i < sT.length; i++) {
      if (matchFieldFast(sT[i].l, sT[i].t, pTerms)) return i + 1;
    }
    if (matchFieldFast(b.dL, b.dT, pTerms)) return sT.length + 2;
    return -1;
  }

  function bnName(s) {
    var r = String(s == null ? '' : s);
    if (!document.body.classList.contains('lang-bn')) return r;
    if (STOPS) {
      for (var si = 0; si < STKEYS.length; si++) {
        if (r.indexOf(STKEYS[si]) > -1) r = r.split(STKEYS[si]).join(STOPS[STKEYS[si]]);
      }
    }
    return BJ_LANG ? BJ_LANG.translate(r) : r;
  }

  function bjTodayStr() {
    function p(n) { return (n < 10 ? '0' : '') + n; }
    var d = new Date();
    return d.getFullYear() + '-' + p(d.getMonth() + 1) + '-' + p(d.getDate());
  }

  var fromI = document.getElementById('bjFrom');
  var toI = document.getElementById('bjTo');
  var dateI = document.getElementById('bjDate');
  var hourS = document.getElementById('bjHour');
  var resEl = document.getElementById('bjOpResults');
  var TOD = 'any', DAY = '';

  if (dateI && !dateI.value) dateI.value = bjTodayStr();
  function dateIsToday() { return !DAY || DAY === bjTodayStr(); }
  function todOK(t) {
    if (TOD === 'any') return true;
    return t != null && Math.floor(t / 60) === TOD;
  }

  function updPh() {
    var isBn = document.body.classList.contains('lang-bn');
    var exF = cfg.exFrom || 'Kolkata';
    var exT = cfg.exTo || 'Digha';
    if (hourS && hourS.options.length) {
      hourS.options[0].text = isBn ? 'যেকোনো সময়' : 'Any time';
    }
    if (fromI) fromI.placeholder = isBn ? 'যেমন: ' + bnName(exF) : 'e.g. ' + exF;
    if (toI) toI.placeholder = isBn ? 'যেমন: ' + bnName(exT) : 'e.g. ' + exT;
  }

  function clearErr() {
    var errEl = document.getElementById('bjOpSearchErr');
    if (errEl) errEl.remove();
  }

  function showErr(msg) {
    clearErr();
    if (!fromI) return;
    var card = fromI.closest ? fromI.closest('.bj-op-search') : fromI.parentElement;
    if (!card) return;
    var errEl = document.createElement('div');
    errEl.id = 'bjOpSearchErr';
    errEl.style.cssText = 'color:var(--maroon,#a13b2e);font-size:12.5px;font-weight:600;margin-top:8px;text-align:center';
    errEl.textContent = msg;
    card.appendChild(errEl);
  }

  function syncClearBtns() {
    [fromI, toI].forEach(function (inp) {
      if (!inp || !inp.parentElement) return;
      var btn = inp.parentElement.querySelector('.bj-op-clr');
      if (btn) btn.classList.toggle('on', !!inp.value);
    });
  }
  window.bjOpClear = function (id) {
    var el = document.getElementById(id);
    if (el) { el.value = ''; syncClearBtns(); el.focus(); }
  };
  if (fromI) fromI.addEventListener('input', syncClearBtns);
  if (toI) toI.addEventListener('input', syncClearBtns);
  syncClearBtns();

  function skelName(nm) {
    var s = String(nm || '').toLowerCase().replace(/\([^)]*\)/g, ' ')
      .replace(/\b(ac|non\s*ac|sleeper|express|travels|bus|service|private|govt|paribahan|\d{4})\b/g, ' ')
      .replace(/[^a-z0-9]+/g, ' ').trim();
    return s.split(/\s+/)[0] || s;
  }

  var __opShown = 20;
  var __opLastMatches = [];

  function renderResultSlice(isBn, opName, globalHref, allWbHref) {
    var shown = __opLastMatches.slice(0, __opShown);
    var isCityOp = cfg.token === 'wbtc';
    var rowsHtml = shown.map(function (m) {
      var b = m.b;
      var isFreq = isCityOp || /^(cstc|wbtc|ac-|s-|e-|eb-|c-|v-|d-|m-|[0-9]{1,3}[a-z]?\b)/i.test(b.nm || '');
      var tmStr = m.t !== null ? fmtTime(m.t) : (isFreq ? (isBn ? 'নিয়মিত বিরতি' : 'Freq. / Daily') : (isBn ? 'সময় নেই' : 'Time N/A'));
      var busHref = '/#/bus/' + encodeURIComponent(b.id);
      var retPill = m.rev ? '<span class="op-ret-pill">' + (isBn ? 'ফেরা' : 'Return') + '</span>' : '';
      var dirFrom = m.rev ? b.d : b.o;
      var dirTo = m.rev ? b.o : b.d;
      var routeLink = b.hasPage
        ? '<a class="op-res-link" href="./' + encodeURIComponent(slug(b.o) + '-to-' + slug(b.d)) + '" onclick="event.stopPropagation()">' + (isBn ? 'রুট &rsaquo;' : 'Route &rsaquo;') + '</a>'
        : '';
      return '<div class="op-res-row" onclick="location.href=' + Q + busHref + Q + '">' +
        '<span class="t">' + esc(tmStr) + '</span>' +
        '<span class="op-res-mid"><span class="nm">' + esc(bnName(b.nm)) + retPill + '</span>' +
        '<span class="dst">' + esc(bnName(dirFrom)) + ' &rarr; ' + esc(bnName(dirTo)) + '</span></span>' +
        routeLink + '</div>';
    }).join('');
    var moreBtn = __opLastMatches.length > __opShown
      ? '<button type="button" class="op-more-btn" onclick="bjOpMore()">' +
        (isBn ? 'আরও ' + Math.min(20, __opLastMatches.length - __opShown) + 'টি দেখুন (' + (__opLastMatches.length - __opShown) + ' বাকি)' : 'Show ' + Math.min(20, __opLastMatches.length - __opShown) + ' more (' + (__opLastMatches.length - __opShown) + ' left)') +
        '</button>'
      : '';
    var extra = __opLastMatches.length > 20
      ? ' <a class="op-res-all" href="' + globalHref + '">' +
        (isBn ? 'সার্চে সব ' + __opLastMatches.length + 'টি দেখুন ↗' : 'Open all ' + __opLastMatches.length + ' in Search ↗') + '</a>'
      : '';
    resEl.innerHTML = '<div class="op-res-card">' +
      '<div class="op-res-h"><span>' + __opLastMatches.length + ' ' + esc(opName) + (isBn ? ' বাস পাওয়া গেছে' : ' matching buses') + '</span>' + extra + '</div>' +
      rowsHtml + moreBtn +
      '<div class="op-res-alt"><a href="' + allWbHref + '" style="color:var(--amber-ink,#6b4610);font-weight:700;text-decoration:none">' +
      (isBn ? 'সব সরকারি ও প্রাইভেট অপারেটরের বাস দেখুন ↗' : 'Compare all WB operators on this route ↗') + '</a></div></div>';
  }

  function renderSearchResults() {
    if (!resEl) return;
    clearErr();
    var fRaw = fromI ? fromI.value.trim() : '';
    var tRaw = toI ? toI.value.trim() : '';
    var hrVal = hourS ? hourS.value : 'any';
    var isBn = document.body.classList.contains('lang-bn');

    if (!fRaw && !tRaw && (!hrVal || hrVal === 'any')) {
      resEl.innerHTML = '';
      showErr(isBn ? 'শুরু বা গন্তব্য বা সময় বেছে নিন' : 'Enter From, To, or pick a Time');
      if (fromI) fromI.focus();
      return;
    }

    var fTerms = prepTerms(expandQuery(fRaw));
    var tTerms = prepTerms(expandQuery(tRaw));
    var hrNum = (hrVal && hrVal !== 'any') ? parseInt(hrVal, 10) : null;
    if (hrNum !== null && isNaN(hrNum)) hrNum = null;
    var now = minutesNow();
    var todayMode = !dateI || !dateI.value || dateI.value === bjTodayStr();

    var matches = [];
    var dedup = Object.create(null);
    for (var i = 0; i < OP_DATA.length; i++) {
      var b = OP_DATA[i];
      var rev = false, fi = -1, ti = -1;
      if (fTerms.length && tTerms.length) {
        fi = posInOp(b, fTerms); ti = posInOp(b, tTerms);
        if (fi < 0 || ti < 0 || fi === ti) continue;
        rev = fi > ti;
      } else if (fTerms.length) {
        fi = posInOp(b, fTerms);
        if (fi < 0) continue;
      } else if (tTerms.length) {
        ti = posInOp(b, tTerms);
        if (ti < 0) continue;
      }
      var boardTm = stopTimeAt(b, fi, rev);
      if (hrNum !== null && (boardTm === null || Math.floor(boardTm / 60) !== hrNum)) continue;
      if (boardTm !== null) {
        var dk = skelName(b.nm) + '|' + boardTm + '|' + slug(rev ? b.o : b.d) + '|' + (rev ? 1 : 0);
        if (dedup[dk]) continue;
        dedup[dk] = 1;
      }
      matches.push({ b: b, t: boardTm, rev: rev });
    }

    // Hydrate full stops & up/down stop times from app-index.json whenever missing (not only on 0 results)
    if (!window.__bjOpStopsHydrated && OP_DATA.some(function (x) { return !x.st.length || !x.ux; }) && typeof fetch === 'function') {
      window.__bjOpStopsHydrated = true;
      fetch('../data/app-index.json').then(function (r) { return r.ok ? r.json() : null; }).then(function (full) {
        if (!full || !Array.isArray(full.buses)) return;
        var sn = full.sn || [], byId = {};
        for (var i2 = 0; i2 < full.buses.length; i2++) {
          var fb = full.buses[i2];
          if (fb && fb.id) byId[fb.id] = fb;
        }
        var changed = false;
        for (var j2 = 0; j2 < OP_DATA.length; j2++) {
          var row = OP_DATA[j2], m = byId[row.id];
          if (!m) continue;
          if (Array.isArray(m.sx) && sn.length) {
            var sts = m.sx.map(function (ix) { return sn[ix] || ''; }).filter(Boolean);
            if (sts.length) {
              row.st = sts;
              row.sT = sts.map(function (x) { return { l: x.toLowerCase(), t: tokStr(x) }; });
              changed = true;
            }
          }
          if (Array.isArray(m.ux) && !row.ux) { row.ux = m.ux; changed = true; }
          if (Array.isArray(m.dx) && !row.dx) { row.dx = m.dx; changed = true; }
        }
        if (changed && (fromI && fromI.value.trim() || toI && toI.value.trim() || (hourS && hourS.value !== 'any'))) {
          renderSearchResults();
        }
      }).catch(function () {});
    }

    matches.sort(function (a, b) {
      if (a.t === null && b.t === null) return a.b.nm.localeCompare(b.b.nm);
      if (a.t === null) return 1;
      if (b.t === null) return -1;
      if (todayMode) {
        var da = (a.t < now - 20 ? a.t + 1440 : a.t) - now;
        var db = (b.t < now - 20 ? b.t + 1440 : b.t) - now;
        return da - db;
      }
      return a.t - b.t;
    });

    var opName = isBn ? (cfg.bn || cfg.name || 'বাস') : (cfg.name || 'Bus');
    var opToken = cfg.token || '';
    var globalHref = '/#/search?from=' + encodeURIComponent(fRaw) + '&to=' + encodeURIComponent(tRaw) + (opToken ? '&op=' + encodeURIComponent(opToken) : '');
    var allWbHref = '/#/search?from=' + encodeURIComponent(fRaw) + '&to=' + encodeURIComponent(tRaw);

    if (!matches.length) {
      var sugRoute = (fRaw && tRaw) ? (fRaw + ' → ' + tRaw) : (fRaw || tRaw || opName);
      var sugBox = (typeof window.bjBuildSuggestHtml === 'function')
        ? window.bjBuildSuggestHtml({ route: sugRoute, placeholderBus: opName + ' / Bus Name' })
        : '';
      resEl.innerHTML = '<div class="op-res-card">' +
        '<div class="op-res-h">' + (isBn ? 'এই অপারেটরে সরাসরি রুট মেলেনি' : 'No exact ' + esc(opName) + ' match found') + '</div>' +
        '<p style="font-size:13px;color:var(--ink-dim);margin:0 0 10px">' +
        (isBn ? 'সব সরকারি ও বেসরকারি বাস দেখতে নিচের বাটনে সার্চ করুন:' : 'Check all West Bengal government & private buses on this corridor:') +
        '</p><a class="op-cta" style="margin-top:0" href="' + allWbHref + '">' +
        (isBn ? 'সব বাসে খুঁজুন ↗' : 'Search ALL West Bengal buses ↗') + '</a></div>' + sugBox;
      if (typeof window.bjBindSuggestForms === 'function') window.bjBindSuggestForms(resEl);
      return;
    }

    __opShown = 20;
    __opLastMatches = matches;
    window.bjOpMore = function () {
      __opShown += 20;
      renderResultSlice(isBn, opName, globalHref, allWbHref);
    };
    renderResultSlice(isBn, opName, globalHref, allWbHref);
  }

  window.bjSwap = function () {
    if (!fromI || !toI) return;
    var v = fromI.value;
    fromI.value = toI.value;
    toI.value = v;
    syncClearBtns();
  };

  window.bjSearchGo = function () {
    renderSearchResults();
  };

  /* ---- autocomplete suggestions on From / To ---- */
  (function () {
    function normKey(s) {
      return String(s).toLowerCase().replace(/[^a-z0-9\u0980-\u09ff]+/g, '')
        .replace(/centre|center/g, 'center')
        .replace(/bardh?haman|barddhaman|bardhaman|bardhman|burdwan/g, 'bardhaman')
        .replace(/midnapore|midnapur|medinipore|medinipur/g, 'medinipur')
        .replace(/tarakeswar|tarkeswar|tarkeshwar/g, 'tarkeshwar')
        .replace(/nawabhat|nababahat/g, 'nababhat')
        .replace(/barrabazar/g, 'barabazar')
        .replace(/choukan/g, 'chowkan')
        .replace(/cossipur/g, 'cossipore');
    }
    function nameScore(n) {
      var s = 0;
      if (n.indexOf('(') === -1 && n.indexOf('[') === -1) s += 4;
      if (/center/i.test(n) && !/CIty/.test(n)) s += 2;
      if (/bardhaman|medinipur|nababhat|barabazar|tarkeshwar/i.test(n)) s += 2;
      if (/^[A-Z]/.test(n) && !/[A-Z]{2}[a-z]/.test(n)) s += 1;
      return s - n.length * 0.001;
    }
    var LIST = (function () {
      var src = window.bjOpStops || PLACES || [], best = {}, order = [];
      src.forEach(function (n) {
        var t = String(n || '').trim();
        if (!t || t.length < 2 || /:\s*$|^(p|t|jn|nr|nh|ne|sr|\d+)$/i.test(t)) return;
        var k = normKey(t);
        if (!(k in best)) { best[k] = t; order.push(k); }
        else if (nameScore(t) > nameScore(best[k])) best[k] = t;
      });
      return order.map(function (k) { return best[k]; });
    })();
    if (!LIST.length || !fromI) return;
    var LOW = LIST.map(function (n) { return String(n).toLowerCase(); });

    function edDist(a, b, maxD) {
      var la = a.length, lb = b.length, i, j, dp = [];
      if (Math.abs(la - lb) > maxD) return 99;
      for (j = 0; j <= lb; j++) dp[j] = j;
      for (i = 1; i <= la; i++) {
        var prev = dp[0], minR = (dp[0] = i);
        for (j = 1; j <= lb; j++) {
          var tmp = dp[j];
          dp[j] = Math.min(dp[j] + 1, dp[j - 1] + 1, prev + (a[i - 1] === b[j - 1] ? 0 : 1));
          if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) dp[j] = Math.min(dp[j], dp[j - 2] + 1);
          prev = tmp;
          if (dp[j] < minR) minR = dp[j];
        }
        if (minR > maxD) return 99;
      }
      return dp[lb];
    }

    function acFind(q) {
      q = String(q || '').trim().toLowerCase();
      if (!q) return [];
      var hasBn = /[\u0980-\u09ff]/.test(q);
      var qComp = q.replace(/\s+/g, '');
      var bnMap = (BJ_LANG && BJ_LANG.places) || STOPS || {};
      var t1 = [], t2 = [], t3 = [];
      for (var i = 0; i < LIST.length; i++) {
        var n = LIST[i], ln = LOW[i];
        if (hasBn) {
          var bLbl = String(bnMap[n] || '').toLowerCase();
          var bComp = bLbl.replace(/\s+/g, '');
          if (ln.indexOf(q) === 0 || (bLbl && (bLbl.indexOf(q) === 0 || bComp.indexOf(qComp) === 0))) t1.push(n);
          else if (ln.indexOf(q) > -1 || (bLbl && (bLbl.indexOf(q) > -1 || bComp.indexOf(qComp) > -1))) t2.push(n);
        } else {
          if (ln.indexOf(q) === 0) t1.push(n);
          else if (ln.indexOf(q) > -1) t2.push(n);
          else if (q.length >= 4 && Math.abs(ln.length - q.length) <= 2) {
            var ed = edDist(q, ln, q.length >= 6 ? 2 : 1);
            if (ed <= 2) t3.push({ n: n, ed: ed });
          }
        }
      }
      var res = t1.concat(t2);
      if (res.length < 8 && t3.length) {
        t3.sort(function (a, b) { return a.ed - b.ed || a.n.length - b.n.length; });
        for (var j = 0; j < t3.length && res.length < 8; j++) res.push(t3[j].n);
      }
      return res.slice(0, 8);
    }

    function acHide() { var d = document.querySelector('.bj-ac'); if (d) d.remove(); }

    function acShow(inp) {
      acHide();
      var m = acFind(inp.value);
      if (!m.length) return;
      var row = inp.parentElement;
      if (!row) return;
      if (getComputedStyle(row).position === 'static') row.style.position = 'relative';
      var d = document.createElement('div');
      d.className = 'bj-ac';
      d.__bjInput = inp;
      d.style.cssText = 'position:absolute;top:' + (inp.offsetTop + inp.offsetHeight + 2) + 'px;left:' + inp.offsetLeft +
        'px;width:' + inp.offsetWidth + 'px;background:var(--surface,#fffcf4);' +
        'border:1px solid var(--line-strong,rgba(33,28,22,.24));border-radius:12px;box-shadow:0 10px 26px rgba(60,40,10,.16);' +
        'z-index:40;max-height:236px;overflow-y:auto;-webkit-overflow-scrolling:touch';
      d.innerHTML = m.map(function (n) {
        return '<div class="bj-ac-i" style="padding:11px 14px;font-size:14px;cursor:pointer;border-bottom:1px solid var(--line,rgba(33,28,22,.13))">' + esc(n) + '</div>';
      }).join('');
      row.appendChild(d);
    }

    function isIn(el) { return !!(el && (el.id === 'bjFrom' || el.id === 'bjTo')); }
    var tm = null;
    document.addEventListener('input', function (e) {
      if (!isIn(e.target)) return;
      if (tm) clearTimeout(tm);
      tm = setTimeout(function () { acShow(e.target); }, 90);
    });
    document.addEventListener('keydown', function (e) {
      if (!isIn(e.target)) return;
      if (e.key === 'Escape' || e.key === 'Tab') { acHide(); return; }
      var d = document.querySelector('.bj-ac');
      if (!d || d.__bjInput !== e.target) {
        if (e.key === 'Enter') { e.preventDefault(); renderSearchResults(); }
        return;
      }
      var items = d.querySelectorAll('.bj-ac-i');
      if (!items.length) return;
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
        e.preventDefault();
        var cur = d.querySelector('.bj-ac-i.on');
        var idx = cur ? Array.prototype.indexOf.call(items, cur) : -1;
        if (cur) cur.classList.remove('on');
        idx = e.key === 'ArrowDown' ? (idx + 1) % items.length : (idx <= 0 ? items.length - 1 : idx - 1);
        items[idx].classList.add('on');
        if (items[idx].scrollIntoView) items[idx].scrollIntoView({ block: 'nearest' });
      } else if (e.key === 'Enter') {
        e.preventDefault();
        var act = d.querySelector('.bj-ac-i.on');
        if (act) {
          e.target.value = act.textContent;
          acHide();
        } else {
          acHide();
          renderSearchResults();
        }
      }
    });
    window.addEventListener('resize', acHide, { passive: true });
    document.addEventListener('click', function (e) {
      var it = e.target.closest ? e.target.closest('.bj-ac-i') : null;
      if (it) {
        var d = it.closest('.bj-ac');
        var inp = d && d.__bjInput ? d.__bjInput : (d && d.parentElement ? d.parentElement.querySelector('input') : null);
        if (inp) { inp.value = it.textContent; acHide(); syncClearBtns(); inp.focus(); }
        return;
      }
      if (isIn(e.target)) { acShow(e.target); return; }
      acHide();
    });
  })();

  /* Enter without ac-drop already handled in keydown listener above */

  updPh();

  /* ---- depo departure board ---- */
  var lvEl = document.getElementById('bjLive');
  if (!lvEl) return;
  var OP_NAME = cfg.name || '';
  var OP_NAME_BN = cfg.bn || OP_NAME;
  var OP_TOKEN = cfg.token || '';
  var OP_COUNT = cfg.count || OP_DATA.length;

  var lvOps = {};
  OP_DATA.forEach(function (b) {
    if (b.o && b.tm !== null) lvOps[b.o] = (lvOps[b.o] || 0) + 1;
  });
  if (!Object.keys(lvOps).length) {
    OP_DATA.forEach(function (b) { if (b.o) lvOps[b.o] = (lvOps[b.o] || 0) + 1; });
  }
  var origins = Object.keys(lvOps).map(function (n) { return { name: n, n: lvOps[n] }; })
    .sort(function (a, b) { return b.n - a.n; }).slice(0, 6);
  var lvOrigin = '';
  for (var oi = 0; oi < origins.length; oi++) {
    if (origins[oi].name === (cfg.exFrom || 'Kolkata')) { lvOrigin = origins[oi].name; break; }
  }
  if (!lvOrigin && origins.length) lvOrigin = origins[0].name;
  var lvQ = '';

  window.bjLvSet = function (n) {
    lvOrigin = n;
    lvQ = '';
    var inp = document.getElementById('bjLvSearch');
    if (inp) inp.value = '';
    renderRows();
  };
  window.bjLvSearchDo = function (v) { lvQ = String(v || '').trim().toLowerCase(); renderRows(); };

  lvEl.innerHTML = '<div class="lv-clock-wrap"><div>' +
    '<div class="lv-clock-label"><span class="ldot"></span> <span class="label-en">' + esc(OP_NAME) + ' Scheduled Departures</span><span class="label-bn">' + esc(OP_NAME_BN) + ' বাস ছাড়ার সময়</span></div>' +
    '<div class="lv-clock-big" id="bjLvClock"></div></div>' +
    '<div class="lv-geo"><span class="label-en">daily timetable</span><span class="label-bn">দৈনিক সময়সূচি</span></div></div>' +
    '<div class="lv-board">' +
    '<input id="bjLvSearch" type="text" oninput="bjLvSearchDo(this.value)" style="width:100%;box-sizing:border-box;background:var(--surface-2,#f4eee0);color:var(--ink,#211c16);border:1px solid var(--line,#d8cdb8);border-radius:999px;padding:9px 16px;font:inherit;font-size:13px;margin-bottom:11px;outline:none">' +
    '<div class="lv-tabs" id="bjLvTabs"></div>' +
    '<div id="lvRows"></div>' +
    '<div style="border-top:1px dashed var(--line-strong,rgba(33,28,22,.2));margin-top:10px;padding-top:11px;text-align:center">' +
    '<a href="/#/search?op=' + encodeURIComponent(OP_TOKEN) + '" style="color:var(--amber-ink,#6b4610);font-weight:800;text-decoration:none;font-size:13.5px">' +
    '<span class="label-en">View all ' + OP_COUNT + ' ' + esc(OP_NAME) + ' buses</span><span class="label-bn">সব ' + OP_COUNT + 'টি ' + esc(OP_NAME_BN) + ' বাস দেখুন</span> ↗</a></div></div>';

  function lvTag(t, now) {
    if (t < now) return '';
    var r = t - now;
    if (r <= 1) return '<span class="ltag">now</span>';
    if (r <= 180) return '<span class="ltag">' + (r < 60 ? r + 'm' : Math.floor(r / 60) + 'h ' + (r % 60) + 'm') + '</span>';
    return '';
  }

  function originOf(b) {
    if (!lvQ) return b.o === lvOrigin;
    return b.oL.indexOf(lvQ) > -1 || b.dL.indexOf(lvQ) > -1 || b.nm.toLowerCase().indexOf(lvQ) > -1;
  }

  function renderRows() {
    var now = minutesNow();
    var tabs = document.getElementById('bjLvTabs');
    if (tabs) {
      tabs.innerHTML = origins.map(function (o) {
        return '<button class="lv-tab' + (o.name === lvOrigin && !lvQ ? ' on' : '') + '" onclick="bjLvSet(' + Q + o.name.split(Q).join('') + Q + ')">' + esc(bnName(o.name)) + '</button>';
      }).join('');
    }
    var inp = document.getElementById('bjLvSearch');
    if (inp) inp.placeholder = document.body.classList.contains('lang-bn') ? 'স্টপ বা গন্তব্য লিখুন' : 'Search origin / stop';
    var rows = OP_DATA.filter(function (b) { return originOf(b) && b.tm !== null && todOK(b.tm); })
      .map(function (b) { return { b: b, t: b.tm }; })
      .sort(!dateIsToday()
        ? function (x, y) { return x.t - y.t; }
        : function (x, y) { return ((x.t < now - 30 ? x.t + 1440 : x.t) - now) - ((y.t < now - 30 ? y.t + 1440 : y.t) - now); })
      .slice(0, 10);
    var el2 = document.getElementById('lvRows');
    if (el2) {
      el2.innerHTML = rows.length ? rows.map(function (r) {
        return '<div class="lv-row" onclick="location.href=' + Q + '/#/bus/' + encodeURIComponent(r.b.id) + Q + '">' +
          '<span class="lt">' + fmtTime(r.t).replace(' ', '') + '</span>' +
          '<span class="lnm">' + esc(bnName(r.b.nm)) + '</span>' +
          '<span class="ldst">' + String.fromCharCode(8594) + ' ' + esc(bnName(r.b.d)) + '</span>' +
          lvTag(r.t, now) + '</div>';
      }).join('') : '<div class="lv-row"><span class="lnm"><span class="label-en">No departures found for selected time</span><span class="label-bn">এই সময়ে কোনো বাস নেই</span></span></div>';
    }
  }

  function tick() {
    var d = new Date();
    var c = document.getElementById('bjLvClock');
    if (c) c.innerHTML = String(d.getHours()).padStart(2, '0') + ':' + String(d.getMinutes()).padStart(2, '0') + ':' + String(d.getSeconds()).padStart(2, '0') + '<small>IST</small>';
  }

  function syncFilters() {
    DAY = dateI ? dateI.value : '';
    TOD = (hourS && hourS.value !== 'any') ? parseInt(hourS.value, 10) : 'any';
    renderRows();
    if (fromI && toI && (fromI.value.trim() || toI.value.trim() || TOD !== 'any')) {
      renderSearchResults();
    } else if (resEl) {
      clearErr();
      resEl.innerHTML = '';
    }
  }
  if (dateI) dateI.addEventListener('change', syncFilters);
  if (hourS) hourS.addEventListener('change', syncFilters);

  if (window.MutationObserver) {
    new MutationObserver(function (mutations) {
      for (var mi = 0; mi < mutations.length; mi++) {
        if (mutations[mi].attributeName === 'class') {
          updPh();
          renderRows();
          if (resEl && resEl.innerHTML) renderSearchResults();
          break;
        }
      }
    }).observe(document.body, { attributes: true, attributeFilter: ['class'] });
  }

  renderRows();
  tick();
  setInterval(tick, 1000);
  setInterval(renderRows, 30000);
})();
