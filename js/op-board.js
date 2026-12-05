/* BusJatri operator pages: search card + depo departure board (2026-09-25).
   Page config and bus data are injected inline by scripts/gen_operator_pages.py
   (window.bjOpCfg / window.bjOpData); this script renders both widgets.
   Honest wording: 'Depo Departure Time' - daily schedule data, not live tracking. */
(function () {
  'use strict';
  var Q = String.fromCharCode(39);
  function esc(s) {
    return String(s == null ? '' : s)
      .split('&').join('&' + 'amp;')
      .split('<').join('&' + 'lt;')
      .split('>').join('&' + 'gt;')
      .split(String.fromCharCode(34)).join('&' + 'quot;');
  }
  function parseTime(s) {
    s = String(s || '').trim().toLowerCase();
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

  /* ---- search card ---- */
  var fromI = document.getElementById('bjFrom');
  var toI = document.getElementById('bjTo');
  var dateI = document.getElementById('bjDate');
  if (dateI) {
    var d0 = new Date();
    dateI.value = d0.getFullYear() + '-' + String(d0.getMonth() + 1).padStart(2, '0') + '-' + String(d0.getDate()).padStart(2, '0');
  }
  window.bjSwap = function () { if (!fromI || !toI) return; var v = fromI.value; fromI.value = toI.value; toI.value = v; };
  window.bjSearchGo = function () {
    var f = fromI ? fromI.value.trim() : '';
    var t = toI ? toI.value.trim() : '';
    if (!f && !t) {
      var errEl = document.getElementById('bjOpSearchErr');
      if (!errEl && fromI && fromI.closest) {
        var card = fromI.closest('.search-box') || fromI.parentElement;
        if (card) {
          errEl = document.createElement('div');
          errEl.id = 'bjOpSearchErr';
          errEl.style.cssText = 'color:var(--maroon,#a13b2e);font-size:12.5px;font-weight:600;margin-top:8px;text-align:center';
          card.appendChild(errEl);
        }
      }
      if (errEl) errEl.textContent = document.body.classList.contains('lang-bn') ? '\u09b6\u09c1\u09b0\u09c1 \u09ac\u09be \u0997\u09a8\u09cd\u09a4\u09ac\u09cd\u09af \u09aa\u09c2\u09b0\u09a3 \u0995\u09b0\u09c1\u09a8' : 'Please enter From or To';
      if (fromI) fromI.focus();
      return;
    }
    var cfgNow = window.bjOpCfg || {};
    var opToken = cfgNow.token || '';
    var q = '?from=' + encodeURIComponent(f) + '&to=' + encodeURIComponent(t);
    if (opToken) q += '&op=' + encodeURIComponent(opToken);
    location.href = '/#/search' + q;
  };

  /* ---- autocomplete suggestions on From / To (this operator's own places) ---- */
  (function () {
    /* Dedupe near-identical place names so a single place is suggested once,
       keeping the cleanest spelling (no brackets, British "Centre", shorter). */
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
      var src = window.bjOpStops || [], best = {}, order = [];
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
      /* Anchor under the INPUT itself (not under the whole card): on a phone the
         on-screen keyboard covers everything below the card, so a card-anchored
         list was invisible while typing. */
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

  /* ---- depo departure board ---- */
  var cfg = window.bjOpCfg || {};
  var OP_DATA = window.bjOpData || [];
  var lvEl = document.getElementById('bjLive');
  if (!lvEl) return;
  var OP_NAME = cfg.name || '';
  var OP_NAME_BN = cfg.bn || OP_NAME;
  var OP_TOKEN = cfg.token || '';
  var OP_COUNT = cfg.count || OP_DATA.length;
  var lvOps = {};
  OP_DATA.forEach(function (b) { if (b[2]) lvOps[b[2]] = (lvOps[b[2]] || 0) + 1; });
  var origins = Object.keys(lvOps).map(function (n) { return { name: n, n: lvOps[n] }; })
    .sort(function (a, b) { return b.n - a.n; }).slice(0, 6);
  var lvOrigin = '';
  for (var oi = 0; oi < origins.length; oi++) if (origins[oi].name === 'Kolkata') lvOrigin = origins[oi].name;
  if (!lvOrigin && origins.length) lvOrigin = origins[0].name;
  var lvQ = '';
  /* Central language system + optional SBSTC-specific stop map. */
  var STOPS = window.bjStops || null;
  var BJ_LANG = window.BJLang || null;
  var STKEYS = STOPS ? Object.keys(STOPS).sort(function (a, b) { return b.length - a.length; }) : [];
  var RSTOPS = {};
  if (STOPS) for (var sk in STOPS) { RSTOPS[STOPS[sk]] = sk; }
  if (STOPS) for (var sk in STOPS) { RSTOPS[STOPS[sk]] = sk; }
  var TOD = 'any', DAY = '';
  function bnName(s) {
    var r = String(s == null ? '' : s);
    if (!document.body.classList.contains('lang-bn')) return r;
    if (STOPS) for (var si = 0; si < STKEYS.length; si++) {
      if (r.indexOf(STKEYS[si]) > -1) r = r.split(STKEYS[si]).join(STOPS[STKEYS[si]]);
    }
    return BJ_LANG ? BJ_LANG.translate(r) : r;
  }
  function bjTodayStr() {
    function p(n) { return (n < 10 ? '0' : '') + n; }
    var d = new Date();
    return d.getFullYear() + '-' + p(d.getMonth() + 1) + '-' + p(d.getDate());
  }
  function dateIsToday() { return !DAY || DAY === bjTodayStr(); }
  function todOK(t) {
    if (TOD === 'any') return true;
    return Math.floor(t / 60) === TOD;
  }
  window.bjLvSet = function (n) { lvOrigin = n; lvQ = ''; var inp = document.getElementById('bjLvSearch'); if (inp) inp.value = ''; renderRows(); };
  window.bjLvSearchDo = function (v) { lvQ = String(v || '').trim().toLowerCase(); renderRows(); };
  lvEl.innerHTML = '<div class="lv-clock-wrap"><div>' +
    '<div class="lv-clock-label"><span class="ldot"></span> <span class="label-en">' + esc(OP_NAME) + ' Depo Departure Time</span><span class="label-bn">' + esc(OP_NAME_BN) + ' ডিপোর ছাড়ার সময়</span></div>' +
    '<div class="lv-clock-big" id="bjLvClock"></div></div>' +
    '<div class="lv-geo"><span class="label-en">daily schedule</span><span class="label-bn">দৈনিক সময়সূচি</span></div></div>' +
    '<div class="lv-board">' +
    '<input id="bjLvSearch" type="text" oninput="bjLvSearchDo(this.value)" style="width:100%;box-sizing:border-box;background:var(--surface-2,#f4eee0);border:1px solid var(--line,#d8cdb8);border-radius:999px;padding:9px 16px;font:inherit;font-size:13px;margin-bottom:11px;outline:none">' +
    '<div class="lv-tabs" id="bjLvTabs"></div>' +
    '<div id="lvRows"></div>' +
    '<div style="border-top:1px dashed var(--line-strong,rgba(33,28,22,.2));margin-top:10px;padding-top:11px;text-align:center">' +
    '<a href="/#/search?op=' + encodeURIComponent(OP_TOKEN) + '" style="color:var(--amber,#b8791f);font-weight:800;text-decoration:none;font-size:13.5px">' +
    '<span class="label-en">View all ' + OP_COUNT + ' ' + esc(OP_NAME) + ' buses</span><span class="label-bn">সব ' + OP_COUNT + ' ' + esc(OP_NAME_BN) + ' বাস দেখুন</span> ↗</a></div></div>';
  function lvTag(t, now) {
    if (t < now) return '';
    var r = t - now;
    if (r <= 1) return '<span class="ltag">now</span>';
    if (r <= 180) return '<span class="ltag">' + (r < 60 ? r + 'm' : Math.floor(r / 60) + 'h ' + (r % 60) + 'm') + '</span>';
    return '';
  }
  function originOf(b) {
    if (!lvQ) return b[2] === lvOrigin;
    return String(b[2] || '').toLowerCase().indexOf(lvQ) > -1 || String(b[3] || '').toLowerCase().indexOf(lvQ) > -1;
  }
  function renderRows() {
    var now = minutesNow();
    var tabs = document.getElementById('bjLvTabs');
    if (tabs) tabs.innerHTML = origins.map(function (o) {
      return '<button class="lv-tab' + (o.name === lvOrigin && !lvQ ? ' on' : '') + '" onclick="bjLvSet(' + Q + o.name.split(Q).join('') + Q + ')">' + esc(bnName(o.name)) + '</button>';
    }).join('');
    var inp = document.getElementById('bjLvSearch');
    if (inp) inp.placeholder = document.body.classList.contains('lang-bn') ? 'স্টপ বা গন্তব্য লিখুন' : 'Search origin / stop';
    var rows = OP_DATA.filter(function (b) { return originOf(b) && parseTime(b[4]) != null && todOK(parseTime(b[4])); })
      .map(function (b) { return { b: b, t: parseTime(b[4]) }; })
      .sort(!dateIsToday()
      ? function (x, y) { return x.t - y.t; }
      : function (x, y) { return ((x.t < now - 30 ? x.t + 1440 : x.t) - now) - ((y.t < now - 30 ? y.t + 1440 : y.t) - now); })
      .slice(0, 9);
    var el2 = document.getElementById('lvRows');
    if (el2) el2.innerHTML = rows.length ? rows.map(function (r) {
      return '<div class="lv-row" onclick="location.href=' + Q + '/#/bus/' + encodeURIComponent(r.b[0]) + Q + '">' +
        '<span class="lt">' + fmtTime(r.t).replace(' ', '') + '</span>' +
        '<span class="lnm">' + esc(bnName(r.b[1])) + '</span>' +
        '<span class="ldst">' + String.fromCharCode(8594) + ' ' + esc(bnName(r.b[3])) + '</span>' +
        lvTag(r.t, now) + '</div>';
    }).join('') : '<div class="lv-row"><span class="lnm"><span class=\"label-en\">No departures found</span><span class=\"label-bn\">\u0995\u09cb\u09a8\u09cb \u099b\u09be\u09dc\u09be\u09b0 \u09b8\u09ae\u09df \u09a8\u09c7\u0987</span></span></div>';
  }
  function tick() {
    var d = new Date();
    var c = document.getElementById('bjLvClock');
    if (c) c.innerHTML = String(d.getHours()).padStart(2, '0') + ':' + String(d.getMinutes()).padStart(2, '0') + ':' + String(d.getSeconds()).padStart(2, '0') + '<small>IST</small>';
  }
  /* ---- v2 (SBSTC only, gated on window.bjStops) ---- */
  if (STOPS) {
    function updPh() {
      var isBn = document.body.classList.contains('lang-bn');
      var hs0 = document.getElementById('bjHour');
      if (hs0 && hs0.options.length) hs0.options[0].text = isBn ? '\u09af\u09c7\u0995\u09cb\u09a8\u09cb \u09b8\u09ae\u09df' : 'Any time';
      if (fromI) fromI.placeholder = isBn ? '\u09af\u09c7\u09ae\u09a8: ' + bnName('Burdwan') : 'e.g. Burdwan';
      if (toI) toI.placeholder = isBn ? '\u09af\u09c7\u09ae\u09a8: ' + bnName('Kolkata') : 'e.g. Kolkata';
    }
    updPh();
    var bjDateI = document.getElementById('bjDate');
    var bjHourS = document.getElementById('bjHour');
    if (bjDateI && !bjDateI.value) bjDateI.value = bjTodayStr();
    function syncFilters() {
      DAY = bjDateI ? bjDateI.value : '';
      TOD = (bjHourS && bjHourS.value !== 'any') ? parseInt(bjHourS.value, 10) : 'any';
      renderRows();
    }
    if (bjDateI) bjDateI.addEventListener('change', syncFilters);
    if (bjHourS) bjHourS.addEventListener('change', syncFilters);
  }

  if (window.MutationObserver) {
    new MutationObserver(function (mutations) {
      for (var mi = 0; mi < mutations.length; mi++) {
        if (mutations[mi].attributeName === 'class') { renderRows(); break; }
      }
    }).observe(document.body, { attributes: true, attributeFilter: ['class'] });
  }

  renderRows();
  tick();
  setInterval(tick, 1000);
  setInterval(renderRows, 30000);
})();
