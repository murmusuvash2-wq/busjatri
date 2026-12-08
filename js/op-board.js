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
  var OP_DATA = RAW.map(function (r) {
    var orig = PLACES && typeof r[2] === 'number' ? (PLACES[r[2]] || '') : (r[2] || '');
    var dest = PLACES && typeof r[3] === 'number' ? (PLACES[r[3]] || '') : (r[3] || '');
    return [r[0] || '', r[1] || '', orig, dest, r[4] || ''];
  });

  var STOPS = window.bjStops || null;
  var BJ_LANG = window.BJLang || null;
  var STKEYS = STOPS ? Object.keys(STOPS).sort(function (a, b) { return b.length - a.length; }) : [];
  var RSTOPS = {};
  if (STOPS) {
    for (var sk in STOPS) {
      if (Object.prototype.hasOwnProperty.call(STOPS, sk)) {
        RSTOPS[String(STOPS[sk]).toLowerCase()] = sk.toLowerCase();
      }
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
    arambag: ['arambagh'],
    arambagh: ['arambag'],
    tarakeswar: ['tarkeshwar'],
    tarkeshwar: ['tarakeswar'],
    krishnagar: ['krishnanagar'],
    krishnanagar: ['krishnagar']
  };

  function expandQuery(q) {
    q = String(q || '').trim().toLowerCase();
    if (!q) return [];
    if (RSTOPS[q]) q = RSTOPS[q];
    var out = [q];
    if (ALIASES[q]) out = out.concat(ALIASES[q]);
    return out;
  }

  function matchField(val, terms) {
    if (!terms.length) return true;
    var low = String(val || '').toLowerCase();
    for (var i = 0; i < terms.length; i++) {
      if (low.indexOf(terms[i]) > -1) return true;
    }
    return false;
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

  function renderSearchResults() {
    if (!resEl) return;
    clearErr();
    var fRaw = fromI ? fromI.value.trim() : '';
    var tRaw = toI ? toI.value.trim() : '';
    var hrVal = hourS ? hourS.value : 'any';
    var isBn = document.body.classList.contains('lang-bn');

    if (!fRaw && !tRaw && hrVal === 'any') {
      resEl.innerHTML = '';
      showErr(isBn ? 'শুরু বা গন্তব্য বা সময় বেছে নিন' : 'Enter From, To, or pick a Time');
      if (fromI) fromI.focus();
      return;
    }

    var fTerms = expandQuery(fRaw);
    var tTerms = expandQuery(tRaw);
    var hrNum = hrVal !== 'any' ? parseInt(hrVal, 10) : null;
    var now = minutesNow();
    var todayMode = !dateI || !dateI.value || dateI.value === bjTodayStr();

    var matches = OP_DATA.filter(function (b) {
      if (fTerms.length && !matchField(b[2], fTerms)) return false;
      if (tTerms.length && !matchField(b[3], tTerms)) return false;
      var tm = parseTime(b[4]);
      if (hrNum !== null && (tm === null || Math.floor(tm / 60) !== hrNum)) return false;
      return true;
    }).map(function (b) {
      return { b: b, t: parseTime(b[4]) };
    });

    matches.sort(function (a, b) {
      if (a.t === null && b.t === null) return String(a.b[1]).localeCompare(String(b.b[1]));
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
      resEl.innerHTML = '<div class="op-res-card">' +
        '<div class="op-res-h">' + (isBn ? 'এই অপারেটরে সরাসরি রুট মেলেনি' : 'No exact ' + esc(opName) + ' match found') + '</div>' +
        '<p style="font-size:13px;color:var(--ink-dim);margin:0 0 10px">' +
        (isBn ? 'সব সরকারি ও বেসরকারি বাস দেখতে নিচের বাটনে সার্চ করুন:' : 'Check all West Bengal government & private buses on this corridor:') +
        '</p><a class="op-cta" style="margin-top:0" href="' + allWbHref + '">' +
        (isBn ? 'সব বাসে খুঁজুন ↗' : 'Search ALL West Bengal buses ↗') + '</a></div>';
      return;
    }

    var shown = matches.slice(0, 20);
    var rowsHtml = shown.map(function (m) {
      var b = m.b;
      var tmStr = m.t !== null ? fmtTime(m.t) : (isBn ? 'নিয়মিত/দৈনিক' : 'Daily / Freq.');
      var busHref = '/#/bus/' + encodeURIComponent(b[0]);
      var routeHref = './' + encodeURIComponent(slug(b[2]) + '-to-' + slug(b[3]));
      return '<div class="op-res-row" onclick="location.href=' + Q + busHref + Q + '">' +
        '<span class="t">' + esc(tmStr) + '</span>' +
        '<span style="flex:1;min-width:0"><span class="nm">' + esc(bnName(b[1])) + '</span> ' +
        '<span class="dst">' + esc(bnName(b[2])) + ' &rarr; ' + esc(bnName(b[3])) + '</span></span>' +
        '<a href="' + routeHref + '" onclick="event.stopPropagation()" style="font-size:11.5px;font-weight:700;color:var(--amber-ink,#6b4610);white-space:nowrap;text-decoration:none">' +
        (isBn ? 'রুট &rsaquo;' : 'Route &rsaquo;') + '</a></div>';
    }).join('');

    var extra = matches.length > 20
      ? ' <a href="' + globalHref + '" style="font-weight:700;color:var(--amber,#b8791f);margin-left:8px">' +
        (isBn ? 'সব ' + matches.length + 'টি দেখুন ↗' : 'View all ' + matches.length + ' ↗') + '</a>'
      : '';

    resEl.innerHTML = '<div class="op-res-card">' +
      '<div class="op-res-h">' + matches.length + ' ' + esc(opName) + (isBn ? ' বাস পাওয়া গেছে' : ' matching buses') + extra + '</div>' +
      rowsHtml +
      '<div class="op-res-alt"><a href="' + allWbHref + '" style="color:var(--amber-ink,#6b4610);font-weight:700;text-decoration:none">' +
      (isBn ? 'অন্যান্য অপারেটরের বাসও দেখুন ↗' : 'Compare all WB operators on this route ↗') + '</a></div></div>';
  }

  window.bjSwap = function () {
    if (!fromI || !toI) return;
    var v = fromI.value;
    fromI.value = toI.value;
    toI.value = v;
  };

  window.bjSearchGo = function () {
    renderSearchResults();
  };

  /* ---- autocomplete suggestions on From / To ---- */
  (function () {
    function normKey(s) {
      return String(s).toLowerCase().replace(/[^a-z0-9\u0980-\u09ff]+/g, '').replace(/centre|center/g, 'centre');
    }
    function nameScore(n) {
      var s = 0;
      if (n.indexOf('(') === -1 && n.indexOf('[') === -1) s += 4;
      if (/centre/i.test(n)) s += 2;
      if (/^[A-Z]/.test(n)) s += 1;
      return s - n.length * 0.001;
    }
    var LIST = (function () {
      var src = window.bjOpStops || PLACES || [], best = {}, order = [];
      src.forEach(function (n) {
        var k = normKey(n);
        if (!(k in best)) { best[k] = n; order.push(k); }
        else if (nameScore(n) > nameScore(best[k])) best[k] = n;
      });
      return order.map(function (k) { return best[k]; });
    })();
    if (!LIST.length || !fromI) return;
    var LOW = LIST.map(function (n) { return String(n).toLowerCase(); });

    function acFind(q) {
      q = String(q || '').trim().toLowerCase();
      if (!q) return [];
      var t1 = [], t2 = [];
      for (var i = 0; i < LIST.length; i++) {
        var ln = LOW[i];
        if (ln.indexOf(q) === 0) t1.push(LIST[i]);
        else if (ln.indexOf(q) > -1) t2.push(LIST[i]);
      }
      return t1.concat(t2).slice(0, 8);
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
      tm = setTimeout(function () { acShow(e.target); }, 120);
    });
    document.addEventListener('click', function (e) {
      var it = e.target.closest ? e.target.closest('.bj-ac-i') : null;
      if (it) {
        var d = it.closest('.bj-ac');
        var inp = d && d.__bjInput ? d.__bjInput : (d && d.parentElement ? d.parentElement.querySelector('input') : null);
        if (inp) { inp.value = it.textContent; acHide(); inp.focus(); }
        return;
      }
      if (isIn(e.target)) { acShow(e.target); return; }
      acHide();
    });
  })();

  /* ---- Enter triggers search cleanly ---- */
  [fromI, toI].forEach(function (inp) {
    if (!inp) return;
    inp.addEventListener('keydown', function (e) {
      if (e.key === 'Enter') { e.preventDefault(); renderSearchResults(); }
    });
  });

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
    if (b[2] && parseTime(b[4]) !== null) lvOps[b[2]] = (lvOps[b[2]] || 0) + 1;
  });
  if (!Object.keys(lvOps).length) {
    OP_DATA.forEach(function (b) { if (b[2]) lvOps[b[2]] = (lvOps[b[2]] || 0) + 1; });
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
    if (!lvQ) return b[2] === lvOrigin;
    return String(b[2] || '').toLowerCase().indexOf(lvQ) > -1 ||
      String(b[3] || '').toLowerCase().indexOf(lvQ) > -1 ||
      String(b[1] || '').toLowerCase().indexOf(lvQ) > -1;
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
    var rows = OP_DATA.filter(function (b) { return originOf(b) && parseTime(b[4]) !== null && todOK(parseTime(b[4])); })
      .map(function (b) { return { b: b, t: parseTime(b[4]) }; })
      .sort(!dateIsToday()
        ? function (x, y) { return x.t - y.t; }
        : function (x, y) { return ((x.t < now - 30 ? x.t + 1440 : x.t) - now) - ((y.t < now - 30 ? y.t + 1440 : y.t) - now); })
      .slice(0, 10);
    var el2 = document.getElementById('lvRows');
    if (el2) {
      el2.innerHTML = rows.length ? rows.map(function (r) {
        return '<div class="lv-row" onclick="location.href=' + Q + '/#/bus/' + encodeURIComponent(r.b[0]) + Q + '">' +
          '<span class="lt">' + fmtTime(r.t).replace(' ', '') + '</span>' +
          '<span class="lnm">' + esc(bnName(r.b[1])) + '</span>' +
          '<span class="ldst">' + String.fromCharCode(8594) + ' ' + esc(bnName(r.b[3])) + '</span>' +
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
