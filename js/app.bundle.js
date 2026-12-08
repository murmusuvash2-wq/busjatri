/* === lang.js === */
/* BusJatri central language system — 2026-10-05
   One source of truth for Bengali UI state and English -> Bengali place names.
   Data JSON stays English; translation is presentation-only.
*/
(function (w, d) {
  'use strict';
  if (w.BJLang) return;

  var PLACES = {
    'Bankura':'বাঁকুড়া','Digha':'দীঘা','Kolkata':'কলকাতা','Medinipur':'মেদিনীপুর',
    'Bardhaman':'বর্ধমান','Burdwan':'বর্ধমান','Kharagpur':'খড়্গপুর','Siliguri':'শিলিগুড়ি','Jalpaiguri':'জলপাইগুড়ি','Jalpaiguri Bypass':'জলপাইগুড়ি বাইপাস','Sitai':'সিতাই','Silda':'শিলদা',
    'Barjora':'বড়জোড়া','Beliatore':'বেলিয়াতোড়','Adra':'আদ্রা','Arsha':'আর্শা','Baghmundi':'বাঘমুন্ডি',
    'Belda':'বেলদা','Binpur':'বিনপুর','Budbud':'বুদবুদ','Chhatna':'ছাতনা','Chittaranjan':'চিত্তরঞ্জন',
    'Dainhat':'দাঁইহাট','Dantan':'দাঁতন','Debra':'দেবরা','Andal':'অন্ডাল',
    'Darjeeling':'দার্জিলিং','Kalimpong':'কালিম্পং','Islampur':'ইসলামপুর','Panitanki':'পানিট্যাঙ্কি',
    'Cooch Behar':'কোচবিহার','Coach Behar':'কোচবিহার','Coochbehar':'কোচবিহার','Koch Bihar':'কোচবিহার',
    'Mainaguri':'ময়নাগুড়ি','Moynaguri':'ময়নাগুড়ি','Dhupguri':'ধূপগুড়ি','Falakata':'ফালাকাটা',
    'Alipurduar':'আলিপুরদুয়ার','Bagdogra':'বাগডোগরা','Fulbari':'ফুলবাড়ি','Fatapukur':'ফাটাপুকুর',
    'Salugara':'সালুগাড়া','Sevoke':'সেবক','Coronation Bridge':'করোনেশন ব্রিজ','Bagrakot':'বাগরাকোট',
    'Oodlabari':'ওদলাবাড়ি','Odlabari':'ওদলাবাড়ি','Damdim':'ডামডিম','Malbazar':'মালবাজার',
    'Kishanganj':'কিশনগঞ্জ','Dalkhola':'ডালখোলা','Itahar':'ইটাহার','Gangarampur':'গঙ্গারামপুর',
    'Buniadpur':'বুনিয়াদপুর','Tapan':'তপন','Samsi':'সামসি','Chanchal':'চাঁচল',
    'Dhubulia':'ধুবুলিয়া','Phulia':'ফুলিয়া','Shantipur':'শান্তিপুর','Beldanga':'বেলডাঙা',
    'Farakka':'ফারাক্কা','Gazole':'গাজোল','Kaliachak':'কালিয়াচক','Sujapur':'সুজাপুর',
    'Baharampur':'বহরমপুর','Madhyamgram':'মধ্যমগ্রাম','Amdanga':'আমডাঙা','Sheikhdighi':'শেখদিঘি',
    'Ahiran':'আহিরণ','Chander':'চাঁদর',
    'Cooch Behar':'কোচবিহার','Asansol':'আসানসোল','Durgapur':'দুর্গাপুর','Purulia':'পুরুলিয়া',
    'Jhargram':'ঝাড়গ্রাম','Contai':'কাঁথি','Tamluk':'তমলুক','Bishnupur':'বিষ্ণুপুর',
    'Khatra':'খাতড়া','Alipurduar':'আলিপুরদুয়ার','Dinhata':'দিনহাটা','Mathabhanga':'মাথাভাঙ্গা',
    'Ghatal':'ঘাটাল','Nabadwip':'নবদ্বীপ','Arambagh':'আরামবাগ','Arambag':'আরামবাগ',
    'Manbazar':'মানবাজার','Tarkeshwar':'তারকেশ্বর','Tarakeswar':'তারকেশ্বর','Mecheda':'মেছেদা',
    'Haldia':'হলদিয়া','Baruipur':'বারুইপুর','Esplanade':'এসপ্ল্যানেড','Howrah':'হাওড়া',
    'Ranaghat':'রানাঘাট','Krishnanagar':'কৃষ্ণনগর','Malda':'মালদা','Raiganj':'রায়গঞ্জ',
    'Balurghat':'বালুরঘাট','Suri':'সিউড়ি','Sainthia':'সাঁইথিয়া','Bolpur':'বোলপুর',
    'Kalna':'কালনা','Guskara':'গুসকরা','Katwa':'কাটোয়া','Bandel':'বান্দেল',
    'Chandannagar':'চন্দননগর','Kalyani':'কল্যাণী','Barasat':'বারাসাত','Barrackpore':'ব্যারাকপুর',
    'Garia':'গড়িয়া','Berhampore':'বহরমপুর','Berhampur':'বহরমপুর','Salar':'সালার',
    'Kirnahar':'কীর্ণাহার','Karunamoyee':'করুণাময়ী','Karunamayee':'করুণাময়ী',
    'Belpahari':'বেলপাহাড়ি','Sonamukhi':'সোনামুখী','Patrasayer':'পাত্রসায়ের',
    'Onda':'ওন্দা','Mukutmanipur':'মুকুটমণিপুর','Ranibandh':'রানিবাঁধ','Simlapal':'সিমলাপাল',
    'Kharagpur (Town)':'খড়্গপুর (টাউন)','Egra':'এগরা','Ramnagar':'রামনগর','Kalinagar':'কালীনগর',
    'Kakdwip':'কাকদ্বীপ','Namkhana':'নামখানা','Falta':'ফলতা','Diamond Harbour':'ডায়মন্ড হারবার',
    'Jaynagar':'জয়নগর','Bagnan':'বাগনান','Amtala':'আমতলা','Behala':'বেহালা',
    'Nabadwip Dham':'নবদ্বীপ ধাম','Sainthia Town':'সাঁইথিয়া টাউন','Panagarh':'পানাগড়',
    'Durgapur (Station)':'দুর্গাপুর (স্টেশন)','Bishnupur (Bankura)':'বিষ্ণুপুর (বাঁকুড়া)',
    'Durgapur (City Center)':'দুর্গাপুর (সিটি সেন্টার)','Durgapur (Bus Stand)':'দুর্গাপুর (বাস স্ট্যান্ড)',
    'Durgapur (Expressway)':'দুর্গাপুর (এক্সপ্রেসওয়ে)','Bankura (Bypass)':'বাঁকুড়া (বাইপাস)',
    'Bankura (Bus Stand)':'বাঁকুড়া (বাস স্ট্যান্ড)','Bankura (Station)':'বাঁকুড়া (স্টেশন)',
    'Bankura (Pump More)':'বাঁকুড়া (পাম্প মোড়)','Bankura (More)':'বাঁকুড়া (মোড়)',
    'Bankura (Satighat Bridge)':'বাঁকুড়া (সতীঘাট ব্রিজ)','Kolkata (Karunamoyee)':'কলকাতা (করুণাময়ী)',
    'Kolkata (Esplanade)':'কলকাতা (এসপ্ল্যানেড)','Kolkata (Dharmatala)':'কলকাতা (ধর্মতলা)',
    'Kolkata (Babughat)':'কলকাতা (বাবুঘাট)',
    /* Common Kolkata-city stop/landmark names. */
    'Howrah Stn':'হাওড়া স্টেশন','Howrah Station':'হাওড়া স্টেশন','Kolkata Stn':'কলকাতা স্টেশন',
    'Kolkata Station':'কলকাতা স্টেশন','Dum Dum':'দমদম','Dum Dum Stn':'দমদম স্টেশন',
    'Nabanna':'নবান্ন','New Town':'নিউ টাউন','Airport':'এয়ারপোর্ট','Airport Gate':'এয়ারপোর্ট গেট',
    'Airport Gate-1':'এয়ারপোর্ট গেট','Airport Gate No-3':'এয়ারপোর্ট গেট',
    'Garia Depot':'গড়িয়া ডিপো','Jadavpur':'যাদবপুর','Ballygunge':'বালিগঞ্জ',
    'Ballygunge Stn':'বালিগঞ্জ স্টেশন','Gariahat':'গড়িয়াহাট','Park Street':'পার্ক স্ট্রিট',
    'Esplanade':'এসপ্ল্যানেড','Sealdah':'শিয়ালদহ','Sealdah-Rajabazar':'শিয়ালদহ-রাজাবাজার',
    'Shyambazar':'শ্যামবাজার','Dunlop':'ডানলপ','Dakshineswar':'দক্ষিণেশ্বর','Behala Chowrastha':'বেহালা চৌরাস্তা',
    'Thakurpukur':'ঠাকুরপুকুর','Joka':'জোকা','Ultadanga':'উল্টোডাঙ্গা','Bagbazar':'বাগবাজার',
    'Hazra':'হাজরা','Rashbehari Ave':'রাসবিহারী অ্যাভিনিউ','EM ByPass':'ইএম বাইপাস',
    'Science City':'সায়েন্স সিটি','Ecospace':'ইকোস্পেস','Eco Space':'ইকোস্পেস',
    'Karunamoyee':'করুণাময়ী','Sector V':'সেক্টর ফাইভ','Salt Lake':'সল্টলেক',
    'Naktala':'নাকতলা','Regent Park':'রিজেন্ট পার্ক','Ranikuthi':'রানিকুঠি',
    'Tollygunge':'টালিগঞ্জ','Park St':'পার্ক স্ট্রিট','Bbd Bag':'বিবিডি বাগ',
    'Bbd.bag':'বিবিডি বাগ','Burra Bazar':'বড়বাজার','Howrah Bridge East':'হাওড়া ব্রিজ পূর্ব',
    'Sinthi More':'সিন্থি মোড়','Chiria More':'চিড়িয়ামোড়','Paikpara':'পাইকপাড়া',
    'Central Jail':'সেন্ট্রাল জেল','Nager Bazar':'নগরবাজার','Jadavpore':'যাদবপুর',
    'Bally Khal':'বালি খাল','Malancha':'মালঞ্চ','Kolaghat':'কোলাঘাট','Chandrakona Road':'চন্দ্রকোনা রোড',
    'Chandrakona Town':'চন্দ্রকোনা টাউন','Garhbeta':'গড়বেতা','Nandigram':'নন্দীগ্রাম',
    'Jamuria':'জামুড়িয়া','Sonachura':'সোনাচুড়া','Gopiganj':'গোপীগঞ্জ','Garhbhowanipur':'গড়ভবানীপুর'
  };

  var KEYS = Object.keys(PLACES).sort(function(a,b){ return b.length-a.length; });

  function isBn() { return d.body && d.body.classList.contains('lang-bn'); }
  function translate(s) {
    var r = String(s == null ? '' : s);
    if (!isBn()) return r;
    for (var i=0;i<KEYS.length;i++) {
      var k=KEYS[i];
      if (r.indexOf(k) > -1) r = r.split(k).join(PLACES[k]);
    }
    return r;
  }
  function translatePlace(s) {
    var raw=String(s == null ? '' : s);
    return isBn() && PLACES[raw] ? PLACES[raw] : translate(raw);
  }
  function apply(lang, emit) {
    var next = lang === 'bn' ? 'bn' : 'en';
    if (d.body) d.body.classList.toggle('lang-bn', next === 'bn');
    if (d.documentElement) d.documentElement.setAttribute('lang', next);
    var en=d.getElementById('langEn')||d.getElementById('langEN');
    var bn=d.getElementById('langBn')||d.getElementById('langBN');
    if(en){
      var enOn=next==='en';
      en.classList.toggle('on',enOn); en.classList.toggle('active',enOn); en.classList.toggle('is-active',enOn);
      en.setAttribute('aria-pressed',enOn?'true':'false');
      en.style.background=enOn?'var(--amber-soft,#f6e7c6)':'transparent';
      en.style.borderColor=enOn?'var(--amber,#b8791f)':'var(--line,#d8cfc0)';
      en.style.fontWeight=enOn?'800':'700';
    }
    if(bn){
      var bnOn=next==='bn';
      bn.classList.toggle('on',bnOn); bn.classList.toggle('active',bnOn); bn.classList.toggle('is-active',bnOn);
      bn.setAttribute('aria-pressed',bnOn?'true':'false');
      bn.style.background=bnOn?'var(--amber-soft,#f6e7c6)':'transparent';
      bn.style.borderColor=bnOn?'var(--amber,#b8791f)':'var(--line,#d8cfc0)';
      bn.style.fontWeight=bnOn?'800':'700';
    }
    try { localStorage.setItem('bj-lang',next); localStorage.setItem('seo-lang',next); } catch(e){}
    try {
      var isB = next === 'bn';
      var fi = d.getElementById('fromInput');
      var ti = d.getElementById('toInput');
      var si = d.getElementById('stopInput');
      var cr = d.getElementById('crSearch');
      var fq = d.getElementById('fromQ');
      var tq = d.getElementById('toQ');
      var rq = d.getElementById('routeQ');
      if (fi) fi.placeholder = isB ? 'যেমন: বাঁকুড়া' : 'e.g. Bankura';
      if (ti) ti.placeholder = isB ? 'যেমন: দীঘা' : 'e.g. Digha';
      if (si) si.placeholder = isB ? 'যেমন: কোলাঘাট' : 'e.g. Kolaghat';
      if (cr) cr.placeholder = isB ? 'রুট নম্বর বা স্টপ খুঁজুন…' : 'Search route number or stop…';
      if (fq) fq.placeholder = isB ? 'হাওড়া, ডানলপ, S9A…' : 'Howrah, Dunlop, S9A…';
      if (tq) tq.placeholder = isB ? 'এয়ারপোর্ট, বালিগঞ্জ…' : 'Airport, Ballygunge…';
      if (rq) rq.placeholder = isB ? 'S9A, AC-39, 31…' : 'S9A, AC-39, 31…';
    } catch(e) {}
    translateDom(d.body);
    if (emit) {
      try { d.dispatchEvent(new CustomEvent('bj:langchange',{detail:{lang:next}})); } catch(e){}
    }
    return next;
  }
  var ORIGINAL = typeof WeakMap !== 'undefined' ? new WeakMap() : null;
  function translateDom(root) {
    root = root || d.body;
    if (!root) return;
    var walker = d.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode: function(n) {
        var p=n.parentNode;
        if (!p) return NodeFilter.FILTER_REJECT;
        var tag=(p.nodeName||'').toLowerCase();
        if (tag==='script'||tag==='style'||tag==='noscript'||tag==='textarea'||tag==='input'||tag==='option') return NodeFilter.FILTER_REJECT;
        var owner=p.closest ? p.closest('.ac-drop, #stopList, [data-lang-static="en"]') : null;
        if (owner) return NodeFilter.FILTER_REJECT;
        if (!n.nodeValue || !n.nodeValue.trim()) return NodeFilter.FILTER_REJECT;
        return NodeFilter.FILTER_ACCEPT;
      }
    });
    var nodes=[], n;
    while ((n=walker.nextNode())) nodes.push(n);
    for (var i=0;i<nodes.length;i++) {
      var node=nodes[i];
      var raw=ORIGINAL ? (ORIGINAL.has(node) ? ORIGINAL.get(node) : node.nodeValue) : node.nodeValue;
      if (ORIGINAL && !ORIGINAL.has(node)) ORIGINAL.set(node,raw);
      node.nodeValue = translate(raw);
    }
  }

  function get() {
    try {
      var v=localStorage.getItem('bj-lang')||localStorage.getItem('seo-lang');
      if(v==='bn'||v==='en') return v;
    } catch(e){}
    return ((navigator.language||'').toLowerCase().indexOf('bn')===0) ? 'bn' : 'en';
  }
  function set(lang) { return apply(lang, true); }
  function on(fn) { d.addEventListener('bj:langchange',fn); return fn; }

  w.BJLang = { places:PLACES, keys:KEYS, isBn:isBn, translate:translate, translatePlace:translatePlace, translateDom:translateDom, getLang:get, setLang:set, applyLang:apply, onChange:on };
  if (d.readyState === 'loading') d.addEventListener('DOMContentLoaded',function(){ apply(get(),false); });
  else apply(get(),false);
  if (w.MutationObserver) {
    new MutationObserver(function(muts){
      for (var i=0;i<muts.length;i++) {
        for (var j=0;j<muts[i].addedNodes.length;j++) {
          var n=muts[i].addedNodes[j];
          if (n.nodeType===1) translateDom(n);
        }
      }
    }).observe(d.body || d.documentElement,{childList:true,subtree:true});
  }
})(window,document);
;
/* === time-overrides.js === */
/* BusJatri — runtime time overrides
 * Loads data/time-overrides.json and patches bus-data responses at fetch
 * level so corrected times show everywhere (search, bus page) without
 * regenerating any build artifacts. Keep this script FIRST in index.html.
 * Format: { "<bus-id>": { "<stop name>": {"up": "9:30 AM", "down": "…"} } }
 */
(function () {
  'use strict';
  var OVERRIDES = {};
  var ready = fetch('/data/time-overrides.json', { cache: 'no-cache' })
    .then(function (r) { return r.ok ? r.json() : {}; })
    .then(function (o) { OVERRIDES = o || {}; })
    .catch(function () { OVERRIDES = {}; });

  function t2m(t) {
    if (!t) return 0;
    var m = /^(\d{1,2}):(\d{2})\s*(AM|PM)$/i.exec(String(t).trim());
    if (!m) return 0;
    var h = +m[1], mi = +m[2], ap = m[3].toUpperCase();
    if (ap === 'AM') h = h === 12 ? 0 : h; else h = h === 12 ? 12 : h + 12;
    return h * 60 + mi;
  }

  function patchBusDetail(d) { // {id, stoppages:[...]}
    if (!d || !d.id || !d.stoppages) return d;
    var ov = OVERRIDES[d.id]; if (!ov) return d;
    if (ov._dep && !d.departure_time) d.departure_time = ov._dep;
    d.stoppages.forEach(function (s) {
      var t = ov[s.name]; if (!t) return;
      if (t.up) s.up_time = t.up;
      if (t.down) s.down_time = t.down;
    });
    return d;
  }

  function patchIndex(d) { // {buses:[{id,sx,ux,dx}], sn:[...]}
    if (!d || !d.buses) return d;
    d.buses.forEach(function (b) {
      var ov = b.id && OVERRIDES[b.id]; if (!ov) return;
      if (ov._dep && !b.departure_time) b.departure_time = ov._dep;
      if (!b.sx) return;
      b.sx.forEach(function (si, i) {
        var nm = d.sn && d.sn[si]; if (!nm) return;
        var t = ov[nm]; if (!t) return;
        if (t.up) b.ux[i] = t2m(t.up);
        if (t.down) b.dx[i] = t2m(t.down);
      });
    });
    return d;
  }

  var orig = window.fetch;
  window.fetch = function () {
    var url = String(arguments[0] || '');
    var self = this, args = arguments;
    return orig.apply(self, args).then(function (resp) {
      if (!resp.ok) return resp;
      var isDetail = /data\/bus-details\/([^\/?]+)\.json/.test(url) && !/bus-details\.json/.test(url.match(/([^\/?]+)\.json/)[0]);
      var isAgg = /data\/bus-details\.json/.test(url);
      var isIndex = /data\/app-index(-lite)?\.json/.test(url);
      if (!(isDetail || isAgg || isIndex)) return resp;
      return ready.then(function () {
        return resp.clone().json().then(function (j) {
          var out = j;
          try {
            if (isDetail) out = patchBusDetail(j);
            else if (isAgg) { Object.keys(j).forEach(function (k) { patchBusDetail(j[k]); }); }
            else if (isIndex) out = patchIndex(j);
          } catch (e) { /* never break the app */ }
          return new Response(JSON.stringify(out), {
            status: 200, statusText: 'OK',
            headers: { 'Content-Type': 'application/json' }
          });
        });
      }).catch(function () { return resp; });
    });
  };
})();
;
/* === app.js === */
/* BusJatri — app logic. Hash-based router over a single local JSON dataset. */

let DATA = null, BUSES = {}, ROUTES = {}, STOPS = {}, FULL_BUSES = null, LANG = 'en', SN = [], TOP_ROUTES = null, FULL_PROMISE = null;

const ICONS = {
  bus: '<svg class="icon" viewBox="0 0 24 24"><path d="M4 16V6a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v10"/><path d="M4 16h16"/><path d="M4 16v2a1 1 0 0 0 1 1h1a1 1 0 0 0 1-1v-2"/><path d="M17 16v2a1 1 0 0 0 1 1h1a1 1 0 0 0 1-1v-2"/><path d="M6 10h12"/><circle cx="7.5" cy="16" r="0"/></svg>',
  sun: '<svg class="icon" viewBox="0 0 24 24"><circle cx="12" cy="12" r="4"/><path d="M12 2v2.5M12 19.5V22M4.2 4.2l1.8 1.8M18 18l1.8 1.8M2 12h2.5M19.5 12H22M4.2 19.8 6 18M18 6l1.8-1.8"/></svg>',
  moon: '<svg class="icon" viewBox="0 0 24 24"><path d="M20.5 14.5a8.5 8.5 0 1 1-9-11 7 7 0 0 0 9 11Z"/></svg>',
  chevronLeft: '<svg class="icon" viewBox="0 0 24 24"><path d="M14.5 5 8 12l6.5 7"/></svg>',
  clock: '<svg class="icon" viewBox="0 0 24 24"><circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/></svg>',
  map: '<svg class="icon" viewBox="0 0 24 24"><path d="M9 4 3 6.5v13L9 17l6 3 6-2.5v-13L15 7 9 4Z"/><path d="M9 4v13M15 7v13"/></svg>',
  pin: '<svg class="icon" viewBox="0 0 24 24"><path d="M12 21s7-6.1 7-11.3A7 7 0 0 0 5 9.7C5 14.9 12 21 12 21Z"/><circle cx="12" cy="9.5" r="2.3"/></svg>',
  stops: '<svg class="icon" viewBox="0 0 24 24"><circle cx="6" cy="6" r="2"/><circle cx="6" cy="18" r="2"/><path d="M6 8v8"/><path d="M6 12h9a3 3 0 0 0 3-3V7"/></svg>',
  search: '<svg class="icon" viewBox="0 0 24 24"><circle cx="10.5" cy="10.5" r="6.5"/><path d="m20 20-4.3-4.3"/></svg>',
  mountain: '<svg class="icon" viewBox="0 0 24 24"><path d="m3 19 6.5-11L14 15l2.5-4L21 19Z"/></svg>',
  waves: '<svg class="icon" viewBox="0 0 24 24"><path d="M2 8c2 2 4 2 6 0s4-2 6 0 4 2 6 0"/><path d="M2 14c2 2 4 2 6 0s4-2 6 0 4 2 6 0"/><path d="M2 20c2 2 4 2 6 0s4-2 6 0 4 2 6 0"/></svg>',
  landmark: '<svg class="icon" viewBox="0 0 24 24"><path d="M4 10h16L12 4z"/><path d="M5 10v9M9 10v9M15 10v9M19 10v9"/><path d="M3 21h18"/></svg>',
  building: '<svg class="icon" viewBox="0 0 24 24"><rect x="5" y="3" width="14" height="18" rx="1"/><path d="M9 7h.01M9 11h.01M9 15h.01M15 7h.01M15 11h.01M15 15h.01"/></svg>',
  factory: '<svg class="icon" viewBox="0 0 24 24"><path d="M3 21V11l5 3v-3l5 3V9l5 3v9Z"/><path d="M3 21h18"/><path d="M8 5.5c0-1 1-1 1-2s-1-1-1-2"/></svg>',
  train: '<svg class="icon" viewBox="0 0 24 24"><rect x="5" y="4" width="14" height="13" rx="3"/><path d="M5 11h14"/><circle cx="9" cy="17.5" r="1.4"/><circle cx="15" cy="17.5" r="1.4"/><path d="m8 21-2 2M16 21l2 2"/></svg>',
  trees: '<svg class="icon" viewBox="0 0 24 24"><path d="M8 3 4 9h2l-3 5h4v6M8 3l4 6h-2l3 5h-4"/><path d="M17 7l-3.5 6H15l-2.5 4.5H18v5.5"/></svg>',
  cog: '<svg class="icon" viewBox="0 0 24 24"><circle cx="12" cy="12" r="3"/><path d="M12 3v2.2M12 18.8V21M21 12h-2.2M5.2 12H3M18.4 5.6l-1.5 1.5M7.1 16.9l-1.5 1.5M18.4 18.4l-1.5-1.5M7.1 7.1 5.6 5.6"/></svg>',
  dome: '<svg class="icon" viewBox="0 0 24 24"><path d="M5 15a7 7 0 0 1 14 0"/><path d="M3 19h18M12 8V4M10 4h4"/><path d="M6 15v4M18 15v4"/></svg>',
  compass: '<svg class="icon" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="m14.5 9.5-1.8 5.2-5.2 1.8 1.8-5.2z"/></svg>',
  ticket: '<svg class="icon" viewBox="0 0 24 24"><path d="M3 8a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v2a2 2 0 0 0 0 4v2a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-2a2 2 0 0 0 0-4Z"/><path d="M10 6v12" stroke-dasharray="2 3"/></svg>',
  alert: '<svg class="icon" viewBox="0 0 24 24"><path d="M12 3 2 20h20L12 3Z"/><path d="M12 10v4M12 17h.01"/></svg>',
  info: '<svg class="icon" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M12 11v5.5M12 7.5h.01"/></svg>',
  data: '<svg class="icon" viewBox="0 0 24 24"><path d="M4 6c0-1.7 3.6-3 8-3s8 1.3 8 3-3.6 3-8 3-8-1.3-8-3Z"/><path d="M4 6v12c0 1.7 3.6 3 8 3s8-1.3 8-3V6"/><path d="M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/></svg>',
};

const BN_PLACES = (window.BJLang && window.BJLang.places) || {};
const BN_PLACE_KEYS = (window.BJLang && window.BJLang.keys) || [];
function pn(s) {
  return (LANG === 'bn' && BN_PLACES[s]) ? BN_PLACES[s] : s;
}
function bnBusName(s) {
  if (window.BJLang) return window.BJLang.translate(s);
  return String(s == null ? '' : s);
}

const PLACE_ICONS = {
  Mukutmanipur: 'waves', Digha: 'waves', Bankura: 'landmark', Kolkata: 'building',
  Asansol: 'factory', Burdwan: 'train', Jhargram: 'trees', Purulia: 'mountain',
  Durgapur: 'cog', Khatra: 'bus', Bishnupur: 'dome', Medinipur: 'pin',
  Tarapith: 'dome', Mayapur: 'dome', Darjeeling: 'mountain',
};
const FEATURED_PLACES = ['Kolkata', 'Digha'];

const POPULAR_PLACES = [
  { name: 'Digha', tag: 'Sea Beach' },
  { name: 'Mukutmanipur', tag: 'Lake & Dam' },
  { name: 'Bishnupur', tag: 'Terracotta Temples' },
  { name: 'Jhargram', tag: 'Forest & Palaces' },
  { name: 'Purulia', tag: 'Hills & Falls' },
  { name: 'Tarapith', tag: 'Temple Town' },
  { name: 'Mayapur', tag: 'Pilgrimage' },
  { name: 'Bolpur', tag: 'Shantiniketan' },
  { name: 'Kolkata', tag: 'City of Joy' },
  { name: 'Mandarmani', tag: 'Beach Resort' },
  { name: 'Bankura', tag: 'Heritage Trails' },
  { name: 'Darjeeling', tag: 'Hill Station' },
];

function icon(name) { return ICONS[name] || ''; }

function renderInitialSkeleton() {
  if (document.querySelector('#app .hero')) return; /* 2026-09-25: static hero in index.html already painted */
  document.getElementById('app').innerHTML = `
  <div class="hero">
    <div class="hero-inner skel-hero">
      <div class="skel skel-line" style="width:40%;height:26px"></div>
      <div class="skel skel-line" style="width:60%"></div>
      <div class="skel" style="height:150px;border-radius:20px;margin-top:20px"></div>
    </div>
  </div>
  <div class="section"><div class="container">
    <div class="skel skel-line" style="width:160px;height:20px;margin:0 0 16px"></div>
    <div class="skel-grid">${Array(8).fill('<div class="skel skel-card"></div>').join('')}</div>
  </div></div>`;
}

async function loadData() {
  renderInitialSkeleton();
  try {
    let home = (typeof window !== 'undefined' && window.__bjHomePromise) ? await window.__bjHomePromise : null;
    if (!home) {
      const res = await fetch('data/home-index.json');
      if (!res.ok) throw new Error('HTTP ' + res.status);
      home = await res.json();
    }
    DATA = { meta: home.meta || {} };
    SN = home.sn || [];
    TOP_ROUTES = home.top || [];
    BUSES = {}; ROUTES = {}; STOPS = {};
    window.addEventListener('hashchange', render);
    if (typeof window !== 'undefined' && window.__bjPendingSearch) {
      window.__bjPendingSearch = false;
      doSearch();
    } else {
      render();
    }
    var kicked = false;
    var kick = function () {
      if (kicked) return;
      if (document.visibilityState === 'hidden') { setTimeout(kick, 5000); return; }
      kicked = true;
      ensureFullData().then(function () { renderBoard(); }).catch(function () {});
    };
    if (typeof requestIdleCallback === 'function') {
      requestIdleCallback(function () { setTimeout(kick, 250); }, { timeout: 1000 });
    } else {
      setTimeout(kick, 700);
    }
    document.addEventListener('input', function () {
      if (DATA && DATA.buses) return;
      kick();
    }, { passive: true });
    document.addEventListener('focusin', function () {
      if (DATA && DATA.buses) return;
      kick();
    }, { passive: true, capture: true });
    document.addEventListener('pointerdown', function (ev) {
      if (DATA && DATA.buses) return;
      if (ev.target && ev.target.closest && ev.target.closest('.search-box, .route-chips, .place-cards')) kick();
    }, { passive: true });
  } catch (e) {
    try {
      await ensureFullData();
      window.addEventListener('hashchange', render);
      render();
      return;
    } catch (e2) {}
    document.getElementById('app').innerHTML = `
    <div class="container"><div class="error-panel">
      ${icon('alert')}
      <p><strong>Could not load the timetable.</strong><br>${esc(e.message)}</p>
      <button class="retry-btn" onclick="loadData()">Try again</button>
    </div></div>`;
  }
}

function ensureFullData() {
  if (DATA && DATA.buses) return Promise.resolve();
  if (!FULL_PROMISE) {
    FULL_PROMISE = fetch('data/app-index.json').then(function (res) {
      if (!res.ok) { FULL_PROMISE = null; throw new Error('HTTP ' + res.status); }
      return res.json();
    }).then(function (full) {
      DATA = full;
      BUSES = {};
      DATA.buses.forEach(b => BUSES[b.id] = b);
      ROUTES = DATA.routes || {};
      STOPS = DATA.stops || {};
      if (DATA.sn && DATA.sn.length) SN = DATA.sn;
      __BJ_STOP_IDX = null;
      if (typeof window !== 'undefined' && typeof requestAnimationFrame === 'function') {
        setTimeout(function () { try { bjBuildStopIdx(); } catch (e) {} }, 50);
      }
    });
  }
  return FULL_PROMISE;
}

function setLang(l) {
  if (window.BJLang) return window.BJLang.setLang(l);
  LANG = l === 'bn' ? 'bn' : 'en';
  document.body.classList.toggle('lang-bn', LANG === 'bn');
  render();
}

/* Central language system owns the state; homepage only updates its renderer. */
document.addEventListener('bj:langchange', function (ev) {
  var next = ev && ev.detail && ev.detail.lang === 'bn' ? 'bn' : 'en';
  if (LANG !== next) {
    LANG = next;
    render();
  }
});

function toggleTheme() {
  const cur = document.body.classList.contains('dark') ||
    document.documentElement.getAttribute('data-theme') === 'dark' ? 'dark' : 'light';
  const next = cur === 'dark' ? 'light' : 'dark';
  document.body.classList.toggle('dark', next === 'dark');
  document.documentElement.setAttribute('data-theme', next);
  try {
    localStorage.setItem('bj-theme', next);
    localStorage.setItem('seo-theme', next);
  } catch (e) {}
  updateThemeIcon(next);
}

function updateThemeIcon(theme) {
  const btn = document.getElementById('themeBtn');
  if (btn) btn.innerHTML = theme === 'dark' ? icon('sun') : icon('moon');
}

(function () {
  try {
    const saved = localStorage.getItem('bj-theme') || localStorage.getItem('seo-theme');
    if (saved === 'dark' || saved === 'light') {
      document.documentElement.setAttribute('data-theme', saved);
      document.body.classList.toggle('dark', saved === 'dark');
    }
  } catch (e) {}
})();

function esc(s) {
  return String(s || '').replace(/[<>&"]/g, c => ({ '<': '&lt;', '>': '&gt;', '&': '&amp;', '"': '&quot;' }[c]));
}
function slug(s) {
  return String(s || '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$|/g, '');
}

function parseTime(t) {
  if (!t) return null;
  const m = t.match(/(\d{1,2}):(\d{2})\s*(AM|PM)?/i);
  if (!m) return null;
  let h = parseInt(m[1], 10), min = parseInt(m[2], 10);
  const ap = (m[3] || '').toUpperCase();
  if (ap === 'PM' && h < 12) h += 12;
  if (ap === 'AM' && h === 12) h = 0;
  return h * 60 + min;
}

function minutesNow() {
  const d = new Date();
  return d.getHours() * 60 + d.getMinutes();
}

function busTypeBadge(t) {
  if (!t) return '';
  const g = t.toLowerCase();
  if (g.includes('gov') || g.includes('sbstc') || g.includes('nbstc') || g.includes('wbtc'))
    return '<span class="badge badge-govt">Govt</span>';
  if (g.includes('ac') && !g.includes('non'))
    return '<span class="badge badge-ac">AC</span>';
  return '<span class="badge badge-private">Private</span>';
}

function timeOrDash(t) {
  return t ? `<span class="stop-time">${esc(t)}</span>` : `<span class="no-time">—</span>`;
}

/* Time query support (UX audit 2026-09-19): "8:15", "8pm", "20:00" */
function looksLikeTime(q) {
  q = String(q || '').trim().toLowerCase();
  return /^\d{1,2}:\d{2}\s*(am|pm)?$/.test(q) || /^\d{1,2}\s*(am|pm)$/.test(q);
}
function parseClock(q) {
  q = String(q || '').trim().toLowerCase().replace(/\s+/g, '');
  const m = /^(\d{1,2})(?::(\d{2}))?(am|pm)?$/.exec(q);
  if (!m) return null;
  let h = +m[1], mi = m[2] ? +m[2] : 0, ap = m[3];
  if (mi > 59) return null;
  if (ap) { if (h < 1 || h > 12) return null; h %= 12; if (ap === 'pm') h += 12; }
  else if (h > 23) return null;
  return h * 60 + mi;
}
function bjSyncClearBtns() {
  ['fromInput', 'toInput', 'stopInput'].forEach(function (id) {
    var inp = document.getElementById(id);
    if (!inp) return;
    var f = inp.closest && inp.closest('.search-field');
    if (f) f.classList.toggle('has-val', !!(inp.value && inp.value.trim()));
  });
}
function bjClearField(id) {
  var inp = document.getElementById(id);
  if (!inp) return;
  inp.value = '';
  bjSyncClearBtns();
  inp.focus();
}
function bjGetRecents() {
  try { return JSON.parse(localStorage.getItem('bj-recent-searches') || '[]') || []; } catch (e) { return []; }
}
function bjSaveRecent(from, to, stop) {
  if (!from && !to && !stop) return;
  try {
    var cur = bjGetRecents();
    var key = (from + '|' + to + '|' + stop).toLowerCase();
    cur = cur.filter(function (x) { return ((x.from || '') + '|' + (x.to || '') + '|' + (x.stop || '')).toLowerCase() !== key; });
    cur.unshift({ from: from, to: to, stop: stop });
    localStorage.setItem('bj-recent-searches', JSON.stringify(cur.slice(0, 4)));
  } catch (e) {}
}
function bjClearRecents() {
  try { localStorage.removeItem('bj-recent-searches'); } catch (e) {}
  bjRenderRecents();
}
function bjRunRecent(i) {
  var item = bjGetRecents()[i];
  if (!item) return;
  var f = document.getElementById('fromInput'), t = document.getElementById('toInput'), s = document.getElementById('stopInput');
  if (f) f.value = item.from || '';
  if (t) t.value = item.to || '';
  if (s) s.value = item.stop || '';
  bjSyncClearBtns();
  doSearch();
}
function bjRenderRecents() {
  var wrap = document.getElementById('bjRecentWrap');
  if (!wrap) return;
  var list = bjGetRecents();
  if (!list.length) { wrap.innerHTML = ''; if (wrap.style) wrap.style.display = 'none'; return; }
  if (wrap.style) wrap.style.display = '';
  wrap.innerHTML = '<span class="bj-rec-lbl"><span class="label-en">Recent:</span><span class="label-bn">সাম্প্রতিক:</span></span>' +
    list.map(function (r, idx) {
      var lbl = (r.from && r.to) ? (esc(r.from) + ' → ' + esc(r.to)) : esc(r.stop || r.from || r.to);
      return '<button type="button" class="bj-rec-chip" onclick="bjRunRecent(' + idx + ')">' + lbl + '</button>';
    }).join('') +
    '<button type="button" class="bj-rec-clr" onclick="bjClearRecents()" aria-label="Clear recent searches" title="Clear recent">✕</button>';
}
document.addEventListener('input', function (e) {
  if (e.target && (e.target.id === 'fromInput' || e.target.id === 'toInput' || e.target.id === 'stopInput')) bjSyncClearBtns();
}, { passive: true });
function doSearch() {
  if (window.bjAcHide) window.bjAcHide();
  const from = (document.getElementById('fromInput')?.value || '').trim();
  const to = (document.getElementById('toInput')?.value || '').trim();
  const stop = (document.getElementById('stopInput')?.value || '').trim();
  if (!from && !to && !stop) {
    document.querySelectorAll('.search-btn.is-busy').forEach(b => {
      b.classList.remove('is-busy');
      b.removeAttribute('aria-busy');
    });
    const emptyBox = document.querySelector('.empty-search');
    const sb = document.querySelector('.search-box');
    const fi = document.getElementById('fromInput');
    if (sb) { sb.classList.remove('bj-shake'); void sb.offsetWidth; sb.classList.add('bj-shake'); }
    if (emptyBox) { emptyBox.classList.add('show'); }
    if (fi) fi.focus();
    return;
  }
  const emptyBox = document.querySelector('.empty-search');
  if (emptyBox) emptyBox.classList.remove('show');
  document.querySelectorAll('.search-btn').forEach(b => {
    b.classList.add('is-busy');
    b.setAttribute('aria-busy', 'true');
  });
  bjSaveRecent(from, to, stop);
  const q = new URLSearchParams();
  if (from) q.set('from', from);
  if (to) q.set('to', to);
  if (stop) q.set('stop', stop);
  const targetHash = '#/search?' + q.toString();
  if (window.__BJ_SEARCH_CACHE) delete window.__BJ_SEARCH_CACHE[targetHash];
  if (location.hash === targetHash) {
    render();
  } else {
    location.hash = targetHash;
  }
}

function swapFromTo() {
  const f = document.getElementById('fromInput');
  const t = document.getElementById('toInput');
  if (!f || !t) return;
  const tmp = f.value; f.value = t.value; t.value = tmp;
  bjSyncClearBtns();
}

function quickSearch(name) {
  const q = new URLSearchParams();
  q.set('from', name);
  location.hash = '#/search?' + q.toString();
}

/* 2026-09-28: same-name-different-place traps. 'Durgapur Bridge' is a
   Kolkata (Behala) landmark on Diamond Harbour Road and 'Dakshin Durgapur'
   is a South 24 Parganas village near Joynagar — neither is Durgapur city
   (Bardhaman district), so both are blocked from matching 'durgapur'. */
const PLACE_TRAPS = {
  'durgapurbridge': ['durgapur'],
  'dakshindurgapur': ['durgapur']
};

/* 2026-10-10: consonant-skeleton collisions. "Bankra" (a Howrah-district
   locality, incl. "Bankra More") and "Bankura" (the district town) both
   reduce to the skeleton "bnkr", so the fuzzy tier below made e.g. WBTC
   AC-2 - which stops at "Bankra More" - show up on the Bankura place page.
   These pairs are genuinely different places and must never cross-match. */
const DISTINCT_PLACE_PAIRS = [['bankra', 'bankura']];
function distinctPlaceBlocked(v, q) {
  for (let i = 0; i < DISTINCT_PLACE_PAIRS.length; i++) {
    const a = DISTINCT_PLACE_PAIRS[i][0], b = DISTINCT_PLACE_PAIRS[i][1];
    const hasA = v.includes(a), hasB = v.includes(b);
    if (hasA && !hasB && q.includes(b) && !q.includes(a)) return true;
    if (hasB && !hasA && q.includes(a) && !q.includes(b)) return true;
  }
  return false;
}
function placeMatchesCore(value, query) {
  const v = String(value || '').toLowerCase().trim();
  const q = String(query || '').toLowerCase().trim();
  if (!v || !q) return false;
  const compact = s => s.replace(/[^a-z0-9\u0980-\u09ff]/g, '');
  const _vcRaw = compact(v);
  const _qcRaw = compact(q);
  if (!_vcRaw || !_qcRaw) return false;
  if (PLACE_TRAPS[_vcRaw] && PLACE_TRAPS[_vcRaw].indexOf(_qcRaw) > -1) return false;
  if (v.includes(q)) return true;
  const vc = _vcRaw.replace(/ac$/, '');
  const qc = _qcRaw.replace(/ac$/, '');
  if (!vc || !qc) return false;
  if (vc === qc || (qc.length >= 2 && vc.includes(qc))) return true;
  if (distinctPlaceBlocked(v, q)) return false;
  /* Fuzzy tier for Bengali transliteration variants: compare consonant
     skeletons (Mallarpur/Mollarpur, Medinipur/Midnapore, Tarapith/...
     Tarapeeth). Only for queries with at least 4 consonants so short
     words like 'pur' cannot match every place. */
  const skel = s => s.replace(/[^bcdfghjklmnpqrstvwxyz]/g, '');
  const vs = skel(v), qs = skel(q);
  /* 2026-10-10: EXACT skeleton only. The old containment branch
     (vs.includes(qs) && diff <= 2) let a longer value match a shorter
     query on consonants alone - "Bankra More" (bnkrmr) matched the query
     "bankura" (bnkr) and put WBTC AC-2 on the Bankura page. Spelling
     variants that matter here (Medinipur/Midnapore, Mallarpur/Mollarpur)
     all have IDENTICAL skeletons, so equality is enough. */
  if (qs.length >= 4 && vs === qs) return true;
  /* 2026-09-29: qualifier tier — query adds a generic suffix to a shorter
     value, e.g. value "Howrah" should match query "howrah station" or
     "howrah bus stand". Reverse of the v.includes(q) tier above. Only
     whitelisted suffix words, value >= 4 chars, so unrelated strings
     can't creep in; PLACE_TRAPS above still apply. */
  if (vc.length >= 4 && qc.startsWith(vc)) {
    const rem = qc.slice(vc.length);
    if (/^(station|stn|busstand|bustand|junction|jn|terminal|depot|court|airport|road|rd|stand|college|university|stadium)$/.test(rem)) return true;
  }
  return false;
}

/* Place alias groups: same town, different names (Bengali vs English
   spellings). The data mixes these spellings, so expand both sides of
   every comparison through the group table. Covers from/to route
   search, stoppage search and place pages (all use placeMatches). */
const PLACE_ALIAS_GROUPS = [
  ['contai', 'kanthi'],
  ['berhampore', 'baharampur'],
  ['bardhaman', 'burdwan'],
  /* 2026-09-28: +babughat/dharmatala — normal users type 'kolkata', SBSTC/private
     intercity termini must be found. Howrah stays a separate city (user decision). */
  ['kolkata', 'calcutta', 'esplanade', 'santragachi', 'garia', 'tollygunge', 'kudghat', 'karunamoyee', 'babughat', 'dharmatala', 'dharmatola'],
  ['bolpur', 'santiniketan'],
  ['tarakeswar', 'tarakeshwar'],
  ['malda', 'english bazar', 'malda town'],
  ['cooch behar', 'koch bihar'],
  ['krishnanagar', 'krishnagar']
];
const PLACE_ALIAS = {};
PLACE_ALIAS_GROUPS.forEach(function (g) { g.forEach(function (n) { PLACE_ALIAS[n] = g; }); });
/* 2026-09-28: display-only canonical names — multi-stand towns read as one
   family: 'Durgapur Station' -> 'Durgapur (Station)', 'Bankura Bypass' ->
   'Bankura (Bypass)', intercity termini get their city: 'Karunamoyee' ->
   'Kolkata (Karunamoyee)'. Data files stay untouched (3,363 SEO pages safe);
   WBTC/Mini Bus city buses keep their raw locality names. */
const DISPLAY_NAME = {
  'durgapur station': 'Durgapur (Station)',
  'durgapur st.': 'Durgapur (Station)',
  'durgapur st': 'Durgapur (Station)',
  'durgapur city center': 'Durgapur (City Center)',
  'durgapur city centre': 'Durgapur (City Center)',
  'durgapur bus stand': 'Durgapur (Bus Stand)',
  'durgapur expressway': 'Durgapur (Expressway)',
  'bankura bypass': 'Bankura (Bypass)',
  'bankura bus stand': 'Bankura (Bus Stand)',
  'bankura station': 'Bankura (Station)',
  'bankura pump more': 'Bankura (Pump More)',
  'bankura pump': 'Bankura (Pump)',
  'bankura more': 'Bankura (More)',
  'bankura satighat bridge': 'Bankura (Satighat Bridge)',
  'karunamoyee': 'Kolkata (Karunamoyee)',
  'saltlake karunamoyee': 'Kolkata (Karunamoyee)',
  'esplanade': 'Kolkata (Esplanade)',
  'dharmatala': 'Kolkata (Dharmatala)',
  'dharmatola': 'Kolkata (Dharmatala)',
  'babughat': 'Kolkata (Babughat)'
};
function dispName(name, operator) {
  const d = DISPLAY_NAME[String(name || '').toLowerCase().trim()];
  if (!d) return name;
  if (/WBTC|Mini Bus/i.test(String(operator || ''))) return name;
  return d;
}
let __BN_REV = null;
function bnRevMap() {
  if (__BN_REV && __BN_REV.size) return __BN_REV;
  const m = new Map();
  const src = (typeof window !== 'undefined' && window.BJLang && window.BJLang.places) || BN_PLACES || {};
  Object.keys(src).forEach(function (en) {
    const bn = String(src[en] || '').trim();
    if (!bn) return;
    const keys = [bn, bn.replace(/\s+/g, '')];
    keys.forEach(function (k) {
      let arr = m.get(k);
      if (!arr) { arr = []; m.set(k, arr); }
      const el = en.toLowerCase();
      if (arr.indexOf(el) === -1) arr.push(el);
    });
  });
  if (m.size) __BN_REV = m;
  return m;
}
function bnToEnVariants(q) {
  const raw = String(q || '').trim();
  if (!/[\u0980-\u09ff]/.test(raw)) return [];
  const rev = bnRevMap();
  const compactBn = raw.replace(/\s+/g, '');
  const out = [];
  const addAll = arr => { if (arr) arr.forEach(x => { if (out.indexOf(x) === -1) out.push(x); }); };
  addAll(rev.get(raw));
  addAll(rev.get(compactBn));
  if (!out.length && compactBn.length >= 2) {
    rev.forEach(function (ens, bnKey) {
      if (bnKey.indexOf(compactBn) === 0 || (compactBn.length >= 3 && bnKey.indexOf(compactBn) > -1)) addAll(ens);
    });
  }
  return out;
}
if (typeof window !== 'undefined') window.bnToEnVariants = bnToEnVariants;
function aliasVariants(name) {
  const k = String(name || '').toLowerCase().trim();
  const out = [k];
  const bnEn = bnToEnVariants(k);
  const seeds = bnEn.length ? out.concat(bnEn) : out;
  const expanded = seeds.slice();
  seeds.forEach(function (s) {
    const g = PLACE_ALIAS[s];
    if (g) g.forEach(function (a) { if (expanded.indexOf(a) === -1) expanded.push(a); });
  });
  return expanded;
}
const __PM_Q = new Map();
function placeMatches(value, query) {
  const vStr = String(value || ''), qStr = String(query || '');
  if (!vStr || !qStr) return false;
  let qMap = __PM_Q.get(qStr);
  if (!qMap) {
    if (__PM_Q.size >= 40) __PM_Q.clear();
    qMap = new Map();
    __PM_Q.set(qStr, qMap);
  }
  const hit = qMap.get(vStr);
  if (hit !== undefined) return hit;
  let ok = placeMatchesCore(vStr, qStr);
  if (!ok) {
    const aq = aliasVariants(qStr);
    for (let i = 0; i < aq.length; i++) {
      if (placeMatchesCore(vStr, aq[i])) { ok = true; break; }
    }
  }
  if (!ok) {
    const av = aliasVariants(vStr);
    for (let i = 0; i < av.length; i++) {
      if (placeMatchesCore(av[i], qStr)) { ok = true; break; }
    }
  }
  qMap.set(vStr, ok);
  return ok;
}

/* Precomputed inverted stop/city index: matches query once against unique
   place names (~4,400) and returns only matching bus objects (< 20 ms). */
let __BJ_STOP_IDX = null;
function bjBuildStopIdx() {
  const buses = (typeof DATA !== 'undefined' && DATA && Array.isArray(DATA.buses)) ? DATA.buses : Object.values(BUSES || {});
  if (__BJ_STOP_IDX && __BJ_STOP_IDX.count === buses.length) return __BJ_STOP_IDX;
  const nameMap = new Map();
  const slugMap = new Map();
  const sn = (typeof DATA !== 'undefined' && DATA && DATA.sn) ? DATA.sn : null;
  const add = (name, b) => {
    if (!name) return;
    let s = nameMap.get(name);
    if (!s) { s = new Set(); nameMap.set(name, s); }
    s.add(b);
  };
  for (let i = 0; i < buses.length; i++) {
    const b = buses[i];
    add(b.origin, b);
    add(b.destination, b);
    if (b.stoppages && b.stoppages.length) {
      for (let k = 0; k < b.stoppages.length; k++) add(b.stoppages[k].name, b);
    } else if (b.sx && sn) {
      for (let k = 0; k < b.sx.length; k++) add(sn[b.sx[k]], b);
    }
  }
  const keys = Array.from(nameMap.keys());
  for (let i = 0; i < keys.length; i++) {
    const nm = keys[i];
    const sk = slug(nm);
    let ss = slugMap.get(sk);
    if (!ss) { ss = new Set(); slugMap.set(sk, ss); }
    const bset = nameMap.get(nm);
    if (bset) bset.forEach(b => ss.add(b));
  }
  __BJ_STOP_IDX = { count: buses.length, keys: keys, map: nameMap, slugMap: slugMap, buses: buses };
  return __BJ_STOP_IDX;
}
function bjFindCandidateBuses(query) {
  const idx = bjBuildStopIdx();
  const q = String(query || '').trim();
  if (!q) return idx.buses;
  const out = new Set();
  for (let i = 0; i < idx.keys.length; i++) {
    const nm = idx.keys[i];
    if (placeMatches(nm, q)) {
      const set = idx.map.get(nm);
      if (set) set.forEach(b => out.add(b));
    }
  }
  return Array.from(out);
}
function bjFindBusesBySlug(slugKey) {
  const idx = bjBuildStopIdx();
  const s = idx.slugMap.get(String(slugKey || ''));
  return s ? Array.from(s) : [];
}
if (typeof window !== 'undefined') {
  window.bjFindCandidateBuses = bjFindCandidateBuses;
  window.bjFindBusesBySlug = bjFindBusesBySlug;
}

async function loadFullBus(id) {
  if (FULL_BUSES && FULL_BUSES[id]) return FULL_BUSES[id];
  try {
    const res = await fetch('data/bus-details/' + encodeURIComponent(id) + '.json');
    if (res.ok) {
      const b = await res.json();
      if (!FULL_BUSES) FULL_BUSES = {};
      FULL_BUSES[id] = b;
      return b;
    }
  } catch (e) {}
  await loadFullBusData();
  return FULL_BUSES[id];
}
async function loadFullBusData() {
  if (FULL_BUSES) return FULL_BUSES;
  const res = await fetch('data/bus-details.json');
  if (!res.ok) throw new Error('Could not load bus details (HTTP ' + res.status + ')');
  FULL_BUSES = await res.json();
  return FULL_BUSES;
}
function freshnessNote() {
  const updated = DATA?.meta?.last_updated || '—';
  return `<div class="data-trust" role="note">Data last refreshed: <strong>${esc(updated)}</strong> · Schedules may change. Verify with the operator before travel.</div>`;
}
async function render() {
  const hash = location.hash.slice(1) || '/';
  const app = document.getElementById('app');
  /* 2026-09-25: bus pages only need their own ~1.5 KB bus-details file -
     never make them wait for the full 1.9 MB index. Other data pages
     (search/stop/route/place) do need it; show a spinner while it
     downloads instead of a frozen screen. */
  if (hash !== '/' && hash !== '' && !hash.startsWith('/bus/')) {
    if (!(DATA && DATA.buses)) {
      app.innerHTML = '<div class="container" style="padding:48px 16px;text-align:center">' +
        '<style>@keyframes bjspin{to{transform:rotate(360deg)}}.bj-ldr{display:inline-block;width:34px;height:34px;border:3px solid #e8ddc8;border-top-color:#b8791f;border-radius:50%;animation:bjspin .9s linear infinite;margin-bottom:14px}</style>' +
        '<div class="bj-ldr"></div>' +
        '<div style="font-size:15px">Loading all bus timings…</div>' +
        '<div class="label-bn" style="font-size:13px;color:var(--ink-dim);margin-top:4px">সব বাস টাইম টেবিল লোড হচ্ছে…</div>' +
        '</div>';
    }
    try { await ensureFullData(); } catch (e) {}
  }
  try {
    if (hash === '/' || hash === '') { document.title = 'BusJatri — West Bengal Bus Timetable | বাস যাত্রী'; renderHome(app); }
    else if (hash.startsWith('/search')) await renderSearch(app);
    else if (hash.startsWith('/route/')) renderRoute(app, decodeURIComponent(hash.slice(7)));
    else if (hash.startsWith('/bus/')) {
      app.innerHTML = `<div class="container" style="padding:40px"><div class="loading">Loading bus details…</div></div>`;
      try { await renderBus(app, decodeURIComponent(hash.slice(5))); } catch (e) { app.innerHTML = `<div class="container"><div class="error-panel"><p><strong>Could not load bus details.</strong><br>${esc(e.message)}</p></div></div>`; }
    }
    else if (hash.startsWith('/stop/')) renderStop(app, decodeURIComponent(hash.slice(6)));
    else if (hash.startsWith('/place/')) renderPlace(app, decodeURIComponent(hash.slice(7)));
    else if (hash.startsWith('/about')) renderAbout(app);
    else renderHome(app);
  } finally {
    document.querySelectorAll('.search-btn.is-busy').forEach(b => {
      b.classList.remove('is-busy');
      b.removeAttribute('aria-busy');
    });
  }
  window.scrollTo(0, 0);
  animateStats();
}

function animateStats() {
  document.querySelectorAll('.stat .num[data-target]').forEach(el => {
    const target = parseInt(el.dataset.target, 10) || 0;
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) { el.textContent = target.toLocaleString(); return; }
    const start = performance.now();
    const dur = 700;
    function step(now) {
      const p = Math.min(1, (now - start) / dur);
      const eased = 1 - Math.pow(1 - p, 3);
      el.textContent = Math.round(target * eased).toLocaleString();
      if (p < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  });
}

/* ===================== Live Departures Board (geo-aware) ===================== */
const LV_ORIGINS = [
  { name: 'Kolkata', lat: 22.56263, lon: 88.36304 },
  { name: 'Digha', lat: 21.62776, lon: 87.51965 },
  { name: 'Burdwan', lat: 23.2324, lon: 87.8678 },
  { name: 'Siliguri', lat: 26.71004, lon: 88.42851 },
  { name: 'Bankura', lat: 23.23241, lon: 87.0716 },
];
const LV_FALLBACK = ['Kolkata', 'Digha', 'Burdwan'];
let lvOrigin = null;
let lvNear = [];

function lvHaversine(lat1, lon1, lat2, lon2) {
  const R = 6371;
  const dLat = (lat2 - lat1) * Math.PI / 180;
  const dLon = (lon2 - lon1) * Math.PI / 180;
  const a = Math.sin(dLat/2)**2 + Math.cos(lat1*Math.PI/180)*Math.cos(lat2*Math.PI/180)*Math.sin(dLon/2)**2;
  return R * 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1-a));
}

function detectNearestStand() {
  if (!navigator.geolocation || !navigator.permissions || !navigator.permissions.query) return;
  navigator.permissions.query({ name: 'geolocation' }).then(function (p) {
    if (p.state !== 'granted') return;
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        const { latitude: lat, longitude: lon } = pos.coords;
        lvNear = LV_ORIGINS.map(o => ({ ...o, dist: lvHaversine(lat, lon, o.lat, o.lon) }))
          .sort((a, b) => a.dist - b.dist).slice(0, 4);
        if (lvNear.length && !lvOrigin) lvOrigin = lvNear[0].name;
        renderBoard();
      },
      () => {},
      { timeout: 5000, maximumAge: 300000 }
    );
  }).catch(function () {});
}

function lvGetOrigins() {
  if (lvNear.length) return lvNear;
  return LV_FALLBACK.map(n => ({ name: n, dist: null }));
}

function renderBoard() {
  const wrap = document.getElementById('lvBoard');
  if (!wrap) return;
  if (!lvOrigin) lvOrigin = lvGetOrigins()[0].name;
  const origins = lvGetOrigins();
  const now = minutesNow();
  const clockT = new Date().toLocaleTimeString('en-IN', { hour12: false, timeZone: 'Asia/Kolkata', hour: '2-digit', minute: '2-digit', second: '2-digit' });

  const originStop = STOPS[lvOrigin];
  const deps = originStop
    ? stopDepartures(slug(lvOrigin), originStop.bus_ids || Object.keys(BUSES), 10)
    : [];

  let rows = '';
  if (deps.length) {
    const nextIdx = deps.findIndex(d => d.diff > 0);
    const allPast = nextIdx < 0;
    const idx = allPast ? 0 : nextIdx;
    rows = deps.map((n, i) => {
      let cls = '', right = '';
      if (i === idx) {
        cls = 'next';
        right = `<span class="ltag">${allPast ? (LANG==='bn'?'কাল +':'tmrw +') : (LANG==='bn'?'এখন +':'in ')}${countdownText(n.diff)}</span>`;
      } else if (i > idx && !allPast) {
        right = `<span class="lgone">+${countdownText(n.diff)}</span>`;
      } else {
        cls = 'past';
        right = `<span class="lgone">✓ ${LANG==='bn'?'চলে গেছে':'departed'}</span>`;
      }
      return `<div class="lv-row ${cls}" style="animation-delay:${i*0.07}s" onclick="location.hash='#/bus/${encodeURIComponent(n.b.id)}'">` +
        `<span class="lt">${fmtTime(n.t).replace(' ','')}</span>` +
        `<span class="lnm">${esc(bnBusName(n.b.bus_name))}</span>` +
        `<span class="ldst">→ ${esc(pn(n.b.destination))}</span>` +
        `${right}</div>`;
    }).join('');
  } else if (!(DATA && DATA.buses)) {
    rows = `<div class="lv-row"><span class="lnm">Loading departures...</span></div>`;
  } else {
    rows = `<div class="lv-row"><span class="lnm">${LANG==='bn'?'সময়ের তথ্য নেই':'No timed departures listed'}</span></div>`;
  }

  const geoHtml = lvNear.length
    ? `<div class="lv-geo"><span class="label-en">Detected near</span><span class="label-bn">কাছাকাছি শনাক্ত</span><b>${esc(pn(lvNear[0].name))}</b>${lvNear[0].dist != null ? `<span>${Math.round(lvNear[0].dist)} km</span>` : ''}</div>`
    : `<div class="lv-geo"><span class="label-en">Popular stops</span><span class="label-bn">জনপ্রিয় স্টপ</span></div>`;

  wrap.innerHTML = `
    <div class="lv-clock-wrap">
      <div>
        <div class="lv-clock-label"><span class="ldot"></span> <span class="label-en">Live Departures</span><span class="label-bn">লাইভ ছাড়ার তালিকা</span></div>
        <div class="lv-clock-big">${clockT}<small>IST</small></div>
      </div>
      ${geoHtml}
    </div>
    <div class="lv-board">
      <div class="lv-tabs">${origins.map(o => `<button class="lv-tab${o.name === lvOrigin ? ' on' : ''}" onclick="lvOrigin='${o.name}';renderBoard()">${esc(pn(o.name))}${o.dist != null ? `<span class="dist">${Math.round(o.dist)}km</span>` : ''}</button>`).join('')}</div>
      <div id="lvRows">${rows}</div>
    </div>`;
}

/* ===================== Popular Routes ===================== */
function computePopularRoutes() {
  if (TOP_ROUTES && TOP_ROUTES.length) return TOP_ROUTES;
  const pair = {};
  for (const id in BUSES) {
    const b = BUSES[id];
    const o = (b.origin || '').trim(), d = (b.destination || '').trim();
    if (o && d && o !== d) {
      const key = o + '||' + d;
      pair[key] = (pair[key] || 0) + 1;
    }
  }
  return Object.entries(pair).sort((a, b) => b[1] - a[1]).slice(0, 10)
    .map(([k, n]) => { const [o, d] = k.split('||'); return { from: o, to: d, n }; });
}


/* SEO/via pages that exist as real files (homepage chips/cards link to these) */
const __BJ_SEO_SLUGS = new Set(['cooch-behar-to-siliguri', 'durgapur-to-karunamoyee', 'kolkata-to-haldia', 'burdwan-to-kolkata', 'durgapur-to-esplanade', 'burdwan-to-karunamoyee', 'kolkata-to-durgapur', 'kolkata-to-asansol', 'durgapur-to-kolkata', 'asansol-to-kolkata']);
const __BJ_VIA_SLUGS = new Set(['digha', 'mukutmanipur', 'bishnupur', 'jhargram', 'purulia', 'tarapith', 'mayapur', 'bolpur', 'kolkata', 'mandarmani', 'bankura', 'darjeeling']);
const __BJ_PLACE_IMAGES = new Set(['digha', 'mukutmanipur', 'bishnupur', 'jhargram', 'purulia', 'tarapith', 'mayapur', 'bolpur', 'kolkata', 'mandarmani', 'bankura', 'darjeeling']);
function renderHome(el) {
  const placeCards = POPULAR_PLACES.map((p, i) => {
    const iconName = PLACE_ICONS[p.name] || 'pin';
    const featured = FEATURED_PLACES.includes(p.name) ? ' featured' : '';
    const vslug = String(p.name).toLowerCase().trim().replace(/[^a-z0-9]+/g, '-');
    const hasImg = __BJ_PLACE_IMAGES.has(vslug);
    const cardInner = hasImg
      ? `<img src="img/places/${vslug}.webp" alt="" width="480" height="270" loading="lazy" decoding="async"><div class="place-card-body"><div class="name">${esc(p.name)}</div><div class="place-tag">${esc(p.tag || 'Explore')}</div></div>`
      : `<div class="icon-badge">${icon(iconName)}</div>
      <div class="name">${esc(p.name)}</div>
      <div class="place-tag">${esc(p.tag || 'Explore')}</div>`;
    const cls = `place-card${featured}${hasImg ? ' place-card--img' : ''}`;
    /* 2026-09-28: real link to via/ page; click still opens the SPA place view. */
    return __BJ_VIA_SLUGS.has(vslug)
      ? `<a class="${cls}" style="--i:${i}" href="via/${vslug}" onclick="event.preventDefault();location.hash='#/place/${encodeURIComponent(p.name)}'">${cardInner}</a>`
      : `<div class="${cls}" style="--i:${i}" onclick="location.hash='#/place/${encodeURIComponent(p.name)}'">${cardInner}</div>`;
  }).join('');

  const bjSlug = s => String(s).toLowerCase().trim().replace(/[^a-z0-9]+/g, '-');
  const routeChips = computePopularRoutes().map(p => {
    const hashNav = `location.hash='#/search?from=${encodeURIComponent(p.from)}&to=${encodeURIComponent(p.to)}'`;
    const slug = bjSlug(p.from) + '-to-' + bjSlug(p.to);
    const inner = `${esc(pn(p.from))} <span class="rarr">→</span> ${esc(pn(p.to))}<span class="rcnt">${p.n}</span>`;
    /* 2026-09-28: chips are real <a> links to the SEO page for Google, but
       onclick preventDefault keeps the in-app SPA search UX unchanged. */
    return __BJ_SEO_SLUGS.has(slug)
      ? `<a class="route-chip" href="bus-time-table/${slug}" onclick="event.preventDefault();${hashNav}">${inner}</a>`
      : `<span class="route-chip" onclick="${hashNav}">${inner}</span>`;
  }).join('');

  var homeHTML = `
  <div class="hero">
    <div class="hero-route-line">${icon('bus')}</div>
    <div class="container hero-inner">
      <span class="eyebrow">${icon('ticket')} West Bengal · Route Data</span>
      <h1>Bus<span class="accent">Jatri</span></h1>
      <p class="tagline en">West Bengal's largest bus timetable</p>
      <p class="tagline bn">পশ্চিমবঙ্গের সবচেয়ে বড় বাস টাইম টেবিল</p>
      <div class="search-box">
        <div class="search-row">
          <div class="search-field">
            <label>${icon('pin')} <span class="label-en">From</span><span class="label-bn">কোথা থেকে</span>
              <button type="button" class="field-geo" onclick="if(window.detectLocation)detectLocation(true)" title="Use my current location" aria-label="Detect current location"><svg viewBox="0 0 24 24" width="12" height="12" fill="none" stroke="currentColor" stroke-width="2.2"><circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3"/></svg> <span class="label-en">Near me</span><span class="label-bn">কাছাকাছি</span></button>
            </label>
            <div class="input-wrap">
              <input id="fromInput" placeholder="e.g. Bankura" onkeydown="if(event.key==='Enter')doSearch()">
              <button type="button" class="field-clear" onclick="bjClearField('fromInput')" aria-label="Clear From">✕</button>
            </div>
            <div class="geo-hint">${icon('pin')} <span class="label-en">Detected:</span> <span class="geo-city"></span></div>
          </div>
          <button type="button" class="swap-btn" onclick="swapFromTo()" title="Swap From & To" aria-label="Swap origin and destination"><svg class="icon" viewBox="0 0 24 24"><path d="M7 16V4m0 0L3 8m4-4 4 4M17 8v12m0 0 4-4m-4 4-4-4"/></svg></button>
          <div class="search-field">
            <label>${icon('compass')} <span class="label-en">To</span><span class="label-bn">কোথায়</span></label>
            <div class="input-wrap">
              <input id="toInput" placeholder="e.g. Digha" onkeydown="if(event.key==='Enter')doSearch()">
              <button type="button" class="field-clear" onclick="bjClearField('toInput')" aria-label="Clear To">✕</button>
            </div>
          </div>
          <div class="search-field">
            <label>${icon('stops')} <span class="label-en">Stoppage</span><span class="label-bn">স্টপেজ</span> <span class="via-hint">(optional)</span></label>
            <div class="input-wrap">
              <input id="stopInput" placeholder="e.g. Kolaghat" onkeydown="if(event.key==='Enter')doSearch()">
              <button type="button" class="field-clear" onclick="bjClearField('stopInput')" aria-label="Clear Stoppage">✕</button>
            </div>
          </div>
        </div>
        <div class="search-actions">
          <button type="button" class="search-btn" onclick="doSearch()">${icon('search')}<span class="bj-btn-lbl"> <span class="label-en">Search buses</span><span class="label-bn">খুঁজুন</span></span><span class="bj-btn-busy"><span class="label-en">Searching…</span><span class="label-bn">খোঁজা হচ্ছে…</span></span></button>
          <a class="browse-btn" href="bus-time-table/"><span class="label-en">All timetables</span><span class="label-bn">সব টাইমটেবিল</span> →</a>
        </div>
      </div>
      <div id="bjRecentWrap" class="bj-recent-wrap" style="display:none"></div>
      <div class="empty-search"><p>${icon('search')} <span class="label-en">Fill <strong>From</strong> + <strong>To</strong> for routes, or just a <strong>Stoppage</strong> to see every bus that halts there.</span><span class="label-bn"><strong>কোথা থেকে</strong> ও <strong>কোথায়</strong> লিখুন, অথবা শুধু একটি <strong>স্টপেজ</strong> লিখলে সেখানে থামা সব বাস দেখা যাবে।</span></p></div>
      <div class="stats-inline stats-strip" style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4px;background:var(--surface,#fffcf4);border:1px solid var(--line,rgba(33,28,22,.12));border-radius:12px;padding:9px 4px;margin:14px auto 0;max-width:460px;box-shadow:0 1px 4px rgba(0,0,0,.03);text-align:center;align-items:center">
        <div class="stat-col" style="display:flex;flex-direction:column;align-items:center;justify-content:center;padding:0 2px">
          <div class="stat-num">${(DATA.meta.total_buses || 0).toLocaleString('en-IN')}+</div>
          <div class="stat-lbl" style="font-size:11px;color:var(--ink-dim,#6f6653);margin-top:2px;font-weight:600;white-space:nowrap;letter-spacing:.02em"><span class="label-en">Buses</span><span class="label-bn">টি বাস</span></div>
        </div>
        <div class="stat-col" style="display:flex;flex-direction:column;align-items:center;justify-content:center;padding:0 2px;border-left:1px solid var(--line,rgba(33,28,22,.15));border-right:1px solid var(--line,rgba(33,28,22,.15))">
          <div class="stat-num">${(DATA.meta.total_routes || 0).toLocaleString('en-IN')}+</div>
          <div class="stat-lbl" style="font-size:11px;color:var(--ink-dim,#6f6653);margin-top:2px;font-weight:600;white-space:nowrap;letter-spacing:.02em"><span class="label-en">Routes</span><span class="label-bn">টি রুট</span></div>
        </div>
        <div class="stat-col" style="display:flex;flex-direction:column;align-items:center;justify-content:center;padding:0 2px">
          <div class="stat-num">${(DATA.meta.total_stops || 0).toLocaleString('en-IN')}+</div>
          <div class="stat-lbl" style="font-size:11px;color:var(--ink-dim,#6f6653);margin-top:2px;font-weight:600;white-space:nowrap;letter-spacing:.02em"><span class="label-en">Stoppages</span><span class="label-bn">টি স্টপেজ</span></div>
        </div>
      </div>
  </div>
  </div>
    <section class="home-ops" data-keep="1">
    <div class="home-ops-head">
      <h2><span class="label-en">Popular Operators &amp; Services</span><span class="label-bn">জনপ্রিয় বাস ও পরিষেবা</span></h2>
    </div>
    <div class="op-chips-wrap">
      <a href="bus-time-table/sbstc-buses" class="op-chip">
        <svg class="chip-ic" viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="color:var(--govt,#35608a);flex-shrink:0"><path d="M4 10h16L12 4z"/><path d="M5 10v9M9 10v9M15 10v9M19 10v9"/><path d="M3 21h18"/></svg>
        <span>SBSTC</span>
      </a>
      <a href="bus-time-table/wbtc-buses" class="op-chip">
        <svg class="chip-ic" viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="color:var(--govt,#35608a);flex-shrink:0"><path d="M4 10h16L12 4z"/><path d="M5 10v9M9 10v9M15 10v9M19 10v9"/><path d="M3 21h18"/></svg>
        <span>WBTC</span>
      </a>
      <a href="bus-time-table/nbstc-buses" class="op-chip">
        <svg class="chip-ic" viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="color:var(--govt,#35608a);flex-shrink:0"><path d="M4 10h16L12 4z"/><path d="M5 10v9M9 10v9M15 10v9M19 10v9"/><path d="M3 21h18"/></svg>
        <span>NBSTC</span>
      </a>
      <a href="kolkata-city-bus-timetable" class="op-chip">
        <svg class="chip-ic" viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="color:var(--amber-ink,#6b4610);flex-shrink:0"><path d="M4 16V6a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v10"/><path d="M4 16h16"/><path d="M4 16v2a1 1 0 0 0 1 1h1a1 1 0 0 0 1-1v-2"/><path d="M17 16v2a1 1 0 0 0 1 1h1a1 1 0 0 0 1-1v-2"/><path d="M6 10h12"/><circle cx="7.5" cy="16" r="0"/></svg>
        <span class="label-en">Kolkata City Bus</span><span class="label-bn">কলকাতা সিটি বাস</span>
      </a>
      <a href="bus-time-table/shyamoli-paribahan-buses" class="op-chip">
        <svg class="chip-ic" viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="color:var(--maroon,#a13b2e);flex-shrink:0"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>
        <span class="label-en">Shyamoli</span><span class="label-bn">শ্যামলী</span>
      </a>
      <a href="bus-time-table/volvo-ac-buses" class="op-chip">
        <svg class="chip-ic" viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="color:var(--green,#3f6b42);flex-shrink:0"><line x1="12" y1="2" x2="12" y2="22"/><line x1="2" y1="12" x2="22" y2="12"/><line x1="4.93" y1="4.93" x2="19.07" y2="19.07"/><line x1="19.07" y1="4.93" x2="4.93" y2="19.07"/></svg>
        <span class="label-en">Volvo AC</span><span class="label-bn">ভলভো এসি</span>
      </a>
    </div>
  </section>
  <div class="container home-desk-wrap">
    <div class="section home-desk-board">
      <div id="lvBoard"></div>
    </div>
    <div class="home-desk-side">
      <div class="section">
        <div class="section-title">${icon('map')} <span class="label-en">Popular Routes</span><span class="label-bn">জনপ্রিয় রুট</span></div>
        <div class="route-chips">${routeChips}</div>
      </div>
      <div class="section">
        <div class="section-title">${icon('pin')} <span class="label-en">Popular Destinations</span><span class="label-bn">জনপ্রিয় স্থান</span></div>
        <div class="place-cards">${placeCards}</div>
      </div>
    </div>
  </div>
  <section id="bjHomeGuides" class="home-guides">
    <div class="hg-head">
      <h2><svg class="hg-ic" viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76"/></svg> <span class="label-en">West Bengal Bus &amp; Stand Guides</span><span class="label-bn">বাস স্ট্যান্ড ও ভ্রমণ গাইড</span></h2>
      <a class="hg-all" href="guides/"><span class="label-en">All 20 Guides &rarr;</span><span class="label-bn">সব গাইড (২০টি) &rarr;</span></a>
    </div>
    <div class="hg-grid">
      <a class="hg-card" href="guides/esplanade-babughat-bus-stand-guide">
        <div class="hg-title"><svg class="hg-ic" viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="3" y1="22" x2="21" y2="22"/><line x1="6" y1="18" x2="6" y2="11"/><line x1="10" y1="18" x2="10" y2="11"/><line x1="14" y1="18" x2="14" y2="11"/><line x1="18" y1="18" x2="18" y2="11"/><polygon points="12 2 20 7 4 7"/></svg> <span class="label-en">Esplanade &amp; Babughat Stand</span><span class="label-bn">এসপ্ল্যানেড ও বাবুঘাট স্ট্যান্ড</span></div>
        <div class="hg-sub"><span class="label-en">Metro gates, SBSTC/NBSTC bays &amp; night boarding tips.</span><span class="label-bn">মেট্রো গেট, সরকারি বাস বে ও বোর্ডিং গাইড।</span></div>
      </a>
      <a class="hg-card" href="guides/karunamoyee-salt-lake-bus-stand-guide">
        <div class="hg-title"><svg class="hg-ic" viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="3" width="16" height="16" rx="2"/><path d="M4 11h16"/><path d="M12 3v8"/><path d="m8 19-2 3"/><path d="m18 22-2-3"/><circle cx="8" cy="15" r="1"/><circle cx="16" cy="15" r="1"/></svg> <span class="label-en">Karunamoyee (Salt Lake) Hub</span><span class="label-bn">করুণাময়ী (সল্টলেক) টার্মিনাস</span></div>
        <div class="hg-sub"><span class="label-en">Green Line Metro, Sector V &amp; Durgapur/Burdwan expresses.</span><span class="label-bn">গ্রিন লাইন মেট্রো ও দুর্গাপুর–বর্ধমান এক্সপ্রেস।</span></div>
      </a>
      <a class="hg-card" href="guides/kolkata-to-digha-bus-travel-guide">
        <div class="hg-title"><svg class="hg-ic" viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 12a10.06 10.06 1 0 0-20 0Z"/><path d="M12 12v8a2 2 0 0 0 4 0"/><path d="M12 2v1"/></svg> <span class="label-en">Kolkata to Digha Travel Guide</span><span class="label-bn">কলকাতা–দীঘা ভ্রমণ গাইড</span></div>
        <div class="hg-sub"><span class="label-en">Kolaghat halts, Mandarmani drops &amp; Sunday return tips.</span><span class="label-bn">কোলাঘাট বিরতি, মন্দারমণি ড্রপ ও ফেরার টিপস।</span></div>
      </a>
      <a class="hg-card" href="guides/siliguri-tenzing-norgay-north-bengal-guide">
        <div class="hg-title"><svg class="hg-ic" viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m8 3 4 8 5-5 5 15H2L8 3z"/></svg> <span class="label-en">Siliguri TNCBT &amp; Hills Guide</span><span class="label-bn">শিলিগুড়ি TNCBT ও পাহাড় গাইড</span></div>
        <div class="hg-sub"><span class="label-en">NJP transfers, Dooars NH-17 &amp; Darjeeling hill buses.</span><span class="label-bn">এনজেপি সংযোগ, ডুয়ার্স ও দার্জিলিং রুট।</span></div>
      </a>
      <a class="hg-card" href="guides/bankura-gobindanagar-bus-stand-guide">
        <div class="hg-title"><svg class="hg-ic" viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 6v6"/><path d="M15 6v6"/><path d="M2 12h19.6"/><path d="M18 18h3s.5-1.7.8-2.8c.1-.4.2-.8.2-1.2 0-.4-.1-.8-.2-1.2l-1.4-5C20.1 6.8 19.1 6 18 6H4a2 2 0 0 0-2 2v10h3"/><circle cx="7" cy="18" r="2"/><path d="M9 18h5"/><circle cx="16" cy="18" r="2"/></svg> <span class="label-en">Bankura Gobindanagar Stand</span><span class="label-bn">বাঁকুড়া গোবিন্দনগর স্ট্যান্ড</span></div>
        <div class="hg-sub"><span class="label-en">Machantala pickups, Durgapur, Digha &amp; Mukutmanipur links.</span><span class="label-bn">মাচানতলা, দুর্গাপুর, দীঘা ও মুকুটমণিপুর রুট।</span></div>
      </a>
      <a class="hg-card" href="guides/durgapur-asansol-burdwan-gt-road-guide">
        <div class="hg-title"><svg class="hg-ic" viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 21h18"/><path d="M5 21V9l7-4 7 4v12"/><path d="M9 21v-6h6v6"/></svg> <span class="label-en">Durgapur, Asansol &amp; Burdwan</span><span class="label-bn">দুর্গাপুর, আসানসোল ও বর্ধমান</span></div>
        <div class="hg-sub"><span class="label-en">City Centre vs Station, Nawabhat vs Alisha NH-19 bays.</span><span class="label-bn">সিটি সেন্টার ও নবাহাট–আলিশা স্ট্যান্ড গাইড।</span></div>
      </a>
    </div>
  </section>`;
  /* 2026-09-25: keep the already-painted static hero (from index.html)
     instead of re-rendering it - the identical re-paint after data
     arrives was becoming the LCP element in PSI. Nothing is injected:
     the static markup already contains the geo hint (initially empty)
     and the stats numbers, which are only rewritten if they actually
     changed (a needless innerHTML write re-paints the element and
     resets LCP). The native datalist stays off - ux-fixes.js uses a
     custom autocomplete dropdown. */
  var keepHero = document.querySelector('#app > .hero');
  if (keepHero) {
    var tmp = document.createElement('div');
    tmp.innerHTML = homeHTML;
    var freshHero = tmp.querySelector('.hero');
    if (freshHero) {
      var s1 = keepHero.querySelector('.stats-inline');
      var s2 = freshHero.querySelector('.stats-inline');
      if (s1 && s2 && s1.innerHTML !== s2.innerHTML) s1.innerHTML = s2.innerHTML;
      freshHero.remove();
    }
    /* keep the static Popular Operators section (data-keep) when re-rendering home */
    var keepOps = el.querySelector('[data-keep="1"]');
    var freshOps = tmp.querySelector('[data-keep="1"]');
    if (keepOps && freshOps) freshOps.remove();
    var oldGuides = el.querySelector('#bjHomeGuides');
    if (oldGuides) oldGuides.remove();
    var sib = keepHero.nextElementSibling;
    while (sib) { var nx2 = sib.nextElementSibling; if (sib.getAttribute && sib.getAttribute('data-keep') === '1') break; sib.remove(); sib = nx2; }
    while (tmp.firstChild) el.appendChild(tmp.firstChild);
  } else {
    el.innerHTML = homeHTML;
  }
  bjSyncClearBtns();
  bjRenderRecents();
  renderBoard();
  detectNearestStand();
}

async function renderSearch(el) {
  window.__bjTimeQuery = null;
  const params = new URLSearchParams(location.hash.split('?')[1] || '');
  const from = (params.get('from') || '').toLowerCase().trim();
  const to = (params.get('to') || '').toLowerCase().trim();
  const stop = (params.get('stop') || '').toLowerCase().trim();
  const op = (params.get('op') || '').toLowerCase().trim();
  const opq = op ? op.replace(/-/g, ' ') : '';
  /* compact index (app-index.json) already carries stop names + times:
     search no longer downloads the 5MB detail file */
  let results = Object.values(BUSES);
  if (opq) {
    /* Operator / type filter. 'volvo-ac' is the AC-buses page: show EVERY AC
       bus (Volvo + other AC operators), not just Volvo. */
    var acOnly = (op === 'volvo-ac' || opq === 'volvo ac');
    results = results.filter(b => {
      if (acOnly) {
        var t = (b.bus_type || '').toUpperCase();
        return t.indexOf('AC') > -1 && t.indexOf('NON') === -1;
      }
      return (b.bus_name || '').toLowerCase().includes(opq) ||
        (b.operator || '').toLowerCase().includes(opq) ||
        (b.bus_type || '').toLowerCase().includes(opq) ||
        (b.id || '').toLowerCase().includes(op);
    });
  }

  if (from && to) {
    const posIn = (b, q) => {
      if (placeMatches(b.origin, q)) return 0;
      const sts = b.stoppages || [];
      const idx = sts.findIndex(s => placeMatches(s.name, q));
      if (idx >= 0) return idx + 1;
      if (placeMatches(b.destination, q)) return sts.length + 2;
      return -1;
    };
    results = results.filter(b => {
      const fi = posIn(b, from), ti = posIn(b, to);
      if (!(fi >= 0 && ti >= 0 && fi < ti)) return false;
      if (stop) {
        const si = posIn(b, stop);
        if (si < 0) return false;
      }
      return true;
    });
    if (!results.length && !stop) {
      results = Object.values(BUSES).filter(b => {
        const fi = posIn(b, from), ti = posIn(b, to);
        return fi >= 0 && ti >= 0;
      });
    }
  } else if (stop) {
    results = results.filter(b =>
      (b.stoppages || []).some(s => placeMatches(s.name, stop)) ||
      placeMatches(b.origin, stop) ||
      placeMatches(b.destination, stop)
    );
  } else if ((from || to) && looksLikeTime(from || to) && parseClock(from || to) != null) {
    const q = from || to;
    const target = parseClock(q);
    const cd = t => { const d = Math.abs(t - target) % 1440; return Math.min(d, 1440 - d); };
    results = results.filter(b => parseTime(b.departure_time) != null && cd(parseTime(b.departure_time)) <= 90);
    results.sort((a, b) => cd(parseTime(a.departure_time)) - cd(parseTime(b.departure_time)));
    window.__bjTimeQuery = q;
  } else if (from || to) {
    const q = from || to;
    results = results.filter(b =>
      placeMatches(b.origin, q) ||
      placeMatches(b.destination, q) ||
      (b.bus_name || '').toLowerCase().includes(q) ||
      (b.route || '').toLowerCase().includes(q) ||
      (b.stoppages || []).some(s => placeMatches(s.name, q))
    );
    if (!results.length && q.length >= 3) {
      const partial = q.slice(0, 5);
      results = Object.values(BUSES).filter(b =>
        (b.origin || '').toLowerCase().startsWith(partial) ||
        (b.destination || '').toLowerCase().startsWith(partial) ||
        (b.stoppages || []).some(s => (s.name || '').toLowerCase().startsWith(partial)));
    }
  }

  const now = minutesNow();
  const rel = t => (t == null ? Infinity : (t < now ? t + 1440 : t) - now);
  results.sort((a, b) => rel(parseTime(a.departure_time)) - rel(parseTime(b.departure_time)));

  const near = results.filter(b => {
    const t = parseTime(b.departure_time);
    return t != null && rel(t) <= 180;
  });

  const emptyState = `
    <div class="empty-state">
      ${icon('bus')}
      <p><span class="label-en">No buses found for that route. Try a nearby town instead.</span><span class="label-bn">কোনো বাস পাওয়া যায়নি। কাছাকাছি কোনো শহর চেষ্টা করুন।</span></p>
      <div class="chip-row">
        ${['Bankura', 'Digha', 'Kolkata', 'Durgapur'].map(n => `<span class="sugg-chip" onclick="quickSearch('${n}')">${esc(n)}</span>`).join('')}
      </div>
    </div>`;

  el.innerHTML = `
  <div class="container" style="padding-top:22px;padding-bottom:40px">
    ${freshnessNote()}
    <div class="back-btn" onclick="location.hash='#/'">${icon('chevronLeft')} <span class="label-en">Back</span><span class="label-bn">পিছনে</span></div>
    <h2 class="page-title"><span class="label-en">Search Results</span><span class="label-bn">সার্চ ফলাফল</span> <span style="color:var(--ink-dim);font-family:var(--font-mono);font-size:1rem">(${results.length})</span></h2>
    ${opq ? `<p style="font-size:13.5px;font-weight:600;color:var(--amber);margin:14px 0 4px">${esc(opq.toUpperCase())} buses (operator filter)</p>` : ''}
    <p style="font-size:12px;color:var(--ink-dim);margin:2px 0 4px">Data updated: ${esc(DATA.meta?.last_updated || '')}</p>
    ${window.__bjTimeQuery ? `<p style="color:var(--amber);font-size:13.5px;font-weight:600;margin-bottom:18px">${icon('clock')} Buses departing around ${esc(window.__bjTimeQuery)} (±90 min)</p>` : from || to ? `<p style="color:var(--ink-dim);font-size:13.5px;margin-bottom:18px">${esc(from || '…')} → ${esc(to || '…')}${stop ? ` <span class="badge badge-ac">stop ${esc(stop)}</span>` : ''}</p>` : ''}
    ${stop && !from && !to ? `<p style="color:var(--ink-dim);font-size:13.5px;margin-bottom:18px">${LANG==='bn'?'এই স্টপেজে থামে: ':'Buses halting at '}${esc(stop)}</p>` : ''}
    ${near.length ? `<p class="near-label">${icon('clock')} <span class="label-en">${near.length} buses around current time</span><span class="label-bn">${near.length} বাস বর্তমান সময়ের কাছাকাছি</span></p>` : ''}
    ${results.length ? results.map((b, i) => {
      const t = parseTime(b.departure_time);
      const isNear = t != null && rel(t) <= 180;
      const stopInfo = (() => {
        const q = from || to;
        if (!q) return '';
        const s = (b.stoppages || []).find(x => (x.name || '').toLowerCase().includes(q));
        if (!s || !s.up_time) return '';
        return `<div style="font-size:12.5px;color:var(--amber);font-weight:600;margin-top:2px"><span class="label-en">at your stop (${esc(s.name)}): ${esc(s.up_time)}</span><span class="label-bn">আপনার স্টপ (${esc(pn(s.name))}): ${esc(s.up_time)}</span></div>`;
      })();
      return `<div class="result-item ${isNear ? 'near' : ''}" style="--i:${i}" onclick="location.hash='#/bus/${encodeURIComponent(b.id)}'">
        <div class="ri-main">
          ${isNear ? `<div class="near-label">${icon('clock')} <span class="label-en">Coming up</span><span class="label-bn">আসছে</span></div>` : ''}
          <div class="name">${esc(bnBusName(b.bus_name))} ${b.reg_no ? `<span class="reg">${esc(b.reg_no)}</span>` : ''} ${busTypeBadge(b.bus_type)}</div>
          <div class="route">${esc(pn(b.origin))} → ${esc(pn(b.destination))}</div>
          ${stopInfo}
          <div class="meta">
            <span>${icon('stops')} ${b.total_stoppages || (b.stoppages || []).length} stops</span>
            ${b.operator ? `<span>${esc(b.operator)}</span>` : ''}
            ${b.fare ? `<span>${esc(b.fare)}</span>` : ''}
          </div>
        </div>
        ${b.departure_time ? `<span class="time-pill">${icon('clock')} ${esc(b.departure_time)}</span>` : ''}
      </div>`;
    }).join('') : emptyState}
  </div>`;
}

function renderPlace(el, placeName) {
  document.title = placeName + ' Bus Timetable | BusJatri';
  const q = placeName.toLowerCase();
  const related = Object.values(BUSES).filter(b =>
    /* skip records that carry nothing useful - no timetable and no stops.
       They rendered as a bare card with no time at the bottom of the list. */
    !(!b.departure_time && !(b.total_stoppages > 0)) &&
    (placeMatches(b.origin, q) ||
    placeMatches(b.destination, q) ||
    (b.stoppages || []).some(s => placeMatches(s.name, q)))
  );
  related.sort((a, b) => {
    const ta = parseTime(a.departure_time), tb = parseTime(b.departure_time);
    if (ta == null && tb == null) return 0;
    if (ta == null) return 1;
    if (tb == null) return -1;
    return ta - tb;
  });

  el.innerHTML = `
  <div class="container" style="padding-top:22px;padding-bottom:40px">
    ${freshnessNote()}
    <div class="back-btn" onclick="location.hash='#/'">${icon('chevronLeft')} <span class="label-en">Back</span><span class="label-bn">পিছনে</span></div>
    <h2 class="page-title">${esc(placeName)}</h2>
    <p style="color:var(--ink-dim);font-size:14px;margin-bottom:18px">${related.length} <span class="label-en">buses related to this place</span><span class="label-bn">বাস এই স্থানের সাথে যুক্ত</span></p>
    ${related.map((b, i) => `
      <div class="result-item" style="--i:${i}" onclick="location.hash='#/bus/${encodeURIComponent(b.id)}'">
        <div class="ri-main">
          <div class="name">${esc(bnBusName(b.bus_name))} ${busTypeBadge(b.bus_type)}</div>
          <div class="route">${esc(b.origin)} → ${esc(b.destination)}</div>
          <div class="meta"><span>${icon('stops')} ${b.total_stoppages || 0} stops</span></div>
        </div>
        ${b.departure_time ? `<span class="time-pill">${icon('clock')} ${esc(b.departure_time)}</span>` : (/^(cstc|wbtc|ac-|s-|e-|eb-|c-|v-|d-|m-|[0-9]{1,3}[a-z]?\b)/i.test(b.bus_name || '') ? `<span class="time-pill" style="opacity:.85;font-weight:500">${icon('clock')} <span class="label-en">Frequent (~10-15m)</span><span class="label-bn">ঘন ঘন (১০-১৫ মি.)</span></span>` : `<span class="time-pill" style="opacity:.55;font-weight:500">${icon('clock')} <span class="label-en">Time not listed</span><span class="label-bn">সময় নেই</span></span>`)}
      </div>`).join('') || `<div class="empty-state">${icon('bus')}<p>No buses found for this place.</p></div>`}
  </div>`;
}

function stationBadge(name) {
  const st = (STOPS[name] || {}).nearest_station;
  if (!st) return '';
  const code = st.code ? ` (${esc(st.code)})` : '';
  return `<div style="font-size:11px;color:var(--ink-dim);font-weight:500;margin-top:1px">${icon('train')} Railway: ${esc(st.name)}${code} · ~${st.km} km</div>`;
}

function countdownText(min) {
  if (min <= 0) return 'now';
  const h = Math.floor(min / 60), m = min % 60;
  return h ? `${h}h ${m}m` : `${m}m`;
}

function fmtTime(min) {
  let h = Math.floor(min / 60) % 24;
  const m = min % 60;
  const ap = h >= 12 ? 'PM' : 'AM';
  h = h % 12 || 12;
  return `${h}:${String(m).padStart(2, '0')} ${ap}`;
}

function stopDepartures(slugKey, busIds, limit) {
  const now = minutesNow();
  const out = [];
  for (const id of busIds) {
    const b = BUSES[id];
    if (!b) continue;
    const s = (b.stoppages || []).find(x => slug(x.name) === slugKey);
    let t = s ? parseTime(s.up_time) : null;
    if (t == null && slug(b.origin) === slugKey) t = parseTime(b.departure_time);
    if (t == null) continue;
    let diff = t - now;
    if (diff < 0) diff += 1440;
    out.push({ b, t, diff });
  }
  out.sort((x, y) => x.diff - y.diff);
  return out.slice(0, limit);
}

let nbTicker = null;
function startNextBusTicker() {
  clearInterval(nbTicker);
  nbTicker = setInterval(() => {
    document.querySelectorAll('[data-nbdep]').forEach(el => {
      let d = parseInt(el.dataset.nbdep, 10) - minutesNow();
      if (d < 0) d += 1440;
      el.textContent = countdownText(d);
    });
  }, 30000);
}

async function renderBus(el, id) {
  id = id.split('?')[0];  // strip query (?full=1) so the bus ID resolves
  const b = await loadFullBus(id);
  if (!b) {
    el.innerHTML = `<div class="container" style="padding:40px"><div class="empty-state">${icon('alert')}<p>Bus not found.</p></div><div class="back-btn" onclick="location.hash='#/'">${icon('chevronLeft')} <span class="label-en">Back</span><span class="label-bn">পিছনে</span></div></div>`;
    return;
  }
  const stops = b.stoppages || [];
  const INITIAL = 8;
  const showAll = location.hash.includes('full=1');
  const visible = showAll ? stops : stops.slice(0, INITIAL);

  const stopNames = stops.map(s => s.name).filter(Boolean);
  let mapUrl = '';
  if (stopNames.length >= 2) {
    const origin = encodeURIComponent(stopNames[0] + ', West Bengal');
    const dest = encodeURIComponent(stopNames[stopNames.length - 1] + ', West Bengal');
    const inters = stopNames.slice(1, -1);
    const wsel = [];
    const WN = Math.min(3, inters.length);
    for (let i = 0; i < WN; i++) {
      const n = inters[Math.round(i * (inters.length - 1) / Math.max(1, WN - 1))];
      if (wsel.indexOf(n) === -1) wsel.push(n);
    }
    const waypoints = wsel.map(n => encodeURIComponent(n + ', West Bengal')).join('%7C');
    mapUrl = `https://www.google.com/maps/dir/?api=1&origin=${origin}&destination=${dest}` + (waypoints ? `&waypoints=${waypoints}` : '') + '&travelmode=driving';
  } else if (b.origin && b.destination) {
    mapUrl = `https://www.google.com/maps/dir/?api=1&origin=${encodeURIComponent(b.origin + ', West Bengal')}&destination=${encodeURIComponent(b.destination + ', West Bengal')}&travelmode=driving`;
  }

  el.innerHTML = `
  <div class="container" style="padding-top:22px;padding-bottom:40px">
    ${freshnessNote()}
    <div class="back-btn" onclick="history.length>1?history.back():location.hash='#/'">${icon('chevronLeft')} <span class="label-en">Back</span><span class="label-bn">পিছনে</span></div>
    <div class="bus-detail">
      <h2>${esc(bnBusName(b.bus_name))} ${b.reg_no ? `<span style="font-size:14px;color:var(--ink-dim);font-weight:500;font-family:var(--font-mono)">${esc(b.reg_no)}</span>` : ''}</h2>
      <div class="route-line">${esc(pn(b.origin))} → ${esc(pn(b.destination))} ${busTypeBadge(b.bus_type)}</div>
      <div class="info-grid">
        ${b.departure_time ? `<div class="info-item"><div class="lbl"><span class="label-en">Departure</span><span class="label-bn">ছাড়ার সময়</span></div><div class="val">${esc(b.departure_time)}</div></div>` : ''}
        ${b.arrival_time ? `<div class="info-item"><div class="lbl"><span class="label-en">Arrival</span><span class="label-bn">পৌঁছানোর সময়</span></div><div class="val">${b.is_estimated_arrival ? '~' : ''}${esc(b.arrival_time)} ${b.is_estimated_arrival ? '<span style="font-size:11px;color:var(--amber-ink);font-weight:600"><span class="label-en">(Est.)</span><span class="label-bn">(আনুমানিক)</span></span>' : ''}</div></div>` : ''}
        ${b.operator ? `<div class="info-item"><div class="lbl"><span class="label-en">Operator</span><span class="label-bn">অপারেটর</span></div><div class="val">${esc(b.operator)}</div></div>` : ''}
        ${b.depot_name ? `<div class="info-item"><div class="lbl"><span class="label-en">Depot</span><span class="label-bn">ডিপো</span></div><div class="val">${esc(b.depot_name)}</div></div>` : ''}
        ${b.contact_number && b.contact_number !== 'Not Available !' ? `<div class="info-item"><div class="lbl"><span class="label-en">Contact</span><span class="label-bn">যোগাযোগ</span></div><div class="val"><a href="tel:${esc(b.contact_number)}">${esc(b.contact_number)}</a></div></div>` : ''}
        <div class="info-item"><div class="lbl"><span class="label-en">Stops</span><span class="label-bn">স্টপ</span></div><div class="val">${stops.length || b.total_stoppages || 0}</div></div>
        ${b.fare ? `<div class="info-item"><div class="lbl"><span class="label-en">Fare</span><span class="label-bn">ভাড়া</span></div><div class="val">${esc(b.fare)}</div></div>` : ''}
      </div>
      <p style="font-size:12px;color:var(--ink-dim);margin:10px 0 0">Data updated: ${esc(DATA.meta?.last_updated || '')}</p>
      ${mapUrl ? `<a class="map-btn" href="${mapUrl}" target="_blank" rel="noopener">${icon('map')} <span class="label-en">View route on Google Maps</span><span class="label-bn">গুগল ম্যাপে রুট দেখুন</span></a>` : ''}
      <a class="map-btn btn-whatsapp" href="javascript:void(0)" data-bus="${esc(bnBusName(b.bus_name))}" data-org="${esc(pn(b.origin))}" data-dest="${esc(pn(b.destination))}" data-dep="${esc(b.departure_time || '')}" data-stops="${stops.length || b.total_stoppages || 0}" onclick="shareWhatsApp(this.dataset.bus,this.dataset.org,this.dataset.dest,this.dataset.dep,this.dataset.stops)">${icon('info')} <span class="label-en">Share on WhatsApp</span><span class="label-bn">শেয়ার করুন</span></a>
      ${b.destination && b.destination !== '—' ? `<div class="info-item" id="weatherCard" data-dest="${esc(b.destination)}" style="margin-top:12px"><div class="lbl">Weather in ${esc(b.destination)} (now)</div><div class="val" id="weatherVal">Loading…</div></div>` : ''}
      ${stops.length ? `
        <h3 class="timetable-title">${icon('ticket')} <span class="label-en">Route Timetable</span><span class="label-bn">রুট টাইমটেবিল</span></h3>
        <div class="timetable-head"><span>#</span><span><span class="label-en">Stoppage</span><span class="label-bn">স্টপ</span></span><span style="text-align:right">→ ${esc(pn(b.destination))}</span><span style="text-align:right">← ${esc(pn(b.origin))}</span></div>
        <div class="stops-list">
          ${visible.map(s => `<div class="stop-row">
            <span class="stop-dot"></span>
            <span class="stop-name"><a href="#/stop/${slug(s.name)}">${esc(pn(s.name))}</a></span>
            ${timeOrDash(s.up_time)}
            ${timeOrDash(s.down_time)}
          </div>`).join('')}
        </div>
        ${!showAll && stops.length > INITIAL ? `<button class="show-more-btn" onclick="location.hash='#/bus/${encodeURIComponent(id)}?full=1'">Show all ${stops.length} stops ↓</button>` : ''}
        ${showAll && stops.length > INITIAL ? `<button class="show-more-btn" onclick="location.hash='#/bus/${encodeURIComponent(id)}'">Show less ↑</button>` : ''}
      ` : '<p style="color:var(--ink-dim);margin-top:12px">Stoppage details not available for this bus.</p>'}
    </div>
  </div>`;
  loadWeather();
}

const WMO_CODES = { 0: 'Clear sky', 1: 'Mainly clear', 2: 'Partly cloudy', 3: 'Overcast',
  45: 'Fog', 48: 'Fog', 51: 'Light drizzle', 53: 'Drizzle', 55: 'Heavy drizzle',
  61: 'Light rain', 63: 'Rain', 65: 'Heavy rain', 66: 'Freezing rain', 67: 'Freezing rain',
  71: 'Light snow', 73: 'Snow', 75: 'Heavy snow', 77: 'Snow', 80: 'Light showers',
  81: 'Showers', 82: 'Heavy showers', 85: 'Snow showers', 86: 'Snow showers',
  95: 'Thunderstorm', 96: 'Thunderstorm', 99: 'Thunderstorm' };

async function loadWeather() {
  const card = document.getElementById('weatherCard');
  if (!card) return;
  const dest = card.dataset.dest;
  try {
    const g = await fetch('https://geocoding-api.open-meteo.com/v1/search?count=1&language=en&format=json&name=' +
      encodeURIComponent(dest + ', West Bengal, India')).then(r => r.json());
    if (!g.results || !g.results.length) { card.style.display = 'none'; return; }
    const r = g.results[0];
    const w = await fetch('https://api.open-meteo.com/v1/forecast?latitude=' + r.latitude +
      '&longitude=' + r.longitude + '&current=temperature_2m,relative_humidity_2m,weather_code&timezone=auto')
      .then(x => x.json());
    const c = w.current || {};
    card.innerHTML = '<div class="lbl">Weather in ' + esc(dest) + ' (now)</div><div class="val">' +
      Math.round(c.temperature_2m) + '°C · ' + (WMO_CODES[c.weather_code] || '—') +
      ' · Humidity ' + c.relative_humidity_2m + '%</div>';
  } catch (e) { card.style.display = 'none'; }
}

async function renderRoute(el, key) {
  if (!Object.keys(ROUTES).length) {
    try {
      const rres = await fetch('data/routes-index.json');
      if (rres.ok) ROUTES = await rres.json();
    } catch (e) {}
  }
  const r = ROUTES[key];
  if (!r) {
    el.innerHTML = `<div class="container" style="padding:40px"><div class="empty-state">${icon('alert')}<p>Route not found.</p></div></div>`;
    return;
  }
  document.title = r.from + ' → ' + r.to + ' Bus Timetable | BusJatri';
  const buses = (r.bus_ids || []).map(id => BUSES[id]).filter(Boolean);
  el.innerHTML = `
  <div class="container" style="padding-top:22px;padding-bottom:40px">
    <div class="back-btn" onclick="location.hash='#/'">${icon('chevronLeft')} <span class="label-en">Back</span><span class="label-bn">পিছনে</span></div>
    <h2 class="page-title">${esc(r.from)} → ${esc(r.to)}</h2>
    <p style="color:var(--ink-dim);margin-bottom:18px">${buses.length} buses</p>
    ${buses.map((b, i) => `
      <div class="result-item" style="--i:${i}" onclick="location.hash='#/bus/${encodeURIComponent(b.id)}'">
        <div class="ri-main">
          <div class="name">${esc(bnBusName(b.bus_name))} ${busTypeBadge(b.bus_type)}</div>
          <div class="meta"><span>${icon('stops')} ${b.total_stoppages || 0} stops</span></div>
        </div>
        ${b.departure_time ? `<span class="time-pill">${icon('clock')} ${esc(b.departure_time)}</span>` : ''}
      </div>`).join('')}
  </div>`;
}

function renderStop(el, slugKey) {
  const stop = Object.values(STOPS).find(s => slug(s.name) === slugKey);
  if (!stop) {
    el.innerHTML = `<div class="container" style="padding:40px"><div class="empty-state">${icon('alert')}<p>Stop not found.</p></div></div>`;
    return;
  }
  document.title = (stop.name || 'Bus Stop') + ' Bus Timings | BusJatri';
  const buses = (stop.bus_ids || []).map(id => BUSES[id]).filter(Boolean);
  const stn = stop.nearest_station;
  const next = stopDepartures(slugKey, stop.bus_ids || [], 6);
  el.innerHTML = `
  <div class="container" style="padding-top:22px;padding-bottom:40px">
    <div class="back-btn" onclick="location.hash='#/'">${icon('chevronLeft')} <span class="label-en">Back</span><span class="label-bn">পিছনে</span></div>
    <h2 class="page-title">${esc(LANG === 'bn' ? (pn(stop.name)) : stop.name)}</h2>
    <p style="color:var(--ink-dim);margin-bottom:14px">${buses.length} buses pass through</p>
    ${stn ? `<div class="info-item" style="margin:0 0 16px"><div class="lbl">${icon('train')} <span class="label-en">Nearest railway station</span><span class="label-bn">নিকটতম রেলওয়ে স্টেশন</span></div><div class="val">${esc(stn.name)}${stn.code ? ' (' + esc(stn.code) + ')' : ''} · ~${stn.km} km</div></div>` : ''}
    ${next.length ? `<h3 class="timetable-title" style="margin-top:8px">${icon('clock')} <span class="label-en">Next buses from ${esc(stop.name)}</span><span class="label-bn">${esc(stop.name)} থেকে পরবর্তী বাস</span></h3>
      ${next.map(n => `<div class="result-item" onclick="location.hash='#/bus/${encodeURIComponent(n.b.id)}'">
        <div class="ri-main">
          <div class="name">${esc(bnBusName(n.b.bus_name))}</div>
          <div class="route">${esc(pn(n.b.origin))} → ${esc(pn(n.b.destination))}</div>
        </div>
        <span class="time-pill">${icon('clock')} ${fmtTime(n.t)} · <span style="color:var(--amber);font-weight:700" data-nbdep="${n.t}">${countdownText(n.diff)}</span></span>
      </div>`).join('')}` : ''}
    <a class="map-btn" href="https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(stop.name + ', West Bengal, India')}" target="_blank" rel="noopener">${icon('map')} View on Google Maps</a>
    ${buses.map((b, i) => `
      <div class="result-item" style="--i:${i}" onclick="location.hash='#/bus/${encodeURIComponent(b.id)}'">
        <div class="ri-main">
          <div class="name">${esc(bnBusName(b.bus_name))}</div>
          <div class="route">${esc(b.origin)} → ${esc(b.destination)}</div>
        </div>
        ${b.departure_time ? `<span class="time-pill">${icon('clock')} ${esc(b.departure_time)}</span>` : ''}
      </div>`).join('')}
  </div>`;
  startNextBusTicker();
}

function renderAbout(el) {
  const sources = [
    'WB Transport Dept (transport.wb.gov.in)',
    'SBSTC (Govt)',
    'WBTC (Govt)',
    'NBSTC (Govt)',
    'Depot Stand Boards',
    'Passenger Reports',
    'Datameet Railways',
    'Open-Meteo',
    'Nominatim OSM',
  ];
  const busesCount = (DATA.meta?.total_buses || 5831).toLocaleString('en-IN');
  const routesCount = (DATA.meta?.total_routes || 3499).toLocaleString('en-IN');
  el.innerHTML = `
  <div class="container" style="padding-top:26px;padding-bottom:40px">
    <div class="back-btn" onclick="location.hash='#/'">${icon('chevronLeft')} <span class="label-en">Back</span><span class="label-bn">পিছনে</span></div>
    <div class="about-card">
      <h3>${icon('bus')} <span class="label-en">About BusJatri</span><span class="label-bn">BusJatri সম্পর্কে</span></h3>
      <p>
        <span class="label-en">BusJatri is an independent, community-built bus timetable for West Bengal (${busesCount}+ services across ${routesCount}+ routes), created in West Bengal by Suvash M. Not affiliated with any government or transport corporation.</span>
        <span class="label-bn">BusJatri পশ্চিমবঙ্গের যাত্রীদের জন্য সুভাষ এম নির্মিত একটি বিনামূল্যের বাস টাইমটেবিল (${busesCount}+ বাস, ${routesCount}+ রুট)। এটি কোনো সরকারি বা পরিবহণ সংস্থার অফিসিয়াল সাইট নয়।</span>
      </p>
      <p style="margin-top:10px"><a href="about" style="color:var(--amber-ink);font-weight:700"><span class="label-en">Full About, Methodology &amp; Founder →</span><span class="label-bn">সম্পূর্ণ তথ্য, যাচাই পদ্ধতি ও নির্মাতা →</span></a></p>
    </div>
    <div class="about-card">
      <h3>${icon('data')} <span class="label-en">Data Sources &amp; Open Credits</span><span class="label-bn">তথ্যসূত্র ও কৃতজ্ঞতা</span></h3>
      <div class="source-list">
        ${sources.map(s => `<span class="source-chip">${esc(s)}</span>`).join('')}
      </div>
      <p style="margin-top:14px;font-size:13px">
        <span class="label-en">Last updated:</span><span class="label-bn">সর্বশেষ হালনাগাদ:</span> ${esc(DATA.meta?.last_updated || '—')} · <a href="about#credits" style="color:var(--amber-ink);font-weight:600"><span class="label-en">Full credits</span><span class="label-bn">সব কৃতজ্ঞতা</span></a> · <a href="contact" style="color:var(--amber-ink);font-weight:600"><span class="label-en">Contact</span><span class="label-bn">যোগাযোগ</span></a>
      </p>
    </div>
  </div>`;
}

loadData();
;
/* === extras.js === */
/* BusJatri Extras — WhatsApp share, geolocation, report time, admin, static-page helpers */

/* ---------- Theme (static pages) ---------- */
function toggleThemeStatic() {
  var cur = document.documentElement.getAttribute('data-theme') ||
    (window.matchMedia && matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
  var next = cur === 'dark' ? 'light' : 'dark';
  document.documentElement.setAttribute('data-theme', next);
  try { localStorage.setItem('bj-theme', next); } catch (e) {}
  updateThemeIconStatic(next);
}
function updateThemeIconStatic(theme) {
  var btn = document.getElementById('themeBtn');
  if (!btn) return;
  btn.innerHTML = theme === 'dark'
    ? '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="width:18px;height:18px"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/></svg>'
    : '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="width:18px;height:18px"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>';
}
(function () {
  var saved = null;
  try { saved = localStorage.getItem('bj-theme'); } catch (e) {}
  if (saved) document.documentElement.setAttribute('data-theme', saved);
  var eff = saved || (window.matchMedia && matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
  updateThemeIconStatic(eff);
})();

/* ---------- WhatsApp Share — bus time + site link ---------- */
function shareWhatsApp(busName, origin, destination, departure, stops) {
  var msg = "BusJatri — West Bengal Bus Timetable\n\n";
  msg += "Bus: " + (busName || "—") + "\n";
  msg += "Route: " + (origin || "—") + " → " + (destination || "—") + "\n";
  if (departure) msg += "Departure: " + departure + "\n";
  if (stops) msg += "Stops: " + stops + "\n";
  msg += "\nView this bus timetable:\n" + window.location.href;
  msg += "\n\nMore buses on BusJatri (বাস যাত্রী)";
  window.open("https://wa.me/?text=" + encodeURIComponent(msg), "_blank");
}
function shareTwitter(data) {
  var text = (data && data.bus ? data.bus + " — " : "") +
    (data && data.org || "—") + " → " + (data && data.dest || "—");
  if (data && data.dep) text += " · Departs " + data.dep;
  window.open("https://x.com/intent/post?text=" + encodeURIComponent(text) + "&url=" + encodeURIComponent(window.location.href), "_blank", "noopener");
}

/* ---------- Geolocation Detect — prefill "From" only on explicit user tap ---------- */
function detectLocation(manual) {
  if (!manual || !navigator.geolocation) return;
  var geoBtn = document.querySelector('.field-geo');
  if (geoBtn) geoBtn.classList.add('is-locating');
  navigator.geolocation.getCurrentPosition(function (pos) {
    fetch("https://nominatim.openstreetmap.org/reverse?lat=" + pos.coords.latitude + "&lon=" + pos.coords.longitude + "&format=json&accept-language=en")
      .then(function (r) { return r.json(); })
      .then(function (data) {
        var a = data.address || {};
        var rawCity = a.city || a.town || a.village || a.suburb || a.state_district || "";
        var city = String(rawCity).replace(/\s+(District|Subdivision|Division|Municipal Corporation|Municipality)$/i, "").trim();
        if (city) {
          var inp = document.getElementById("fromInput") || document.querySelector(".search-field input");
          if (inp) {
            inp.value = city;
            if (typeof bjSyncClearBtns === "function") bjSyncClearBtns();
            var hint = document.querySelector(".geo-hint");
            if (hint) {
              var c = hint.querySelector(".geo-city");
              if (c) c.textContent = city;
              hint.classList.add("show");
            }
          }
        }
      })
      .catch(function () { /* silent */ })
      .finally(function () { if (geoBtn) geoBtn.classList.remove("is-locating"); });
  }, function () {
    if (geoBtn) geoBtn.classList.remove("is-locating");
  }, { timeout: 8000 });
}

/* ---------- Contact Form — opens user's email client ---------- */
function sendContact() {
  var name = ((document.getElementById("cName") || {}).value || "").trim();
  var email = ((document.getElementById("cEmail") || {}).value || "").trim();
  var subject = (document.getElementById("cSubject") || {}).value || "Feedback";
  var message = ((document.getElementById("cMessage") || {}).value || "").trim();
  var ok = document.getElementById("contactSuccess");
  var err = document.getElementById("contactError");
  if (!name || !message) {
    if (ok) ok.style.display = "none";
    if (!err) {
      err = document.createElement("div");
      err.id = "contactError";
      err.style.cssText = "margin:0 0 12px;padding:10px 14px;border-radius:10px;background:rgba(161,59,46,.12);border:1px solid var(--maroon,#a13b2e);color:var(--maroon,#a13b2e);font-size:13px;font-weight:600";
      var form = document.querySelector(".contact-form");
      if (form && form.parentNode) form.parentNode.insertBefore(err, form);
    }
    err.textContent = "Please enter your name and message before sending.";
    err.style.display = "block";
    return;
  }
  if (err) err.style.display = "none";
  var body = "Name: " + name + (email ? "\nEmail: " + email : "") + "\n\n" + message;
  var url = "mailto:busjatri@zohomail.in?subject=" + encodeURIComponent("[BusJatri] " + subject) + "&body=" + encodeURIComponent(body);
  if (ok) ok.style.display = "flex";
  window.location.href = url;
}

/* ---------- Report / Suggest - on bus detail pages ----------
   Submits to the BusJatri receiver (Google Apps Script web app).
   REPORT_FORM.action holds the web-app URL once deployed.
   Types: time-report | bus-stopped | route-change | add-time (from the
   + mini box in ux-fixes.js). No email, no login, no popup. */
var REPORT_FORM = { action: "https://script.google.com/macros/s/AKfycby3uePQMRoPwXg-7rWRgtF5TIyHe7e1brhGscIC_t_CtzVJiHke8DOf3-Ff5zMk1VZv/exec" };
var REPORT_CTX = null;
/* Silent report submit - no email, no popup. Fire-and-forget. */
function sendReport(payload) {
  var url = window.BJ_REPORT_URL || REPORT_FORM.action;
  if (!url) return false;
  try {
    var body = new URLSearchParams();
    Object.keys(payload).forEach(function (k) { body.append(k, payload[k] == null ? "" : payload[k]); });
    fetch(url, { method: "POST", mode: "no-cors", body: body });
  } catch (e) { /* never bother the user */ }
  return true;
}
function toggleReport(btn) {
  var existing = document.getElementById("bjReportForm");
  if (existing) { existing.remove(); return; }
  REPORT_CTX = {
    id: btn.getAttribute("data-id") || "",
    bus: btn.getAttribute("data-bus") || "",
    reg: btn.getAttribute("data-reg") || "",
    org: btn.getAttribute("data-org") || "",
    dest: btn.getAttribute("data-dest") || "",
    dep: btn.getAttribute("data-dep") || ""
  };
  var f = document.createElement("div");
  f.className = "report-form show";
  f.id = "bjReportForm";
  var bn = document.body.classList.contains("lang-bn");
  var savedName = "";
  try { savedName = localStorage.getItem("bj-name") || ""; } catch (e) {}
  f.innerHTML =
    '<div class="rf-title">' + (bn ? "\u0995\u09bf\u099b\u09c1 \u09ad\u09c1\u09b2? \u099c\u09be\u09a8\u09bf\u09df\u09c7 \u09a6\u09bf\u09a8:" : "Something wrong? Tell us:") + '</div>' +
    '<div class="rf-row">' +
      '<select id="bjReportType" aria-label="Report type">' +
        '<option value="bus-stopped">' + (bn ? "\u09ac\u09be\u09b8 \u098f\u0996\u09a8 \u099a\u09b2\u09c7 \u09a8\u09be" : "Bus no longer runs") + '</option>' +
        '<option value="route-change">' + (bn ? "\u09b0\u09c1\u099f \u09ac\u09a6\u09b2\u09c7 \u0997\u09c7\u099b\u09c7" : "Route has changed") + '</option>' +
      '</select>' +
      '<input type="text" id="bjReportNote" placeholder="' + (bn ? "\u09ae\u09a8\u09cd\u09a4\u09ac\u09cd\u09af (\u0990\u099a\u09cd\u099b\u09bf\u0995)" : "Note (optional)") + '" maxlength="140">' +
      '<input type="text" id="bjReportName" placeholder="' + (bn ? "\u09a8\u09be\u09ae (\u0990\u099a\u09cd\u099b\u09bf\u0995)" : "Name (optional)") + '" maxlength="30" value="' + savedName.replace(/"/g, '&quot;') + '">' +
      '<button class="rf-send" onclick="submitReport()">Send</button>' +
    '</div>' +
    '<div class="rf-done" id="bjReportDone">\u2713 ' + (bn ? "\u0985\u09ac\u09a6\u09be\u09a8\u09c7\u09b0 \u099c\u09a8\u09cd\u09af \u09a7\u09a8\u09cd\u09af\u09ac\u09be\u09a6!" : "Thank you for contributing!") + '</div>';
  var row = btn.closest(".wa-row");
  if (row && row.parentNode) row.parentNode.insertBefore(f, row.nextSibling);
  var n = document.getElementById("bjReportNote");
  if (n) n.focus();
}
function submitReport() {
  var c = REPORT_CTX || {};
  var sel = document.getElementById("bjReportType");
  var type = sel ? sel.value : "bus-stopped";
  var note = (document.getElementById("bjReportNote") || {}).value || "";
  var name = (document.getElementById("bjReportName") || {}).value || "";
  try { if (name) localStorage.setItem("bj-name", name); } catch (e) {}
  var payload = {
    type: type, bus: c.bus, reg: c.reg, route: (c.org || "") + " \u21c4 " + (c.dest || ""),
    current: c.dep, time: "", note: note, page: location.href,
    bus_id: c.id, name: name
  };
  sendReport(payload);
  var done = function () {
    var d = document.getElementById("bjReportDone");
    if (d) d.style.display = "block";
    var r = document.getElementById("bjReportForm");
    if (r) { var rw = r.querySelector(".rf-row"); if (rw) rw.style.display = "none"; }
  };
  done();
}

/* ---------- Bus share (WhatsApp / Facebook) - full stoppage list ---------- */
function bjBuildBusText() {
  var s = window.BJ_SHARE;
  if (!s) return "";
  var msg = "BusJatri \u2014 West Bengal Bus Timetable\n\n";
  msg += "Bus: " + (s.bus || "\u2014") + (s.reg ? " (" + s.reg + ")" : "") + "\n";
  msg += "Route: " + (s.org || "\u2014") + " \u21c4 " + (s.dest || "\u2014") + "\n";
  if (s.dep) msg += "Departure: " + s.dep + "\n";
  if (s.stops && s.stops.length) {
    msg += "\nStoppages (outbound / return):\n";
    s.stops.forEach(function (st, i) {
      msg += (i + 1) + ". " + st.name + " \u2014 " + (st.up || "\u2014") + " / " + (st.down || "\u2014") + "\n";
    });
  }
  msg += "\nView full timetable:\n" + location.href;
  msg += "\n\nMore buses on BusJatri (\u09ac\u09be\u09b8 \u09af\u09be\u09a4\u09cd\u09b0\u09c0)";
  return msg;
}
function shareBusWhatsApp() {
  var msg = bjBuildBusText(); if (!msg) return;
  window.open("https://wa.me/?text=" + encodeURIComponent(msg), "_blank");
}
function shareBusFacebook() {
  var msg = bjBuildBusText(); if (!msg) return;
  window.open("https://www.facebook.com/sharer/sharer.php?u=" + encodeURIComponent(location.href) + "&quote=" + encodeURIComponent(msg), "_blank", "noopener");
}

/* ---------- Footer contributors credit line ---------- */
function loadContributors() {
  var el = document.getElementById("bjContrib");
  if (!el) return;
  fetch("data/contributors.json", { cache: "no-cache" })
    .then(function (r) { return r.ok ? r.json() : null; })
    .then(function (list) {
      if (!list || !list.length) return;
      while (el.firstChild) el.removeChild(el.firstChild);
      el.appendChild(document.createTextNode("\u2764 Times improved by: "));
      list.slice(0, 5).forEach(function (c, i) {
        if (i) el.appendChild(document.createTextNode(", "));
        var b = document.createElement("b");
        b.textContent = c.name;
        el.appendChild(b);
      });
      if (list.length > 5) el.appendChild(document.createTextNode(" +" + (list.length - 5) + " more"));
    })
    .catch(function () { /* silent */ });
}

/* ---------- Admin Dashboard (demo actions) ---------- */
function adminUpdate(btn, msg) {
  if (!btn) return;
  var old = btn.textContent;
  btn.textContent = "✓ Saved";
  btn.disabled = true;
  setTimeout(function () { btn.textContent = old; btn.disabled = false; }, 1600);
  if (msg) {
    var bar = document.getElementById("adminMsg");
    if (bar) { bar.textContent = msg; bar.style.display = "block"; setTimeout(function () { bar.style.display = "none"; }, 2600); }
  }
}
function approveReport(btn) {
  if (!btn) return;
  var row = btn.closest(".admin-report-row");
  btn.textContent = "Approved ✓";
  btn.disabled = true;
  if (row) { row.style.opacity = ".55"; }
}

/* ---------- AdSense zone activation (when ads script present) ---------- */
(function () {
  if (window.adsbygoogle) {
    document.querySelectorAll(".ad-zone").forEach(function (z) { z.classList.add("active"); });
  }
})();

/* ---------- Footer init (no unsolicited geolocation popup on page load) ---------- */
document.addEventListener("DOMContentLoaded", function () {
  loadContributors();
});
;
/* === bus-page.js === */
/* BusJatri — Bus Detail Page redesign (overrides app.js renderBus)
   Loaded AFTER app.js so function redefinition takes effect at call time.
   Depends on globals from app.js: BUSES, STOPS, DATA, esc, pn, busTypeBadge, icon, loadWeather */
var COMMUNITY_TIME_KEY = 'busjatri-community-times-v1';
function communityTimes() {
  try { return JSON.parse(localStorage.getItem(COMMUNITY_TIME_KEY) || '{}'); } catch (e) { return {}; }
}
function communityTimeKey(busId, stopIndex, direction) { return busId + '|' + stopIndex + '|' + direction; }
function normalizeCommunityTime(value) {
  var v = String(value || '').trim().replace('.', ':').toUpperCase();
  var m = v.match(/^(\d{1,2}):(\d{2})\s*(AM|PM)$/);
  if (!m || Number(m[1]) < 1 || Number(m[1]) > 12 || Number(m[2]) > 59) return '';
  return Number(m[1]) + ':' + m[2] + ' ' + m[3];
}
function addCommunityTime(busId, stopIndex, direction, stopName) {
  var value = normalizeCommunityTime(window.prompt('Enter time, for example 11:30 AM'));
  if (!value) { window.alert('Please enter time like 11:30 AM.'); return; }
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
  var m = String(r || '').trim().toUpperCase().match(/^([A-Z]{2})(\d{2}[A-Z]?)(\d{4})$/);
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
  const stops = b.stoppage_pages || b.stoppages || [];
  const INITIAL = 8;
  const showAll = location.hash.includes('full=1');
  const visible = showAll ? stops : stops.slice(0, INITIAL);
  let retDepIdx = -1, retArrIdx = -1;
  for (let i = stops.length - 1; i >= 0; i--) { if (stops[i].down_time) { retDepIdx = i; break; } }
  for (let i = 0; i < stops.length; i++) { if (stops[i].down_time) { retArrIdx = i; break; } }
  const returnDeparture = retDepIdx >= 0 ? stops[retDepIdx].down_time : '';
  const returnArrival = (retArrIdx >= 0 && retArrIdx < retDepIdx) ? stops[retArrIdx].down_time : '';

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
    var h = Math.floor(dur / 60), m2 = dur % 60;
    var txt = (h ? h + 'h ' : '') + (h ? String(m2).padStart(2, '0') : m2) + 'm';
    return '<div class="info-item"><div class="lbl">Travel time</div><div class="val">\u2248 ' + txt + '</div></div>';
  })();
  el.innerHTML =
    '<div class="container" style="padding-top:22px;padding-bottom:40px">' +
      '<div class="back-btn" onclick="history.length>1?history.back():location.hash=\'#/\'">' + icon('chevronLeft') + ' <span class="label-en">Back</span><span class="label-bn">পিছনে</span></div>' +
      '<div class="bus-head">' +
        '<div style="display:flex;align-items:flex-start;justify-content:space-between;gap:10px">' +
        '<h2 style="flex:1 1 auto;min-width:0">' + esc(b.bus_name) + (b.reg_no ? ' <span class="reg">' + esc(b.reg_no) + '</span>' : '') + ' ' + busTypeBadge(b.bus_type) + '</h2>' +
        '<button onclick="copyBusDetails(this)" title="Copy bus details" aria-label="Copy bus details" style="flex:0 0 auto;width:42px;height:42px;border-radius:12px;border:1px solid #e5dcc9;background:linear-gradient(135deg,#fdf6e6,#f7ecd4);display:flex;align-items:center;justify-content:center;cursor:pointer;margin-top:2px;padding:0">' + BJ_COPY_ICON + '</button>' +
      '</div>' +
        '<div class="route-line">' + icon('bus') + ' ' + esc(pn(b.origin)) + ' \u21c4 ' + esc(pn(b.destination)) + '</div>' +
        '<div class="info-grid">' +
          (b.departure_time ? '<div class="info-item"><div class="lbl">Departure</div><div class="val">' + esc(b.departure_time) + '</div></div>' : '') +
          (b.arrival_time ? '<div class="info-item"><div class="lbl">Arrival</div><div class="val">' + esc(b.arrival_time) + '</div></div>' : '') +
          travelItem +
          '<div class="info-item"><div class="lbl">Stops</div><div class="val">' + (stops.length || b.total_stoppage_pages || 0) + '</div></div>' +
          (b.fare ? '<div class="info-item"><div class="lbl">Fare</div><div class="val">' + esc(b.fare) + '</div></div>' : '') +
          (b.operator ? '<div class="info-item"><div class="lbl">Operator</div><div class="val">' + esc(b.operator) + '</div></div>' : '') +
          (b.depot_name ? '<div class="info-item"><div class="lbl">Depot</div><div class="val">' + esc(b.depot_name) + '</div></div>' : '') +
          (b.contact_number && b.contact_number !== 'Not Available !' ? '<div class="info-item"><div class="lbl">Contact</div><div class="val"><a href="tel:' + esc(b.contact_number) + '">' + esc(b.contact_number) + '</a></div></div>' : '') +
        '</div>' +
        (returnDeparture ? '<div class="return-journey"><strong><span class="label-en">Return journey</span><span class="label-bn">\u09ab\u09c7\u09b0\u09be\u09b0 \u09af\u09be\u09a4\u09cd\u09b0\u09be</span></strong><span>' + esc(pn(b.destination)) + ' \u2192 ' + esc(pn(b.origin)) + '</span><span><span class="label-en">Departs </span><span class="label-bn">\u099b\u09be\u09a1\u09bc\u09c7 </span>' + esc(returnDeparture) + (returnArrival ? ' \u00b7 <span class="label-en">arrives around </span><span class="label-bn">\u09aa\u09cc\u0981\u099b\u09be\u09df </span>' + esc(returnArrival) : '') + '</span></div>' : '') +
      '</div>' +
      '<div class="wa-row">' +
        (mapUrl ? '<a class="map-btn" href="' + mapUrl + '" target="_blank" rel="noopener" title="Open route in Google Maps" aria-label="Open route in Google Maps">' + '<svg viewBox="0 0 24 24" style="width:18px;height:18px;flex:0 0 auto" aria-hidden="true" fill="currentColor"><path fill-rule="evenodd" d="M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7zm0 9.5c-1.38 0-2.5-1.12-2.5-2.5s1.12-2.5 2.5-2.5 2.5 1.12 2.5 2.5-1.12 2.5-2.5 2.5z"/></svg>' + '</a>' : '') +
        '<a class="wa-btn" href="javascript:void(0)" onclick="shareBusWhatsApp()" title="Share on WhatsApp" aria-label="Share on WhatsApp">' + '<svg viewBox="0 0 24 24" style="width:18px;height:18px;flex:0 0 auto" aria-hidden="true" fill="currentColor"><path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.347-.347.52-.52.174-.174.232-.298.347-.497.115-.198.057-.371-.058-.52-.115-.148-.669-1.611-.916-2.207-.244-.579-.487-.5-.669-.51l-.57-.01c-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.263.489 1.694.626.712.226 1.36.194 1.872.118.571-.085 1.758-.719 2.006-1.413.248-.695.248-1.29.173-1.414-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 0 1-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 0 1-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 0 1 2.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0 0 12.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 0 0 5.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 0 0-3.48-8.413"/></svg>' + '</a>' +
        '<a class="fb-btn" href="javascript:void(0)" onclick="shareBusFacebook()" title="Share on Facebook" aria-label="Share on Facebook">' + '<svg viewBox="0 0 24 24" style="width:18px;height:18px;flex:0 0 auto" aria-hidden="true" fill="currentColor"><path d="M24 12.073c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.99 4.388 10.954 10.125 11.854v-8.385H7.078v-3.47h3.047V9.43c0-3.007 1.792-4.669 4.533-4.669 1.312 0 2.686.235 2.686.235v2.953H15.83c-1.491 0-1.956.925-1.956 1.874v2.25h3.328l-.532 3.47h-2.796v8.385C19.612 23.027 24 18.062 24 12.073z"/></svg>' + '</a>' +
        '<a class="report-btn" href="javascript:void(0)" onclick="toggleReport(this)" title="Report issue" aria-label="Report issue" data-id="' + esc(id) + '" data-bus="' + esc(b.bus_name) + '" data-reg="' + esc(b.reg_no || '') + '" data-org="' + esc(pn(b.origin)) + '" data-dest="' + esc(pn(b.destination)) + '" data-dep="' + esc(b.departure_time || '') + '">' + '<svg viewBox="0 0 24 24" style="width:18px;height:18px;flex:0 0 auto" aria-hidden="true" fill="currentColor"><path d="M14.4 6L14 4H5v17h2v-7h5.6l.4 2h7V6z"/></svg>' + '</a>' +
      '</div>' +
      (b.destination && b.destination !== '\u2014' ? '<div class="weather-card" id="weatherCard" data-dest="' + esc(b.destination) + '"><div class="lbl"><span class="label-en">Weather in ' + esc(b.destination) + ' (now)</span><span class="label-bn">' + esc(pn(b.destination)) + '-\u098f\u09b0 \u0986\u09ac\u09b9\u09be\u0993\u09df\u09be (\u098f\u0996\u09a8)</span></div><div class="val" id="weatherVal">Loading\u2026</div></div>' : '') +
      (stops.length ? '<h3 class="section-title" style="margin-top:22px">' + icon('ticket') + ' <span class="label-en">Route Timetable</span><span class="label-bn">\u09b0\u09c1\u099f \u099f\u09be\u0987\u09ae\u099f\u09c7\u09ac\u09bf\u09b2</span></h3><div class="schedule-legend"><span><i class="legend-dot outbound"></i> From ' + esc(pn(b.origin)) + '</span><span><i class="legend-dot inbound"></i> Return to ' + esc(pn(b.origin)) + '</span><span class="community-note">Times marked \u201cUser updated\u201d are community-submitted.</span></div><div class="schedule-table"><div class="schedule-head"><span><span class="label-en">Stop</span><span class="label-bn">\u09b8\u09cd\u099f\u09aa</span></span><span><span class="label-en">Outbound</span><span class="label-bn">\u09af\u09be\u09a4\u09cd\u09b0\u09be</span></span><span><span class="label-en">Return</span><span class="label-bn">\u09ab\u09c7\u09b0\u09be</span></span></div><div class="stop-list">' + stopHTML + showMoreBtn + '</div></div>' : '<p style="color:var(--ink-dim);margin-top:12px"><span class="label-en">Stoppage details not available.</span><span class="label-bn">\u09b8\u09cd\u099f\u09aa\u09c7\u099c\u09c7\u09b0 \u09a4\u09a5\u09cd\u09af \u09a8\u09c7\u0987\u0964</span></p>') +
      '<p style="font-size:12px;color:var(--ink-dim);margin:10px 0 0"><span class="label-en">Data updated: </span><span class="label-bn">\u09b6\u09c7\u09b7 \u09b9\u09be\u09b2\u09a8\u09be\u0997\u09be\u09a6: </span>' + esc((DATA.meta||{}).last_updated || '') + '</p>' +
    '</div>';
  loadWeather();
}
;
/* === lang-persist.js === */
/* BusJatri — legacy compatibility shim.
   Language state now belongs to js/lang.js / window.BJLang.
   Kept as a tiny bridge so older pages that still include this file do not
   create a second language controller. */
(function () {
  'use strict';
  if (!window.BJLang) return;
  window.setLang = function (lang) { return window.BJLang.setLang(lang); };
})();
;
/* === ux-fixes.js === */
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

  /* Restore the old stop-page fallback: when a route has official
     first/last times but a middle stop has no stored time, estimate its
     position by evenly distributing the trip duration across the listed
     stops. These are deliberately marked approximate in the UI. */
  function bjEstimatedStop(b, stopIndex, dir) {
    if (!b || !Array.isArray(b.stoppages) || stopIndex < 0) return null;
    if (dir !== 'up') return null;
    var dep = parseTime(b.departure_time), arr = parseTime(b.arrival_time);
    if (dep == null || arr == null) return null;
    var count = b.stoppages.length;
    if (!count || stopIndex >= count) return null;
    var total = arr - dep;
    if (total < 0) total += 1440;
    if (total <= 0) return null;
    return Math.round(dep + total * (stopIndex / Math.max(1, count - 1))) % 1440;
  }

  function bjStopTime(b, stopIndex, dir) {
    var s = b && b.stoppages ? b.stoppages[stopIndex] : null;
    var exact = bjFromStop(s, dir);
    if (exact != null) return { t: exact, approx: false };
    var est = bjEstimatedStop(b, stopIndex, dir);
    return est == null ? null : { t: est, approx: true };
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
      el.innerHTML =
        '<div class="container" style="padding-top:22px;padding-bottom:40px">' +
        '<div class="back-btn" onclick="location.hash=' + String.fromCharCode(39) + '#/' + String.fromCharCode(39) + '">' + icon('chevronLeft') + ' <span class="label-en">Back</span><span class="label-bn">পিছনে</span></div>' +
        '<h2 class="page-title" style="text-align:center;margin-bottom:2px">' + esc(placeName) + ' <span style="color:var(--ink-dim);font-family:var(--font-mono);font-size:1rem">(' + related.length + ')</span></h2>' +
        '<p style="text-align:center;font-size:12px;color:var(--ink-dim);margin:2px 0 0">' + related.length + ' <span class="label-en">buses · </span><span class="label-bn">বাস · </span>' + near2 + ' <span class="label-en">around current time</span><span class="label-bn">বর্তমান সময়ের কাছাকাছি</span></p>' +
        (near2 ? '<p class="near-label">' + icon('clock') + ' <span class="label-en">' + near2 + ' buses around current time</span><span class="label-bn">' + near2 + ' বাস বর্তমান সময়ের কাছাকাছি</span></p>' : '') +
        related.map(function (b, i) {
          var t = parseTime(b.departure_time);
          var dd = t == null ? null : (t < nowM ? t + 1440 : t) - nowM;
          var tPill = t != null ? '<span class="time-pill">' + icon('clock') + ' ' + fmtTime(t) + (dd != null && dd <= 180 ? ' · <b style="color:var(--amber)">' + countdownText(dd) + '</b>' : '') + '</span>' : '';
          return '<div class="result-item' + (dd != null && dd <= 180 ? ' near' : '') + '" style="--i:' + i + '" onclick="location.hash=' + String.fromCharCode(39) + '#/bus/' + encodeURIComponent(b.id) + String.fromCharCode(39) + '">' +
            '<div class="ri-main">' +
            (dd != null && dd <= 180 ? '<div class="near-label">' + icon('clock') + ' <span class="label-en">Coming up</span><span class="label-bn">আসছে</span></div>' : '') +
            '<div class="name">' + esc(b.bus_name) + ' ' + busTypeBadge(b.bus_type) + '</div>' +
            '<div class="route">' + esc(pn(b.origin)) + ' <span class="rarr">→</span> ' + esc(pn(b.destination)) + '</div>' +
            '<div class="meta"><span>' + icon('stops') + ' ' + (b.total_stoppages || (b.stoppages || []).length || 0) + ' stops</span></div>' +
            '</div>' + tPill + '</div>';
        }).join('') +
        '<p style="text-align:center;font-size:11px;color:var(--ink-dim);margin:18px 0 0;border-top:1px solid var(--line,rgba(33,28,22,.13));padding-top:10px"><span class="label-en">Data last refreshed: </span><span class="label-bn">শেষ হালনাগাদ: </span><strong>' + esc((DATA.meta || {}).last_updated || '—') + '</strong> · <span class="label-en">Schedules may change. Verify with the operator before travel.</span><span class="label-bn">সময়সূচি বদলাতে পারে। যাত্রার আগে যাচাই করে নিন।</span></p>' +
        '</div>';
    };
  }

  /* ---- 7. Direction-aware departures: board + stop pages ---- */
  function bjBusesAt(slugKey) {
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
  function bjDepsAt(slugKey, limit) {
    var now = minutesNow();
    var out = [];
    var list = bjBusesAt(slugKey);
    list.forEach(function (b) {
      var sts = b.stoppages || [];
      var addedUp = false;
      for (var k = 0; k < sts.length; k++) {
        if (slug(sts[k].name) !== slugKey) continue;
        var tuObj = bjStopTime(b, k, 'up');
        var tu = tuObj ? tuObj.t : null;
        var td = bjFromStop(sts[k], 'down');
        if (tu != null) { var d = tu - now; if (d < -10) d += 1440; out.push({ b: b, t: tu, diff: d, dir: 'up', approx: !!(tuObj && tuObj.approx) }); addedUp = true; }
        if (td != null) { var d2 = td - now; if (d2 < -10) d2 += 1440; out.push({ b: b, t: td, diff: d2, dir: 'down' }); }
        break;
      }
      if (!addedUp && slug(b.origin) === slugKey) {
        var tu2 = parseTime(b.departure_time);
        if (tu2 != null) { var d3 = tu2 - now; if (d3 < -10) d3 += 1440; out.push({ b: b, t: tu2, diff: d3, dir: 'up' }); }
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
      var deps = bjDepsAt(slug(lvOrigin), 10);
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
            right = '';
          }
          var head = n.dir === 'down' ? n.b.origin : n.b.destination;
          var ret = n.dir === 'down' ? ' <span style="color:var(--maroon);font-weight:700">⇙</span>' : '';
          return '<div class="lv-row ' + cls + '" style="animation-delay:' + (i * 0.07) + 's" onclick="location.hash=' + String.fromCharCode(39) + '#/bus/' + encodeURIComponent(n.b.id) + String.fromCharCode(39) + '">' +
            '<span class="lt">' + fmtTime(n.t).replace(' ', '') + '</span>' +
            '<span class="lnm">' + esc(n.b.bus_name) + ret + '</span>' +
            '<span class="ldst">→ ' + esc(pn(head)) + '</span>' +
            right + '</div>';
        }).join('');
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
        el.innerHTML = '<div class="container" style="padding:40px"><div class="empty-state">' + icon('alert') + '<p>Stop not found.</p></div></div>';
        return;
      }
      var buses = bjBusesAt(slugKey);
      var stn = stop.nearest_station;
      var next = bjDepsAt(slugKey, 6);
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
            var m = null, mIdx = -1;
            (b.stoppages || []).forEach(function (s, k) { if (!m && slug(s.name) === slugKey) { m = s; mIdx = k; } });
            var tuObj = mIdx >= 0 ? bjStopTime(b, mIdx, 'up') : null;
            var tU = tuObj ? tuObj.t : null;
            var tD = m ? bjFromStop(m, 'down') : null;
            if (slug(b.origin) === slugKey) {
              var dO = parseTime(b.departure_time);
              if (dO != null) { tU = dO; tuObj = null; }
            }
            if (tU != null) allDeps.push({ b: b, t: tU, fwd: true, approx: !!(tuObj && tuObj.approx) });
            if (tD != null) allDeps.push({ b: b, t: tD, fwd: false });
            if (tU == null && tD == null) allDeps.push({ b: b, t: null, fwd: true });
          });
          var nowM = minutesNow();
          allDeps.sort(function (x, y) {
            var ax = x.t == null ? Infinity : (x.t < nowM ? x.t + 1440 : x.t);
            var ay = y.t == null ? Infinity : (y.t < nowM ? y.t + 1440 : y.t);
            return ax - ay;
          });
          return allDeps.map(function (n, i) {
            var isRet = !n.fwd;
            var head = isRet ? n.b.origin : n.b.destination;
            var tail = isRet ? n.b.destination : n.b.origin;
            var dd = n.t == null ? null : n.t - nowM; if (dd != null && dd < 0) dd += 1440;
            var near = dd != null && dd <= 180 ? ' · <b style="color:var(--amber)">' + countdownText(dd) + '</b>' : '';
            var badge = isRet ? ' <span style="font-size:10px;font-weight:700;color:var(--maroon);border:1px solid var(--maroon);border-radius:6px;padding:2px 7px;white-space:nowrap"><span class="label-en">RETURN</span><span class="label-bn">ফেরার বাস</span></span>' : '';
            return '<div class="result-item" style="--i:' + i + '" onclick="location.hash=' + String.fromCharCode(39) + '#/bus/' + encodeURIComponent(n.b.id) + String.fromCharCode(39) + '">' +
              '<div class="ri-main"><div class="name">' + esc(n.b.bus_name) + badge + '</div>' +
              '<div class="route">' + esc(pn(tail)) + ' <span class="rarr">→</span> ' + esc(pn(head)) + '</div>' +
              '<div class="meta"><span>' + icon('stops') + ' ' + ((n.b.stoppages || []).length || n.b.total_stoppages || 0) + ' stops</span></div></div>' +
              '<span class="time-pill">' + icon('clock') + ' ' + (n.t == null ? '<span class="label-en">Time not listed</span><span class="label-bn">সময় জানা নেই</span>' : (n.approx ? '≈ ' : '') + fmtTime(n.t)) + near + '</span></div>';
          }).join('');
        })() +
        '</div>';
      startNextBusTicker();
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
    var other = communityTimes()[communityTimeKey(busId, stopIndex, direction === 'up' ? 'down' : 'up')];
    var otherMer = other ? (other.indexOf('PM') > -1 ? 'PM' : 'AM') : null;
    var existingMer = existing ? (existing.indexOf('PM') > -1 ? 'PM' : 'AM') : null;
    var mer = existingMer || (otherMer === 'AM' ? 'PM' : 'AM');
    var box = document.createElement('div');
    box.className = 'bj-timebox';
    box.innerHTML = '<input type="tel" placeholder="11:30" maxlength="5" aria-label="time" value="' + escHtml(existing ? existing.split(' ')[0] : '') + '">' +
      '<button type="button" class="bj-mer" title="AM/PM"></button>' +
      '<input type="text" class="bj-name" placeholder="' + (typeof LANG !== 'undefined' && LANG === 'bn' ? '\u09a8\u09be\u09ae (\u0990\u099a\u09cd\u099b\u09bf\u0995)' : 'Name (optional)') + '" maxlength="30" aria-label="name">' +
      '<button type="button" class="bj-ok" title="Save">✓</button>' +
      (existing ? '<button type="button" class="bj-del" title="Delete">' + TRASH_SVG + '</button>' : '') +
      '<button type="button" class="bj-no" title="Close">✕</button>';
    var input = box.querySelector('input');
    var merBtn = box.querySelector('.bj-mer');
    function paint() {
      merBtn.textContent = mer;
      merBtn.className = 'bj-mer' + (mer === 'PM' ? ' pm' : '') + (otherMer && mer === otherMer ? ' warn' : '');
    }
    paint();
    merBtn.addEventListener('click', function () { mer = mer === 'AM' ? 'PM' : 'AM'; paint(); input.focus(); });
    function save() {
      var v = normalizeCommunityTime(input.value + ' ' + mer);
      if (!v) { input.value = ''; input.placeholder = '11:30?'; input.focus(); return; }
      var times = communityTimes();
      times[communityTimeKey(busId, stopIndex, direction)] = v;
      try { localStorage.setItem(COMMUNITY_TIME_KEY, JSON.stringify(times)); } catch (e) {}
      /* also send to the review queue - approved ones go live for everyone */
      try {
        var nmI = box.querySelector('.bj-name');
        var nm = nmI ? nmI.value.trim() : '';
        if (nm) { try { localStorage.setItem('bj-name', nm); } catch (e2) {} }
        var bb = (typeof BUSES !== 'undefined' && BUSES[busId]) || null;
        var stn = (bb && bb.stoppages && bb.stoppages[stopIndex]) ? bb.stoppages[stopIndex].name : '';
        if (typeof sendReport === 'function') {
          sendReport({ type: 'add-time', bus: bb ? bb.bus_name : '', bus_id: busId,
            stop: stn || '', dir: direction, time: v, note: '',
            page: location.href, name: nm, reg: bb ? (bb.reg_no || '') : '',
            route: bb ? ((bb.origin || '') + ' \u21c4 ' + (bb.destination || '')) : '', current: '' });
        }
      } catch (e3) { /* never block saving */ }
      box.remove();
      render();
      try { bjToast((typeof LANG !== 'undefined' && LANG === 'bn') ? '\u0985\u09ac\u09a6\u09be\u09a8\u09c7\u09b0 \u099c\u09a8\u09cd\u09af \u09a7\u09a8\u09cd\u09af\u09ac\u09be\u09a6!' : 'Thank you for contributing!'); } catch (e4) {}
    }
    box.querySelector('.bj-ok').addEventListener('click', save);
    box.querySelector('.bj-no').addEventListener('click', function () { box.remove(); });
    var delBtn = box.querySelector('.bj-del');
    if (delBtn) delBtn.addEventListener('click', function () {
      var times = communityTimes();
      delete times[communityTimeKey(busId, stopIndex, direction)];
      try { localStorage.setItem(COMMUNITY_TIME_KEY, JSON.stringify(times)); } catch (e) {}
      box.remove();
      render();
    });
    input.addEventListener('keydown', function (e) { if (e.key === 'Enter') save(); });
    document.body.appendChild(box);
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
    document.querySelectorAll('.section-title').forEach(function (t) {
      var x = t.textContent || '';
      if (x.indexOf('Bus Stand Departure Times') > -1 || x.indexOf('বাস স্ট্যান্ডের ছাড়ার সময়') > -1) t.remove();
    });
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
;
/* === stop-search-all.js === */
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

  function canonName(q) {
    var qNorm = String(q || '').trim();
    if (/[\u0980-\u09ff]/.test(qNorm) && typeof bnToEnVariants === 'function') {
      var bnList = bnToEnVariants(qNorm);
      if (bnList.length) qNorm = bnList[0];
    }
    var qSlug = slug(qNorm);
    var best = null;
    if (qSlug) {
      Object.values(STOPS || {}).forEach(function (s) {
        if (!best && slug(s.name) === qSlug) best = s.name;
      });
      if (!best) {
        Object.values(BUSES).forEach(function (b) {
          if (!best) {
            if (slug(b.origin) === qSlug) best = b.origin;
            else if (slug(b.destination) === qSlug) best = b.destination;
          }
        });
      }
    }
    if (!best) {
      /* fuzzy tiers: prefix, then placeMatches (typos + aliases), so a
         misspelled query still gets the real place name in the title */
      var t = qNorm.toLowerCase();
      acNames().forEach(function (n) {
        if (!best) {
          if (n.toLowerCase().indexOf(t) === 0) best = n;
          else if (t.length >= 4 && placeMatches(n, t)) best = n;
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
  /* Collapse near-duplicate place names (brackets, Center/Centre) to one entry,
     keeping the cleanest spelling. */
  function placeKey(s) {
    return String(s).toLowerCase().replace(/[^a-z0-9\u0980-\u09ff]+/g, '').replace(/centre|center/g, 'centre');
  }
  function placeScore(n) {
    var s = 0;
    if (n.indexOf('(') === -1 && n.indexOf('[') === -1) s += 4;
    if (/centre/i.test(n)) s += 2;
    if (/^[A-Z]/.test(n)) s += 1;
    return s - n.length * 0.001;
  }
  function dedupePlaces(arr) {
    var best = {}, order = [];
    arr.forEach(function (n) {
      if (!n) return;
      var k = placeKey(n);
      if (!(k in best)) { best[k] = n; order.push(k); }
      else if (placeScore(n) > placeScore(best[k])) best[k] = n;
    });
    return order.map(function (k) { return best[k]; });
  }
  function acNames() {
    var curCnt = (typeof SN !== 'undefined' && SN ? SN.length : 0) + Object.keys(BUSES || {}).length;
    if (AC_NAMES && __AC_CNT === curCnt) return AC_NAMES;
    var out = [];
    function add(n) { if (n) out.push(String(n)); }
    Object.values(STOPS || {}).forEach(function (s) { if (s && s.name) add(s.name); });
    if (typeof DATA !== 'undefined' && DATA && DATA.sn) DATA.sn.forEach(add);
    else if (typeof SN !== 'undefined' && SN) SN.forEach(add);
    Object.values(BUSES).forEach(function (b) { add(b.origin); add(b.destination); });
    AC_NAMES = dedupePlaces(out);
    __AC_CNT = curCnt;
    return AC_NAMES;
  }
  function acFind(q) {
    var t = (q || '').toLowerCase().trim();
    if (!t) return [];
    var hasBn = /[\u0980-\u09ff]/.test(t);
    var tComp = t.replace(/\s+/g, '');
    var bnMap = (typeof window !== 'undefined' && window.BJLang && window.BJLang.places) ||
      (typeof BN_PLACES !== 'undefined' ? BN_PLACES : {});
    var t1 = [], t2 = [], t3 = [];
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
        if (ln.indexOf(t) === 0) t1.push(n);
        else if (ln.indexOf(t) !== -1) t2.push(n);
        else if (t.length >= 4 && placeMatches(n, t)) t3.push(n);
      }
    }
    var rank = function (a, b) {
      var la = a.toLowerCase(), lb = b.toLowerCase();
      if (la === t && lb !== t) return -1;
      if (lb === t && la !== t) return 1;
      if (a.length !== b.length) return a.length - b.length;
      return la < lb ? -1 : (la > lb ? 1 : 0);
    };
    var res = t1.sort(rank).concat(t2.sort(rank));
    if (res.length < AC_LIMIT) res = res.concat(t3);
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
      var routeMode = !!(from && to);

      var all = (FULL_BUSES && Object.keys(FULL_BUSES).length >= Object.keys(BUSES).length) ? Object.values(FULL_BUSES) : ((typeof DATA !== 'undefined' && DATA && Array.isArray(DATA.buses)) ? DATA.buses : Object.values(BUSES));
      var rows = [];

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
          if (stop && bjPosIn(b, stop) < 0) return;
          var fwd = fi < ti;
          var depMin = fwd ? bjStopMin(b, fi, 'up') : bjStopMin(b, fi, 'down');
          if (depMin == null && fwd) depMin = parseTime(b.departure_time);
          rawRows.push({ b: b, fwd: fwd, depMin: depMin, fi: fi, ti: ti });
        });
        function routeBusKey(b) {
          var s = String(b.bus_name || '').toLowerCase()
            .replace(/\([^)]*\)/g, ' ')
            .replace(/\b(ac|non\s*ac|sleeper|express|travels|bus|service|private|govt|paribahan)\b/g, ' ')
            .replace(/[^a-z0-9]+/g, ' ').trim();
          var tok = s.split(/\s+/)[0] || '';
          if (tok === 'sbstc' || tok === 'nbstc' || tok === 'wbtc' || tok === 'cstc') return s;
          return tok || s;
        }
        var dedupMap = new Map();
        rawRows.forEach(function (r) {
          if (r.depMin == null) { rows.push(r); return; }
          var rd = r.fwd ? r.b.destination : r.b.origin;
          var dk = routeBusKey(r.b) + '|' + r.depMin + '|' + slug(canonName(rd || to));
          var prev = dedupMap.get(dk);
          if (!prev) {
            dedupMap.set(dk, r);
          } else {
            var score = function (x) { return (x.fwd ? 1000 : 0) + (x.fi === 0 ? 100 : 0) + ((x.b.stoppages || []).length); };
            if (score(r) > score(prev)) dedupMap.set(dk, r);
          }
        });
        dedupMap.forEach(function (r) { rows.push(r); });
      } else if (stop) {
        var seenIds = {};
        var nBuses = 0;
        var sCands = (typeof bjFindCandidateBuses === 'function') ? bjFindCandidateBuses(stop) : all;
        sCands.forEach(function (b) {
          var mS = null;
          (b.stoppages || []).forEach(function (s) {
            if (!mS && placeMatches(s.name, stop)) mS = s;
          });
          var isO = placeMatches(b.origin, stop);
          var isD = placeMatches(b.destination, stop);
          if (!mS && !isO && !isD) return;
          if (!seenIds[b.id]) { seenIds[b.id] = 1; nBuses++; }
          var tU = mS ? bjFromStop(mS, 'up') : null;
          var tD = mS ? bjFromStop(mS, 'down') : null;
          if (isO) {
            var dO = parseTime(b.departure_time);
            if (dO != null) tU = dO;
          }
          if (tU != null) rows.push({ b: b, fwd: true, depMin: tU });
          if (tD != null) rows.push({ b: b, fwd: false, depMin: tD });
          if (tU == null && tD == null) rows.push({ b: b, fwd: true, depMin: null, untimed: true });
        });
        window.__bjStopCount = nBuses;
        window.__bjDepCount = rows.filter(function (r) { return r.depMin != null; }).length;
      } else if ((from || to) && looksLikeTime(from || to) && parseClock(from || to) != null) {
        var q = from || to;
        var target = parseClock(q);
        function bjDist(t) { var d = Math.abs(t - target) % 1440; return Math.min(d, 1440 - d); }
        rows = all.filter(function (b) { return parseTime(b.departure_time) != null && bjDist(parseTime(b.departure_time)) <= 90; })
          .map(function (b) { return { b: b, fwd: true, depMin: parseTime(b.departure_time) }; });
        rows.sort(function (x, y) { return bjDist(x.depMin) - bjDist(y.depMin); });
        window.__bjTimeQuery = q;
      } else {
        var q = from || to;
        var fromOnly = !!(from && !to);
        var matched = all.filter(function (b) {
          return placeMatches(b.origin, q) || placeMatches(b.destination, q) ||
                 (b.bus_name || '').toLowerCase().includes(q) ||
                 (b.route || '').toLowerCase().includes(q) ||
                 (b.stoppages || []).some(function (s) { return placeMatches(s.name, q); });
        });
        if (!matched.length && q.length >= 3) {
          var partial = q.slice(0, 5);
          matched = Object.values(BUSES).filter(function (b) {
            return (b.origin || '').toLowerCase().startsWith(partial) ||
                    (b.destination || '').toLowerCase().startsWith(partial) ||
                    (b.stoppages || []).some(function (s) { return (s.name || '').toLowerCase().startsWith(partial); });
          });
        }
        matched.forEach(function (b) {
          if (fromOnly) {
            var pos = bjPosIn(b, q);
            var stsLen = (b.stoppages || []).length;
            if (pos === 0) {
              rows.push({ b: b, fwd: true, depMin: parseTime(b.departure_time) });
              return;
            }
            if (pos > 0) {
              var td = bjStopMin(b, pos, 'down');
              var tu = pos <= stsLen ? bjStopMin(b, pos, 'up') : null;
              if (td != null) rows.push({ b: b, fwd: false, depMin: td });
              if (tu != null) rows.push({ b: b, fwd: true, depMin: tu });
              if (td == null && tu == null) rows.push({ b: b, fwd: pos <= stsLen, depMin: null });
              return;
            }
          }
          rows.push({ b: b, fwd: true, depMin: parseTime(b.departure_time) });
        });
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
      var rel = function (t) { return t == null ? Infinity : (t < now ? t + 1440 : t) - now; };
      if (!window.__bjTimeQuery) {
        rows.sort(function (x, y) { return rel(x.depMin) - rel(y.depMin); });
      }
      var near = rows.filter(function (r) { return r.depMin != null && rel(r.depMin) <= 180; });

      var emptyState = '<div class="empty-state">' + icon('bus') +
        '<p><span class="label-en">No buses found for that route. Try a nearby town instead.</span><span class="label-bn">কোনো বাস পাওয়া যায়নি। কাছাকাছি কোনো শহর চেষ্টা করুন।</span></p>' +
        '<div class="chip-row">' +
        ['Bankura', 'Digha', 'Kolkata', 'Durgapur'].map(function (n) {
          return '<span class="sugg-chip" onclick="quickSearch(' + String.fromCharCode(39) + n + String.fromCharCode(39) + ')">' + esc(n) + '</span>';
        }).join('') + '</div></div>';

      var titleTxt = routeMode ? canonName(from) + ' → ' + canonName(to)
        : (stop ? canonName(stop) : (from || to || (opq ? opq.toUpperCase() : '')));
      if (titleTxt) document.title = titleTxt + ' Bus Timetable | BusJatri';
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
              viaCount[sts2[vi].name] = (viaCount[sts2[vi].name] || 0) + 1;
            }
          }
        });
        var viaTop = Object.keys(viaCount).sort(function (a, b) { return viaCount[b] - viaCount[a]; })
          .filter(function (n) { return slug(n) !== slug(from) && slug(n) !== slug(to); }).slice(0, 4);
        if (viaTop.length) {
          viaHtml = '<p style="text-align:center;font-size:12px;color:var(--ink-dim);margin:2px 0 0"><span class="label-en">via </span><span class="label-bn">হয়ে </span>' + esc(viaTop.join(' · ')) + '</p>';
        }
      }
      var timeHtml = window.__bjTimeQuery ? '<p style="text-align:center;font-size:12.5px;color:var(--amber);font-weight:600;margin:2px 0 10px">Buses departing around ' + esc(window.__bjTimeQuery) + ' (±90 min)</p>' : '';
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
        'Karunamoyee': ['Haldia', 'haldia'], 'Haldia': ['Haldia', 'haldia'], 'Haldia Township': ['Haldia', 'haldia'], 'Haldia Via-Kolkata': ['Haldia', 'haldia'],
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
      function rowCard(r, i) {
          var b = r.b;
          var isNear = r.depMin != null && rel(r.depMin) <= 180;
          var isRet = !r.fwd;
          var revBadge = isRet ? '<span class="rc-ret"><span class="label-en">RETURN</span><span class="label-bn">ফেরার বাস</span></span>' : '';
          var ro = isRet ? b.destination : b.origin;
          var rd = isRet ? b.origin : b.destination;
          var isFreq = /^(cstc|wbtc|ac-|s-|e-|eb-|c-|v-|d-|m-|[0-9]{1,3}[a-z]?\b)/i.test(b.bus_name || '') || (b.bus_type && b.bus_type.toLowerCase().indexOf('city') !== -1);
          var noTimeText = isFreq ? '<span class="label-en">Frequent (~10-15m)</span><span class="label-bn">ঘন ঘন (১০-১৫ মি.)</span>' : '<span class="label-en">Time not listed</span><span class="label-bn">সময় জানা নেই</span>';
          var tPill = r.depMin != null ? '<span class="time-pill">' + icon('clock') + ' ' + fmtTime(r.depMin) + (r.depMin < now ? ' · <span class="label-en">tomorrow</span><span class="label-bn">আগামীকাল</span>' : '') + (isNear ? ' · <b style="color:var(--amber)">' + countdownText(rel(r.depMin)) + '</b>' : '') + '</span>' : '<span class="time-pill" style="opacity:' + (isFreq ? '.85' : '.55') + ';font-weight:500">' + icon('clock') + ' ' + noTimeText + '</span>';
          var seatBtn = bookChip(b, ro, rd, r.depMin != null && r.depMin < now);
          return '<div class="result-item rc' + (isNear ? ' near' : '') + '" style="--i:' + (i % RC_BATCH) + '" onclick="location.hash=' + String.fromCharCode(39) + '#/bus/' + encodeURIComponent(b.id) + String.fromCharCode(39) + '">' +
            '<div class="ri-main">' +
            '<div class="name">' + esc(b.bus_name) + ' ' + busTypeBadge(b.bus_type) + revBadge + '</div>' +
            '<div class="route">' + esc(pn(dispName(ro, b.operator))) + ' <span class="rarr">→</span> ' + esc(pn(dispName(rd, b.operator))) + (b.operator ? ' · ' + esc(b.operator) : '') + '</div>' +
            '</div><div class="rc-right">' + tPill + seatBtn + '</div></div>';
      }
      var fromCity = routeMode ? canonName(from) : '';
      function buildCards(subset) {
        var out = [];
        if (routeMode) {
          var oRows = [], pRows = [];
          subset.forEach(function (r) { ((r.fi != null ? r.fi : bjPosIn(r.b, from)) === 0 ? oRows : pRows).push(r); });
          if (oRows.length) {
            out.push('<div class="rc-glabel"><span class="label-en">Starting from ' + esc(fromCity) + '</span><span class="label-bn">' + esc(pn(fromCity)) + ' থেকে ছাড়ে</span></div>');
            oRows.forEach(function (r, i) { out.push(rowCard(r, i)); });
          }
          if (pRows.length) {
            out.push('<div class="rc-glabel"><span class="label-en">Passing through ' + esc(fromCity) + '</span><span class="label-bn">' + esc(pn(fromCity)) + ' হয়ে যায়</span></div>');
            pRows.forEach(function (r, i) { out.push(rowCard(r, i)); });
          }
        } else {
          subset.forEach(function (r, i) { out.push(rowCard(r, i)); });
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
      /* Quick filter bar when >= 3 results */
      var filterHtml = '';
      if (rows.length >= 3) {
        var hasG = rows.some(function (r) { return isGovtRow(r.b); });
        var hasA = rows.some(function (r) { return isAcRow(r.b); });
        var hasM = rows.some(function (r) { return r.depMin != null && r.depMin < 720; });
        var hasE = rows.some(function (r) { return r.depMin != null && r.depMin >= 720; });
        var fOpts = [['all', 'All (' + rows.length + ')', 'সব (' + bnD(rows.length) + ')']];
        if (hasG) fOpts.push(['govt', 'Govt', 'সরকারি']);
        if (hasA) fOpts.push(['ac', 'AC', 'এসি']);
        if (hasM && hasE) { fOpts.push(['morn', 'Morning', 'সকাল']); fOpts.push(['eve', 'Afternoon / Night', 'বিকাল / রাত']); }
        if (fOpts.length > 1) {
          filterHtml = '<div class="bj-filter-bar bj-search-filters">' + fOpts.map(function (fo, idx) {
            return '<button type="button" class="bj-fchip' + (idx === 0 ? ' on' : '') + '" data-f="' + fo[0] + '" onclick="bjSearchFilter(\'' + fo[0] + '\', this)"><span class="label-en">' + fo[1] + '</span><span class="label-bn">' + fo[2] + '</span></button>';
          }).join('') + '</div>';
        }
      }
      window.bjSearchFilter = function (mode, btn) {
        var bar = btn && btn.closest && btn.closest('.bj-search-filters');
        if (bar) bar.querySelectorAll('.bj-fchip').forEach(function (x) { x.classList.remove('on'); });
        if (btn) btn.classList.add('on');
        var sub = rows.filter(function (r) {
          if (mode === 'govt') return isGovtRow(r.b);
          if (mode === 'ac') return isAcRow(r.b);
          if (mode === 'morn') return r.depMin != null && r.depMin < 720;
          if (mode === 'eve') return r.depMin != null && r.depMin >= 720;
          return true;
        });
        var fCards = buildCards(sub);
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
        '<div class="search-box bj-mod-card">' +
        '<div class="search-row">' +
        '<div class="search-field"><label><span class="label-en">From</span><span class="label-bn">কোথা থেকে</span></label><div class="input-wrap"><input id="fromInput" value="' + esc(rawFrom) + '" placeholder="e.g. Bankura" onkeydown="if(event.key===\'Enter\')doSearch()"><button type="button" class="field-clear" onclick="if(window.bjClearField)bjClearField(\'fromInput\')" aria-label="Clear From">✕</button></div></div>' +
        '<button type="button" class="swap-btn" onclick="if(window.swapFromTo)swapFromTo()" title="Swap" aria-label="Swap"><svg class="icon" viewBox="0 0 24 24"><path d="M7 16V4m0 0L3 8m4-4 4 4M17 8v12m0 0 4-4m-4 4-4-4"/></svg></button>' +
        '<div class="search-field"><label><span class="label-en">To</span><span class="label-bn">কোথায়</span></label><div class="input-wrap"><input id="toInput" value="' + esc(rawTo) + '" placeholder="e.g. Digha" onkeydown="if(event.key===\'Enter\')doSearch()"><button type="button" class="field-clear" onclick="if(window.bjClearField)bjClearField(\'toInput\')" aria-label="Clear To">✕</button></div></div>' +
        '<div class="search-field"><label><span class="label-en">Stoppage</span><span class="label-bn">স্টপেজ</span></label><div class="input-wrap"><input id="stopInput" value="' + esc(rawStop) + '" placeholder="optional" onkeydown="if(event.key===\'Enter\')doSearch()"><button type="button" class="field-clear" onclick="if(window.bjClearField)bjClearField(\'stopInput\')" aria-label="Clear Stoppage">✕</button></div></div>' +
        '</div>' +
        '<div class="search-actions"><button type="button" class="search-btn" onclick="doSearch()">' + icon('search') + '<span class="bj-btn-lbl"> <span class="label-en">Search buses</span><span class="label-bn">খুঁজুন</span></span><span class="bj-btn-busy"><span class="label-en">Searching…</span><span class="label-bn">খোঁজা হচ্ছে…</span></span></button></div>' +
        '</div></div>';
      el.innerHTML =
        '<div class="container" style="padding-top:18px;padding-bottom:40px">' +
        '<div class="bj-search-top"><div class="back-btn" style="margin-bottom:0" onclick="location.hash=' + String.fromCharCode(39) + '#/' + String.fromCharCode(39) + '">' + icon('chevronLeft') + ' <span class="label-en">Back</span><span class="label-bn">পিছনে</span></div><div class="bj-top-actions">' + editBtn + revRouteBtn + '</div></div>' +
        modBoxHtml +
        '<h2 class="page-title" style="text-align:center;margin:10px 0 2px">' + esc(titleTxt) + ' <span style="color:var(--ink-dim);font-family:var(--font-mono);font-size:1rem">(' + rows.length + ')</span></h2>' +
        viaHtml + timeHtml + opHtml + redbHtml + filterHtml +
        (stop && !from && !to && window.__bjStopCount ? '<p style="text-align:center;font-size:12px;color:var(--ink-dim);margin:2px 0 0">' + window.__bjStopCount + ' <span class="label-en">buses · </span><span class="label-bn">বাস · </span>' + window.__bjDepCount + ' <span class="label-en">with timings</span><span class="label-bn">সময় সহ</span></p>' : '') +
        (stop && !from && !to && window.__bjStopCount ? '<p style="text-align:center;font-size:11px;color:var(--ink-dim);margin:2px 0 10px"><span class="label-en">timed departures first · rest listed below</span><span class="label-bn">সময় সহ বাস আগে · বাকি নিচে</span></p>' : '') +
        (near.length ? '<p class="near-label">' + icon('clock') + ' <span class="label-en">' + near.length + ' buses around current time</span><span class="label-bn">' + near.length + ' বাস বর্তমান সময়ের কাছাকাছি</span></p>' : '') +
        (routeMode || (stop && !from && !to) ? '<p style="font-size:11.5px;color:var(--ink-dim);margin:0 0 10px"><b style="color:var(--amber)">⇗</b> <span class="label-en">outward · </span><span class="label-bn">যাত্রা · </span><b style="color:var(--maroon)">⇙</b> <span class="label-en">return service</span><span class="label-bn">ফেরার বাস</span></p>' : '') +
        '<div id="bj-search-list">' + (cards.length ? listHtml : emptyState) + '</div>' +
        '<p style="text-align:center;font-size:11px;color:var(--ink-dim);margin:18px 0 0;border-top:1px solid var(--line,rgba(33,28,22,.13));padding-top:10px"><span class="label-en">Data last refreshed: </span><span class="label-bn">শেষ হালনাগাদ: </span><strong>' + esc((DATA.meta || {}).last_updated || '—') + '</strong> · <span class="label-en">Schedules may change. Verify with the operator before travel.</span><span class="label-bn">সময়সূচি বদলাতে পারে। যাত্রার আগে যাচাই করে নিন।</span></p>' +
        '</div>';
    };
})();
;
/* === alt-route.js === */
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
  window.__BJ_SEARCH_SCROLL = window.__BJ_SEARCH_SCROLL || {};

  renderSearch = async function (el) {
    var curHash = location.hash;
    var cachedTs = window.__BJ_SEARCH_CACHE_TS[curHash] || 0;
    if (window.__BJ_SEARCH_CACHE[curHash] && (Date.now() - cachedTs < 60000)) {
      el.innerHTML = window.__BJ_SEARCH_CACHE[curHash];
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
    window.__BJ_SEARCH_CACHE[curHash] = el.innerHTML;
    window.__BJ_SEARCH_CACHE_TS[curHash] = Date.now();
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
      var lastHubPos = b1.stoppages.length + 2;
      for (var hp = fPos + 1; hp <= lastHubPos; hp++) {
        var hub = posName(b1, hp);
        if (!hub) continue;
        if (placeMatches(hub, from) || placeMatches(hub, to)) continue;
        var arrHub1 = stopAt(b1, hp, 'up');
        var depFrom1 = stopAt(b1, fPos, 'up');
        if (depFrom1 == null || arrHub1 == null) continue;
        var arr1 = arrHub1; if (arr1 < depFrom1) arr1 += 1440;
        var cands = HC.hubIndex[slug(hub)];
        if (!cands) continue;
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
    return '<div id="bj-alt-route" style="margin:26px 0 4px;border-top:1.5px dashed var(--line,rgba(33,28,22,.13));padding-top:18px">' +
      '<h3 style="font-size:15px;font-weight:800;margin:0 0 4px;color:var(--ink)">' + head + '</h3>' +
      '<p style="font-size:12.5px;color:var(--ink-dim,#665);margin:0 0 14px;line-height:1.5">' + note + '</p>' +
      opts.map(function (o, i) { o.fromLbl = fromLbl; o.toLbl = toLbl; return optCard(o, i + 1); }).join('') +
      '</div>';
  }

  /* ---- mount: decide trigger + inject ---- */
  function mount(el) {
    var params = new URLSearchParams(location.hash.split('?')[1] || '');
    var from = (params.get('from') || '').toLowerCase().trim();
    var to = (params.get('to') || '').toLowerCase().trim();
    if (!from || !to) return;
    if ((params.get('stop') || '').trim()) return;
    var container = el.querySelector && el.querySelector('.container');
    if (!container) return;

    var now = minutesNow();
    var direct = [], minRel = Infinity, nextB = null, nextDep = null;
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
      direct.push(b);
      var dm = fi < ti ? stopAt(b, fi, 'up') : stopAt(b, fi, 'down');
      if (dm != null) { if (dm < now) dm += 1440; if (dm - now < minRel) { minRel = dm - now; nextB = b; nextDep = dm; } }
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
      /* 2026-09-30: no direct bus and even relaxed search found nothing —
         give a real answer instead of a silent dead end. */
      html = '<div id="bj-alt-route" style="margin:26px 0 4px;border-top:1.5px dashed var(--line,rgba(33,28,22,.13));padding-top:18px">' +
        '<h3 style="font-size:15px;font-weight:800;margin:0 0 4px;color:var(--ink)"><span class="label-en">No 1-change route found</span><span class="label-bn">বদলে-যাওয়া পথ পাওয়া যায়নি</span></h3>' +
        '<p style="font-size:12.5px;color:var(--ink-dim,#665);margin:0;line-height:1.6"><span class="label-en">We could not build a timetable-based one-change plan for this search. Try a nearby major bus stand as your start or end point — for example Esplanade, Howrah, Barasat, Bardhaman or Digha — and search again.</span><span class="label-bn">এই খোঁজার জন্য সময়সূচি-ভিত্তিক এক-বার-বদল পথ পাওয়া যায়নি। শুরু বা শেষ বিন্দু হিসেবে কাছের বড় বাস স্ট্যান্ড নিয়ে আবার খুঁজুন — যেমন এসপ্ল্যানেড, হাওড়া, বারাসত, বর্ধমান বা দীঘা।</span></p></div>';
    }
    if (!html) return;

    var footer = container.querySelector('p[style*="border-top"]') || container.lastElementChild;
    if (footer && footer !== container.firstElementChild) footer.insertAdjacentHTML('beforebegin', html);
    else container.insertAdjacentHTML('beforeend', html);
  }
})();
;
/* === pwa-install.js === */
/* BusJatri PWA install banner: catches Chrome's beforeinstallprompt
   and shows a small bottom banner with an Install button. Dismissal
   is remembered for 7 days. Text follows the site's label-en /
   label-bn pattern (see css/style.css). */
(function () {
  var KEY = 'bj-pwa-dismissed';
  var deferred = null;

  function dismissed() {
    try {
      var t = parseInt(localStorage.getItem(KEY) || '0', 10);
      return t > 0 && (Date.now() - t < 7 * 24 * 60 * 60 * 1000);
    } catch (e) { return false; }
  }

  function standalone() {
    return window.matchMedia('(display-mode: standalone)').matches
      || window.navigator.standalone === true;
  }

  function hide() {
    var d = document.getElementById('pwaInstall');
    if (d) d.remove();
  }

  function show() {
    if (document.getElementById('pwaInstall')) return;
    if (document.querySelector('.bj-consent')) return;
    var d = document.createElement('div');
    d.id = 'pwaInstall';
    d.setAttribute('role', 'dialog');
    d.setAttribute('aria-label', 'Install BusJatri');
    d.style.cssText = 'position:fixed;left:12px;right:12px;bottom:14px;z-index:9999;display:flex;align-items:center;gap:12px;background:#211c16;color:#fffcf4;border:1px solid rgba(255,252,244,.15);border-radius:16px;padding:12px 14px;box-shadow:0 10px 34px rgba(0,0,0,.4);font-family:inherit';
    d.innerHTML =
      '<img src="/icons/icon-192.png" alt="" width="44" height="44" style="width:44px;height:44px;border-radius:12px;flex:0 0 auto">' +
      '<div style="flex:1;min-width:0">' +
      '<div style="font-weight:700;font-size:14px;line-height:1.25"><span class="label-en">Install BusJatri</span><span class="label-bn">BusJatri ইনস্টল করুন</span></div>' +
      '<div style="font-size:12px;opacity:.82;line-height:1.35"><span class="label-en">Works offline - one tap from your home screen</span><span class="label-bn">অফলাইনেও চলবে - হোম স্ক্রিন থেকে এক ট্যাপে</span></div>' +
      '</div>' +
      '<button id="pwaInstallBtn" style="background:#b8791f;color:#fff;border:0;border-radius:10px;padding:10px 16px;font-weight:700;font-size:13px;flex:0 0 auto"><span class="label-en">Install</span><span class="label-bn">ইনস্টল</span></button>' +
      '<button id="pwaInstallClose" aria-label="Close" style="background:transparent;color:#fffcf4;border:0;font-size:19px;padding:4px 2px;flex:0 0 auto;line-height:1">×</button>';
    document.body.appendChild(d);
  }

  window.addEventListener('beforeinstallprompt', function (e) {
    e.preventDefault();
    deferred = e;
    if (standalone() || dismissed()) return;
    show();
  });
  document.addEventListener('bj:consent', function () {
    if (deferred && !standalone() && !dismissed()) show();
  });

  document.addEventListener('click', function (ev) {
    var t = ev.target;
    if (t && (t.id === 'pwaInstallBtn' || (t.parentNode && t.parentNode.id === 'pwaInstallBtn')) && deferred) {
      var btn = document.getElementById('pwaInstallBtn');
      if (btn) { btn.disabled = true; btn.style.opacity = '.6'; }
      deferred.prompt();
      if (deferred.userChoice) {
        deferred.userChoice.then(function () { deferred = null; hide(); });
      } else { deferred = null; hide(); }
    } else if (t && (t.id === 'pwaInstallClose' || (t.parentNode && t.parentNode.id === 'pwaInstallClose'))) {
      try { localStorage.setItem(KEY, String(Date.now())); } catch (e) {}
      hide();
    }
  });

  window.addEventListener('appinstalled', hide);
})();
;
/* === hdr.js === */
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
;
/* === cookie-consent.js === */
/* BusJatri cookie consent — simple Accept / Reject (stored in localStorage) */
(function () {
  try {
    var KEY = 'bj-consent';
    var saved = localStorage.getItem(KEY);
    if (saved) {
      if (saved === 'rejected') {
        window['ga-disable-G-L4E3D1YX9X'] = true;
      } else if (saved === 'accepted' && typeof window.gtag === 'function') {
        window.gtag('consent', 'update', {
          analytics_storage: 'granted',
          ad_storage: 'granted',
          ad_user_data: 'granted',
          ad_personalization: 'granted'
        });
      }
      return;
    }
    var css = document.createElement('style');
    css.textContent =
      '.bj-consent{position:fixed;left:0;right:0;bottom:0;z-index:9999;background:var(--surface,#fffcf4);' +
      'border-top:1px solid var(--line,#e0d6c4);box-shadow:0 -4px 18px rgba(50,35,10,.12);padding:12px 16px;' +
      'font-size:13px;color:var(--ink,#211c16);display:flex;flex-wrap:wrap;gap:10px;align-items:center;justify-content:center}' +
      '.bj-consent p{margin:0;flex:1 1 260px;line-height:1.5}' +
      '.bj-consent a{color:var(--accent,#b8791f);font-weight:700;text-decoration:underline}' +
      '.bj-consent button{min-height:40px;padding:0 18px;border-radius:10px;font-size:13px;font-weight:700;cursor:pointer;border:1px solid var(--line,#e0d6c4)}' +
      '.bj-consent .ok{background:var(--accent,#b8791f);color:#fff;border-color:transparent}' +
      '.bj-consent .no{background:transparent;color:var(--ink,#211c16)}' +
      '@media(max-width:560px){.bj-consent{padding:8px 12px;font-size:12px;gap:6px}.bj-consent p{flex:1 1 100%;line-height:1.35}.bj-consent button{min-height:34px;padding:0 14px;font-size:12px}}';
    document.head.appendChild(css);
    function decide(v) {
      localStorage.setItem(KEY, v);
      if (v === 'rejected') {
        window['ga-disable-G-L4E3D1YX9X'] = true;
        if (typeof window.gtag === 'function') {
          window.gtag('consent', 'update', {
            analytics_storage: 'denied',
            ad_storage: 'denied',
            ad_user_data: 'denied',
            ad_personalization: 'denied'
          });
        }
      } else if (typeof window.gtag === 'function') {
        window.gtag('consent', 'update', {
          analytics_storage: 'granted',
          ad_storage: 'granted',
          ad_user_data: 'granted',
          ad_personalization: 'granted'
        });
      }
      bar.remove();
      try { document.dispatchEvent(new CustomEvent('bj:consent', { detail: { value: v } })); } catch (e) {}
    }
    var bar = document.createElement('div');
    bar.className = 'bj-consent';
    bar.setAttribute('role', 'dialog');
    bar.innerHTML =
      '<p>We use cookies for analytics and (where shown) advertising. ' +
      '<a href="/privacy-policy">Privacy Policy</a></p>' +
      '<button class="ok" type="button">Accept</button>' +
      '<button class="no" type="button">Reject</button>';
    bar.querySelector('.ok').onclick = function () { decide('accepted'); };
    bar.querySelector('.no').onclick = function () { decide('rejected'); };
    (document.body || document.documentElement).appendChild(bar);
  } catch (e) { /* no-op */ }
})();
