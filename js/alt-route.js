/* ============================================================
   BusJatri — Alternative Route finder (v1, 2026-09-22)
   ------------------------------------------------------------
   1-change journey suggestions for route searches
   (#/search?from=X&to=Y). Wraps renderSearch; must load AFTER
   stop-search-all.js.

   Trigger A - no direct bus found: alternatives appear below the
   empty state (no more dead end).
   Trigger B - next direct departure is > 3 hours away: amber note
   + alternatives below the results list.

   Everything is computed client-side from the compact index that
   search already loads (BUSES). No new data file, no server, no
   new pages. Untimed legs are skipped - times are never invented.
   ============================================================ */
(function () {
  'use strict';
  if (window.__bjAltRouteV1) return;
  window.__bjAltRouteV1 = true;
  if (typeof renderSearch !== 'function' || typeof BUSES === 'undefined') return;
  var prevRender = renderSearch;
  var hubCache = {}; /* slug(to) -> {deliverers, hubIndex}; 2026-09-30 perf */
  window.__BJ_SEARCH_CACHE = window.__BJ_SEARCH_CACHE || {};
  window.__BJ_SEARCH_CACHE_TS = window.__BJ_SEARCH_CACHE_TS || {};
  window.__BJ_SEARCH_CARDS = window.__BJ_SEARCH_CARDS || {};
  window.__BJ_SEARCH_FNS = window.__BJ_SEARCH_FNS || {};
  window.__BJ_SEARCH_SCROLL = window.__BJ_SEARCH_SCROLL || {};

  renderSearch = async function (el) {
    var curHash = location.hash;
    var cachedTs = window.__BJ_SEARCH_CACHE_TS[curHash] || 0;
    if (window.__BJ_SEARCH_CACHE[curHash] && (Date.now() - cachedTs < 60000)) {
      el.innerHTML = window.__BJ_SEARCH_CACHE[curHash];
      var cMeta = window.__BJ_SEARCH_CARDS[curHash];
      if (cMeta) {
        window.__bjCards = cMeta.cards || null;
        window.__bjShown = cMeta.shown || 0;
      }
      var fMeta = window.__BJ_SEARCH_FNS[curHash];
      if (fMeta) {
        window.bjSearchFilter = fMeta.filter;
        window.bjSeeMore = fMeta.more;
      }
      if (typeof window.bjBindSuggestForms === 'function') window.bjBindSuggestForms(el);
      var savedY = window.__BJ_SEARCH_SCROLL[curHash] || 0;
      setTimeout(function () { window.scrollTo(0, savedY); }, 10);
      return;
    }
    await prevRender(el);
    /* Let browser paint direct results immediately before running 1-change fallback */
    if (typeof window !== 'undefined' && typeof window.requestAnimationFrame === 'function' && !window.__BJ_SYNC_SEARCH) {
      await new Promise(function (r) { setTimeout(r, 0); });
      if (location.hash !== curHash) return;
    }
    try { mount(el); } catch (e) { /* never break search */ }
    var cKeys = Object.keys(window.__BJ_SEARCH_CACHE);
    if (cKeys.length >= 8 && !window.__BJ_SEARCH_CACHE[curHash]) {
      var oldK = cKeys[0];
      delete window.__BJ_SEARCH_CACHE[oldK];
      delete window.__BJ_SEARCH_CACHE_TS[oldK];
      delete window.__BJ_SEARCH_CARDS[oldK];
      delete window.__BJ_SEARCH_FNS[oldK];
    }
    window.__BJ_SEARCH_CACHE[curHash] = el.innerHTML;
    window.__BJ_SEARCH_CACHE_TS[curHash] = Date.now();
    window.__BJ_SEARCH_CARDS[curHash] = { cards: window.__bjCards || null, shown: window.__bjShown || 0 };
    window.__BJ_SEARCH_FNS[curHash] = { filter: window.bjSearchFilter, more: window.bjSeeMore };
  };

  /* Save scroll position when clicking into a bus detail from search */
  document.addEventListener('click', function (e) {
    var card = e.target && e.target.closest && e.target.closest('.result-item, .bus-row, .rc, .bus-card');
    if (card && location.hash.indexOf('#/search') === 0) {
      window.__BJ_SEARCH_SCROLL[location.hash] = window.scrollY || window.pageYOffset || 0;
    }
  }, { capture: true, passive: true });

  /* ---- helpers (same semantics as stop-search-all.js closures) ---- */
  function posIn(b, q) {
    if (placeMatches(b.origin, q)) return 0;
    var sts = b.stoppages || [];
    for (var i = 0; i < sts.length; i++) if (placeMatches(sts[i].name, q)) return i + 1;
    if (placeMatches(b.destination, q)) return sts.length + 2;
    return -1;
  }
  function fromStop(s, dir) {
    if (!s) return null;
    if (dir === 'up') { if (s.um != null) return s.um || null; return parseTime(s.up_time); }
    if (s.dm != null) return s.dm || null;
    return parseTime(s.down_time);
  }
  function stopAt(b, pos, dir) {
    var sts = b.stoppages || [];
    if (pos === 0) return dir === 'up' ? parseTime(b.departure_time) : fromStop(sts.length ? sts[0] : null, 'down');
    if (pos >= 1 && pos <= sts.length) return fromStop(sts[pos - 1], dir);
    if (pos === sts.length + 2) return dir === 'up' ? parseTime(b.arrival_time) : fromStop(sts.length ? sts[sts.length - 1] : null, 'down');
    return null;
  }
  function posName(b, pos) {
    var sts = b.stoppages || [];
    if (pos === 0) return b.origin;
    if (pos >= 1 && pos <= sts.length) return sts[pos - 1].name;
    if (pos === sts.length + 2) return b.destination;
    return null;
  }
  function bnNum(n) { return String(n).replace(/[0-9]/g, function (d) { return '০১২৩৪৫৬৭৮৯'[+d]; }); }
  function durTxt(min) {
    var h = Math.floor(min / 60), m = Math.round(min % 60);
    return (h ? h + 'h ' : '') + m + 'm';
  }
  function durTxtBn(min) {
    var h = Math.floor(min / 60), m = Math.round(min % 60);
    return (h ? bnNum(h) + ' ঘণ্টা ' : '') + (m ? bnNum(m) + ' মিনিট' : (h ? '' : '—'));
  }

  /* ---- core: find 1-change options from -> to ---- */
  function findAlt(from, to, now, maxWait, maxTotal) {
    maxWait = maxWait || 90; maxTotal = maxTotal || 480;
    var toBuses = (typeof bjFindCandidateBuses === 'function') ? bjFindCandidateBuses(to) : Object.values(BUSES);
    var fromBuses = (typeof bjFindCandidateBuses === 'function') ? bjFindCandidateBuses(from) : Object.values(BUSES);
    var i, b, p;

    /* deliverers + hub index: depend only on `to` — cached per session (2026-09-30) */
    var hubCacheKey = slug(to);
    var HC = hubCache[hubCacheKey];
    if (!HC) {
      /* deliverers: buses that can reach `to` (boarded somewhere before) */
      var deliverers = [];
      for (i = 0; i < toBuses.length; i++) {
        b = toBuses[i];
        if (!b.stoppages && b.sx && window.DATA && DATA.sn) {
          b.stoppages = b.sx.map(function (x, k) { return { name: DATA.sn[x] || '', um: (b.ux && b.ux[k]) || 0, dm: (b.dx && b.dx[k]) || 0 }; });
        }
        if (b.stoppages && b.stoppages.length) {
          var t = posIn(b, to);
          if (t >= 1 && posIn(b, from) < 0) deliverers.push({ b: b, tPos: t });
        }
      }

      /* hub index: hub slug -> deliverer board points */
      var hubIndex = {};
      for (i = 0; i < deliverers.length; i++) {
        var d = deliverers[i];
        var maxPos = (d.b.stoppages || []).length + 2;
        for (p = 0; p <= maxPos; p++) {
          if (p === (d.b.stoppages || []).length + 1) continue; /* unreachable pos */
          if (p === d.tPos) continue;
          var nm = posName(d.b, p);
          if (!nm) continue;
          var key = slug(nm);
          if (!hubIndex[key]) hubIndex[key] = [];
          hubIndex[key].push({ b: d.b, tPos: d.tPos, hPos: p });
        }
      }
      HC = hubCache[hubCacheKey] = { deliverers: deliverers, hubIndex: hubIndex };
    }

    var options = [];
    var best = {}; /* key -> option, keep earliest arrival */
    for (i = 0; i < fromBuses.length; i++) {
      var b1 = fromBuses[i];
      var fPos = posIn(b1, from);
      if (fPos < 0 || posIn(b1, to) >= 0) continue;
      if (!b1.stoppages) continue;
      var depFrom1 = stopAt(b1, fPos, 'up');
      if (depFrom1 == null) continue;
      var lastHubPos = b1.stoppages.length + 2;
      for (var hp = fPos + 1; hp <= lastHubPos; hp++) {
        var hub = posName(b1, hp);
        if (!hub) continue;
        var cands = HC.hubIndex[slug(hub)];
        if (!cands) continue;
        if (placeMatches(hub, from) || placeMatches(hub, to)) continue;
        var arrHub1 = stopAt(b1, hp, 'up');
        if (arrHub1 == null) continue;
        var arr1 = arrHub1; if (arr1 < depFrom1) arr1 += 1440;
        for (var c = 0; c < cands.length; c++) {
          var e = cands[c], b2 = e.b;
          if (b2 === b1 || b2.id === b1.id) continue;
          var brd2, arr2;
          if (e.hPos < e.tPos) { brd2 = stopAt(b2, e.hPos, 'up'); arr2 = stopAt(b2, e.tPos, 'up'); }
          else { brd2 = stopAt(b2, e.hPos, 'down'); arr2 = stopAt(b2, e.tPos, 'down'); }
          if (brd2 == null || arr2 == null) continue;
          var b2n = brd2; while (b2n < arr1 + 5) b2n += 1440;
          var wait = b2n - arr1;
      /* 2026-09-28 sanity: a >90 min changeover or >8 h door-to-door is a
         worse plan than waiting for the next direct bus — don't offer it. */
      if (wait < 5 || wait > maxWait) continue;
      var a2n = arr2; while (a2n <= b2n) a2n += 1440;
      var start = depFrom1; if (start < now - 15) { start += 1440; arr1 += 1440; b2n += 1440; a2n += 1440; }
      if (a2n - start > maxTotal) continue;
          var okey = slug(hub) + '|' + b1.id + '|' + b2.id;
          var opt = { b1: b1, b2: b2, hub: hub, depFrom: start, arrHub: arr1, boardHub: b2n, arriveTo: a2n, wait: wait, arrivalRel: a2n - now };
          if (!best[okey] || opt.arrivalRel < best[okey].arrivalRel) best[okey] = opt;
        }
      }
    }

    /* best option per hub, then top 3 hubs by earliest arrival */
    var perHub = {};
    Object.keys(best).forEach(function (k) {
      var o = best[k], hk = slug(o.hub);
      if (!perHub[hk] || o.arrivalRel < perHub[hk].arrivalRel) perHub[hk] = o;
    });
    Object.keys(perHub).forEach(function (k) { options.push(perHub[k]); });
    options.sort(function (x, y) { return x.arrivalRel - y.arrivalRel; });
    return options.slice(0, 3);
  }

  /* ---- rendering ---- */
  function optCard(o, n) {
    var b1 = o.b1, b2 = o.b2;
    function leg(b, fromLbl, toLbl, depMin, pillNote) {
      return '<div class="result-item rc" style="--i:0;margin:0" onclick="location.hash=\'#/bus/' + encodeURIComponent(b.id) + '\'">' +
        '<div class="ri-main">' +
        '<div class="name">' + esc(b.bus_name) + ' ' + busTypeBadge(b.bus_type) + '</div>' +
        '<div class="route">' + esc(pn(dispName(fromLbl, b.operator))) + ' <span class="rarr">→</span> ' + esc(pn(dispName(toLbl, b.operator))) + '</div>' +
        '<div style="font-size:12px;color:var(--amber);font-weight:600;margin-top:2px"><span class="label-en">' + pillNote.en + '</span><span class="label-bn">' + pillNote.bn + '</span></div>' +
        '</div>' +
        '<span class="time-pill">' + icon('clock') + ' <span class="label-en">' + fmtTime(depMin) + '</span><span class="label-bn">' + bnTime(depMin) + '</span></span></div>';
    }
    return '<div style="margin:0 0 14px;border:1.5px solid var(--line,rgba(33,28,22,.13));border-radius:14px;padding:12px;background:var(--surface,#fffcf4)">' +
      '<div style="display:flex;align-items:center;gap:8px;margin-bottom:10px;font-size:12px;color:var(--ink-dim,#665)">' +
      '<span style="background:rgba(46,125,50,.09);color:#2e7d32;border-radius:99px;padding:2px 10px;font-weight:700;white-space:nowrap"><span class="label-en">Route ' + n + ' · via </span><span class="label-bn">রুট ' + bnNum(n) + ' · </span>' + esc(pn(dispName(o.hub, o.b1.operator))) + '</span>' +
      '<span class="label-en">1 change</span><span class="label-bn">১ বার বাস বদল</span></div>' +
      leg(b1, o.fromLbl, o.hub, o.depFrom, { en: 'arrives ' + esc(pn(dispName(o.hub, o.b1.operator))) + ' ' + fmtTime(o.arrHub % 1440), bn: esc(pn(dispName(o.hub, o.b1.operator))) + ' পৌঁছায় ' + bnTime(o.arrHub) }) +
      '<div style="display:flex;align-items:center;gap:10px;margin:8px 0;padding:8px 12px;border-radius:10px;background:rgba(46,125,50,.08)">' +
      '<span style="color:#2e7d32;font-weight:800;line-height:1">⇅</span>' +
      '<span style="flex:1;min-width:0;font-size:12.5px;color:#2e7d32;font-weight:600"><span class="label-en">Change at </span><span class="label-bn">বাস বদলান: </span>' + esc(pn(dispName(o.hub, o.b2.operator))) + '</span>' +
      '<span style="font-size:11px;color:#2e7d32;border:1px solid rgba(46,125,50,.35);border-radius:99px;padding:1px 8px;white-space:nowrap;margin-left:6px">'+'<span class="label-en">' + o.wait + ' min wait</span><span class="label-bn">' + bnNum(o.wait) + ' মিনিট অপেক্ষা</span></span></div>' +
      leg(b2, o.hub, o.toLbl, o.boardHub % 1440, { en: 'arrives ' + esc(pn(o.toLbl)) + ' ' + fmtTime(o.arriveTo % 1440), bn: esc(pn(o.toLbl)) + ' পৌঁছায় ' + bnTime(o.arriveTo) }) +
      '<div style="font-size:11.5px;color:var(--ink-dim,#665);margin-top:8px;text-align:right"><span class="label-en">Total: <b>' + fmtTime(o.depFrom % 1440) + ' → ' + fmtTime(o.arriveTo % 1440) + ' · ' + durTxt(o.arriveTo - o.depFrom) + '</b></span><span class="label-bn">মোট যাত্রা: <b>' + bnTime(o.depFrom) + ' → ' + bnTime(o.arriveTo) + ' · ' + durTxtBn(o.arriveTo - o.depFrom) + '</b></span></div>' +
      '</div>';
  }
  function bnTime(min) {
    var t = fmtTime(min % 1440);
    return t.replace(/[0-9]/g, function (d) { return '০১২৩৪৫৬৭৮৯'[+d]; });
  }

  function sectionHtml(opts, mode, gapHrs, fromLbl, toLbl) {
    var head, note;
    if (mode === 'A') {
      head = '<span class="label-en">Alternative route · 1 change</span><span class="label-bn">বিকল্প পথ · ১ বার বাস বদল</span>';
      note = '<span class="label-en">No direct bus on this route — but you can get there with one bus change:</span><span class="label-bn">এই পথে সরাসরি কোনো বাস নেই — কিন্তু এক বার বাস বদলে যাওয়া যায়:</span>';
    } else if (mode === 'AR') {
      head = '<span class="label-en">Alternative route · 1 change (longer wait)</span><span class="label-bn">বিকল্প পথ · ১ বার বাস বদল</span>';
      note = '<span class="label-en">No direct bus, and no quick connection either — these options need a longer wait at the change point, but they still get you there:</span><span class="label-bn">সরাসরি বাস নেই, দ্রুত বদলও নেই — এই পথগুলোতে বদলের জায়গায় একটু বেশি অপেক্ষা লাগবে, কিন্তু পৌঁছানো যাবে:</span>';
    } else {
      head = '<span class="label-en">Alternative route · 1 change</span><span class="label-bn">বিকল্প পথ · ১ বার বাস বদল</span>';
      note = '<span class="label-en">The next direct bus is about <b>' + gapHrs + 'h away</b> — these routes may get you there sooner:</span><span class="label-bn">পরের সরাসরি বাস প্রায় <b>' + bnNum(gapHrs) + ' ঘণ্টা পরে</b> — এই পথগুলোতে আগে পৌঁছানো যেতে পারে:</span>';
    }
    var sugHtml = (typeof window.bjBuildSuggestHtml === 'function')
      ? window.bjBuildSuggestHtml({ route: fromLbl + ' → ' + toLbl })
      : '';
    return '<div id="bj-alt-route" style="margin:26px 0 4px;border-top:1.5px dashed var(--line,rgba(33,28,22,.13));padding-top:18px">' +
      '<h3 style="font-size:15px;font-weight:800;margin:0 0 4px;color:var(--ink)">' + head + '</h3>' +
      '<p style="font-size:12.5px;color:var(--ink-dim,#665);margin:0 0 14px;line-height:1.5">' + note + '</p>' +
      opts.map(function (o, i) { o.fromLbl = fromLbl; o.toLbl = toLbl; return optCard(o, i + 1); }).join('') +
      (mode !== 'B' ? sugHtml : '') +
      '</div>';
  }

  var SPA_STAY_HUBS = {
    'digha': ['Digha & New Digha', 'দিঘা ও নিউ দিঘা', 'digha', 'img/places/digha.webp', 1],
    'new digha': ['New Digha', 'নিউ দিঘা', 'digha', 'img/places/digha.webp', 1],
    'mandarmani': ['Mandarmani', 'মন্দারমণি', 'mandarmani', 'img/places/mandarmani.webp', 1],
    'tajpur': ['Tajpur & Mandarmani', 'তাজপুর ও মন্দারমণি', 'tajpur', 'img/places/mandarmani.webp', 1],
    'darjeeling': ['Darjeeling Hills', 'দার্জিলিং', 'darjeeling', 'img/places/darjeeling.webp', 1],
    'kalimpong': ['Kalimpong', 'কালিম্পং', 'kalimpong', 'img/places/darjeeling.webp', 1],
    'mirik': ['Mirik', 'মিরিক', 'mirik', 'img/places/darjeeling.webp', 1],
    'siliguri': ['Siliguri & NJP', 'শিলিগুড়ি ও এনজেপি', 'siliguri', 'img/places/darjeeling.webp', 0],
    'cooch behar': ['Cooch Behar', 'কোচবিহার', 'cooch-behar', 'img/places/cooch-behar.webp', 1],
    'malda': ['Malda', 'মালদা', 'malda', 'img/places/malda.webp', 0],
    'tarapith': ['Tarapith & Rampurhat', 'তারাপীঠ', 'tarapith', 'img/places/tarapith.webp', 1],
    'bolpur': ['Bolpur Santiniketan', 'বোলপুর শান্তিনিকেতন', 'bolpur', 'img/places/bolpur.webp', 1],
    'santiniketan': ['Santiniketan', 'শান্তিনিকেতন', 'santiniketan', 'img/places/bolpur.webp', 1],
    'mayapur': ['Mayapur & Nabadwip', 'মায়াপুর ও নবদ্বীপ', 'mayapur', 'img/places/mayapur.webp', 1],
    'berhampore': ['Berhampore', 'বহরমপুর', 'berhampore', 'img/places/berhampore.webp', 0],
    'bishnupur': ['Bishnupur', 'বিষ্ণুপুর', 'bishnupur', 'img/places/bishnupur.webp', 1],
    'mukutmanipur': ['Mukutmanipur', 'মুকুটমণিপুর', 'mukutmanipur', 'img/places/mukutmanipur.webp', 1],
    'bankura': ['Bankura', 'বাঁকুড়া', 'bankura', 'img/places/bankura.webp', 0],
    'purulia': ['Purulia & Ajodhya', 'পুরুলিয়া ও অযোধ্যা', 'purulia', 'img/places/purulia.webp', 1],
    'jhargram': ['Jhargram', 'ঝাড়গ্রাম', 'jhargram', 'img/places/jhargram.webp', 1],
    'kolkata': ['Kolkata', 'কলকাতা', 'kolkata', 'img/places/kolkata.webp', 0],
    'esplanade': ['Esplanade, Kolkata', 'ধর্মতলা, কলকাতা', 'kolkata', 'img/places/kolkata.webp', 0],
    'howrah': ['Howrah & Kolkata', 'হাওড়া ও কলকাতা', 'howrah', 'img/places/howrah.webp', 0],
    'karunamoyee': ['Salt Lake Karunamoyee', 'করুণাময়ী', 'karunamoyee', 'img/places/karunamoyee.webp', 0],
    'barasat': ['Barasat', 'বারাসাত', 'barasat', 'img/places/barasat.webp', 0],
    'airport': ['Kolkata Airport', 'এয়ারপোর্ট', 'airport', 'img/places/airport-newtown.webp', 0],
    'arambagh': ['Arambagh', 'আরামবাগ', 'arambagh', 'img/places/arambagh.webp', 0],
    'durgapur': ['Durgapur', 'দুর্গাপুর', 'durgapur', 'img/places/durgapur.webp', 0],
    'asansol': ['Asansol', 'আসানসোল', 'asansol', 'img/places/durgapur.webp', 0],
    'bardhaman': ['Bardhaman', 'বর্ধমান', 'bardhaman', 'img/partners/stay-banner.webp', 0],
    'haldia': ['Haldia', 'হলদিয়া', 'haldia', 'img/partners/stay-banner.webp', 0],
    'bakkhali': ['Bakkhali', 'বকখালি', 'bakkhali', 'img/partners/stay-banner.webp', 1]
  };
  var SPA_ALIASES = {
    'dharamtala': 'esplanade', 'dharmatala': 'esplanade', 'babughat': 'esplanade',
    'calcutta': 'kolkata', 'kolkata esplanade': 'esplanade', 'esplanade kolkata': 'esplanade',
    'esplanade dharamtala': 'esplanade', 'burdwan': 'bardhaman', 'baharampur': 'berhampore',
    'shantiniketan': 'santiniketan', 'new town': 'airport', 'tenzing norgay': 'siliguri', 'njp': 'siliguri'
  };
  function buildSpaStayHtml(toRaw, directList) {
    if (!directList || !directList.length) return '';
    var k = String(toRaw || '').toLowerCase().replace(/\([^)]*\)/g, ' ').replace(/\b(bus stand|terminus|stand|more)\b/g, ' ').replace(/\s+/g, ' ').trim();
    k = SPA_ALIASES[k] || k;
    var hub = SPA_STAY_HUBS[k];
    if (!hub) return '';
    var durs = [];
    for (var i = 0; i < directList.length && durs.length < 15; i++) {
      var r = directList[i];
      var t1 = stopAt(r.b, r.fi, r.dir), t2 = stopAt(r.b, r.ti, r.dir);
      if (t1 != null && t2 != null) {
        var d = t2 - t1; if (d < 0) d += 1440;
        if (d > 10 && d < 900) durs.push(d);
      }
    }
    var medDur = 0;
    if (durs.length) { durs.sort(function (a, b) { return a - b; }); medDur = durs[Math.floor(durs.length / 2)]; }
    if (medDur > 0 && medDur < 110) return '';
    if (!(medDur >= 150 || (hub[4] && (medDur === 0 || medDur >= 110)))) return '';
    var sub = 'bj-spa-' + hub[2];
    var goiUrl = 'https://linksredirect.com/?cid=343449&source=linkkit&url=https%3A%2F%2Fwww.goibibo.com%2Fhotels%2F&subId=' + encodeURIComponent(sub + '-goibibo');
    var mmtUrl = 'https://linksredirect.com/?cid=343449&source=linkkit&url=https%3A%2F%2Fwww.makemytrip.com%2Fhotels%2F&subId=' + encodeURIComponent(sub + '-mmt');
    return '<section class="bj-stay-card" aria-label="Travel Stay Partners">' +
      '<div class="bj-stay-hero">' +
      '<img class="bj-stay-hero-img" src="' + hub[3] + '" alt="Hotels and stays in ' + esc(hub[0]) + '" loading="lazy" decoding="async" width="720" height="405">' +
      '<div class="bj-stay-hero-top">' +
      '<span class="bj-stay-pill"><span class="label-en">Travel Stay Partners</span><span class="label-bn">ভ্রমণ ও হোটেল পার্টনার</span></span>' +
      '<span class="bj-stay-disc"><span class="label-en">Partner links</span><span class="label-bn">পার্টনার লিংক</span></span>' +
      '</div>' +
      '<div class="bj-stay-hero-copy">' +
      '<h3 class="bj-stay-title"><span class="label-en">Planning an overnight stay in ' + esc(hub[0]) + '?</span><span class="label-bn">' + esc(hub[1]) + ' রাতে থাকার প্ল্যান আছে?</span></h3>' +
      '<p class="bj-stay-sub"><span class="label-en">Compare verified hotels &amp; resorts on Goibibo and MakeMyTrip before you board.</span><span class="label-bn">বাসে ওঠার আগে গোইবিবো ও মেকমাইট্রিপে হোটেল রেট দেখে নিন।</span></p>' +
      '</div></div>' +
      '<div class="bj-stay-body"><div class="bj-stay-grid">' +
      '<a class="bj-stay-item" href="' + goiUrl + '" target="_blank" rel="sponsored nofollow noopener noreferrer">' +
      '<span class="bj-stay-logo-wrap"><img class="bj-stay-logo" src="img/partners/goibibo.png" alt="Goibibo" loading="lazy" decoding="async" width="68" height="24"></span>' +
      '<span class="bj-stay-copy"><strong>Goibibo Hotels</strong><span><span class="label-en">Verified stays, resorts &amp; lodges</span><span class="label-bn">যাচাই করা হোটেল ও রিসর্ট</span></span></span>' +
      '<span class="bj-stay-cta"><span class="label-en">Check Deals →</span><span class="label-bn">দাম দেখুন →</span></span></a>' +
      '<a class="bj-stay-item" href="' + mmtUrl + '" target="_blank" rel="sponsored nofollow noopener noreferrer">' +
      '<span class="bj-stay-logo-wrap"><img class="bj-stay-logo" src="img/partners/makemytrip.jpg" alt="MakeMyTrip" loading="lazy" decoding="async" width="68" height="24"></span>' +
      '<span class="bj-stay-copy"><strong>MakeMyTrip Hotels</strong><span><span class="label-en">Compare hotels &amp; guest houses</span><span class="label-bn">হোটেল ও গেস্ট হাউস বুকিং</span></span></span>' +
      '<span class="bj-stay-cta"><span class="label-en">Book Stay →</span><span class="label-bn">বুক করুন →</span></span></a>' +
      '</div></div></section>';
  }

  /* ---- mount: decide trigger + inject ---- */
  function mount(el) {
    var params = new URLSearchParams(location.hash.split('?')[1] || '');
    var from = (params.get('from') || '').toLowerCase().trim();
    var to = (params.get('to') || '').toLowerCase().trim();
    if (!from || !to) {
      if (typeof window.bjBindSuggestForms === 'function') window.bjBindSuggestForms(el);
      return;
    }
    if ((params.get('stop') || '').trim()) {
      if (typeof window.bjBindSuggestForms === 'function') window.bjBindSuggestForms(el);
      return;
    }
    var container = el.querySelector && el.querySelector('.container');
    if (!container) return;

    var now = minutesNow();
    var direct = [], directMeta = [], minRel = Infinity, nextB = null, nextDep = null;
    var buses = (typeof bjFindCandidateBuses === 'function')
      ? (function () { var ts = new Set(bjFindCandidateBuses(to)); return bjFindCandidateBuses(from).filter(function (b) { return ts.has(b); }); })()
      : Object.values(BUSES);
    for (var i = 0; i < buses.length; i++) {
      var b = buses[i];
      if (!b.stoppages && b.sx && window.DATA && DATA.sn) {
        b.stoppages = b.sx.map(function (x, k) { return { name: DATA.sn[x] || '', um: (b.ux && b.ux[k]) || 0, dm: (b.dx && b.dx[k]) || 0 }; });
      }
      if (!b.stoppages) continue;
      var fi = posIn(b, from), ti = posIn(b, to);
      if (fi < 0 || ti < 0 || fi === ti) continue;
      var dir = fi < ti ? 'up' : 'down';
      direct.push(b);
      directMeta.push({ b: b, fi: fi, ti: ti, dir: dir });
      var dm = stopAt(b, fi, dir);
      if (dm != null) { if (dm < now) dm += 1440; if (dm - now < minRel) { minRel = dm - now; nextB = b; nextDep = dm; } }
    }

    var footer = container.querySelector('p[style*="border-top"]') || container.lastElementChild;
    if (direct.length > 0 && !container.querySelector('.bj-stay-card')) {
      var stayHtml = buildSpaStayHtml(to, directMeta);
      if (stayHtml) {
        if (footer && footer !== container.firstElementChild) footer.insertAdjacentHTML('beforebegin', stayHtml);
        else container.insertAdjacentHTML('beforeend', stayHtml);
      }
    }

    var mode = null;
    if (!direct.length) mode = 'A';
    else if (minRel !== Infinity && minRel > 180) mode = 'B';
    if (!mode) return;

    var opts = findAlt(from, to, now);
    var relaxed = false;
    if (mode === 'A' && !opts.length) {
      /* 2026-09-30: no direct bus AND no quick 1-change — retry with relaxed
         caps (wait up to 3 h, door-to-door up to 12 h) before giving up. */
      opts = findAlt(from, to, now, 180, 720);
      relaxed = true;
    }
    var fromLbl = from.charAt(0).toUpperCase() + from.slice(1);
    var toLbl = to.charAt(0).toUpperCase() + to.slice(1);
    var gapHrs = Math.round(minRel / 60);
    var html = null;
    if (opts.length) {
      html = sectionHtml(opts, relaxed && mode === 'A' ? 'AR' : mode, gapHrs, fromLbl, toLbl);
    } else if (mode === 'B' && nextB && nextDep != null) {
      /* 2026-09-28: every 1-change option failed sanity (wait >90 min or
         total >8 h) — show the next direct bus instead of junk detours */
      /* 2026-09-30: place-name caution — West Bengal has more than one place
         called e.g. Mayapur / Bishnupur; a mid-route stop match may be the
         wrong one. Warn instead of advising blindly. */
      var AMBIG = ['mayapur', 'bishnupur'];
      var ambWhich = null;
      if (AMBIG.indexOf(to) !== -1) ambWhich = toLbl;
      else if (AMBIG.indexOf(from) !== -1) ambWhich = fromLbl;
      var caution = '';
      if (ambWhich) {
        caution = '<p style="font-size:12px;color:#8a5a00;background:rgba(184,121,31,.09);border:1px solid rgba(184,121,31,.25);border-radius:10px;padding:8px 12px;margin:10px 0 0;line-height:1.5"><span class="label-en">Heads-up: more than one place in West Bengal is called ' + esc(ambWhich) + '. This bus serves a stop with that name mid-route — please confirm it is the one you want before traveling.</span><span class="label-bn">সতর্কতা: পশ্চিমবঙ্গে একাধিক জায়গার নাম ' + esc(ambWhich) + '। এই বাস পথের মাঝে সেই নামের স্টপে থাকে — যাত্রার আগে নিশ্চিত হয়ে নিন এটি আপনার চাওয়া জায়গাই কি না।</span></p>';
      }
      html = '<div id="bj-alt-route" style="margin:26px 0 4px;border-top:1.5px dashed var(--line,rgba(33,28,22,.13));padding-top:18px">' +
        '<h3 style="font-size:15px;font-weight:800;margin:0 0 4px;color:var(--ink)"><span class="label-en">No quicker 1-change route</span><span class="label-bn">এত ভালো বদলে-যাওয়া পথ নেই</span></h3>' +
        '<p style="font-size:12.5px;color:var(--ink-dim,#665);margin:0;line-height:1.6"><span class="label-en">Every option with a change needs a long wait or a big detour. Next direct bus: <b>' + esc(nextB.bus_name) + '</b> at <b>' + fmtTime(nextDep % 1440) + '</b> — best to wait.</span><span class="label-bn">বাস বদলে গেলে দীর্ঘ অপেক্ষা বা বড় পথ লাগবে। পরের সরাসরি বাস: <b>' + esc(pn(nextB.bus_name)) + '</b>, <b>' + bnTime(nextDep) + '</b>-এ — অপেক্ষা করাই ভালো।</span></p>' + caution + '</div>';
    } else if (mode === 'A') {
      /* Route-wise dynamic fallback: suggest hubs actually connected to the matched stop instead of generic Kolkata stands */
      var candFn = (typeof bjFindCandidateBuses === 'function') ? bjFindCandidateBuses : null;
      var fromSeed = candFn ? candFn(from) : [];
      var toSeed = candFn ? candFn(to) : [];
      var topHubs = function (list, ex1, ex2, lim) {
        var counts = Object.create(null);
        var rawByKey = Object.create(null);
        for (var k = 0; k < list.length; k++) {
          var bs = list[k], seenK = Object.create(null);
          var addH = function (nm, w) {
            if (!nm || nm.length < 2) return;
            if ((typeof placeMatches === 'function') && (placeMatches(nm, ex1) || placeMatches(nm, ex2))) return;
            var key = slug(nm);
            if (!key || seenK[key]) return;
            seenK[key] = 1;
            counts[key] = (counts[key] || 0) + w;
            if (!rawByKey[key]) rawByKey[key] = nm;
          };
          addH(bs.origin, 3);
          addH(bs.destination, 3);
          if (bs.sx && window.DATA && DATA.sn) {
            for (var x = 0; x < bs.sx.length; x++) addH(DATA.sn[bs.sx[x]], 1);
          } else if (bs.stoppages) {
            for (var x2 = 0; x2 < bs.stoppages.length; x2++) addH(bs.stoppages[x2].name, 1);
          }
        }
        return Object.keys(counts).sort(function (a, b) { return counts[b] - counts[a]; })
          .slice(0, lim || 5).map(function (k) { return rawByKey[k]; });
      };
      var hasF = fromSeed.length > 0, hasT = toSeed.length > 0;
      var chips = [], ttlEn, ttlBn, msgEn, msgBn;
      var chipStyle = 'display:inline-flex;align-items:center;gap:4px;padding:6px 12px;border-radius:999px;border:1px solid var(--line,rgba(33,28,22,.16));background:var(--surface,#fffcf4);color:var(--ink,#211c16);font-size:12px;font-weight:700;text-decoration:none';
      if (hasF && !hasT) {
        ttlEn = 'No listed route to “' + esc(toLbl) + '” yet';
        ttlBn = '“' + esc(pn(toLbl)) + '” পর্যন্ত তালিকাভুক্ত বাস নেই';
        msgEn = 'We found buses from <b>' + esc(fromLbl) + '</b>, but “' + esc(toLbl) + '” is not in our stop list yet. Check routes to a nearby hub on this side:';
        msgBn = '<b>' + esc(pn(fromLbl)) + '</b> থেকে বাস পাওয়া গেছে, তবে “' + esc(pn(toLbl)) + '” স্টপ তালিকায় নেই। কাছের প্রধান স্ট্যান্ডগুলো দেখুন:';
        topHubs(fromSeed, from, to, 5).forEach(function (h) {
          chips.push('<a style="' + chipStyle + '" href="#/search?from=' + encodeURIComponent(fromLbl) + '&amp;to=' + encodeURIComponent(h) + '">' + esc(pn(fromLbl)) + ' → ' + esc(pn(h)) + '</a>');
        });
        chips.push('<a style="' + chipStyle + ';border-color:var(--amber,#b8791f);color:var(--amber-ink,#6b4610)" href="#/search?from=' + encodeURIComponent(fromLbl) + '"><span class="label-en">All ' + esc(fromLbl) + ' buses (' + fromSeed.length + ')</span><span class="label-bn">' + esc(pn(fromLbl)) + '-এর সব বাস (' + bnNum(fromSeed.length) + ')</span></a>');
      } else if (hasT && !hasF) {
        ttlEn = 'No listed route from “' + esc(fromLbl) + '” yet';
        ttlBn = '“' + esc(pn(fromLbl)) + '” থেকে তালিকাভুক্ত বাস নেই';
        msgEn = 'We found buses serving <b>' + esc(toLbl) + '</b>, but “' + esc(fromLbl) + '” is not in our stop list yet. Check routes from a nearby hub on this side:';
        msgBn = '<b>' + esc(pn(toLbl)) + '</b> রুটের বাস পাওয়া গেছে, তবে “' + esc(pn(fromLbl)) + '” স্টপ তালিকায় নেই। কাছের প্রধান স্ট্যান্ড থেকে খুঁজুন:';
        topHubs(toSeed, from, to, 5).forEach(function (h) {
          chips.push('<a style="' + chipStyle + '" href="#/search?from=' + encodeURIComponent(h) + '&amp;to=' + encodeURIComponent(toLbl) + '">' + esc(pn(h)) + ' → ' + esc(pn(toLbl)) + '</a>');
        });
        chips.push('<a style="' + chipStyle + ';border-color:var(--amber,#b8791f);color:var(--amber-ink,#6b4610)" href="#/search?stop=' + encodeURIComponent(toLbl) + '"><span class="label-en">All ' + esc(toLbl) + ' buses (' + toSeed.length + ')</span><span class="label-bn">' + esc(pn(toLbl)) + '-এর সব বাস (' + bnNum(toSeed.length) + ')</span></a>');
      } else {
        var fHubs = hasF ? topHubs(fromSeed, from, to, 3) : [];
        var tHubs = hasT ? topHubs(toSeed, from, to, 3) : [];
        ttlEn = 'No 1-change timetable connection found';
        ttlBn = '১-বার বদলের সময়সূচি-ভিত্তিক পথ পাওয়া যায়নি';
        msgEn = (fHubs.length || tHubs.length)
          ? 'No direct or timed 1-change bus pair was found between <b>' + esc(fromLbl) + '</b> and <b>' + esc(toLbl) + '</b>. Try a connected stand along your route:'
          : 'No direct or 1-change route matched <b>' + esc(fromLbl) + ' → ' + esc(toLbl) + '</b>. Try searching a single stop or nearby district headquarters.';
        msgBn = (fHubs.length || tHubs.length)
          ? '<b>' + esc(pn(fromLbl)) + '</b> ও <b>' + esc(pn(toLbl)) + '</b>-এর মধ্যে সরাসরি বা ১-বার বদলের সময়সূচি মেলেনি। এই রুটের কাছের বড় স্ট্যান্ড দেখুন:'
          : '<b>' + esc(pn(fromLbl)) + ' → ' + esc(pn(toLbl)) + '</b>-এর কোনো সরাসরি বা ১-বার বদল বাস মেলেনি। কাছের বড় স্ট্যান্ডের নাম লিখে আবার খুঁজুন।';
        fHubs.forEach(function (h) {
          chips.push('<a style="' + chipStyle + '" href="#/search?from=' + encodeURIComponent(fromLbl) + '&amp;to=' + encodeURIComponent(h) + '">' + esc(pn(fromLbl)) + ' → ' + esc(pn(h)) + '</a>');
        });
        tHubs.forEach(function (h) {
          chips.push('<a style="' + chipStyle + '" href="#/search?from=' + encodeURIComponent(h) + '&amp;to=' + encodeURIComponent(toLbl) + '">' + esc(pn(h)) + ' → ' + esc(pn(toLbl)) + '</a>');
        });
      }
      var chipRow = chips.length ? '<div style="display:flex;flex-wrap:wrap;gap:7px;margin-top:10px">' + chips.join('') + '</div>' : '';
      var viaLinks = [], viaSeen = Object.create(null);
      var addVia = function (nm, countScore) {
        if (!nm || countScore < 4) return;
        var vs = slug(nm);
        if (!vs || viaSeen[vs]) return;
        viaSeen[vs] = 1;
        viaLinks.push('<a style="' + chipStyle + ';border-color:color-mix(in srgb,var(--amber,#b8791f) 45%,transparent)" href="via/' + encodeURIComponent(vs) + '"><span class="label-en">Buses via ' + esc(nm) + ' &rarr;</span><span class="label-bn">' + esc(pn(nm)) + ' হয়ে বাস &rarr;</span></a>');
      };
      if (fromSeed.length >= 6) addVia(fromLbl, fromSeed.length);
      if (toSeed.length >= 6) addVia(toLbl, toSeed.length);
      var viaHubSeed = hasF ? topHubs(fromSeed, from, to, 3) : [];
      var viaHubSeedT = hasT ? topHubs(toSeed, from, to, 3) : [];
      viaHubSeed.concat(viaHubSeedT).slice(0, 4).forEach(function (h) { addVia(h, 6); });
      var viaRow = viaLinks.length
        ? '<div style="margin-top:12px"><div style="font-size:11.5px;font-weight:700;color:var(--ink-dim);text-transform:uppercase;letter-spacing:.05em;margin-bottom:6px"><span class="label-en">Stop-wise Passing Bus Boards (/via)</span><span class="label-bn">স্টপেজ-ভিত্তিক পাসিং বাস বোর্ড</span></div><div style="display:flex;flex-wrap:wrap;gap:7px">' + viaLinks.join('') + '</div></div>'
        : '';
      var sugEmpty = (typeof window.bjBuildSuggestHtml === 'function')
        ? window.bjBuildSuggestHtml({ route: fromLbl + ' → ' + toLbl })
        : '';
      html = '<div id="bj-alt-route" data-empty-fallback="1" style="margin:26px 0 4px;border-top:1.5px dashed var(--line,rgba(33,28,22,.13));padding-top:18px">' +
        '<h3 style="font-size:15px;font-weight:800;margin:0 0 4px;color:var(--ink)"><span class="label-en">' + ttlEn + '</span><span class="label-bn">' + ttlBn + '</span></h3>' +
        '<p style="font-size:12.5px;color:var(--ink-dim,#665);margin:0;line-height:1.6"><span class="label-en">' + msgEn + '</span><span class="label-bn">' + msgBn + '</span></p>' + chipRow + viaRow + sugEmpty + '</div>';
    }
    if (!html) return;

    var footer2 = container.querySelector('p[style*="border-top"]') || container.lastElementChild;
    if (footer2 && footer2 !== container.firstElementChild) footer2.insertAdjacentHTML('beforebegin', html);
    else container.insertAdjacentHTML('beforeend', html);
    if (typeof window.bjBindSuggestForms === 'function') window.bjBindSuggestForms(container);
  }
})();
