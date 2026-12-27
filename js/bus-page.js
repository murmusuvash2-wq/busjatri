/* BusJatri — Bus Detail Page redesign (overrides app.js renderBus)
   Loaded AFTER app.js so function redefinition takes effect at call time.
   Depends on globals from app.js: BUSES, STOPS, DATA, esc, pn, busTypeBadge, icon, loadWeather */
var COMMUNITY_TIME_KEY = 'busjatri-community-times-v1';
function communityTimes() {
  try { return JSON.parse(localStorage.getItem(COMMUNITY_TIME_KEY) || '{}'); } catch (e) { return {}; }
}
function communityTimeKey(busId, stopIndex, direction) { return busId + '|' + stopIndex + '|' + direction; }
function normalizeCommunityTime(value) {
  var v = String(value || '').trim().replace(/\./g, ':').toUpperCase();
  // Accept bare 3-4 digit numeric time like "1130 AM", "530 PM", "1730"
  var bare = v.match(/^(\d{1,2})(\d{2})\s*(AM|PM)?$/);
  if (bare) {
    v = bare[1] + ':' + bare[2] + (bare[3] ? ' ' + bare[3] : '');
  }
  // Accept hour-only like "5 PM" -> "5:00 PM"
  var hrOnly = v.match(/^(\d{1,2})\s*(AM|PM)$/);
  if (hrOnly) {
    v = hrOnly[1] + ':00 ' + hrOnly[2];
  }
  // Accept 24h "17:30" or "0:15"
  var m24 = v.match(/^(\d{1,2}):(\d{2})$/);
  if (m24) {
    var h24 = Number(m24[1]), mi24 = Number(m24[2]);
    if (h24 > 23 || mi24 > 59) return '';
    var ap24 = h24 >= 12 ? 'PM' : 'AM';
    var h12 = h24 % 12 || 12;
    return h12 + ':' + String(mi24).padStart(2, '0') + ' ' + ap24;
  }
  var m = v.match(/^(\d{1,2}):(\d{2})\s*(AM|PM)$/);
  if (!m || Number(m[2]) > 59) return '';
  var h = Number(m[1]), mi = Number(m[2]), ap = m[3];
  if (h === 0) return '';
  if (h >= 13 && h <= 23) {
    ap = 'PM';
    h = h % 12 || 12;
  }
  if (h < 1 || h > 12) return '';
  return h + ':' + String(mi).padStart(2, '0') + ' ' + ap;
}
function addCommunityTime(busId, stopIndex, direction, stopName) {
  var rawVal = window.prompt('Enter time, for example 11:30 AM');
  if (rawVal === null) return;
  var value = normalizeCommunityTime(rawVal);
  if (!value) {
    var msgEl = document.getElementById('bjTtMsg');
    if (!msgEl) {
      var bar = document.querySelector('.bj-tt-tools') || document.querySelector('.bj-tt-bar');
      if (bar) {
        msgEl = document.createElement('div');
        msgEl.id = 'bjTtMsg';
        msgEl.style.cssText = 'margin:6px 0;padding:8px 12px;border-radius:8px;background:#fef2f2;color:#991b1b;font-size:13px;font-weight:600';
        bar.insertAdjacentElement('afterend', msgEl);
      }
    }
    if (msgEl) { msgEl.textContent = 'Invalid time format. Please enter a time like 11:30 AM.'; setTimeout(function () { if (msgEl && msgEl.parentNode) msgEl.remove(); }, 4000); }
    return;
  }
  var times = communityTimes();
  times[communityTimeKey(busId, stopIndex, direction)] = value;
  try { localStorage.setItem(COMMUNITY_TIME_KEY, JSON.stringify(times)); } catch (e) {}
  /* silently report the addition to the team (no email, no popup) */
  try {
    var bb = (typeof BUSES !== 'undefined' && BUSES && BUSES[busId]) || {};
    if (typeof sendReport === 'function') {
      sendReport({
        type: 'add-time',
        bus: bb.bus_name || busId, reg: bb.reg_no || '',
        route: (bb.origin || '') + ' \u21c4 ' + (bb.destination || ''),
        current: (direction === 'up' ? 'not available' : (bb.departure_time || '')),
        time: value,
        note: 'Stop: ' + (stopName || '?') + ' \u00b7 ' + (direction === 'up' ? 'outbound' : 'return'),
        page: location.href, bus_id: busId
      });
    }
  } catch (e) {}
  render();
}
function timeCell(stop, stopIndex, direction, busId) {
  var official = stop[direction + '_time'] || '';
  if (official) return '<span>' + esc(official) + '</span>';
  var userTime = communityTimes()[communityTimeKey(busId, stopIndex, direction)];
  if (userTime) return '<span class="community-time">' + esc(userTime) + '<small>User updated</small></span>';
  return '<button class="add-time-btn" onclick="addCommunityTime(\'' + esc(busId) + '\',' + stopIndex + ',\'' + direction + '\',\'' + esc(stop.name) + '\')">+ Add time</button>';
}

function fmtRegNo(r) {
  var compact = String(r || '').trim().toUpperCase().replace(/[-\s]+/g, '');
  var m = compact.match(/^([A-Z]{2})(\d{2}[A-Z]{0,3})(\d{4})$/);
  return m ? (m[1] + ' ' + m[2] + ' ' + m[3]) : String(r || '').trim();
}
function buildBusCopyText(b, stops) {
  var E = String.fromCharCode;
  var BUS = E(0xD83D,0xDE8C), NUM = E(0xD83D,0xDD22), PHONE = E(0xD83D,0xDCDE), PIN = E(0xD83D,0xDCCD), STOP = E(0xD83D,0xDE8F);
  var CLOCK = E(0x23F0), FLAG = E(0x1F3C1), DOT = E(0xB7), ARROW = E(0x2192), DASH = E(0x2014), NL = E(10);
  var L = [];
  L.push(BUS + ' ' + (b.bus_name || ''));
  if (b.reg_no) L.push(NUM + ' ' + fmtRegNo(b.reg_no));
  if (b.origin && b.destination) L.push(PIN + ' ' + pn(b.origin) + ' ' + ARROW + ' ' + pn(b.destination));
  var det = [];
  if (b.departure_time) det.push(CLOCK + ' Departure: ' + b.departure_time);
  if (b.arrival_time) det.push(FLAG + ' Arrival: ' + b.arrival_time);
  if (b.contact_number && b.contact_number !== 'Not Available !') det.push(PHONE + ' Contact: ' + b.contact_number);
  if (det.length) { L.push(''); L.push(det.join(NL)); }
  var hasUp = stops.some(function (s) { return s.up_time; });
  var hasDown = stops.some(function (s) { return s.down_time; });
  if (hasUp || hasDown) {
    L.push('');
    L.push(STOP + (hasUp && hasDown ? ' Stoppages (outbound / return):' : ' Stoppages:'));
    var n = 0;
    stops.forEach(function (s) {
      var up = s.up_time || '', down = s.down_time || '';
      var line = '';
      if (hasUp && hasDown) {
        if (up || down) line = pn(s.name) + ' ' + DASH + ' ' + (up || '-') + ' / ' + (down || '-');
      } else if (up) {
        line = pn(s.name) + ' ' + DASH + ' ' + up;
      } else if (down) {
        line = pn(s.name) + ' ' + DASH + ' ' + down;
      }
      if (line) { n = n + 1; L.push(n + '. ' + line); }
    });
  }
  L.push('');
  L.push(DASH + ' BusJatri.in ' + BUS);
  return L.join(NL);
}
var BJ_COPY_ICON = '<svg viewBox="0 0 24 24" style="width:19px;height:19px;fill:#b8791f" aria-hidden="true"><path d="M16 1H4a2 2 0 0 0-2 2v14h2V3h12V1Zm3 4H8a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h11a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2Zm0 16H8V7h11v14Z"/></svg>';
function copyBusDetails(btn) {
  var txt = window.BJ_COPY_TEXT || '';
  if (!txt || !btn) return;
  function done() {
    btn.style.background = '#2b7a3e'; btn.style.borderColor = '#2b7a3e';
    btn.innerHTML = '<svg viewBox="0 0 24 24" style="width:19px;height:19px;fill:#fff" aria-hidden="true"><path d="M9 16.2 4.8 12l-1.4 1.4L9 19 21 7l-1.4-1.4L9 16.2Z"/></svg>';
    setTimeout(function () {
      btn.style.background = 'linear-gradient(135deg,#fdf6e6,#f7ecd4)'; btn.style.borderColor = '#e5dcc9';
      btn.innerHTML = BJ_COPY_ICON;
    }, 2000);
  }
  function fallback() {
    try {
      var ta = document.createElement('textarea');
      ta.value = txt; ta.style.position = 'fixed'; ta.style.opacity = '0';
      document.body.appendChild(ta); ta.focus(); ta.select();
      document.execCommand('copy'); document.body.removeChild(ta); done();
    } catch (e) {}
  }
  if (navigator.clipboard && navigator.clipboard.writeText) { navigator.clipboard.writeText(txt).then(done, fallback); }
  else { fallback(); }
}

async function renderBus(el, id) {
  id = id.split('?')[0];
  const b = typeof loadFullBus === 'function' ? await loadFullBus(id) : BUSES[id];
  if (!b) {
    el.innerHTML = '<div class="container" style="padding:40px"><div class="empty-state">' + icon('alert') + '<p>Bus not found.</p></div><div class="back-btn" onclick="location.hash=\'#/\'">' + icon('chevronLeft') + ' <span class=\"label-en\">Back</span><span class=\"label-bn\">পিছনে</span></div></div>';
    return;
  }
  if (b.id) id = b.id;
  const stops = b.stoppage_pages || b.stoppages || [];
  const INITIAL = 8;
  const showAll = location.hash.includes('full=1');
  const visible = showAll ? stops : stops.slice(0, INITIAL);
  const savedTimes = communityTimes();
  function downTimeAt(idx) {
    return (stops[idx] && stops[idx].down_time) || savedTimes[communityTimeKey(id, idx, 'down')] || '';
  }
  let retDepIdx = -1, retArrIdx = -1;
  for (let i = stops.length - 1; i >= 0; i--) { if (downTimeAt(i)) { retDepIdx = i; break; } }
  for (let i = 0; i < stops.length; i++) { if (downTimeAt(i)) { retArrIdx = i; break; } }
  const returnDeparture = retDepIdx >= 0 ? downTimeAt(retDepIdx) : '';
  const returnArrival = (retArrIdx >= 0 && retArrIdx < retDepIdx) ? downTimeAt(retArrIdx) : '';

  const stopNames = stops.map(s => s.name).filter(Boolean);
  let mapUrl = '';
  if (stopNames.length >= 2) {
    const o = encodeURIComponent(stopNames[0] + ', West Bengal');
    const d2 = encodeURIComponent(stopNames[stopNames.length - 1] + ', West Bengal');
    const inters = stopNames.slice(1, -1);
    const wsel = [];
    const WN = Math.min(3, inters.length);
    for (let i = 0; i < WN; i++) {
      const n = inters[Math.round(i * (inters.length - 1) / Math.max(1, WN - 1))];
      if (wsel.indexOf(n) === -1) wsel.push(n);
    }
    const wp = wsel.map(n => encodeURIComponent(n + ', West Bengal')).join('%7C');
    mapUrl = 'https://www.google.com/maps/dir/?api=1&origin=' + o + '&destination=' + d2 + (wp ? '&waypoints=' + wp : '') + '&travelmode=driving';
  } else if (b.origin && b.destination) {
    mapUrl = 'https://www.google.com/maps/dir/?api=1&origin=' + encodeURIComponent(b.origin + ', West Bengal') + '&destination=' + encodeURIComponent(b.destination + ', West Bengal') + '&travelmode=driving';
  }

  const stopHTML = visible.map(function(s, i) {
    var isEnd = i === 0 || i === visible.length - 1;
    var stn = null; /* 2026-09-29: railway station badge removed from stop rows per user */
    var stnBadge = stn ? '<span class="rail">Railway: ' + esc(stn.name) + (stn.code ? ' (' + esc(stn.code) + ')' : '') + ' \u00b7 ~' + stn.km + ' km</span>' : '';
    var upT = timeCell(s, i, 'up', id);
    var dnT = timeCell(s, i, 'down', id);
    return '<div class="stop-row ' + (isEnd ? 'end' : '') + '"><span class="stop-dot"></span><span class="stop-name">' + esc(pn(s.name)) + stnBadge + '</span><span class="stop-times"><span class="time-out">' + upT + '</span><span class="time-in">' + dnT + '</span></span></div>';
  }).join('');

  var showMoreBtn = '';
  if (!showAll && stops.length > INITIAL) {
    showMoreBtn = '<button class="show-all" onclick="location.hash=\'#/bus/' + encodeURIComponent(id) + '?full=1\'">Show all ' + stops.length + ' stops \u21d3</button>';
  } else if (showAll && stops.length > INITIAL) {
    showMoreBtn = '<button class="show-all" onclick="location.hash=\'#/bus/' + encodeURIComponent(id) + '\'">Show less \u21d1</button>';
  }

  window.BJ_SHARE = { bus: b.bus_name, reg: b.reg_no || '', org: pn(b.origin), dest: pn(b.destination),
    dep: b.departure_time || '', stops: stops.map(function (s) { return { name: pn(s.name), up: s.up_time || '', down: s.down_time || '' }; }) };
  window.BJ_COPY_TEXT = buildBusCopyText(b, stops);
  if (typeof document !== 'undefined') {
    document.title = (b.bus_name || 'Bus') + (b.origin && b.destination ? ' (' + b.origin + ' \u2192 ' + b.destination + ')' : '') + ' | BusJatri';
  }
  /* approx travel time (kitna time lagega) — only when both dep & arr are known */
  var travelItem = (function () {
    function t2m(t) {
      if (!t) return null;
      var m = /^(\d{1,2}):(\d{2})\s*(AM|PM)?/i.exec(String(t).trim());
      if (!m) return null;
      var h = +m[1], mi = +m[2], s = (m[3] || '').toUpperCase();
      if (mi > 59) return null;
      if (s === 'PM' && h < 12) h += 12;
      if (s === 'AM' && h === 12) h = 0;
      if (h > 23) return null;
      return h * 60 + mi;
    }
    var d1 = t2m(b.departure_time), d2 = t2m(b.arrival_time);
    if (d1 == null || d2 == null) return '';
    var dur = d2 < d1 ? d2 + 1440 - d1 : d2 - d1;
    if (dur < 10 || dur > 900) return '';
    // Guard against bogus arrival_time that finishes before intermediate monotonic stops
    var pm = d1, cumM = 0;
    for (var ti = 0; ti < stops.length - 1; ti++) {
      var sm = t2m(stops[ti] && stops[ti].up_time);
      if (sm == null) continue;
      var df = (sm - pm + 1440) % 1440;
      if (df <= 300) { cumM += df; pm = sm; }
    }
    if (cumM > dur + 15) return '';
    var h = Math.floor(dur / 60), m2 = dur % 60;
    var txt = (h ? h + 'h ' : '') + (h ? String(m2).padStart(2, '0') : m2) + 'm';
    return '<div class="info-item"><div class="lbl">Travel time</div><div class="val">\u2248 ' + txt + '</div></div>';
  })();
  const opLow = String(b.operator || '').toLowerCase();
  const bnLow = String(b.bus_name || '').toLowerCase();
  const btLow = String(b.bus_type || '').toUpperCase();
  let opCrumb = '';
  if (opLow.includes('sbstc') || opLow.includes('south bengal') || bnLow.includes('sbstc')) {
    opCrumb = '<a href="/bus-time-table/sbstc-buses">SBSTC</a><span aria-hidden="true">›</span>';
  } else if (opLow.includes('nbstc') || opLow.includes('north bengal') || bnLow.includes('nbstc')) {
    opCrumb = '<a href="/bus-time-table/nbstc-buses">NBSTC</a><span aria-hidden="true">›</span>';
  } else if (opLow.includes('wbtc') || opLow.includes('cstc') || opLow.includes('calcutta state')) {
    opCrumb = '<a href="/bus-time-table/wbtc-buses">WBTC</a><span aria-hidden="true">›</span>';
  } else if (opLow.includes('shyamoli') || bnLow.includes('shyamoli')) {
    opCrumb = '<a href="/bus-time-table/shyamoli-paribahan-buses">Shyamoli</a><span aria-hidden="true">›</span>';
  } else if (btLow.includes('AC') && !btLow.includes('NON')) {
    opCrumb = '<a href="/bus-time-table/volvo-ac-buses">Volvo AC</a><span aria-hidden="true">›</span>';
  }
  const routeCrumb = (b.origin && b.destination)
    ? '<a href="#/search?from=' + encodeURIComponent(b.origin) + '&to=' + encodeURIComponent(b.destination) + '">' + esc(pn(b.origin)) + ' → ' + esc(pn(b.destination)) + '</a><span aria-hidden="true">›</span>'
    : '';
  const crumbsHtml =
    '<nav class="crumbs bus-crumbs" aria-label="Breadcrumb">' +
      '<a href="#/"><span class="label-en">Home</span><span class="label-bn">হোম</span></a><span aria-hidden="true">›</span>' +
      '<a href="/bus-time-table/"><span class="label-en">Bus Timetable</span><span class="label-bn">বাস সময়সূচী</span></a><span aria-hidden="true">›</span>' +
      opCrumb + routeCrumb +
      '<span>' + esc(b.bus_name || 'Bus') + '</span>' +
    '</nav>';

  let activeCheckinHtml = '';
  try {
    var allCk = JSON.parse(localStorage.getItem('busjatri-live-checkins-v1') || '{}');
    var ck = allCk && allCk[id];
    if (ck && ck.ts && (Date.now() - ck.ts) <= 10800000) {
      var minsAgo = Math.max(0, Math.round((Date.now() - ck.ts) / 60000));
      var agoTxt = minsAgo < 1 ? 'just now' : (minsAgo + 'm ago');
      activeCheckinHtml = '<div id="bjLiveCheckinBanner" class="bj-bus-near"><strong>\ud83d\udfe2 Rider check-in:</strong> Spotted near <b>' + esc(pn(ck.stop)) + '</b> (' + esc(ck.status || 'On time') + ') &middot; ' + esc(agoTxt) + (ck.note ? ' &middot; ' + esc(ck.note) : '') + ' <small style="opacity:.75">(community report)</small></div>';
    }
  } catch (eCk) {}
  var ckOpts = stops.map(function (s) { return '<option value="' + esc(s.name) + '">' + esc(pn(s.name)) + '</option>'; }).join('');

  var relBusesHtml = '';
  if (returnDeparture && typeof BUSES !== 'undefined' && BUSES) {
    var relArr = [];
    Object.values(BUSES).forEach(function (o) {
      if (!o || o.id === id || relArr.length >= 4) return;
      if ((o.origin === b.origin && o.destination === b.destination) ||
          (o.origin === b.destination && o.destination === b.origin)) {
        relArr.push({ o: o, t: typeof parseTime === 'function' ? parseTime(o.departure_time) : null });
      }
    });
    relArr.sort(function (x, y) { return (x.t == null ? 9999 : x.t) - (y.t == null ? 9999 : y.t); });
    if (relArr.length) {
      relBusesHtml = '<div class="bj-relbuses"><div class="bj-rel-title">' + icon('bus') + ' <span class="label-en">More buses on this route</span><span class="label-bn">\u098f\u0987 \u09b0\u09c1\u099f\u09c7\u09b0 \u0986\u09b0\u0993 \u09ac\u09be\u09b8</span></div>' +
        relArr.map(function (r) {
          var tt = r.t != null && typeof fmtTime === 'function' ? '<b>' + fmtTime(r.t) + '</b>' : '<span class="bj-rel-notime"><span class="label-en">Time not listed</span><span class="label-bn">\u09b8\u09ae\u09df \u099c\u09be\u09a8\u09be \u09a8\u09c7\u0987</span></span>';
          return '<a class="bj-rel-item" href="#/bus/' + encodeURIComponent(r.o.id) + '">' + tt + '<span class="bj-rel-name">' + esc(r.o.bus_name || '') + '</span><svg viewBox="0 0 24 24" class="bj-rel-arrow" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m9 6 6 6-6 6"/></svg></a>';
        }).join('') + '</div>';
    }
  }
  var viaStops = [];
  for (var vi = 1; vi < stops.length - 1 && viaStops.length < 3; vi++) {
    var vnm = stops[vi] && stops[vi].name;
    if (vnm && viaStops.indexOf(vnm) === -1) viaStops.push(vnm);
  }
  var viaLineHtml = viaStops.length
    ? '<div class="via-line"><span class="label-en">Via: </span><span class="label-bn">\u09b9\u09df\u09c7: </span>' + esc(viaStops.join(' \u00b7 ')) + (stops.length - 2 > viaStops.length ? ' \u2026' : '') + '</div>'
    : '';
  var returnJourneyHtml = returnDeparture
    ? '<div class="return-journey"><strong><span class="label-en">Return journey</span><span class="label-bn">\u09ab\u09c7\u09b0\u09be\u09b0 \u09af\u09be\u09a4\u09cd\u09b0\u09be</span></strong><span>' + esc(pn(b.destination)) + ' \u2192 ' + esc(pn(b.origin)) + '</span><span><span class="label-en">Departs </span><span class="label-bn">\u099b\u09be\u09a1\u09bc\u09c7 </span>' + esc(returnDeparture) + (returnArrival ? ' \u00b7 <span class="label-en">arrives around </span><span class="label-bn">\u09aa\u09cc\u0981\u099b\u09be\u09df </span>' + esc(returnArrival) : '') + '</span></div>'
    : '';
  var ttNearIc = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 21s7-6.1 7-11.3A7 7 0 0 0 5 9.7C5 14.9 12 21 12 21Z"/><circle cx="12" cy="9.5" r="2.3"/></svg>';
  var ttBusIc = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="5" width="16" height="12" rx="2.5"/><path d="M4 11h16M8 17v2M16 17v2"/></svg>';

  el.innerHTML =
    '<div class="container" style="padding-top:14px;padding-bottom:40px">' +
      crumbsHtml +
      '<div class="bus-head">' +
        '<div style="display:flex;align-items:flex-start;justify-content:space-between;gap:10px">' +
        '<h2 style="flex:1 1 auto;min-width:0">' + esc(b.bus_name) + ' ' + busTypeBadge(b.bus_type) + '</h2>' +
        '<button onclick="copyBusDetails(this)" title="Copy bus details" aria-label="Copy bus details" style="flex:0 0 auto;width:42px;height:42px;border-radius:12px;border:1px solid #e5dcc9;background:linear-gradient(135deg,#fdf6e6,#f7ecd4);display:flex;align-items:center;justify-content:center;cursor:pointer;margin-top:2px;padding:0">' + BJ_COPY_ICON + '</button>' +
      '</div>' +
        '<div class="route-line">' + icon('bus') + ' ' + esc(pn(b.origin)) + ' \u21c4 ' + esc(pn(b.destination)) + '</div>' +
        viaLineHtml +
        '<div class="info-grid">' +
          (b.departure_time ? '<div class="info-item"><div class="lbl">Departure</div><div class="val">' + esc(b.departure_time) + '</div></div>' : '') +
          (b.arrival_time ? '<div class="info-item"><div class="lbl">Arrival</div><div class="val">' + esc(b.arrival_time) + '</div></div>' : '') +
          travelItem +
          (b.reg_no ? '<div class="info-item"><div class="lbl"><span class="label-en">Bus Number</span><span class="label-bn">\u09ac\u09be\u09b8 \u09a8\u09ae\u09cd\u09ac\u09b0</span></div><div class="val" style="font-family:var(--font-mono)">' + esc(fmtRegNo(b.reg_no)) + '</div></div>' : '') +
          (b.fare ? '<div class="info-item"><div class="lbl">Fare</div><div class="val">' + esc(b.fare) + '</div></div>' : '') +
          (b.contact_number && b.contact_number !== 'Not Available !' ? '<div class="info-item"><div class="lbl">Contact</div><div class="val"><a href="tel:' + esc(b.contact_number) + '">' + esc(b.contact_number) + '</a></div></div>' : '') +
        '</div>' +
      '</div>' +
      '<div class="wa-row">' +
        (mapUrl ? '<a class="map-btn" href="' + mapUrl + '" target="_blank" rel="noopener" title="Open route in Google Maps" aria-label="Open route in Google Maps">' + '<svg viewBox="0 0 24 24" style="width:18px;height:18px;flex:0 0 auto" aria-hidden="true" fill="currentColor"><path fill-rule="evenodd" d="M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7zm0 9.5c-1.38 0-2.5-1.12-2.5-2.5s1.12-2.5 2.5-2.5 2.5 1.12 2.5 2.5-1.12 2.5-2.5 2.5z"/></svg>' + '</a>' : '') +
        '<a class="wa-btn" href="javascript:void(0)" onclick="shareBusWhatsApp()" title="Share on WhatsApp" aria-label="Share on WhatsApp">' + '<svg viewBox="0 0 24 24" style="width:18px;height:18px;flex:0 0 auto" aria-hidden="true" fill="currentColor"><path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.347-.347.52-.52.174-.174.232-.298.347-.497.115-.198.057-.371-.058-.52-.115-.148-.669-1.611-.916-2.207-.244-.579-.487-.5-.669-.51l-.57-.01c-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.263.489 1.694.626.712.226 1.36.194 1.872.118.571-.085 1.758-.719 2.006-1.413.248-.695.248-1.29.173-1.414-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 0 1-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 0 1-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 0 1 2.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0 0 12.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 0 0 5.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 0 0-3.48-8.413"/></svg>' + '</a>' +
        '<a class="fb-btn" href="javascript:void(0)" onclick="shareBusFacebook()" title="Share on Facebook" aria-label="Share on Facebook">' + '<svg viewBox="0 0 24 24" style="width:18px;height:18px;flex:0 0 auto" aria-hidden="true" fill="currentColor"><path d="M24 12.073c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.99 4.388 10.954 10.125 11.854v-8.385H7.078v-3.47h3.047V9.43c0-3.007 1.792-4.669 4.533-4.669 1.312 0 2.686.235 2.686.235v2.953H15.83c-1.491 0-1.956.925-1.956 1.874v2.25h3.328l-.532 3.47h-2.796v8.385C19.612 23.027 24 18.062 24 12.073z"/></svg>' + '</a>' +
        '<a class="report-btn" href="javascript:void(0)" onclick="toggleReport(this)" title="Report issue" aria-label="Report issue" data-id="' + esc(id) + '" data-bus="' + esc(b.bus_name) + '" data-reg="' + esc(b.reg_no || '') + '" data-org="' + esc(pn(b.origin)) + '" data-dest="' + esc(pn(b.destination)) + '" data-dep="' + esc(b.departure_time || '') + '">' + '<svg viewBox="0 0 24 24" style="width:18px;height:18px;flex:0 0 auto" aria-hidden="true" fill="currentColor"><path d="M14.4 6L14 4H5v17h2v-7h5.6l.4 2h7V6z"/></svg>' + '</a>' +
      '</div>' +
      (b.destination && b.destination !== '\u2014' ? '<div class="weather-card" id="weatherCard" data-dest="' + esc(b.destination) + '"><div class="lbl"><span class="label-en">Weather in ' + esc(b.destination) + ' (now)</span><span class="label-bn">' + esc(pn(b.destination)) + '-\u098f\u09b0 \u0986\u09ac\u09b9\u09be\u0993\u09df\u09be (\u098f\u0996\u09a8)</span></div><div class="val" id="weatherVal">Loading\u2026</div></div>' : '') +
      (stops.length ? '<div class="bj-tt-bar"><h3 class="section-title">' + icon('ticket') + ' <span class="label-en">Route Timetable (' + stops.length + ' stops)</span><span class="label-bn">\u09b0\u09c1\u099f \u099f\u09be\u0987\u09ae\u099f\u09c7\u09ac\u09bf\u09b2 (' + stops.length + ' \u09b8\u09cd\u099f\u09aa)</span></h3><div class="bj-tt-tools"><button type="button" class="bj-bus-addstop-btn" onclick="bjNearStopOnBus()">' + ttNearIc + ' <span class="label-en">Nearest stop</span><span class="label-bn">\u0995\u09be\u099b\u09c7\u09b0 \u09b8\u09cd\u099f\u09aa</span></button><button type="button" class="bj-bus-addstop-btn" onclick="bjToggleCheckin()">' + ttBusIc + ' <span class="label-en">On this bus?</span><span class="label-bn">\u09ac\u09be\u09b8\u09c7 \u0986\u099b\u09c7\u09a8?</span></button><button type="button" class="bj-bus-addstop-btn" onclick="bjToggleAddBusStop(this)">+ <span class="label-en">Missing stop?</span><span class="label-bn">\u09b8\u09cd\u099f\u09aa \u09af\u09cb\u0997 \u0995\u09b0\u09c1\u09a8</span></button></div></div>' + activeCheckinHtml + '<div id="bjBusNearBanner" class="bj-bus-near" style="display:none"></div><div id="bjCheckinBox" class="bj-suggest-form" style="display:none"><div class="bj-sf-grid"><select id="bjCkStop" aria-label="Current stop">' + ckOpts + '</select><select id="bjCkStatus" aria-label="Status"><option value="On time">On time</option><option value="+10 min late">+10 min late</option><option value="+20 min late">+20 min late</option><option value="+30 min+ late">+30 min+ late</option></select><button type="button" class="bj-bus-addstop-btn" onclick="bjCkAutoGps()" style="margin-left:0">' + ttNearIc + ' GPS</button><input id="bjCkNote" type="text" placeholder="Note (optional, e.g. Crossing Panagarh)" maxlength="70"><button type="button" class="bj-sf-send" onclick="bjSendCheckin(\'' + esc(id) + '\',\'' + esc(b.bus_name) + '\',\'' + esc(b.origin) + ' - ' + esc(b.destination) + '\')">Check in</button></div><div id="bjCkDone" class="bj-sf-done" style="display:none"></div></div><div id="bjAddBusStopBox" class="bj-suggest-form" style="display:none"><div class="bj-sf-grid"><input id="bjAbsName" type="text" placeholder="Stoppage name (e.g. Kanksa)" maxlength="60"><input id="bjAbsTime" type="text" placeholder="Approx time (e.g. 9:15 AM)" maxlength="24"><button type="button" class="bj-sf-send" onclick="bjSendAddBusStop(\'' + esc(id) + '\',\'' + esc(b.bus_name) + '\',\'' + esc(b.reg_no || '') + '\',\'' + esc(b.origin) + ' - ' + esc(b.destination) + '\')">Submit</button></div><div id="bjAbsDone" class="bj-sf-done" style="display:none"></div></div><div class="schedule-table"><div class="schedule-head"><span><span class="label-en">Stop</span><span class="label-bn">\u09b8\u09cd\u099f\u09aa</span></span><span><span class="label-en">Outbound</span><span class="label-bn">\u09af\u09be\u09a4\u09cd\u09b0\u09be</span></span><span><span class="label-en">Return</span><span class="label-bn">\u09ab\u09c7\u09b0\u09be</span></span></div><div class="stop-list">' + stopHTML + showMoreBtn + '</div></div>' : '<p style="color:var(--ink-dim);margin-top:12px"><span class="label-en">Stoppage details not available.</span><span class="label-bn">\u09b8\u09cd\u099f\u09aa\u09c7\u099c\u09c7\u09b0 \u09a4\u09a5\u09cd\u09af \u09a8\u09c7\u0987\u0964</span></p>') +
      returnJourneyHtml + relBusesHtml +
      '<p style="font-size:12px;color:var(--ink-dim);margin:10px 0 0"><span class="label-en">Data updated: </span><span class="label-bn">\u09b6\u09c7\u09b7 \u09b9\u09be\u09b2\u09a8\u09be\u0997\u09be\u09a6: </span>' + esc((DATA.meta||{}).last_updated || '') + '</p>' +
    '</div>';
  loadWeather();
  if (typeof bjApplyBusEstimates === 'function') bjApplyBusEstimates(b, stops, id);
}
window.bjToggleCheckin = function () {
  var box = document.getElementById('bjCheckinBox');
  if (!box) return;
  box.style.display = box.style.display === 'none' ? 'block' : 'none';
};
window.bjCkAutoGps = function () {
  var ctx = window.__bjCurBusCtx, sel = document.getElementById('bjCkStop');
  if (!ctx || !sel || typeof window.bjNearStop !== 'object') return;
  Promise.all([window.bjNearStop.detectGps(), window.bjNearStop.loadStopPoints()]).then(function (res) {
    var pos = res[0], pts = res[1];
    if (!pos || !pts) return;
    var best = null;
    (ctx.stops || []).forEach(function (s) {
      var c = bjCoordForStop(pts, s.name);
      if (!c) return;
      var km = bjGeoKm([pos.lat, pos.lon], c);
      if (!best || km < best.km) best = { name: s.name, km: km };
    });
    if (best) sel.value = best.name;
  }).catch(function () {});
};
window.bjSendCheckin = function (busId, busName, route) {
  var stopNm = (document.getElementById('bjCkStop') || {}).value || '';
  var st = (document.getElementById('bjCkStatus') || {}).value || 'On time';
  var note = ((document.getElementById('bjCkNote') || {}).value || '').trim();
  if (!stopNm) return;
  try {
    var allCk = JSON.parse(localStorage.getItem('busjatri-live-checkins-v1') || '{}');
    allCk[busId] = { stop: stopNm, status: st, note: note, ts: Date.now() };
    localStorage.setItem('busjatri-live-checkins-v1', JSON.stringify(allCk));
  } catch (e) {}
  if (typeof sendReport === 'function') {
    sendReport({ type: 'live-checkin', bus_id: busId, bus: busName, route: route, time: st, note: 'Near ' + stopNm + (note ? ' · ' + note : ''), page: location.href });
  }
  var doneEl = document.getElementById('bjCkDone');
  if (doneEl) { doneEl.style.display = 'block'; doneEl.style.color = 'var(--green,#3f6b42)'; doneEl.textContent = '\u2713 Live rider check-in saved! Updating page\u2026'; }
  setTimeout(function () { if (typeof render === 'function') render(); }, 300);
};
window.bjToggleAddBusStop = function () {
  var box = document.getElementById('bjAddBusStopBox');
  if (!box) return;
  var show = box.style.display === 'none';
  box.style.display = show ? 'block' : 'none';
  if (show) { var inp = document.getElementById('bjAbsName'); if (inp) inp.focus(); }
};

function bjCoordForStop(pts, name) {
  if (!pts || !name) return null;
  var byKey = pts.byKey || pts;
  var clean = String(name).trim();
  var base = clean.replace(/\s*\([^)]*\)\s*/g, '').trim();
  var noStand = base.replace(/\s+(?:Central\s+)?Bus\s+Stand$/i, '').trim();
  var alias = noStand.replace(/\bMidnapore\b/i, 'Medinipur').replace(/\bSuri\b/i, 'Siuri').replace(/\bBurdwan\b/i, 'Bardhaman');
  var cands = [clean, base, noStand, alias];
  for (var i = 0; i < cands.length; i++) {
    var k = cands[i];
    if (!k) continue;
    var p = byKey[k.toLowerCase()] || byKey[k];
    if (p && p.lat != null && p.lon != null) return [p.lat, p.lon];
    if (Array.isArray(p) && p.length >= 2) return p;
  }
  return null;
}
function bjGeoKm(a, b) {
  var R = 6371, dLat = (b[0] - a[0]) * Math.PI / 180, dLon = (b[1] - a[1]) * Math.PI / 180;
  var s1 = Math.sin(dLat / 2), s2 = Math.sin(dLon / 2);
  var q = s1 * s1 + Math.cos(a[0] * Math.PI / 180) * Math.cos(b[0] * Math.PI / 180) * s2 * s2;
  return R * 2 * Math.atan2(Math.sqrt(q), Math.sqrt(1 - q));
}
function bjParseClockMin(t) {
  if (!t) return null;
  var m = /^(\d{1,2}):(\d{2})\s*(AM|PM)?$/i.exec(String(t).trim());
  if (!m) return null;
  var h = +m[1], mi = +m[2], ap = (m[3] || '').toUpperCase();
  if (mi > 59) return null;
  if (ap === 'PM' && h < 12) h += 12;
  if (ap === 'AM' && h === 12) h = 0;
  if (h > 23) return null;
  return h * 60 + mi;
}
function bjFmtClockMin(m) {
  m = ((Math.round(m) % 1440) + 1440) % 1440;
  var h = Math.floor(m / 60), mi = m % 60, ap = h >= 12 ? 'PM' : 'AM';
  h = h % 12 || 12;
  return h + ':' + String(mi).padStart(2, '0') + ' ' + ap;
}
function bjCycDiffMin(a, b) {
  var d = Math.abs(a - b);
  return Math.min(d, 1440 - d);
}
function bjBuildEstArray(stops, pts, key, anchorDep, anchorArr) {
  var n = stops.length;
  var minKey = key === 'up_time' ? 'um' : 'dm';
  function stopOfficialMin(st) {
    if (!st) return null;
    if (st[key]) return bjParseClockMin(st[key]);
    var m = st[minKey];
    return (typeof m === 'number' && m > 0) ? m : null;
  }
  var rawKnown = [];
  for (var i = 0; i < n; i++) {
    var tm = stopOfficialMin(stops[i]);
    if (tm == null && i === 0 && key === 'up_time' && anchorDep) tm = bjParseClockMin(anchorDep);
    if (tm != null) rawKnown.push({ i: i, tm: tm });
  }
  var arrAnchorUsed = false;
  if (key === 'up_time' && anchorArr && n >= 2 && stopOfficialMin(stops[n - 1]) == null) {
    var arrTm = bjParseClockMin(anchorArr);
    if (arrTm != null) {
      if (!rawKnown.length) {
        rawKnown.push({ i: n - 1, tm: arrTm });
        arrAnchorUsed = true;
      } else {
        var lastK = rawKnown[rawKnown.length - 1];
        var dArr = (arrTm - lastK.tm + 1440) % 1440;
        if (lastK.i < n - 1 && dArr > 0 && dArr <= 720) {
          // Verify anchorArr doesn't conflict with earlier stops relative to departure
          var dDep = rawKnown[0].i === 0 ? ((arrTm - rawKnown[0].tm + 1440) % 1440) : dArr;
          if (dDep >= dArr && (rawKnown[0].i > 0 || dDep <= 900)) {
            rawKnown.push({ i: n - 1, tm: arrTm });
            arrAnchorUsed = true;
          }
        }
      }
    }
  }
  if (!rawKnown.length) return [];

  // Filter out isolated single-stop corrupted timestamps (e.g. +7h wrong AM/PM spike between two nearby stops)
  var known = [];
  for (var rk = 0; rk < rawKnown.length; rk++) {
    if (rk > 0 && rk < rawKnown.length - 1) {
      var kp = rawKnown[rk - 1], kc = rawKnown[rk], kn = rawKnown[rk + 1];
      if (bjCycDiffMin(kp.tm, kn.tm) <= 100 && bjCycDiffMin(kp.tm, kc.tm) > 120 && bjCycDiffMin(kc.tm, kn.tm) > 120) {
        continue;
      }
    }
    known.push(rawKnown[rk]);
  }
  if (!known.length) known = rawKnown.slice();

  // Detect reverse-chronological schedule (typical for return `down_time` column:
  // stop[0] = final return arrival e.g. 5:00 PM, stop[n-1] = return departure e.g. 2:00 PM).
  var revChrono = false;
  if (key === 'down_time') {
    if (known.length === 1) {
      revChrono = true;
    } else {
      var decCount = 0, incCount = 0, decBig = 0, incBig = 0;
      for (var ki = 0; ki < known.length - 1; ki++) {
        var diff = known[ki + 1].tm - known[ki].tm;
        if (diff > 0 && diff <= 780) {
          incCount++;
          if (diff >= 15) incBig++;
        } else if (diff < 0 && -diff <= 780) {
          decCount++;
          if (-diff >= 15) decBig++;
        }
      }
      var netFwd = (known[known.length - 1].tm - known[0].tm + 1440) % 1440;
      var netRev = (known[0].tm - known[known.length - 1].tm + 1440) % 1440;
      // Return column runs reverse-chronologically unless major & overall progression is clearly forward
      revChrono = !(incBig > decBig && incCount > decCount && netFwd < 780);
      if (!revChrono && decBig > incBig) revChrono = true;
      if (incBig === 0 && decBig === 0 && netRev <= netFwd) revChrono = true;
    }
  }

  // Resolve coordinates & reject off-route name-clash outliers (interior triangle + endpoint homonyms)
  var rawC = stops.map(function (s) { return bjCoordForStop(pts, s && s.name); });
  var validC = rawC.slice();
  for (var pass = 0; pass < 2; pass++) {
    var mappedIdxs = [];
    for (var mi = 0; mi < n; mi++) if (validC[mi]) mappedIdxs.push(mi);
    var lastGood = mappedIdxs[0];
    for (var p = 1; p < mappedIdxs.length - 1; p++) {
      var iCur = mappedIdxs[p], iNext = mappedIdxs[p + 1];
      if (!validC[lastGood] || !validC[iCur] || !validC[iNext]) continue;
      var d12 = bjGeoKm(validC[lastGood], validC[iCur]);
      var d23 = bjGeoKm(validC[iCur], validC[iNext]);
      var d13 = bjGeoKm(validC[lastGood], validC[iNext]);
      if ((d12 + d23) > Math.max(18, d13 * 2.4)) {
        validC[iCur] = null;
      } else {
        lastGood = iCur;
      }
    }
  }
  // Endpoint homonym outlier check (first/last stop jumping >75km vs <35km route scale without matching travel time)
  var epMapped = [];
  for (var em = 0; em < n; em++) if (validC[em]) epMapped.push(em);
  if (epMapped.length >= 3) {
    var totalKnownDur = 0;
    if (known.length >= 2) {
      totalKnownDur = revChrono ? (known[0].tm - known[known.length - 1].tm) : (known[known.length - 1].tm - known[0].tm);
      if (totalKnownDur < 0) totalKnownDur += 1440;
    }
    var i0 = epMapped[0], i1 = epMapped[1], i2 = epMapped[2];
    var d01 = bjGeoKm(validC[i0], validC[i1]), d12 = bjGeoKm(validC[i1], validC[i2]);
    if (d01 > 75 && d12 < 35 && d01 > d12 * 3.5 && (i1 - i0) <= 2 && (totalKnownDur <= 0 || (d01 * 1.15) / (totalKnownDur / 60) > 95)) {
      validC[i0] = null;
    }
    var j2 = epMapped[epMapped.length - 3], j1 = epMapped[epMapped.length - 2], j0 = epMapped[epMapped.length - 1];
    if (validC[j2] && validC[j1] && validC[j0]) {
      var dj10 = bjGeoKm(validC[j1], validC[j0]), dj21 = bjGeoKm(validC[j2], validC[j1]);
      if (dj10 > 75 && dj21 < 35 && dj10 > dj21 * 3.5 && (j0 - j1) <= 2 && (totalKnownDur <= 0 || (dj10 * 1.15) / (totalKnownDur / 60) > 95)) {
        validC[j0] = null;
      }
    }
  }

  // Build monotone cumulative km, splitting unmapped stretches evenly across valid anchors
  var cumKm = new Array(n);
  var anchors = [];
  for (var ai = 0; ai < n; ai++) if (validC[ai]) anchors.push(ai);
  if (!anchors.length) {
    for (var fi = 0; fi < n; fi++) cumKm[fi] = fi * 12;
  } else {
    for (var l = 0; l < anchors[0]; l++) cumKm[l] = l * 10;
    var baseKm = anchors[0] * 10;
    cumKm[anchors[0]] = baseKm;
    for (var a = 0; a < anchors.length - 1; a++) {
      var sIdx = anchors[a], eIdx = anchors[a + 1];
      var segDist = Math.max(0.5 * (eIdx - sIdx), bjGeoKm(validC[sIdx], validC[eIdx]) * 1.25);
      var steps = eIdx - sIdx;
      for (var m = 1; m <= steps; m++) {
        cumKm[sIdx + m] = cumKm[sIdx] + (segDist * m) / steps;
      }
    }
    var lastA = anchors[anchors.length - 1];
    for (var r = lastA + 1; r < n; r++) cumKm[r] = cumKm[r - 1] + 10;
  }

  // Validate arrAnchorUsed against straight geo route speed if coordinates exist
  if (arrAnchorUsed && known.length >= 2) {
    var kPrev = known[known.length - 2], kArr = known[known.length - 1];
    var arrDur = (kArr.tm - kPrev.tm + 1440) % 1440;
    if (validC[kPrev.i] && validC[kArr.i] && arrDur > 0) {
      var arrGeoKm = bjGeoKm(validC[kPrev.i], validC[kArr.i]) * 1.25;
      if (arrGeoKm >= 15) {
        var arrSpd = arrGeoKm / (arrDur / 60);
        if ((arrDur > 45 && arrSpd < 10) || arrSpd > 95) {
          known.pop();
          rawKnown.pop();
          arrAnchorUsed = false;
        }
      }
    }
  }

  var out = new Array(n);
  for (var k = 0; k < rawKnown.length; k++) out[rawKnown[k].i] = null; // already official
  if (arrAnchorUsed && stopOfficialMin(stops[n - 1]) == null) {
    out[n - 1] = bjFmtClockMin(rawKnown[rawKnown.length - 1].tm);
  }
  for (var idx = 0; idx < n; idx++) {
    if (stopOfficialMin(stops[idx]) != null || (idx === 0 && key === 'up_time' && anchorDep)) continue;
    if (idx === n - 1 && arrAnchorUsed) continue;
    var prev = null, next = null;
    for (var p2 = known.length - 1; p2 >= 0; p2--) { if (known[p2].i < idx) { prev = known[p2]; break; } }
    for (var q = 0; q < known.length; q++) { if (known[q].i > idx) { next = known[q]; break; } }
    if (prev && next) {
      var dur = revChrono ? (prev.tm - next.tm) : (next.tm - prev.tm);
      if (dur < 0) dur += 1440;
      var spanKm = cumKm[next.i] - cumKm[prev.i];
      var geoMapped = !!(validC[prev.i] && validC[next.i]);
      var maxDur = (geoMapped && spanKm >= 160) ? 720 : 480;
      if (dur > maxDur) { out[idx] = null; continue; }
      if (!geoMapped && (next.i - prev.i) <= 2 && dur > 210) { out[idx] = null; continue; }
      if (geoMapped && spanKm >= 10 && dur > 45 && (spanKm / (dur / 60)) < 10) { out[idx] = null; continue; }
      var frac = spanKm > 0 ? (cumKm[idx] - cumKm[prev.i]) / spanKm : ((idx - prev.i) / (next.i - prev.i));
      var estMin = revChrono ? (prev.tm - dur * frac) : (prev.tm + dur * frac);
      out[idx] = bjFmtClockMin(estMin);
    } else if (prev) {
      var dk = Math.max(4, cumKm[idx] - cumKm[prev.i]);
      var delta1 = Math.round((dk / 32) * 60);
      out[idx] = delta1 <= 150 ? bjFmtClockMin(revChrono ? (prev.tm - delta1) : (prev.tm + delta1)) : null;
    } else if (next) {
      var dk2 = Math.max(4, cumKm[next.i] - cumKm[idx]);
      var delta2 = Math.round((dk2 / 32) * 60);
      out[idx] = delta2 <= 150 ? bjFmtClockMin(revChrono ? (next.tm + delta2) : (next.tm - delta2)) : null;
    }
  }
  return out;
}
window.bjBuildEstArray = bjBuildEstArray;
window.bjApplyBusEstimates = function (b, stops, busId) {
  window.__bjCurBusCtx = { b: b, stops: stops, id: busId };
  if (!stops || !stops.length || typeof window.bjNearStop !== 'object' || typeof document === 'undefined') return;
  window.bjNearStop.loadStopPoints().then(function (pts) {
    if (!pts) return;
    window.__bjStopPoints = pts;
    var upEst = bjBuildEstArray(stops, pts, 'up_time', b.departure_time, b.arrival_time);
    var dnEst = bjBuildEstArray(stops, pts, 'down_time', null, null);
    var rows = document.querySelectorAll('.schedule-table .stop-row');
    rows.forEach(function (row, idx) {
      if (idx >= stops.length) return;
      var outCell = row.querySelector('.time-out');
      var inCell = row.querySelector('.time-in');
      if (outCell && upEst[idx] && outCell.querySelector('.add-time-btn') && !outCell.querySelector('.est-time')) {
        var sp = document.createElement('span');
        sp.className = 'est-time';
        sp.title = 'Estimated from route distance & schedule';
        sp.innerHTML = '~' + esc(upEst[idx]) + '<small>Est.</small>';
        outCell.insertBefore(sp, outCell.firstChild);
      }
      if (inCell && dnEst[idx] && inCell.querySelector('.add-time-btn') && !inCell.querySelector('.est-time')) {
        var sp2 = document.createElement('span');
        sp2.className = 'est-time';
        sp2.title = 'Estimated from route distance & return schedule';
        sp2.innerHTML = '~' + esc(dnEst[idx]) + '<small>Est.</small>';
        inCell.insertBefore(sp2, inCell.firstChild);
      }
    });
  }).catch(function () {});
};
window.bjNearStopOnBus = function () {
  var banner = document.getElementById('bjBusNearBanner');
  var ctx = window.__bjCurBusCtx;
  if (!banner || !ctx || typeof window.bjNearStop !== 'object') return;
  banner.style.display = 'block';
  banner.textContent = 'Checking your GPS location…';
  Promise.all([
    window.bjNearStop.detectGps(),
    window.bjNearStop.loadStopPoints()
  ]).then(function (res) {
    var pos = res[0], pts = res[1];
    if (!pos) { banner.textContent = 'Please allow location access to find the nearest stop on this bus.'; return; }
    var best = null;
    (ctx.stops || []).forEach(function (s, idx) {
      var c = bjCoordForStop(pts, s.name);
      if (!c) return;
      var km = bjGeoKm([pos.lat, pos.lon], c);
      if (!best || km < best.km) best = { stop: s, idx: idx, km: km };
    });
    if (!best) { banner.textContent = 'Could not match stop coordinates on this route.'; return; }
    var upEst = bjBuildEstArray(ctx.stops, pts, 'up_time', ctx.b.departure_time, ctx.b.arrival_time);
    var tStr = best.stop.up_time || (upEst[best.idx] ? '~' + upEst[best.idx] + ' (Est.)' : '');
    banner.innerHTML = '<strong>\ud83d\udccd Nearest stop to you:</strong> ' + esc(pn(best.stop.name)) +
      ' <span class="bj-bn-km">' + best.km.toFixed(1) + ' km away</span>' +
      (tStr ? ' &middot; <b>' + esc(tStr) + '</b>' : '');
    var rows = document.querySelectorAll('.schedule-table .stop-row');
    if (!rows[best.idx] && ctx.stops.length > rows.length && typeof timeCell === 'function') {
      var listEl = document.querySelector('.schedule-table .stop-list');
      if (listEl) {
        listEl.innerHTML = ctx.stops.map(function (s, idx2) {
          var isEnd = idx2 === 0 || idx2 === ctx.stops.length - 1;
          var upT = timeCell(s, idx2, 'up', ctx.id);
          var dnT = timeCell(s, idx2, 'down', ctx.id);
          return '<div class="stop-row ' + (isEnd ? 'end' : '') + '"><span class="stop-dot"></span><span class="stop-name">' + esc(pn(s.name)) + '</span><span class="stop-times"><span class="time-out">' + upT + '</span><span class="time-in">' + dnT + '</span></span></div>';
        }).join('');
        bjApplyBusEstimates(ctx.b, ctx.stops, ctx.id);
        rows = document.querySelectorAll('.schedule-table .stop-row');
      }
    }
    rows.forEach(function (r) { r.classList.remove('bj-near-hit'); });
    if (rows[best.idx]) {
      rows[best.idx].classList.add('bj-near-hit');
      try { rows[best.idx].scrollIntoView({ behavior: 'smooth', block: 'center' }); } catch (e) {}
    }
  }).catch(function () {
    banner.textContent = 'Location permission denied or unavailable.';
  });
};
window.bjSendAddBusStop = function (busId, busName, reg, route) {
  var nm = ((document.getElementById('bjAbsName') || {}).value || '').trim();
  var tm = ((document.getElementById('bjAbsTime') || {}).value || '').trim();
  var doneEl = document.getElementById('bjAbsDone');
  if (!nm) {
    if (doneEl) { doneEl.style.display = 'block'; doneEl.style.color = 'var(--maroon,#a13b2e)'; doneEl.textContent = 'Please enter stoppage name.'; }
    return;
  }
  if (typeof sendReport === 'function') {
    sendReport({ type: 'add-bus-stop', bus_id: busId, bus: busName, reg: reg, route: route, time: tm, note: 'Missing stop: ' + nm + (tm ? ' @ ' + tm : ''), page: location.href });
  }
  if (doneEl) {
    doneEl.style.display = 'block';
    doneEl.style.color = 'var(--green,#3f6b42)';
    doneEl.textContent = '\u2713 Submitted for review! Thank you.';
  }
  var nEl = document.getElementById('bjAbsName'); if (nEl) nEl.value = '';
  var tEl = document.getElementById('bjAbsTime'); if (tEl) tEl.value = '';
};
