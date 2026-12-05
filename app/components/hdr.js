/* BusJatri unified header controller - 2026-10-05 Phase 1
   Supports both legacy header id casing variants during migration.

   
   One language switch + one theme switch, wired the same way on every page.

   Before this, each page family shipped its own header wiring: inline
   setLang()/toggleTheme() handlers on some pages, js/seo-page.js on others,
   and a second "bjThemeBtn" theme button on ~2,900 pages that used a
   different localStorage key and could disagree with the first one.

   This file is the single controller. It is defensive:
     - it clears any legacy .onclick on the three controls before adding its
       own listener, so an older handler cannot double-fire;
     - it marks each click event as handled, so a second listener on the same
       element (e.g. seo-page.js on legacy pages) cannot toggle twice - while
       two different buttons clicked in quick succession still both work;
     - it persists to both the old and new storage keys so a visitor's
       saved preference carries over.
*/
(function () {
  'use strict';
  if (window.__bjHdrCtl) return;
  window.__bjHdrCtl = true;

  var SUN = '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4.2"/><path d="M12 2.5v2.2M12 19.3v2.2M2.5 12h2.2M19.3 12h2.2M5.1 5.1l1.6 1.6M17.3 17.3l1.6 1.6M18.9 5.1l-1.6 1.6M6.7 17.3l-1.6 1.6"/></svg>';
  var MOON = '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20.5 14.5A8.5 8.5 0 1 1 9.5 3.5a7 7 0 0 0 11 11z"/></svg>';

  function read(key) {
    try { return localStorage.getItem(key); } catch (e) { return null; }
  }
  function write(key, val) {
    try { localStorage.setItem(key, val); } catch (e) {}
  }

  function applyTheme(dark) {
    document.body.classList.toggle('dark', dark);
    document.documentElement.setAttribute('data-theme', dark ? 'dark' : 'light');
    var b = document.getElementById('themeBtn');
    if (b) b.innerHTML = dark ? SUN : MOON;
    write('bj-theme', dark ? 'dark' : 'light');
    write('seo-theme', dark ? 'dark' : 'light');
  }

  function applyLang(bn) {
    if (window.BJLang) {
      window.BJLang.setLang(bn ? 'bn' : 'en');
      return;
    }
    document.body.classList.toggle('lang-bn', bn);
    var en = firstById(['langEn', 'langEN']);
    var bnBtn = firstById(['langBn', 'langBN']);
    if (en) {
      en.classList.toggle('on', !bn);
      en.style.background = bn ? 'transparent' : 'var(--amber-soft,#f6e7c6)';
    }
    if (bnBtn) {
      bnBtn.classList.toggle('on', bn);
      bnBtn.style.background = bn ? 'var(--amber-soft,#f6e7c6)' : 'transparent';
    }
    var lang = bn ? 'bn' : 'en';
    write('bj-lang', lang);
    write('seo-lang', lang);
    try { document.dispatchEvent(new CustomEvent('bj:langchange', { detail: { lang: lang } })); } catch (e) {}
  }

  var IDS = ['themeBtn', 'langEn', 'langBn', 'langEN', 'langBN'];
  function firstById(ids) {
    for (var i = 0; i < ids.length; i++) {
      var el = document.getElementById(ids[i]);
      if (el) return el;
    }
    return null;
  }

  /* Some legacy pages load js/seo-page.js, which assigns .onclick to these
     same ids. Clear any handler set by another script so only this
     controller acts - re-checked shortly after load, because that script
     may wire them after we do. */
  function neutralise() {
    for (var i = 0; i < IDS.length; i++) {
      var el = document.getElementById(IDS[i]);
      if (el) el.onclick = null;
    }
  }

  function wire(id, fn) {
    var el = document.getElementById(id);
    if (!el) return;
    el.onclick = null;                      // drop any legacy inline handler
    el.addEventListener('click', function (ev) {
      if (ev.__bjHdrHandled) return;        // another listener already acted on THIS click
      ev.__bjHdrHandled = true;
      ev.preventDefault();
      fn();
    });
  }

  var started = false;
  function init() {
    if (started) return;
    started = true;
    var t = read('bj-theme') || read('seo-theme');
    if (t === 'dark') applyTheme(true);
    else if (t === 'light') applyTheme(false);
    else if (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) applyTheme(true);
    else applyTheme(false);

    applyLang(read('bj-lang') === 'bn' || read('seo-lang') === 'bn');

    wire('themeBtn', function () { applyTheme(!document.body.classList.contains('dark')); });
    wire(firstById(['langEn', 'langEN']) ? firstById(['langEn', 'langEN']).id : 'langEn', function () { applyLang(false); });
    wire(firstById(['langBn', 'langBN']) ? firstById(['langBn', 'langBN']).id : 'langBn', function () { applyLang(true); });

    neutralise();
    setTimeout(neutralise, 0);
    setTimeout(neutralise, 300);
    enhanceRoutePage();
  }

  function enhanceRoutePage() {
    var main = document.querySelector('main.seo-main');
    if (!main) return;
    var rows = Array.prototype.slice.call(main.querySelectorAll('.bus-row'));
    if (rows.length < 2) return;
    var sec = rows[0].parentElement;
    if (!sec || sec.dataset.bjEnhanced) return;
    sec.dataset.bjEnhanced = '1';

    /* Wrap rows in desktop 2-column grid only when rows aren't split by day-group headings */
    var hasGroups = !!sec.querySelector('.day-group, div[style*="letter-spacing"]');
    if (rows.length >= 4 && !hasGroups && !sec.querySelector('.bus-row-grid')) {
      var grid = document.createElement('div');
      grid.className = 'bus-row-grid';
      sec.insertBefore(grid, rows[0]);
      rows.forEach(function (r) { grid.appendChild(r); });
    }

    function parseRowMin(r) {
      var dt = r.querySelector('.dep-t') || r.querySelector('.dep');
      if (!dt) return null;
      var m = /(\d{1,2}):(\d{2})\s*(AM|PM)/i.exec(dt.textContent || '');
      if (!m) return null;
      var h = parseInt(m[1], 10), mi = parseInt(m[2], 10), ap = m[3].toUpperCase();
      if (ap === 'PM' && h < 12) h += 12;
      if (ap === 'AM' && h === 12) h = 0;
      return h * 60 + mi;
    }

    var istStr = new Date().toLocaleTimeString('en-GB', { timeZone: 'Asia/Kolkata', hour: '2-digit', minute: '2-digit', hour12: false });
    var p = istStr.split(':');
    var nowM = (parseInt(p[0], 10) || 0) * 60 + (parseInt(p[1], 10) || 0);

    var bestRow = null, bestDiff = 9999, bestTimeTxt = '';
    var hasGovt = false, hasAc = false, hasMorn = false, hasEve = false;
    rows.forEach(function (r) {
      var txt = (r.textContent || '').toUpperCase();
      var m = parseRowMin(r);
      var isG = !!r.querySelector('.badge-gov,.badge-govt');
      var isA = !!r.querySelector('.badge-ac') || (txt.indexOf(' AC') > -1 && txt.indexOf('NON AC') === -1 && txt.indexOf('NON-AC') === -1);
      r.dataset.bjGovt = isG ? '1' : '0';
      r.dataset.bjAc = isA ? '1' : '0';
      if (isG) hasGovt = true;
      if (isA) hasAc = true;
      if (m != null) {
        r.dataset.bjMin = String(m);
        if (m < 720) hasMorn = true; else hasEve = true;
        var diff = m >= nowM ? m - nowM : (m + 1440 - nowM);
        if (diff < bestDiff) {
          bestDiff = diff;
          bestRow = r;
          var dtEl = r.querySelector('.dep-t') || r.querySelector('.dep');
          bestTimeTxt = dtEl ? (dtEl.childNodes[0] ? dtEl.childNodes[0].textContent : dtEl.textContent).trim() : '';
        }
      }
    });

    if (bestRow) bestRow.classList.add('bj-next-row');

    var tools = document.createElement('div');
    tools.className = 'bj-route-tools';
    if (bestRow && bestTimeTxt) {
      var np = document.createElement('div');
      np.className = 'bj-next-pill';
      var hrs = Math.floor(bestDiff / 60), mins = bestDiff % 60;
      var inTxt = bestDiff === 0 ? 'now' : (hrs ? hrs + 'h ' + mins + 'm' : mins + 'm');
      np.innerHTML = '<span class="label-en">Next bus: ' + bestTimeTxt + ' (in ' + inTxt + ')</span>' +
                     '<span class="label-bn">পরবর্তী বাস: ' + bestTimeTxt + '</span>';
      tools.appendChild(np);
    }

    var filters = [['all', 'All', 'সব']];
    if (hasGovt) filters.push(['govt', 'Govt', 'সরকারি']);
    if (hasAc) filters.push(['ac', 'AC', 'এসি']);
    if (hasMorn && hasEve) {
      filters.push(['morn', 'Morning', 'সকাল']);
      filters.push(['eve', 'Afternoon / Night', 'বিকাল / রাত']);
    }
    if (filters.length > 1) {
      var bar = document.createElement('div');
      bar.className = 'bj-filter-bar';
      filters.forEach(function (f, idx) {
        var btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'bj-fchip' + (idx === 0 ? ' on' : '');
        btn.innerHTML = '<span class="label-en">' + f[1] + '</span><span class="label-bn">' + f[2] + '</span>';
        btn.addEventListener('click', function () {
          bar.querySelectorAll('.bj-fchip').forEach(function (x) { x.classList.remove('on'); });
          btn.classList.add('on');
          rows.forEach(function (r) {
            r.classList.remove('cut');
            var ok = true;
            if (f[0] === 'govt') ok = r.dataset.bjGovt === '1';
            else if (f[0] === 'ac') ok = r.dataset.bjAc === '1';
            else if (f[0] === 'morn') ok = r.dataset.bjMin != null && parseInt(r.dataset.bjMin, 10) < 720;
            else if (f[0] === 'eve') ok = r.dataset.bjMin != null && parseInt(r.dataset.bjMin, 10) >= 720;
            r.classList.toggle('bj-hidden', !ok);
          });
          var sm = sec.querySelector('.see-more-btn');
          if (sm) sm.style.display = f[0] === 'all' ? '' : 'none';
        });
        bar.appendChild(btn);
      });
      tools.appendChild(bar);
    }

    if (tools.childNodes.length) {
      var anchor = sec.querySelector('.bus-row-grid') || rows[0];
      sec.insertBefore(tools, anchor);
    }
  }

  function boot() {
    if (window.BJLang) {
      if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
      else init();
      return;
    }
    /* Legacy/generated pages may not yet include lang.js. Load the same
       central controller relative to this hdr.js path so old page families
       converge on one language system without another per-page map. */
    var cur = document.currentScript;
    var src = cur && cur.src ? cur.src : '';
    var langSrc = src ? src.replace(/hdr\\.js(?:\\?[^#]*)?(?:#.*)?$/, 'lang.js?v=lang20261005c') : 'lang.js?v=lang20261005c';
    var s = document.createElement('script');
    s.src = langSrc;
    s.onload = function () {
      if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
      else init();
    };
    s.onerror = function () {
      if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
      else init();
    };
    document.head.appendChild(s);
  }
  boot();
})();
