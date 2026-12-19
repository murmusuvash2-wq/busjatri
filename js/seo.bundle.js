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
})(window,document);;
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
function neutralise() {
for (var i = 0; i < IDS.length; i++) {
var el = document.getElementById(IDS[i]);
if (el) el.onclick = null;
}
}
function wire(id, fn) {
var el = document.getElementById(id);
if (!el) return;
el.onclick = null;
el.addEventListener('click', function (ev) {
if (ev.__bjHdrHandled) return;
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
})();;
(function () {
function makeArr(el, dir) {
var b = document.createElement('button');
b.type = 'button';
b.className = 'hscroll-arr ' + (dir < 0 ? 'hsa-prev' : 'hsa-next');
b.setAttribute('aria-label', dir < 0 ? 'Scroll left' : 'Scroll right');
b.textContent = dir < 0 ? '\u276E' : '\u276F';
b.addEventListener('click', function (e) {
e.preventDefault();
el.scrollBy({ left: dir * Math.max(120, el.clientWidth * 0.7), behavior: 'smooth' });
});
el.parentNode.insertBefore(b, el);
return b;
}
function initOne(el) {
if (el.__bjSlider) return;
el.__bjSlider = 1;
var prev = makeArr(el, -1);
var next = makeArr(el, 1);
function upd() {
var over = el.scrollWidth - el.clientWidth > 8;
prev.style.display = (over && el.scrollLeft > 4) ? 'flex' : 'none';
next.style.display = (over && el.scrollLeft < el.scrollWidth - el.clientWidth - 4) ? 'flex' : 'none';
}
el.addEventListener('scroll', upd, { passive: true });
window.addEventListener('resize', upd);
if (typeof MutationObserver !== 'undefined') {
new MutationObserver(upd).observe(el, { childList: true, subtree: true });
}
upd();
}
function init() {
document.querySelectorAll('.routemap, .chip-row.hscroll').forEach(initOne);
}
if (document.readyState === 'loading') {
document.addEventListener('DOMContentLoaded', init);
} else {
init();
}
})();;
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
} catch (e) {  }
})();;
(function () {
"use strict";
var REPORT_URL = "https://script.google.com/macros/s/AKfycby3uePQMRoPwXg-7rWRgtF5TIyHe7e1brhGscIC_t_CtzVJiHke8DOf3-Ff5zMk1VZv/exec";
function esc(s) {
return String(s || "").replace(/[&<>"']/g, function (c) {
return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
});
}
function submitMissingBus(payload) {
if (typeof window.sendReport === "function") {
try {
window.sendReport(payload);
return true;
} catch (e) {}
}
try {
var body = new URLSearchParams();
Object.keys(payload || {}).forEach(function (k) {
if (payload[k] !== undefined && payload[k] !== null) body.append(k, String(payload[k]));
});
if (navigator.sendBeacon) {
var blob = new Blob([body.toString()], { type: "application/x-www-form-urlencoded" });
if (navigator.sendBeacon(REPORT_URL, blob)) return true;
}
fetch(REPORT_URL, {
method: "POST",
mode: "no-cors",
headers: { "Content-Type": "application/x-www-form-urlencoded" },
body: body.toString(),
}).catch(function () {});
return true;
} catch (e) {
return false;
}
}
function buildHtml(opts) {
opts = opts || {};
var route = opts.route || "";
var stop = opts.stop || "";
var placeholderBus = opts.placeholderBus || "e.g. SBSTC / Maa Tara / S-9";
var placeholderTime = opts.placeholderTime || "e.g. 7:30 AM, 2:15 PM";
var uid = "bjSug_" + Math.random().toString(36).slice(2, 8);
return (
'<div class="bj-suggest-card" data-bj-suggest="' + uid + '">' +
'<div class="bj-suggest-top">' +
'<div>' +
'<div class="bj-suggest-title">' +
'<span class="label-en">Know a bus that runs here?</span>' +
'<span class="label-bn">এই রুটে বাস চলে কিন্তু তালিকায় নেই?</span>' +
'</div>' +
'<p class="bj-suggest-sub">' +
'<span class="label-en">Share the bus name &amp; departure time — we verify and add real schedules to BusJatri.</span>' +
'<span class="label-bn">বাসের নাম ও ছাড়ার সময় পাঠান — যাচাই করে সময়সূচীতে যুক্ত করা হবে।</span>' +
'</p>' +
'</div>' +
'<button type="button" class="bj-suggest-toggle" data-bj-toggle>' +
'<span class="label-en">+ Suggest a bus</span>' +
'<span class="label-bn">+ বাসের তথ্য দিন</span>' +
'</button>' +
'</div>' +
'<form class="bj-suggest-form" data-bj-form hidden>' +
'<div class="bj-suggest-fields">' +
'<input type="text" class="bj-suggest-in" data-bj-route placeholder="' + esc(stop ? "Route / Via " + stop : "From → To (e.g. Bankura → Asansol)") + '" value="' + esc(route) + '" required>' +
'<input type="text" class="bj-suggest-in" data-bj-bus placeholder="' + esc(placeholderBus) + '" required>' +
'<input type="text" class="bj-suggest-in" data-bj-time placeholder="' + esc(placeholderTime) + '">' +
'<input type="text" class="bj-suggest-in" data-bj-note placeholder="Via stops / notes (optional)">' +
'</div>' +
'<div class="bj-suggest-actions">' +
'<button type="submit" class="bj-suggest-send">' +
'<span class="label-en">Submit Bus Info &rarr;</span>' +
'<span class="label-bn">তথ্য পাঠান &rarr;</span>' +
'</button>' +
'<span class="bj-suggest-status" data-bj-status></span>' +
'</div>' +
'</form>' +
'</div>'
);
}
function bindSuggestForms(root) {
var scope = root || document;
var cards = scope.querySelectorAll ? scope.querySelectorAll(".bj-suggest-card:not([data-bound])") : [];
for (var i = 0; i < cards.length; i++) {
(function (card) {
card.setAttribute("data-bound", "1");
var toggle = card.querySelector("[data-bj-toggle]");
var form = card.querySelector("[data-bj-form]");
var status = card.querySelector("[data-bj-status]");
if (toggle && form) {
toggle.addEventListener("click", function () {
var isHidden = form.hasAttribute("hidden");
if (isHidden) {
form.removeAttribute("hidden");
var firstIn = form.querySelector("[data-bj-bus]") || form.querySelector("input");
if (firstIn) firstIn.focus();
} else {
form.setAttribute("hidden", "");
}
});
}
if (form) {
form.addEventListener("submit", function (e) {
e.preventDefault();
var rVal = (form.querySelector("[data-bj-route]") || {}).value || "";
var bVal = (form.querySelector("[data-bj-bus]") || {}).value || "";
var tVal = (form.querySelector("[data-bj-time]") || {}).value || "";
var nVal = (form.querySelector("[data-bj-note]") || {}).value || "";
if (!rVal.trim() || !bVal.trim()) return;
submitMissingBus({
type: "missing-bus",
bus: bVal.trim(),
reg: "",
route: rVal.trim(),
current: "",
time: tVal.trim(),
note: (nVal.trim() ? nVal.trim() + " | " : "") + "Missing bus suggestion",
page: location.href,
name: "Commuter",
});
var btn = form.querySelector(".bj-suggest-send");
if (btn) btn.disabled = true;
if (status) {
status.innerHTML = '<span class="label-en">Thank you! Received for verification.</span><span class="label-bn">ধন্যবাদ! তথ্যটি যাচাইয়ের জন্য পাঠানো হয়েছে।</span>';
}
});
}
})(cards[i]);
}
}
window.bjBuildSuggestHtml = buildHtml;
window.bjBindSuggestForms = bindSuggestForms;
window.bjSubmitMissingBus = submitMissingBus;
window.bjRenderSuggestBox = function (targetEl, opts) {
if (!targetEl) return;
targetEl.innerHTML = buildHtml(opts);
bindSuggestForms(targetEl);
};
if (document.readyState === "loading") {
document.addEventListener("DOMContentLoaded", function () { bindSuggestForms(document); });
} else {
bindSuggestForms(document);
}
})();
