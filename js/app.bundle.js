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
"use strict";
var BRAND_SVGS = {
sbstc:
'<svg viewBox="0 0 40 40" width="{s}" height="{s}" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">' +
'<defs><linearGradient id="bjgSbstc{u}" x1="0" y1="0" x2="1" y2="1">' +
'<stop offset="0%" stop-color="#dc5a21"/><stop offset="100%" stop-color="#9e300d"/></linearGradient></defs>' +
'<rect x="1" y="1" width="38" height="38" rx="11" fill="url(#bjgSbstc{u})" stroke="rgba(255,244,224,.28)" stroke-width="1"/>' +
'<path d="M9 12c0-2.5 2-4 5-4h12c3 0 5 1.5 5 4v14.5c0 1.4-1.1 2.5-2.5 2.5h-17C10.1 29 9 27.9 9 26.5V12Z" fill="#fff6e8"/>' +
'<path d="M9 19.5h22v4.5H9z" fill="#e05d22" opacity=".92"/>' +
'<rect x="11.5" y="11" width="7.8" height="6.8" rx="1.6" fill="#2c1d13"/>' +
'<rect x="20.7" y="11" width="7.8" height="6.8" rx="1.6" fill="#2c1d13"/>' +
'<rect x="14" y="8.8" width="12" height="1.6" rx=".8" fill="#c94b16"/>' +
'<circle cx="13" cy="26" r="1.9" fill="#f5a623"/><circle cx="27" cy="26" r="1.9" fill="#f5a623"/>' +
'<rect x="16.5" y="25" width="7" height="2.2" rx="1" fill="#4b3222"/>' +
'<rect x="11.5" y="29" width="3" height="2.5" rx=".9" fill="#2c1d13"/><rect x="25.5" y="29" width="3" height="2.5" rx=".9" fill="#2c1d13"/>' +
'</svg>',
wbtc:
'<svg viewBox="0 0 40 40" width="{s}" height="{s}" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">' +
'<defs><linearGradient id="bjgWbtc{u}" x1="0" y1="0" x2="1" y2="1">' +
'<stop offset="0%" stop-color="#2268b8"/><stop offset="100%" stop-color="#133d73"/></linearGradient></defs>' +
'<rect x="1" y="1" width="38" height="38" rx="11" fill="url(#bjgWbtc{u})" stroke="rgba(220,238,255,.3)" stroke-width="1"/>' +
'<rect x="13" y="7" width="14" height="2.4" rx="1.2" fill="#9bd1ff"/>' +
'<path d="M9.5 12.2c0-2 1.6-3.2 4.2-3.2h12.6c2.6 0 4.2 1.2 4.2 3.2v14.3c0 1.4-1.1 2.5-2.5 2.5H12c-1.4 0-2.5-1.1-2.5-2.5V12.2Z" fill="#f7fbff"/>' +
'<path d="M9.5 20.5h21v4.2h-21z" fill="#1d65b8"/>' +
'<rect x="11.5" y="11" width="17" height="8" rx="2" fill="#10294a"/>' +
'<path d="M12.5 12.2h6l-3 5.5h-3z" fill="#52a5ff" opacity=".28"/>' +
'<circle cx="13" cy="26.4" r="1.7" fill="#ffd166"/><circle cx="27" cy="26.4" r="1.7" fill="#ffd166"/>' +
'<rect x="16.2" y="25.6" width="7.6" height="1.7" rx=".8" fill="#133d73"/>' +
'<rect x="12" y="29" width="2.8" height="2.5" rx=".8" fill="#0d2340"/><rect x="25.2" y="29" width="2.8" height="2.5" rx=".8" fill="#0d2340"/>' +
'</svg>',
nbstc:
'<svg viewBox="0 0 40 40" width="{s}" height="{s}" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">' +
'<defs><linearGradient id="bjgNbstc{u}" x1="0" y1="0" x2="1" y2="1">' +
'<stop offset="0%" stop-color="#227948"/><stop offset="100%" stop-color="#114528"/></linearGradient></defs>' +
'<rect x="1" y="1" width="38" height="38" rx="11" fill="url(#bjgNbstc{u})" stroke="rgba(215,245,224,.28)" stroke-width="1"/>' +
'<circle cx="29" cy="10.5" r="3" fill="#ffd25a"/>' +
'<path d="M4 23l7.5-9.5 5 5.8 5.2-7.3 7.8 9.2 6.5-5V32H4Z" fill="#195c36" opacity=".65"/>' +
'<path d="M16.5 19.3 21.7 12l4.4 5.2-2.8-1-1.6 1.8-2.2-1.4z" fill="#e9f9ef" opacity=".88"/>' +
'<path d="M9.5 21.5c0-1.6 1.3-2.5 3.3-2.5h14.4c2 0 3.3.9 3.3 2.5v6.8c0 1.2-1 2.2-2.2 2.2H11.7c-1.2 0-2.2-1-2.2-2.2v-6.8Z" fill="#fffaf0"/>' +
'<rect x="11.5" y="20.6" width="17" height="3.8" rx="1.2" fill="#163c27"/>' +
'<path d="M9.5 25.5h21v2.2h-21z" fill="#25804c"/>' +
'<circle cx="13" cy="28.7" r="1.4" fill="#ffb703"/><circle cx="27" cy="28.7" r="1.4" fill="#ffb703"/>' +
'</svg>',
"kolkata-city":
'<svg viewBox="0 0 40 40" width="{s}" height="{s}" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">' +
'<defs><linearGradient id="bjgKol{u}" x1="0" y1="0" x2="1" y2="1">' +
'<stop offset="0%" stop-color="#c9801d"/><stop offset="100%" stop-color="#8c331e"/></linearGradient></defs>' +
'<rect x="1" y="1" width="38" height="38" rx="11" fill="url(#bjgKol{u})" stroke="rgba(255,238,200,.32)" stroke-width="1"/>' +
'<path d="M7 22l4.5-11L15 22M25 22l3.5-11L33 22M11.5 11h17M8.5 16.5h23M15 22l5-5.5L25 22" fill="none" stroke="#ffe5b4" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" opacity=".9"/>' +
'<path d="M10.5 21.5c0-1.5 1.2-2.5 3-2.5h13c1.8 0 3 1 3 2.5v7c0 1.1-.9 2-2 2h-15c-1.1 0-2-.9-2-2v-7Z" fill="#fff9ee"/>' +
'<rect x="12.5" y="20.6" width="15" height="3.8" rx="1.1" fill="#1e3a5f"/>' +
'<path d="M10.5 25.5h19v2.2h-19z" fill="#236bb5"/>' +
'<circle cx="13.5" cy="28.7" r="1.4" fill="#ffb703"/><circle cx="26.5" cy="28.7" r="1.4" fill="#ffb703"/>' +
'</svg>',
shyamoli:
'<svg viewBox="0 0 40 40" width="{s}" height="{s}" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">' +
'<defs><linearGradient id="bjgShy{u}" x1="0" y1="0" x2="1" y2="1">' +
'<stop offset="0%" stop-color="#b5282c"/><stop offset="100%" stop-color="#6e1116"/></linearGradient></defs>' +
'<rect x="1" y="1" width="38" height="38" rx="11" fill="url(#bjgShy{u})" stroke="rgba(255,218,140,.35)" stroke-width="1"/>' +
'<path d="M6 17.5C6 13.5 9 11 13.5 11H28c3.6 0 6 2.3 6 5.5v8.8c0 1.2-1 2.2-2.2 2.2H8.2c-1.2 0-2.2-1-2.2-2.2v-7.8Z" fill="#fff7ed"/>' +
'<path d="M6.2 20.5h27.6v2.2H6.2z" fill="#d97706"/>' +
'<path d="M6.2 23.2h27.6v1.4H6.2z" fill="#b5282c"/>' +
'<path d="M8.5 13h17l4.2 5.8H8.5z" fill="#2b1718"/>' +
'<circle cx="12.5" cy="27.8" r="2.6" fill="#2b1718" stroke="#fbbf24" stroke-width="1.2"/>' +
'<circle cx="27.5" cy="27.8" r="2.6" fill="#2b1718" stroke="#fbbf24" stroke-width="1.2"/>' +
'<path d="M10.5 8.5h15l2 1.8h-17z" fill="#fbbf24"/>' +
'</svg>',
"volvo-ac":
'<svg viewBox="0 0 40 40" width="{s}" height="{s}" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">' +
'<defs><linearGradient id="bjgVol{u}" x1="0" y1="0" x2="1" y2="1">' +
'<stop offset="0%" stop-color="#0f7c8a"/><stop offset="100%" stop-color="#0a3f4a"/></linearGradient></defs>' +
'<rect x="1" y="1" width="38" height="38" rx="11" fill="url(#bjgVol{u})" stroke="rgba(165,243,252,.32)" stroke-width="1"/>' +
'<path d="M9.5 11.5C9.5 9.2 11.4 8 14 8h12c2.6 0 4.5 1.2 4.5 3.5v15c0 1.4-1.1 2.5-2.5 2.5H12c-1.4 0-2.5-1.1-2.5-2.5v-15Z" fill="#ecfeff"/>' +
'<rect x="11.5" y="10.2" width="17" height="9.2" rx="2.2" fill="#0d2e36"/>' +
'<path d="M14 14.8l2-2.6m2 2.6l2-2.6" stroke="#67e8f9" stroke-width="1.3" stroke-linecap="round" opacity=".7"/>' +
'<path d="M9.5 21.6h21v2.6h-21z" fill="#0891b2"/>' +
'<circle cx="13" cy="26.4" r="1.6" fill="#67e8f9"/><circle cx="27" cy="26.4" r="1.6" fill="#67e8f9"/>' +
'<path d="M17.2 25.4h5.6l-2.8 2.4z" fill="#0e7490"/>' +
'<rect x="12" y="29" width="2.8" height="2.4" rx=".8" fill="#0a2e36"/><rect x="25.2" y="29" width="2.8" height="2.4" rx=".8" fill="#0a2e36"/>' +
'</svg>',
santosh:
'<svg viewBox="0 0 40 40" width="{s}" height="{s}" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">' +
'<defs><linearGradient id="bjgSan{u}" x1="0" y1="0" x2="1" y2="1">' +
'<stop offset="0%" stop-color="#c26513"/><stop offset="100%" stop-color="#7c3609"/></linearGradient></defs>' +
'<rect x="1" y="1" width="38" height="38" rx="11" fill="url(#bjgSan{u})" stroke="rgba(254,243,199,.3)" stroke-width="1"/>' +
'<path d="M8 28c4-5 10-7.5 16-7.5 3.2 0 6 .6 8 1.5v5c0 1.4-1.1 2.5-2.5 2.5h-19C9.1 29.5 8 28.9 8 28Z" fill="#fde68a" opacity=".28"/>' +
'<path d="M9.5 13c0-2 1.6-3.5 4-3.5h13c2.4 0 4 1.5 4 3.5v13.2c0 1.3-1 2.3-2.3 2.3H11.8c-1.3 0-2.3-1-2.3-2.3V13Z" fill="#fffbeb"/>' +
'<rect x="11.5" y="12.2" width="17" height="6.8" rx="1.6" fill="#451a03"/>' +
'<path d="M9.5 20.5h21v3.2h-21z" fill="#d97706"/>' +
'<circle cx="13" cy="25.8" r="1.6" fill="#f59e0b"/><circle cx="27" cy="25.8" r="1.6" fill="#f59e0b"/>' +
'<path d="M17.5 10.4h5" stroke="#b45309" stroke-width="1.6" stroke-linecap="round"/>' +
'</svg>',
greenline:
'<svg viewBox="0 0 40 40" width="{s}" height="{s}" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">' +
'<defs><linearGradient id="bjgGrn{u}" x1="0" y1="0" x2="1" y2="1">' +
'<stop offset="0%" stop-color="#13855d"/><stop offset="100%" stop-color="#0a4d36"/></linearGradient></defs>' +
'<rect x="1" y="1" width="38" height="38" rx="11" fill="url(#bjgGrn{u})" stroke="rgba(167,243,208,.32)" stroke-width="1"/>' +
'<path d="M6.5 17c0-3.2 2.4-5.5 6-5.5H28c3.4 0 5.5 2.2 5.5 5.2v8.6c0 1.2-1 2.2-2.2 2.2H8.7c-1.2 0-2.2-1-2.2-2.2V17Z" fill="#f0fdf4"/>' +
'<path d="M7 20.5h26.5v2.4H7z" fill="#10b981"/>' +
'<path d="M8.8 13.4h16.5l4.4 5.5H8.8z" fill="#064e3b"/>' +
'<path d="M12 21.7l5-3m2 3l5-3" stroke="#d1fae5" stroke-width="1.2" stroke-linecap="round"/>' +
'<circle cx="12.5" cy="27.8" r="2.5" fill="#064e3b" stroke="#6ee7b7" stroke-width="1.2"/>' +
'<circle cx="27.5" cy="27.8" r="2.5" fill="#064e3b" stroke="#6ee7b7" stroke-width="1.2"/>' +
'</svg>'
};
window.bjBrandIcon = function (key, size, uid) {
var k = String(key || "").toLowerCase().trim();
var s = size || 40;
var u = uid || k.replace(/[^a-z0-9]/g, "");
var tpl = BRAND_SVGS[k] || BRAND_SVGS.sbstc;
return tpl.replace(/\{s\}/g, String(s)).replace(/\{u\}/g, String(u));
};
})();;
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
function patchBusDetail(d) {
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
function patchIndex(d) {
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
var isShard = /data\/bus-details\/s[0-9a-f]{2}\.json(\?|$)/.test(url);
var isDetail = !isShard && /data\/bus-details\/([^\/?]+)\.json/.test(url) && !/bus-details\.json/.test(url.match(/([^\/?]+)\.json/)[0]);
var isAgg = /data\/bus-details\.json/.test(url);
var isIndex = /data\/app-index(-lite)?\.json/.test(url);
if (!(isShard || isDetail || isAgg || isIndex)) return resp;
return ready.then(function () {
return resp.clone().json().then(function (j) {
var out = j;
try {
if (isDetail) out = patchBusDetail(j);
else if (isShard || isAgg) { Object.keys(j).forEach(function (k) { patchBusDetail(j[k]); }); }
else if (isIndex) out = patchIndex(j);
} catch (e) {  }
return new Response(JSON.stringify(out), {
status: 200, statusText: 'OK',
headers: { 'Content-Type': 'application/json' }
});
});
}).catch(function () { return resp; });
});
};
})();;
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
const TAG_BN = {
'Sea Beach': 'সমুদ্র সৈকত',
'Lake & Dam': 'হ্রদ ও ড্যাম',
'Terracotta Temples': 'টেরাকোটা মন্দির',
'Forest & Palaces': 'অরণ্য ও প্রাসাদ',
'Hills & Falls': 'পাহাড় ও ঝরনা',
'Temple Town': 'তীর্থ শহর',
Pilgrimage: 'পুণ্যতীর্থ',
Shantiniketan: 'শান্তিনিকেতন',
'City of Joy': 'আনন্দের শহর',
'Beach Resort': 'সৈকত রিসর্ট',
'Heritage Trails': 'ঐতিহ্য ভ্রমণ',
'Hill Station': 'শৈলশহর',
};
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
if (document.querySelector('#app .hero')) return;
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
DATA = { meta: home.meta || {}, lv: home.lv || null };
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
var conn = navigator && navigator.connection;
var saveNet = !!(conn && (conn.saveData || /(^2g|slow-2g)/.test(conn.effectiveType || '')));
if (!saveNet) {
if (typeof requestIdleCallback === 'function') {
requestIdleCallback(function () { setTimeout(kick, 3500); }, { timeout: 4500 });
} else {
setTimeout(kick, 4000);
}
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
if (ev.target && ev.target.closest && ev.target.closest('.search-box, .route-chips, .place-cards, .lv-board, .lv-findbtn, .lv-tabs')) kick();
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
DATA.buses.forEach(function (b) {
if (!b.total_stoppages && b.sx) b.total_stoppages = b.sx.length;
BUSES[b.id] = b;
});
ROUTES = DATA.routes || {};
STOPS = DATA.stops || {};
if (DATA.sn && DATA.sn.length) SN = DATA.sn;
__BJ_STOP_IDX = null;
if (typeof window !== 'undefined' && typeof requestAnimationFrame === 'function') {
setTimeout(function () { try { bjBuildStopIdx(); } catch (e) {} }, 50);
}
}).catch(function (err) { FULL_PROMISE = null; throw err; });
}
return FULL_PROMISE;
}
function setLang(l) {
if (window.BJLang) return window.BJLang.setLang(l);
LANG = l === 'bn' ? 'bn' : 'en';
document.body.classList.toggle('lang-bn', LANG === 'bn');
render();
}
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
return '<span class="badge badge-private">Pvt</span>';
}
function timeOrDash(t) {
return t ? `<span class="stop-time">${esc(t)}</span>` : `<span class="no-time">—</span>`;
}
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
document.querySelectorAll('.swap-btn').forEach(function (btn) {
btn.classList.toggle('is-swapped');
});
bjSyncClearBtns();
}
function quickSearch(name) {
const q = new URLSearchParams();
q.set('from', name);
location.hash = '#/search?' + q.toString();
}
const PLACE_TRAPS = {
'durgapurbridge': ['durgapur'],
'dakshindurgapur': ['durgapur']
};
const DISTINCT_PLACE_PAIRS = [
['bankra', 'bankura'],
['chapra', 'chopra'],
['paarashya', 'purusha'], ['parashya', 'purusha'],
['paarashya', 'purash'], ['parashya', 'purash'],
['kolaghat', 'kalighat'],
['baruipur', 'birpara'],
['sealdah', 'saldiha'],
['kona', 'khanna'],
['batanagar', 'bhattanagar'],
['shikarpur', 'shikharpur'],
['sikarpur', 'shikharpur'],
['kandra', 'khandra'],
['noapara', 'napara'],
['salboni', 'salbani'],
['dhantala', 'dhantola'],
['boalia', 'balia'],
['bhatar', 'batar'],
['gajar', 'gojar'],
['atghora', 'atghara'],
['gobindapur', 'gabindapur'],
['phulberia', 'fulberia'],
['shyampur', 'syampur'],
['panchanantala', 'ponchanantala'],
['simulia', 'shimulia']
];
function distinctPlaceBlocked(v, q) {
for (let i = 0; i < DISTINCT_PLACE_PAIRS.length; i++) {
const a = DISTINCT_PLACE_PAIRS[i][0], b = DISTINCT_PLACE_PAIRS[i][1];
const hasA = v.includes(a), hasB = v.includes(b);
if (hasA && !hasB && q.includes(b) && !q.includes(a)) return true;
if (hasB && !hasA && q.includes(a) && !q.includes(b)) return true;
}
return false;
}
const __STR_META = new Map();
function getStrMeta(s) {
const raw = String(s || '');
let m = __STR_META.get(raw);
if (m) return m;
const lRaw = raw.toLowerCase().trim();
const l = lRaw.indexOf('centre') > -1 ? lRaw.replace(/\bcentre\b/g, 'center') : lRaw;
const tk = l.replace(/[^a-z0-9\u0980-\u09ff]/g, '');
const c = tk.replace(/ac$/, '');
const isBn = /[\u0980-\u09ff]/.test(l);
const w = isBn ? l.split(/[\s,()\[\]\-–—/.]+/).filter(Boolean) : l.split(/[^a-z0-9]+/).filter(Boolean);
m = { l: l, tk: tk, c: c, isBn: isBn, w: w };
if (__STR_META.size < 16000) __STR_META.set(raw, m);
return m;
}
function wordMatchesMeta(vm, qm) {
const vt = vm.w, qt = qm.w;
if (!vt.length || !qt.length) return false;
if (qm.isBn) {
if (vt.length < qt.length) return false;
for (let i = 0; i <= vt.length - qt.length; i++) {
let ok = true;
for (let k = 0; k < qt.length; k++) {
if (vt[i + k] !== qt[k]) { ok = false; break; }
}
if (ok) return true;
}
return false;
}
if (qt.length === 1) {
const w = qt[0];
if (vm.l.indexOf(w) === -1) return false;
for (let i = 0; i < vt.length; i++) {
if (vt[i] === w) return true;
if (w.length >= 4 && vt[i].startsWith(w)) {
const rem = vt[i].slice(w.length);
if (/^(more|stand|busstand|bazar|bazaar|bypass|station|stn|bridge|gate|town|crossing|depot|terminal)$/.test(rem)) return true;
}
}
return false;
}
if (vt.length < qt.length || vm.l.indexOf(qt[0]) === -1) return false;
for (let i = 0; i <= vt.length - qt.length; i++) {
let ok = true;
for (let k = 0; k < qt.length; k++) {
if (vt[i + k] !== qt[k]) { ok = false; break; }
}
if (ok) return true;
}
return false;
}
function wordMatches(v, q) {
return wordMatchesMeta(getStrMeta(v), getStrMeta(q));
}
const __PHON_CACHE = new Map();
function phonNorm(s) {
const raw = String(s || '');
const hit = __PHON_CACHE.get(raw);
if (hit !== undefined) return hit;
let x = raw.toLowerCase().trim().replace(/\([^)]*\)/g, ' ').replace(/\[[^\]]*\]/g, ' ').replace(/[^a-z0-9]/g, '');
if (x) {
x = x
.replace(/aa/g, 'a').replace(/ee/g, 'i').replace(/oo/g, 'u').replace(/ou/g, 'u')
.replace(/ae/g, 'e').replace(/ie/g, 'i').replace(/ey/g, 'i').replace(/au/g, 'ou')
.replace(/bh/g, 'b').replace(/ph/g, 'f').replace(/dh/g, 'd').replace(/kh/g, 'k')
.replace(/th/g, 't').replace(/gh/g, 'g').replace(/jh/g, 'j').replace(/chh/g, 'ch')
.replace(/sh/g, 's').replace(/z/g, 'j').replace(/v/g, 'w')
.replace(/([bcdfghjklmnpqrstvwxyz])e(?=[bcdfghjklmnpqrstvwxyz]|$)/g, function (m, c, off) {
return off >= 2 ? c : m;
})
.replace(/o/g, 'a')
.replace(/(ia|ya)$/g, 'ia')
.replace(/([a-hj-z])\1+/g, '$1');
}
if (__PHON_CACHE.size < 16000) __PHON_CACHE.set(raw, x);
return x;
}
if (typeof window !== 'undefined') window.bjPhonNorm = phonNorm;
function placeMatchesCore(value, query) {
const vm = getStrMeta(value), qm = getStrMeta(query);
if (!vm.l || !qm.l || !vm.tk || !qm.tk) return false;
if (PLACE_TRAPS[vm.tk] && PLACE_TRAPS[vm.tk].indexOf(qm.tk) > -1) return false;
if (vm.l === qm.l) return true;
if (!vm.c || !qm.c) return false;
if (wordMatchesMeta(vm, qm)) return !distinctPlaceBlocked(vm.l, qm.l);
if (vm.c === qm.c) return true;
if (vm.c.length >= 4 && qm.c.length >= 4 && phonNorm(vm.l) === phonNorm(qm.l)) {
return !distinctPlaceBlocked(vm.l, qm.l);
}
if (vm.c.length >= 4 && qm.c.startsWith(vm.c)) {
const rem = qm.c.slice(vm.c.length);
if (/^(station|stn|busstand|bustand|junction|jn|terminal|depot|court|airport|road|rd|stand|college|university|stadium)$/.test(rem)) {
return !distinctPlaceBlocked(vm.l, qm.l);
}
}
if (!vm.isBn && !qm.isBn && qm.w.length === 1 && qm.c.length >= 5) {
const v0 = vm.w[0] || '', q0 = qm.c;
const diff = v0.length - q0.length;
if (diff >= 1 && diff <= 2 && v0.slice(0, 2) === q0.slice(0, 2) && v0[v0.length - 1] === q0[q0.length - 1]) {
let vi = 0, qi = 0, okSub = true;
while (vi < v0.length && qi < q0.length) {
if (v0[vi] === q0[qi]) { vi++; qi++; }
else if ('aeiou'.indexOf(v0[vi]) > -1) vi++;
else { okSub = false; break; }
}
while (okSub && vi < v0.length) {
if ('aeiou'.indexOf(v0[vi]) > -1) vi++;
else okSub = false;
}
if (okSub && qi === q0.length) return !distinctPlaceBlocked(vm.l, qm.l);
}
}
return false;
}
const PLACE_ALIAS_GROUPS = [
['contai', 'kanthi'],
['berhampore', 'baharampur'],
['bardhaman', 'burdwan', 'barddhaman'],
['kolkata', 'calcutta'],
['esplanade', 'dharmatala', 'dharmatola'],
['nababhat', 'nawabhat'],
['suri', 'siuri'],
['maugram', 'mougram'],
['arambagh', 'arambag'],
['chhatna', 'chatna'],
['guskara', 'gushkara', 'gukara'],
['barasat', 'chapadali', 'champadali'],
['siliguri', 'tenzing norgay', 'tncbt siliguri'],
['medinipur', 'midnapore', 'midnapur', 'midnapore town'],
['krishnanagar', 'krishnagar'],
['bolpur', 'santiniketan'],
['tarakeswar', 'tarakeshwar'],
['malda', 'english bazar', 'malda town'],
['cooch behar', 'koch bihar'],
['paarashya', 'parashya', 'paarashia', 'parashia'],
['jorehira', 'jorhira', 'jorhirah'],
['umarpur', 'omarpur'],
['bandwan', 'banduan', 'bandowan'],
['baroda chowkan', 'borda choukan', 'barda chaukan', 'barda choukan', 'barada chaukan', 'borda choukon'],
['natunhat', 'nutanhat'],
['natungram', 'nutangram'],
['seharabazar', 'seherabazar', 'sehara bazar'],
['sinthi', 'sinthee'],
['sainthia', 'sainthiya'],
['palashi', 'palasi'],
['paraj', 'paraz'],
['singhee', 'singi', 'singee'],
['siddha', 'sidha', 'sidda'],
['bolgona', 'balgona', 'balgana'],
['norja', 'narja'],
['bhowanipore', 'bhowanipor'],
['garhbhowanipur', 'garh bhowanipore', 'garh bhowanipur']
];
const CITY_HUB_CHILDREN = {
kolkata: ['esplanade', 'santragachi', 'garia', 'tollygunge', 'kudghat', 'karunamoyee', 'babughat', 'dharmatala', 'dharmatola'],
calcutta: ['esplanade', 'santragachi', 'garia', 'tollygunge', 'kudghat', 'karunamoyee', 'babughat', 'dharmatala', 'dharmatola'],
bardhaman: ['nababhat', 'nawabhat', 'alisha', 'tinkonia', 'ullash'],
burdwan: ['nababhat', 'nawabhat', 'alisha', 'tinkonia', 'ullash'],
barddhaman: ['nababhat', 'nawabhat', 'alisha', 'tinkonia', 'ullash']
};
const PLACE_ALIAS = {};
PLACE_ALIAS_GROUPS.forEach(function (g) { g.forEach(function (n) { PLACE_ALIAS[n] = g; }); });
if (typeof window !== 'undefined') {
window.BJ_PLACE_ALIAS = PLACE_ALIAS;
window.bjDistinctBlocked = distinctPlaceBlocked;
}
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
const __ALIAS_CACHE = new Map();
const __ALIAS_Q_CACHE = new Map();
function aliasVariants(name, expandHubs) {
const k = String(name || '').toLowerCase().trim();
const cache = expandHubs ? __ALIAS_Q_CACHE : __ALIAS_CACHE;
const hit = cache.get(k);
if (hit !== undefined) return hit;
let res;
const kBase = k.indexOf('(') > -1 ? k.replace(/\s*\([^)]*\)/g, '').trim()
: k.replace(/\s+(?:junction\s+bus\s+stand|bus\s*stand|high\s+road|more|stand)\s*$/g, '').trim();
const hasDirectAlias = !!(PLACE_ALIAS[k] || (kBase && PLACE_ALIAS[kBase]) || (expandHubs && (CITY_HUB_CHILDREN[k] || (kBase && CITY_HUB_CHILDREN[kBase]))));
if (!/[\u0980-\u09ff]/.test(k) && !hasDirectAlias) {
res = [k];
} else {
const out = [k];
const bnEn = bnToEnVariants(k);
const seeds = bnEn.length ? out.concat(bnEn) : out;
if (kBase && seeds.indexOf(kBase) === -1) seeds.push(kBase);
const expanded = seeds.slice();
seeds.forEach(function (s) {
const g = PLACE_ALIAS[s];
if (g) g.forEach(function (a) { if (expanded.indexOf(a) === -1) expanded.push(a); });
if (expandHubs && CITY_HUB_CHILDREN[s]) {
CITY_HUB_CHILDREN[s].forEach(function (a) { if (expanded.indexOf(a) === -1) expanded.push(a); });
}
});
res = expanded;
}
if (cache.size < 16000) cache.set(k, res);
return res;
}
const __PM_Q = new Map();
function placeMatches(value, query) {
const vStr = String(value || ''), qStr = String(query || '');
if (!vStr || !qStr) return false;
let qMap = __PM_Q.get(qStr);
if (!qMap) {
if (__PM_Q.size >= 80) __PM_Q.clear();
qMap = new Map();
__PM_Q.set(qStr, qMap);
}
const hit = qMap.get(vStr);
if (hit !== undefined) return hit;
let ok = placeMatchesCore(vStr, qStr);
if (!ok) {
const aq = aliasVariants(qStr, true);
for (let i = 1; i < aq.length; i++) {
if (placeMatchesCore(vStr, aq[i])) { ok = true; break; }
}
}
if (!ok) {
const av = aliasVariants(vStr, false);
for (let i = 1; i < av.length; i++) {
if (placeMatchesCore(av[i], qStr)) { ok = true; break; }
}
}
qMap.set(vStr, ok);
return ok;
}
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
const __BJ_CAND_CACHE = new Map();
function bjFindCandidateBuses(query) {
const idx = bjBuildStopIdx();
const q = String(query || '').trim();
if (!q) return idx.buses;
const ck = idx.count + '|' + q.toLowerCase();
const hit = __BJ_CAND_CACHE.get(ck);
if (hit) return hit;
const out = new Set();
for (let i = 0; i < idx.keys.length; i++) {
const nm = idx.keys[i];
if (placeMatches(nm, q)) {
const set = idx.map.get(nm);
if (set) set.forEach(b => out.add(b));
}
}
const arr = Array.from(out);
if (__BJ_CAND_CACHE.size >= 250) __BJ_CAND_CACHE.clear();
__BJ_CAND_CACHE.set(ck, arr);
return arr;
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
function busDetailShard(id) {
let h = 0x811c9dc5;
const s = String(id || '');
const bytes = typeof TextEncoder !== 'undefined' ? new TextEncoder().encode(s) : null;
const n = bytes ? bytes.length : s.length;
for (let i = 0; i < n; i++) {
h = Math.imul(h ^ (bytes ? bytes[i] : (s.charCodeAt(i) & 0xff)), 0x01000193) >>> 0;
}
return 's' + (h & 63).toString(16).padStart(2, '0');
}
async function resolveBusIdAlias(id) {
try {
if (!window.__bjIdAliases) {
const res = await fetch('data/id-aliases.json');
window.__bjIdAliases = res.ok ? await res.json() : {};
}
const next = window.__bjIdAliases && window.__bjIdAliases[id];
if (next && next !== id) return next;
} catch (e) {}
return null;
}
function migrateBusCommunityTimes(oldId, newId) {
try {
const k = 'busjatri-community-times-v1';
const raw = localStorage.getItem(k);
if (!raw || raw.indexOf(oldId + '|') === -1) return;
const obj = JSON.parse(raw);
let moved = false;
Object.keys(obj).forEach(entry => {
if (entry.indexOf(oldId + '|') === 0) {
const nk = newId + entry.slice(oldId.length);
if (!(nk in obj)) obj[nk] = obj[entry];
delete obj[entry];
moved = true;
}
});
if (moved) localStorage.setItem(k, JSON.stringify(obj));
} catch (e) {}
}
async function loadFullBus(id) {
if (FULL_BUSES && FULL_BUSES[id]) return FULL_BUSES[id];
try {
const res = await fetch('data/bus-details/' + busDetailShard(id) + '.json');
if (res.ok) {
const shard = await res.json();
if (!FULL_BUSES) FULL_BUSES = {};
if (shard && typeof shard === 'object') {
Object.assign(FULL_BUSES, shard);
if (FULL_BUSES[id]) return FULL_BUSES[id];
}
}
} catch (e) {}
const aliased = await resolveBusIdAlias(id);
if (aliased) {
migrateBusCommunityTimes(id, aliased);
try {
const suffix = location.hash.includes('full=1') ? '?full=1' : '';
history.replaceState(null, '', '#/bus/' + encodeURIComponent(aliased) + suffix);
} catch (e) {}
return await loadFullBus(aliased);
}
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
const __BJ_SEO_SLUGS = new Set(['kolkata-to-bardhaman', 'durgapur-to-kolkata', 'bankura-to-durgapur', 'durgapur-to-bardhaman', 'durgapur-to-asansol', 'raniganj-to-asansol', 'kolkata-to-digha', 'bardhaman-to-asansol', 'bishnupur-to-bankura', 'bardhaman-to-raniganj', 'cooch-behar-to-siliguri', 'siliguri-to-cooch-behar', 'alipurduar-to-siliguri', 'kolkata-to-haldia', 'kolkata-to-durgapur', 'kolkata-to-asansol', 'asansol-to-kolkata', 'asansol-to-karunamoyee', 'bankura-to-kolkata', 'kolkata-to-malda', 'burdwan-to-kolkata', 'digha-to-kolkata-a-c']);
const __BJ_VIA_SLUGS = new Set(['digha', 'mukutmanipur', 'bishnupur', 'jhargram', 'purulia', 'tarapith', 'mayapur', 'bolpur', 'kolkata', 'mandarmani', 'bankura', 'darjeeling']);
const __BJ_PLACE_IMAGES = new Set(['digha', 'mukutmanipur', 'bishnupur', 'jhargram', 'purulia', 'tarapith', 'mayapur', 'bolpur', 'kolkata', 'mandarmani', 'bankura', 'darjeeling']);
function renderHome(el) {
const placeCards = POPULAR_PLACES.map((p, i) => {
const iconName = PLACE_ICONS[p.name] || 'pin';
const featured = FEATURED_PLACES.includes(p.name) ? ' featured' : '';
const vslug = String(p.name).toLowerCase().trim().replace(/[^a-z0-9]+/g, '-');
const hasImg = __BJ_PLACE_IMAGES.has(vslug);
const pTitle = `<span class="label-en">${esc(p.name)}</span><span class="label-bn">${esc(pn(p.name))}</span>`;
const pTag = `<span class="label-en">${esc(p.tag || 'Explore')}</span><span class="label-bn">${esc(TAG_BN[p.tag] || p.tag || 'ভ্রমণ')}</span>`;
const cardInner = hasImg
? `<img src="img/places/${vslug}.webp" alt="" width="480" height="270" loading="lazy" decoding="async"><div class="place-card-body"><div class="name">${pTitle}</div><div class="place-tag">${pTag}</div></div>`
: `<div class="icon-badge">${icon(iconName)}</div>
<div class="name">${pTitle}</div>
<div class="place-tag">${pTag}</div>`;
const cls = `place-card${featured}${hasImg ? ' place-card--img' : ''}`;
return __BJ_VIA_SLUGS.has(vslug)
? `<a class="${cls}" style="--i:${i}" href="via/${vslug}" onclick="event.preventDefault();location.hash='#/place/${encodeURIComponent(p.name)}'">${cardInner}</a>`
: `<div class="${cls}" style="--i:${i}" onclick="location.hash='#/place/${encodeURIComponent(p.name)}'">${cardInner}</div>`;
}).join('');
const bjSlug = s => String(s).toLowerCase().trim().replace(/[^a-z0-9]+/g, '-');
const routeChips = computePopularRoutes().map(p => {
const hashNav = `location.hash='#/search?from=${encodeURIComponent(p.from)}&to=${encodeURIComponent(p.to)}'`;
const slug = bjSlug(p.from) + '-to-' + bjSlug(p.to);
const inner = `<span class="rtxt"><span class="label-en">${esc(p.from)} <span class="rarr">→</span> ${esc(p.to)}</span><span class="label-bn">${esc(pn(p.from))} <span class="rarr">→</span> ${esc(pn(p.to))}</span></span><span class="rcnt">${p.n}</span>`;
return __BJ_SEO_SLUGS.has(slug)
? `<a class="route-chip" href="bus-time-table/${slug}" onclick="event.preventDefault();${hashNav}">${inner}</a>`
: `<span class="route-chip" onclick="${hashNav}">${inner}</span>`;
}).join('');
const opCardHtml = (href, brandKey, enName, bnName, enSub, bnSub) => {
const ic = (typeof window.bjBrandIcon === 'function')
? window.bjBrandIcon(brandKey, 42, 'home_' + brandKey.replace(/[^a-z0-9]/g, ''))
: `<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="4" y="4" width="16" height="14" rx="3"/><path d="M4 11h16"/></svg>`;
const nameMarkup = bnName
? `<span class="label-en">${enName}</span><span class="label-bn">${bnName}</span>`
: enName;
return `<a href="${href}" class="hop-card">` +
`<span class="hop-icon">${ic}</span>` +
`<span class="hop-info">` +
`<span class="hop-name">${nameMarkup}</span>` +
`<span class="hop-sub"><span class="label-en">${enSub}</span><span class="label-bn">${bnSub}</span></span>` +
`</span>` +
`<svg class="hop-chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m9 18 6-6-6-6"/></svg>` +
`</a>`;
};
const homeOpsCards = [
opCardHtml('bus-time-table/sbstc-buses', 'sbstc', 'SBSTC', '', '597 buses &middot; 205 routes', '৫৯৭ বাস &middot; ২০৫ রুট'),
opCardHtml('bus-time-table/wbtc-buses', 'wbtc', 'WBTC', '', '1,291 buses &middot; 971 routes', '১,২৯১ বাস &middot; ৯৭১ রুট'),
opCardHtml('bus-time-table/nbstc-buses', 'nbstc', 'NBSTC', '', '493 buses &middot; 227 routes', '৪৯৩ বাস &middot; ২২৭ রুট'),
opCardHtml('kolkata-city-bus-timetable', 'kolkata-city', 'Kolkata City Bus', 'কলকাতা সিটি বাস', '73 CSTC &middot; 254 pvt routes', '৭৩ CSTC &middot; ২৫৪ প্রাইভেট'),
opCardHtml('bus-time-table/shyamoli-paribahan-buses', 'shyamoli', 'Shyamoli', 'শ্যামলী', '178 buses &middot; 112 routes', '১৭৮ বাস &middot; ১১২ রুট'),
opCardHtml('bus-time-table/volvo-ac-buses', 'volvo-ac', 'Volvo AC', 'ভলভো এসি', '631 AC &middot; 410 routes', '৬৩১ এসি &middot; ৪১০ রুট'),
].join('');
var homeHTML = `
<div class="hero">
<div class="hero-route-line">${icon('bus')}</div>
<div class="container hero-inner">
<h1>Bus<span class="accent">Jatri</span></h1>
<p class="tagline en">West Bengal's largest bus timetable</p>
<p class="tagline bn">পশ্চিমবঙ্গের সবচেয়ে বড় বাস টাইম টেবিল</p>
<form class="search-box" onsubmit="event.preventDefault();doSearch()" novalidate>
<div class="search-row">
<div class="search-field">
<label>${icon('pin')} <span class="label-en">From</span><span class="label-bn">কোথা থেকে</span>
<button type="button" class="field-geo" onclick="if(window.detectLocation)detectLocation(true)" title="Use my current location" aria-label="Detect current location"><svg viewBox="0 0 24 24" width="12" height="12" fill="none" stroke="currentColor" stroke-width="2.2"><circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3"/></svg> <span class="label-en">Near me</span><span class="label-bn">কাছাকাছি</span></button>
</label>
<div class="input-wrap">
<input id="fromInput" type="search" enterkeyhint="search" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" placeholder="e.g. Bankura">
<button type="button" class="field-clear" onclick="bjClearField('fromInput')" aria-label="Clear From">✕</button>
</div>
<div class="geo-hint">${icon('pin')} <span class="label-en">Detected:</span><span class="label-bn">শনাক্ত:</span> <span class="geo-city"></span></div>
</div>
<button type="button" class="swap-btn" onclick="swapFromTo()" title="Swap From & To" aria-label="Swap origin and destination"><svg class="icon" viewBox="0 0 24 24"><path d="M7 16V4m0 0L3 8m4-4 4 4M17 8v12m0 0 4-4m-4 4-4-4"/></svg></button>
<div class="search-field">
<label>${icon('compass')} <span class="label-en">To</span><span class="label-bn">কোথায়</span></label>
<div class="input-wrap">
<input id="toInput" type="search" enterkeyhint="search" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" placeholder="e.g. Digha">
<button type="button" class="field-clear" onclick="bjClearField('toInput')" aria-label="Clear To">✕</button>
</div>
</div>
<div class="search-field">
<label>${icon('stops')} <span class="label-en">Stoppage</span><span class="label-bn">স্টপেজ</span> <span class="via-hint"><span class="label-en">(optional)</span><span class="label-bn">(ঐচ্ছিক)</span></span></label>
<div class="input-wrap">
<input id="stopInput" type="search" enterkeyhint="search" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" placeholder="e.g. Kolaghat">
<button type="button" class="field-clear" onclick="bjClearField('stopInput')" aria-label="Clear Stoppage">✕</button>
</div>
</div>
</div>
<div class="search-actions">
<button type="submit" class="search-btn">${icon('search')}<span class="bj-btn-lbl"> <span class="label-en">Search buses</span><span class="label-bn">খুঁজুন</span></span><span class="bj-btn-busy"><span class="label-en">Searching…</span><span class="label-bn">খোঁজা হচ্ছে…</span></span></button>
<a class="browse-btn" href="bus-time-table/"><span class="label-en">All timetables</span><span class="label-bn">সব টাইমটেবিল</span> →</a>
</div>
</form>
<div id="bjRecentWrap" class="bj-recent-wrap" style="display:none"></div>
<div class="empty-search"><p>${icon('search')} <span class="label-en">Fill <strong>From</strong> + <strong>To</strong> for routes, or just a <strong>Stoppage</strong> to see every bus that halts there.</span><span class="label-bn"><strong>কোথা থেকে</strong> ও <strong>কোথায়</strong> লিখুন, অথবা শুধু একটি <strong>স্টপেজ</strong> লিখলে সেখানে থামা সব বাস দেখা যাবে।</span></p></div>
<div class="stats-inline stats-strip" style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4px;background:var(--surface,#fffcf4);border:1px solid var(--line,rgba(33,28,22,.12));border-radius:12px;padding:9px 4px;margin:14px auto 0;max-width:460px;box-shadow:0 1px 4px rgba(0,0,0,.03);text-align:center;align-items:center">
<div class="stat-col" style="display:flex;flex-direction:column;align-items:center;justify-content:center;padding:0 2px">
<div class="stat-num">${((DATA && DATA.meta && DATA.meta.total_buses) || 6590).toLocaleString('en-IN')}+</div>
<div class="stat-lbl" style="font-size:11px;color:var(--ink-dim,#6f6653);margin-top:2px;font-weight:600;white-space:nowrap;letter-spacing:.02em"><span class="label-en">Buses</span><span class="label-bn">টি বাস</span></div>
</div>
<div class="stat-col" style="display:flex;flex-direction:column;align-items:center;justify-content:center;padding:0 2px;border-left:1px solid var(--line,rgba(33,28,22,.15));border-right:1px solid var(--line,rgba(33,28,22,.15))">
<div class="stat-num">${((DATA && DATA.meta && DATA.meta.total_routes) || 3909).toLocaleString('en-IN')}+</div>
<div class="stat-lbl" style="font-size:11px;color:var(--ink-dim,#6f6653);margin-top:2px;font-weight:600;white-space:nowrap;letter-spacing:.02em"><span class="label-en">Routes</span><span class="label-bn">টি রুট</span></div>
</div>
<div class="stat-col" style="display:flex;flex-direction:column;align-items:center;justify-content:center;padding:0 2px">
<div class="stat-num">${((DATA && DATA.meta && DATA.meta.total_stops) || 6991).toLocaleString('en-IN')}+</div>
<div class="stat-lbl" style="font-size:11px;color:var(--ink-dim,#6f6653);margin-top:2px;font-weight:600;white-space:nowrap;letter-spacing:.02em"><span class="label-en">Stoppages</span><span class="label-bn">টি স্টপেজ</span></div>
</div>
</div>
</div>
</div>
<section class="home-ops" data-keep="1">
<div class="home-ops-head">
<h2><svg class="hg-ic" viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="12" rx="2"/><path d="M3 10h18M7 20l2-4m8 4-2-4"/></svg> <span class="label-en">Popular Operators &amp; Services</span><span class="label-bn">জনপ্রিয় বাস ও পরিষেবা</span></h2>
</div>
<div class="home-ops-grid">
${homeOpsCards}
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
<a class="hg-all" href="guides/"><span class="label-en">All 32 Guides &rarr;</span><span class="label-bn">সব গাইড (৩২টি) &rarr;</span></a>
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
</section>
<section class="home-feedback" id="bjFeedbackSec" aria-label="User Feedback">
<div class="bj-fb-card">
<div class="bj-fb-head">
<div>
<h2><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="color:var(--amber)" aria-hidden="true"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg> <span class="label-en">Share Feedback</span><span class="label-bn">মতামত ও পরামর্শ দিন</span></h2>
<p><span class="label-en">Help improve timings, layout, or report a missing route directly.</span><span class="label-bn">সময়সূচি, ডিজাইন বা নতুন রুটের পরামর্শ সরাসরি পাঠান।</span></p>
</div>
<div class="bj-fb-rates" role="group" aria-label="Rate BusJatri">
<button type="button" class="bj-fb-rate" data-rate="1" onclick="bjPickFeedbackRate(this)" title="1 star" aria-label="1 star"><svg class="bj-star-ic" viewBox="0 0 24 24" aria-hidden="true"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg></button>
<button type="button" class="bj-fb-rate" data-rate="2" onclick="bjPickFeedbackRate(this)" title="2 stars" aria-label="2 stars"><svg class="bj-star-ic" viewBox="0 0 24 24" aria-hidden="true"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg></button>
<button type="button" class="bj-fb-rate" data-rate="3" onclick="bjPickFeedbackRate(this)" title="3 stars" aria-label="3 stars"><svg class="bj-star-ic" viewBox="0 0 24 24" aria-hidden="true"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg></button>
<button type="button" class="bj-fb-rate" data-rate="4" onclick="bjPickFeedbackRate(this)" title="4 stars" aria-label="4 stars"><svg class="bj-star-ic" viewBox="0 0 24 24" aria-hidden="true"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg></button>
<button type="button" class="bj-fb-rate" data-rate="5" onclick="bjPickFeedbackRate(this)" title="5 stars" aria-label="5 stars"><svg class="bj-star-ic" viewBox="0 0 24 24" aria-hidden="true"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg></button>
<span class="bj-fb-score" id="bjFbScore"><span class="label-en">Tap to rate</span><span class="label-bn">রেটিং দিন</span></span>
</div>
</div>
<div id="bjFbForm">
<input type="hidden" id="bjFbTag" value="General feedback">
<input type="hidden" id="bjFbRate" value="0">
<div class="bj-fb-tags">
<button type="button" class="bj-fb-tag on" data-tag="General feedback" onclick="bjPickFeedbackTag(this)"><span class="label-en">General</span><span class="label-bn">সাধারণ</span></button>
<button type="button" class="bj-fb-tag" data-tag="Design & Layout" onclick="bjPickFeedbackTag(this)"><span class="label-en">Design &amp; Layout</span><span class="label-bn">ডিজাইন</span></button>
<button type="button" class="bj-fb-tag" data-tag="Wrong Timing / Route" onclick="bjPickFeedbackTag(this)"><span class="label-en">Wrong Timing</span><span class="label-bn">ভুল সময়</span></button>
<button type="button" class="bj-fb-tag" data-tag="Missing Bus" onclick="bjPickFeedbackTag(this)"><span class="label-en">Missing Bus</span><span class="label-bn">নতুন বাস</span></button>
</div>
<div class="bj-fb-inputs">
<input type="text" id="bjFbRoute" placeholder="Route or page (optional, e.g. Bankura - Durgapur)" maxlength="80">
<input type="text" id="bjFbName" placeholder="Your name (optional)" maxlength="40">
</div>
<textarea id="bjFbMsg" placeholder="Write what felt confusing, slow, or what bus we should add next…" maxlength="500"></textarea>
<div id="bjFbErr" class="bj-fb-err"><span class="label-en">Please pick a rating or write a quick message first.</span><span class="label-bn">দয়া করে একটি রেটিং বা বার্তা দিন।</span></div>
<div class="bj-fb-foot">
<span style="font-size:12px;color:var(--ink-dim)"><span class="label-en">Sent straight to the BusJatri team (no login).</span><span class="label-bn">সরাসরি BusJatri টিমের কাছে পৌঁছাবে।</span></span>
<button type="button" class="bj-fb-send" onclick="sendHomeFeedback()"><span class="label-en">Send Feedback</span><span class="label-bn">মতামত পাঠান</span></button>
</div>
</div>
<div id="bjFbDone" class="bj-fb-done">✓ <span class="label-en">Thank you! Your feedback helps make BusJatri better.</span><span class="label-bn">ধন্যবাদ! আপনার মতামত BusJatri উন্নত করতে সাহায্য করবে।</span></div>
</div>
</section>`;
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
var keepOps = el.querySelector('[data-keep="1"]');
var freshOps = tmp.querySelector('[data-keep="1"]');
if (keepOps && freshOps) freshOps.remove();
var oldGuides = el.querySelector('#bjHomeGuides');
if (oldGuides) oldGuides.remove();
var oldFb = el.querySelector('#bjFeedbackSec');
if (oldFb) oldFb.remove();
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
if (typeof bjRestoreFeedbackRate === 'function') bjRestoreFeedbackRate();
}
async function renderSearch(el) {
window.__bjTimeQuery = null;
const params = new URLSearchParams(location.hash.split('?')[1] || '');
const from = (params.get('from') || '').toLowerCase().trim();
const to = (params.get('to') || '').toLowerCase().trim();
const stop = (params.get('stop') || '').toLowerCase().trim();
const op = (params.get('op') || '').toLowerCase().trim();
const opq = op ? op.replace(/-/g, ' ') : '';
let results = Object.values(BUSES);
if (opq) {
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
const limit = 20;
const rem = Math.max(0, related.length - limit);
const bnDigits = (n) => String(n).replace(/[0-9]/g, (d) => '০১২৩৪৫৬৭৮৯'[+d]);
el.innerHTML = `
<div class="container" style="padding-top:22px;padding-bottom:40px">
${freshnessNote()}
<div class="back-btn" onclick="location.hash='#/'">${icon('chevronLeft')} <span class="label-en">Back</span><span class="label-bn">পিছনে</span></div>
<h2 class="page-title">${esc(placeName)}</h2>
<p style="color:var(--ink-dim);font-size:14px;margin-bottom:18px">${related.length} <span class="label-en">buses related to this place</span><span class="label-bn">বাস এই স্থানের সাথে যুক্ত</span></p>
<div id="bjPlaceList">
${related.map((b, i) => `
<div class="result-item${i >= limit ? ' bj-extra-place' : ''}" style="--i:${Math.min(i, 19)}${i >= limit ? ';display:none' : ''}" onclick="location.hash='#/bus/${encodeURIComponent(b.id)}'">
<div class="ri-main">
<div class="name">${esc(bnBusName(b.bus_name))} ${busTypeBadge(b.bus_type)}</div>
<div class="route">${esc(b.origin)} → ${esc(b.destination)}</div>
<div class="meta"><span>${icon('stops')} ${b.total_stoppages || 0} stops</span></div>
</div>
${b.departure_time ? `<span class="time-pill">${icon('clock')} ${esc(b.departure_time)}</span>` : ((/^(cstc|wbtc|ac-|s-|e-|eb-|c-|v-|d-|m-|[0-9]{1,3}[a-z]?\b)/i.test(b.bus_name || '') || /(city|wbtc|cstc|mini\s*bus)/i.test((b.bus_type || '') + ' ' + (b.operator || ''))) ? `<span class="time-pill" style="opacity:.85;font-weight:500">${icon('clock')} <span class="label-en">Frequent (~10-15m)</span><span class="label-bn">ঘন ঘন (১০-১৫ মি.)</span></span>` : `<span class="time-pill" style="opacity:.55;font-weight:500">${icon('clock')} <span class="label-en">Time not listed</span><span class="label-bn">সময় নেই</span></span>`)}
</div>`).join('') || `<div class="empty-state">${icon('bus')}<p>No buses found for this place.</p></div>`}
</div>
${rem > 0 ? `<div class="bj-showmore-wrap" id="bjPlaceMoreWrap"><button type="button" class="bj-showmore-btn" id="bjPlaceMoreBtn"><span class="label-en">Show 20 more (${rem} remaining)</span><span class="label-bn">আরও ২০টি বাস দেখুন (বাকি ${bnDigits(rem)}টি)</span></button><span class="bj-showmore-meta"><span class="label-en">Showing ${limit} of ${related.length}</span><span class="label-bn">দেখানো হচ্ছে ${bnDigits(limit)} / ${bnDigits(related.length)}</span></span></div>` : ''}
</div>`;
const moreBtn = document.getElementById('bjPlaceMoreBtn');
if (moreBtn) {
moreBtn.onclick = () => {
const hidden = document.querySelectorAll('#bjPlaceList .bj-extra-place');
for (let i = 0; i < hidden.length && i < 20; i++) {
hidden[i].style.display = '';
hidden[i].classList.remove('bj-extra-place');
}
const left = document.querySelectorAll('#bjPlaceList .bj-extra-place').length;
const wrap = document.getElementById('bjPlaceMoreWrap');
if (!left) { if (wrap) wrap.remove(); return; }
const vis = related.length - left;
const bEn = moreBtn.querySelector('.label-en'), bBn = moreBtn.querySelector('.label-bn');
if (bEn) bEn.textContent = `Show 20 more (${left} remaining)`;
if (bBn) bBn.textContent = `আরও ২০টি বাস দেখুন (বাকি ${bnDigits(left)}টি)`;
const mEn = wrap && wrap.querySelector('.bj-showmore-meta .label-en');
const mBn = wrap && wrap.querySelector('.bj-showmore-meta .label-bn');
if (mEn) mEn.textContent = `Showing ${vis} of ${related.length}`;
if (mBn) mBn.textContent = `দেখানো হচ্ছে ${bnDigits(vis)} / ${bnDigits(related.length)}`;
};
}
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
id = id.split('?')[0];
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
<h2>${esc(bnBusName(b.bus_name))}</h2>
<div class="route-line">${esc(pn(b.origin))} → ${esc(pn(b.destination))} ${busTypeBadge(b.bus_type)}</div>
<div class="info-grid">
${b.departure_time ? `<div class="info-item"><div class="lbl"><span class="label-en">Departure</span><span class="label-bn">ছাড়ার সময়</span></div><div class="val">${esc(b.departure_time)}</div></div>` : ''}
${b.arrival_time ? `<div class="info-item"><div class="lbl"><span class="label-en">Arrival</span><span class="label-bn">পৌঁছানোর সময়</span></div><div class="val">${b.is_estimated_arrival ? '~' : ''}${esc(b.arrival_time)} ${b.is_estimated_arrival ? '<span style="font-size:11px;color:var(--amber-ink);font-weight:600"><span class="label-en">(Est.)</span><span class="label-bn">(আনুমানিক)</span></span>' : ''}</div></div>` : ''}
${b.reg_no ? `<div class="info-item"><div class="lbl"><span class="label-en">Bus Number</span><span class="label-bn">বাস নম্বর</span></div><div class="val" style="font-family:var(--font-mono)">${esc(b.reg_no)}</div></div>` : ''}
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
const busesCount = (DATA.meta?.total_buses || 6368).toLocaleString('en-IN');
const routesCount = (DATA.meta?.total_routes || 3778).toLocaleString('en-IN');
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
loadData();;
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
function detectLocation(manual) {
if (!manual || !navigator.geolocation) return;
var geoBtn = document.querySelector('.field-geo');
var nominatimAt = function (lat, lon) {
fetch("https://nominatim.openstreetmap.org/reverse?lat=" + lat + "&lon=" + lon + "&format=json&accept-language=en")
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
.catch(function () {  })
.finally(function () { if (geoBtn) geoBtn.classList.remove("is-locating"); });
};
if (window.bjNearStop && typeof window.bjNearStop.detectGps === "function") {
window.bjNearStop.detectGps(geoBtn, nominatimAt);
return;
}
if (geoBtn) geoBtn.classList.add('is-locating');
navigator.geolocation.getCurrentPosition(function (pos) {
nominatimAt(pos.coords.latitude, pos.coords.longitude);
}, function () {
if (geoBtn) geoBtn.classList.remove("is-locating");
}, { timeout: 8000 });
}
function bjPickFeedbackTag(btn) {
if (!btn) return;
var box = btn.closest('.bj-fb-tags');
if (box) box.querySelectorAll('.bj-fb-tag').forEach(function (b) { b.classList.remove('on'); });
btn.classList.add('on');
var hid = document.getElementById('bjFbTag');
if (hid) hid.value = btn.getAttribute('data-tag') || 'General feedback';
}
var FB_RATE_LABELS = {
1: ['1/5 ★ · Poor', '১/৫ ★ · খারাপ'],
2: ['2/5 ★ · Fair', '২/৫ ★ · মোটামুটি'],
3: ['3/5 ★ · Okay', '৩/৫ ★ · ভালো'],
4: ['4/5 ★ · Good', '৪/৫ ★ · খুব ভালো'],
5: ['5/5 ★ · Loved it', '৫/৫ ★ · অসাধারণ']
};
function _applyFeedbackRateUI(r, persist) {
var box = document.querySelector('#bjFeedbackSec .bj-fb-rates');
if (box) {
box.querySelectorAll('.bj-fb-rate').forEach(function (b) {
b.classList.toggle('on', Number(b.getAttribute('data-rate') || 0) <= r);
});
}
var hid = document.getElementById('bjFbRate');
if (hid) hid.value = String(r);
var sc = document.getElementById('bjFbScore');
if (sc) {
if (r > 0 && FB_RATE_LABELS[r]) {
sc.classList.add('is-rated');
sc.innerHTML = '<span class="label-en">' + FB_RATE_LABELS[r][0] + '</span><span class="label-bn">' + FB_RATE_LABELS[r][1] + '</span>';
} else {
sc.classList.remove('is-rated');
sc.innerHTML = '<span class="label-en">Tap to rate</span><span class="label-bn">রেটিং দিন</span>';
}
}
if (persist) {
try { localStorage.setItem('bj-fb-rate', String(r)); } catch (e) {}
}
}
function bjPickFeedbackRate(btn) {
if (!btn) return;
var r = Number(btn.getAttribute('data-rate') || 0);
_applyFeedbackRateUI(r, true);
}
function bjRestoreFeedbackRate() {
try {
var saved = Number(localStorage.getItem('bj-fb-rate') || 0);
if (saved >= 1 && saved <= 5) _applyFeedbackRateUI(saved, false);
} catch (e) {}
}
if (typeof document !== 'undefined') {
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', bjRestoreFeedbackRate);
else setTimeout(bjRestoreFeedbackRate, 0);
}
function sendHomeFeedback() {
var msgEl = document.getElementById('bjFbMsg');
var nameEl = document.getElementById('bjFbName');
var routeEl = document.getElementById('bjFbRoute');
var tagEl = document.getElementById('bjFbTag');
var rateEl = document.getElementById('bjFbRate');
var errEl = document.getElementById('bjFbErr');
var okEl = document.getElementById('bjFbDone');
var formWrap = document.getElementById('bjFbForm');
var msg = ((msgEl || {}).value || '').trim();
if (!msg && !(rateEl && Number(rateEl.value) > 0)) {
if (errEl) errEl.style.display = 'block';
if (msgEl) msgEl.focus();
return;
}
if (errEl) errEl.style.display = 'none';
var nm = ((nameEl || {}).value || '').trim();
var rt = ((routeEl || {}).value || '').trim();
var tg = ((tagEl || {}).value || 'General feedback').trim();
var starNum = rateEl ? Number(rateEl.value || 0) : 0;
var star = starNum ? ('[' + starNum + '/5] ') : '';
if (nm) { try { localStorage.setItem('bj-name', nm); } catch (e) {} }
if (starNum > 0) { try { localStorage.setItem('bj-fb-rate', String(starNum)); } catch (e) {} }
sendReport({
type: 'feedback',
bus: 'Feedback (' + tg + ')',
reg: starNum ? (starNum + '/5') : '',
route: rt || 'Website',
current: '',
time: '',
note: star + '[' + tg + '] ' + (msg || 'Quick rating'),
page: location.href,
name: nm
});
if (formWrap) formWrap.style.display = 'none';
if (okEl) okEl.style.display = 'flex';
}
function sendContact() {
var name = ((document.getElementById("cName") || {}).value || "").trim();
var email = ((document.getElementById("cEmail") || {}).value || "").trim();
var subject = (document.getElementById("cSubject") || {}).value || "General feedback";
var message = ((document.getElementById("cMessage") || {}).value || "").trim();
var ok = document.getElementById("contactSuccess");
var err = document.getElementById("contactError");
var bn = document.body && document.body.classList.contains("lang-bn");
if (!name || !message) {
if (ok) ok.style.display = "none";
if (!err) {
err = document.createElement("div");
err.id = "contactError";
err.style.cssText = "margin:0 0 12px;padding:10px 14px;border-radius:10px;background:rgba(161,59,46,.12);border:1px solid var(--maroon,#a13b2e);color:var(--maroon,#a13b2e);font-size:13px;font-weight:600";
var form = document.querySelector(".contact-form");
if (form && form.parentNode) form.parentNode.insertBefore(err, form);
}
err.textContent = bn ? "দয়া করে আপনার নাম ও বার্তা লিখুন।" : "Please enter your name and message before sending.";
err.style.display = "block";
return;
}
if (err) err.style.display = "none";
try { localStorage.setItem("bj-name", name); } catch (e) {}
var sent = sendReport({
type: "feedback",
bus: "Contact: " + subject,
reg: email || "",
route: "Contact Page",
current: "",
time: "",
note: "[" + subject + "] " + message + (email ? " (" + email + ")" : ""),
page: location.href,
name: name
});
if (sent) {
if (ok) ok.style.display = "flex";
var formEl = document.getElementById("contactFormBox");
if (formEl) formEl.style.display = "none";
return;
}
var body = "Name: " + name + (email ? "\nEmail: " + email : "") + "\n\n" + message;
var url = "mailto:busjatri@zohomail.in?subject=" + encodeURIComponent("[BusJatri] " + subject) + "&body=" + encodeURIComponent(body);
if (ok) ok.style.display = "flex";
window.location.href = url;
}
var REPORT_FORM = { action: "https://script.google.com/macros/s/AKfycby3uePQMRoPwXg-7rWRgtF5TIyHe7e1brhGscIC_t_CtzVJiHke8DOf3-Ff5zMk1VZv/exec" };
var REPORT_CTX = null;
function sendReport(payload) {
var url = window.BJ_REPORT_URL || REPORT_FORM.action;
if (!url) return false;
try {
var body = new URLSearchParams();
Object.keys(payload).forEach(function (k) { body.append(k, payload[k] == null ? "" : payload[k]); });
fetch(url, { method: "POST", mode: "no-cors", body: body });
} catch (e) {  }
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
.catch(function () {  });
}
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
(function () {
if (window.adsbygoogle) {
document.querySelectorAll(".ad-zone").forEach(function (z) { z.classList.add("active"); });
}
})();
document.addEventListener("DOMContentLoaded", function () {
loadContributors();
});;
var COMMUNITY_TIME_KEY = 'busjatri-community-times-v1';
function communityTimes() {
try { return JSON.parse(localStorage.getItem(COMMUNITY_TIME_KEY) || '{}'); } catch (e) { return {}; }
}
function communityTimeKey(busId, stopIndex, direction) { return busId + '|' + stopIndex + '|' + direction; }
function normalizeCommunityTime(value) {
var v = String(value || '').trim().replace(/\./g, ':').toUpperCase();
var bare = v.match(/^(\d{1,2})(\d{2})\s*(AM|PM)?$/);
if (bare) {
v = bare[1] + ':' + bare[2] + (bare[3] ? ' ' + bare[3] : '');
}
var hrOnly = v.match(/^(\d{1,2})\s*(AM|PM)$/);
if (hrOnly) {
v = hrOnly[1] + ':00 ' + hrOnly[2];
}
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
var stn = null;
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
revChrono = !(incBig > decBig && incCount > decCount && netFwd < 780);
if (!revChrono && decBig > incBig) revChrono = true;
if (incBig === 0 && decBig === 0 && netRev <= netFwd) revChrono = true;
}
}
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
for (var k = 0; k < rawKnown.length; k++) out[rawKnown[k].i] = null;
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
};;
(function () {
'use strict';
if (!window.BJLang) return;
window.setLang = function (lang) { return window.BJLang.setLang(lang); };
})();;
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
function fixWording() {
document.querySelectorAll('.label-en').forEach(function (el) {
if (el.textContent.trim() === 'Live Departures') el.textContent = 'Bus Stand Departure Times';
});
document.querySelectorAll('.label-bn').forEach(function (el) {
if (el.textContent.trim() === 'লাইভ ছাড়ার তালিকা') el.textContent = 'বাস স্ট্যান্ডের ছাড়ার সময়';
});
document.querySelectorAll('.lv-clock-label .ldot').forEach(function (d) { d.remove(); });
}
function removeBrowseBtn() {
}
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
} catch (e3) {  }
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
}
document.querySelectorAll('.container .data-trust').forEach(function (dt) {
var c = dt.closest('.container');
if (c && c.lastElementChild !== dt) c.appendChild(dt);
});
}
var t = null;
var mo = new MutationObserver(function () {
clearTimeout(t);
t = setTimeout(runAll, 60);
});
mo.observe(document.body, { childList: true, subtree: true });
runAll();
})();;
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
var AC_LIMIT = 8;
var AC_NAMES = null;
var __AC_CNT = -1;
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
})();;
(function () {
'use strict';
if (window.bjNearStop) return;
var WB_MIN_LAT = 21.3, WB_MAX_LAT = 27.4, WB_MIN_LON = 85.7, WB_MAX_LON = 90.0;
var PRIMARY_KM = 4.0;
var FALLBACK_KM = 10.0;
var SEG_MAX_KM = 25.0;
var PERP_MAX_KM = 2.5;
var CORRIDOR_SLICE = 15;
var POINTS_PROMISE = null;
var POINTS_DATA = null;
var RURAL_PROMISE = null;
var RURAL_DATA = null;
var GEO_PREFIX = 'bj-geo-v2:';
function escHtml(s) {
return String(s == null ? '' : s)
.split('&').join('&amp;')
.split('<').join('&lt;')
.split('>').join('&gt;')
.split('"').join('&quot;');
}
function inWB(lat, lon) {
return lat >= WB_MIN_LAT && lat <= WB_MAX_LAT && lon >= WB_MIN_LON && lon <= WB_MAX_LON;
}
function haversineKm(la1, lo1, la2, lo2) {
var R = 6371;
var p1 = la1 * Math.PI / 180, p2 = la2 * Math.PI / 180;
var dp = (la2 - la1) * Math.PI / 180, dl = (lo2 - lo1) * Math.PI / 180;
var a = Math.sin(dp / 2) * Math.sin(dp / 2) +
Math.cos(p1) * Math.cos(p2) * Math.sin(dl / 2) * Math.sin(dl / 2);
return R * 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
}
function distToSegKm(plat, plon, la1, lo1, la2, lo2) {
var midLat = ((la1 + la2 + plat) / 3) * Math.PI / 180;
var kx = 111.32 * Math.cos(midLat);
var ky = 110.574;
var ax = (lo1 - plon) * kx, ay = (la1 - plat) * ky;
var bx = (lo2 - plon) * kx, by = (la2 - plat) * ky;
var dx = bx - ax, dy = by - ay;
var len2 = dx * dx + dy * dy;
var segKm = Math.sqrt(len2);
if (len2 < 0.01) return { km: Math.sqrt(ax * ax + ay * ay), t: 0, segKm: segKm };
var t = -(ax * dx + ay * dy) / len2;
var tc = Math.max(0, Math.min(1, t));
var px = ax + tc * dx, py = ay + tc * dy;
return { km: Math.sqrt(px * px + py * py), t: t, segKm: segKm };
}
function skelKey(s) {
return String(s || '').toLowerCase().replace(/[^a-z0-9]+/g, '')
.replace(/ee/g, 'i').replace(/oo/g, 'u').replace(/aa/g, 'a')
.replace(/bh/g, 'b').replace(/chh/g, 'ch').replace(/dh/g, 'd')
.replace(/gh/g, 'g').replace(/jh/g, 'j').replace(/kh/g, 'k')
.replace(/ph/g, 'f').replace(/th/g, 't').replace(/sh/g, 's')
.replace(/w/g, 'v').replace(/(.)\1+/g, '$1');
}
function editDist(a, b, maxD) {
var la = a.length, lb = b.length, i, j, dp = [];
if (Math.abs(la - lb) > maxD) return 99;
for (j = 0; j <= lb; j++) dp[j] = j;
for (i = 1; i <= la; i++) {
var prev = dp[0], minR = (dp[0] = i);
for (j = 1; j <= lb; j++) {
var tmp = dp[j];
dp[j] = Math.min(dp[j] + 1, dp[j - 1] + 1, prev + (a[i - 1] === b[j - 1] ? 0 : 1));
if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) {
dp[j] = Math.min(dp[j], dp[j - 2] + 1);
}
prev = tmp;
if (dp[j] < minR) minR = dp[j];
}
if (minR > maxD) return 99;
}
return dp[lb];
}
function loadStopPoints() {
if (POINTS_DATA) return Promise.resolve(POINTS_DATA);
if (POINTS_PROMISE) return POINTS_PROMISE;
var url = (typeof location !== 'undefined' && /\/(bus-time-table|guides|via|operators)\//.test(location.pathname))
? '../data/stop-points.json' : 'data/stop-points.json';
POINTS_PROMISE = fetch(url)
.then(function (r) { return r.ok ? r.json() : null; })
.then(function (raw) {
var rows = (raw && Array.isArray(raw.s)) ? raw.s : [];
var list = [];
var byKey = Object.create(null);
for (var i = 0; i < rows.length; i++) {
var row = rows[i];
var pt = { name: row[0], lat: row[1], lon: row[2], count: row[3] || 1, key: String(row[0] || '').toLowerCase() };
list.push(pt);
if (!byKey[pt.key]) byKey[pt.key] = pt;
}
POINTS_DATA = { list: list, byKey: byKey };
return POINTS_DATA;
})
.catch(function () { return { list: [], byKey: Object.create(null) }; });
return POINTS_PROMISE;
}
function loadRuralPoints() {
if (RURAL_DATA) return Promise.resolve(RURAL_DATA);
if (RURAL_PROMISE) return RURAL_PROMISE;
var url = (typeof location !== 'undefined' && /\/(bus-time-table|guides|via|operators)\//.test(location.pathname))
? '../data/rural-points.json' : 'data/rural-points.json';
RURAL_PROMISE = fetch(url)
.then(function (r) { return r.ok ? r.json() : null; })
.then(function (raw) {
var rows = (raw && Array.isArray(raw.r)) ? raw.r : [];
var list = [];
for (var i = 0; i < rows.length; i++) {
var row = rows[i];
var nm = String(row[0] || '');
var key = nm.toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
var bn = row[4] ? String(row[4]).replace(/\s+/g, '').trim() : '';
list.push({ name: nm, lat: row[1], lon: row[2], label: row[3] || 'WB Highway', key: key, ns: key.replace(/\s+/g, ''), bn: bn });
}
RURAL_DATA = list;
return RURAL_DATA;
})
.catch(function () { return []; });
return RURAL_PROMISE;
}
function lookupRuralPoints(query, list) {
if (!list || !list.length) return [];
var rawQ = String(query || '').trim();
var qBn = /[\u0980-\u09FF]/.test(rawQ) ? rawQ.replace(/[\s\u09F7।,.-]+/g, '') : '';
var qk = rawQ.toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
var qns = qk.replace(/\s+/g, '');
if ((!qns || qns.length < 3) && (!qBn || qBn.length < 2)) return [];
var exact = [], fuzzy = [];
for (var i = 0; i < list.length; i++) {
var p = list[i];
if ((qBn && p.bn && (p.bn === qBn || (qBn.length >= 3 && p.bn.indexOf(qBn) !== -1))) || (qns && (p.ns === qns || p.key === qk))) {
exact.push({ lat: p.lat, lon: p.lon, label: p.label, address: p.name, score: 98 });
} else if (!exact.length && qns.length >= 5 && p.ns && Math.abs(p.ns.length - qns.length) <= 1 && editDist(qns, p.ns, 1) <= 1) {
fuzzy.push({ lat: p.lat, lon: p.lon, label: p.label, address: p.name, score: 94 });
}
}
return dedupePlaces(exact.length ? exact : fuzzy);
}
function pickTopStops(lat, lon, store, limit, maxKm) {
var cands = [];
for (var i = 0; i < store.list.length; i++) {
var p = store.list[i];
if (Math.abs(p.lat - lat) > 0.25 || Math.abs(p.lon - lon) > 0.25) continue;
var km = haversineKm(lat, lon, p.lat, p.lon);
if (km > maxKm) continue;
var penalty = p.count < 3 ? 1.4 : (p.count < 8 ? 0.5 : 0);
cands.push({ name: p.name, lat: p.lat, lon: p.lon, count: p.count, km: km, eff: km + penalty });
}
cands.sort(function (a, b) {
if (Math.abs(a.eff - b.eff) > 0.15) return a.eff - b.eff;
return b.count - a.count;
});
var picked = [];
for (var j = 0; j < cands.length && picked.length < limit; j++) {
var c = cands[j], dup = false;
for (var k = 0; k < picked.length; k++) {
if (haversineKm(c.lat, c.lon, picked[k].lat, picked[k].lon) < 1.0) { dup = true; break; }
}
if (!dup) picked.push(c);
}
return picked;
}
function findNearestStops(lat, lon, store, limit, maxKm) {
limit = limit || 4;
if (!store || !store.list || !store.list.length) return { stops: [], within4: true };
if (typeof maxKm === 'number' && maxKm > PRIMARY_KM) {
var custom = pickTopStops(lat, lon, store, limit, maxKm);
return { stops: custom, within4: custom.some(function (s) { return s.km <= PRIMARY_KM; }) };
}
var near4 = pickTopStops(lat, lon, store, limit, PRIMARY_KM);
if (near4.length) return { stops: near4, within4: true };
var fb = pickTopStops(lat, lon, store, Math.min(limit, 3), FALLBACK_KM);
return { stops: fb, within4: false };
}
function getSeqForBus(b) {
var sn = (typeof DATA !== 'undefined' && DATA && DATA.sn) ? DATA.sn : [];
var seq = [];
var pDep = (typeof parseTime === 'function') ? parseTime(b.departure_time) : null;
var pArr = (typeof parseTime === 'function') ? parseTime(b.arrival_time) : null;
seq.push({ name: b.origin || '', up: pDep, down: null });
if (Array.isArray(b.stoppages) && b.stoppages.length) {
for (var i = 0; i < b.stoppages.length; i++) {
var st = b.stoppages[i];
var um = st.um ? st.um : ((typeof parseTime === 'function') ? parseTime(st.up_time) : null);
var dm = st.dm ? st.dm : ((typeof parseTime === 'function') ? parseTime(st.down_time) : null);
seq.push({ name: st.name || '', up: um || null, down: dm || null });
}
} else if (Array.isArray(b.sx) && sn.length) {
for (var j = 0; j < b.sx.length; j++) {
var sname = sn[b.sx[j]] || '';
var ux = b.ux && b.ux[j] ? b.ux[j] : null;
var dx = b.dx && b.dx[j] ? b.dx[j] : null;
if (sname) seq.push({ name: sname, up: ux, down: dx });
}
}
seq.push({ name: b.destination || '', up: pArr, down: null });
return seq;
}
function findCorridorBuses(plat, plon, store, mode, optOther) {
if (!store || !store.byKey || typeof BUSES === 'undefined') return [];
var all = Object.values(BUSES);
var out = [];
var seen = Object.create(null);
var byKey = store.byKey;
var hasMatcher = typeof placeMatches === 'function';
for (var bi = 0; bi < all.length; bi++) {
var b = all[bi];
if (!b || !b.id) continue;
var seq = getSeqForBus(b);
if (seq.length < 2) continue;
var bestHit = null;
for (var i = 0; i < seq.length - 1; i++) {
var s1 = seq[i];
var c1 = byKey[String(s1.name || '').toLowerCase()];
if (!c1) continue;
if (Math.abs(c1.lat - plat) > 0.28 || Math.abs(c1.lon - plon) > 0.28) continue;
var s2 = null, c2 = null, jEnd = -1;
for (var k = i + 1; k <= Math.min(seq.length - 1, i + 4); k++) {
var cand2 = byKey[String(seq[k].name || '').toLowerCase()];
if (cand2) { s2 = seq[k]; c2 = cand2; jEnd = k; break; }
}
if (!c2) continue;
var d = distToSegKm(plat, plon, c1.lat, c1.lon, c2.lat, c2.lon);
if (d.segKm > SEG_MAX_KM || d.segKm < 0.3 || d.km > PERP_MAX_KM || d.t < -0.05 || d.t > 1.05) continue;
var rev = false, otherOk = true, depMin = s1.up;
if (mode !== 'single' && optOther && hasMatcher) {
otherOk = false;
var wantAfter = (mode === 'from');
for (var j = 0; j < seq.length; j++) {
if (!placeMatches(seq[j].name, optOther)) continue;
if (wantAfter && j >= jEnd) { otherOk = true; rev = false; break; }
if (!wantAfter && j <= i) { otherOk = true; rev = false; break; }
if (wantAfter && j <= i && (s2.down != null || s1.down != null)) {
otherOk = true; rev = true; depMin = s2.down != null ? s2.down : s1.down; break;
}
if (!wantAfter && j >= jEnd && (s2.down != null || s1.down != null)) {
otherOk = true; rev = true; depMin = seq[j].down != null ? seq[j].down : s2.down; break;
}
}
}
if (!otherOk) continue;
if (!rev && depMin != null && s2.up != null && s2.up > depMin && d.t > 0 && d.t < 1) {
depMin = Math.round(depMin + d.t * (s2.up - depMin));
}
if (!bestHit || d.km < bestHit.km) {
bestHit = {
b: b,
s1: rev ? s2.name : s1.name,
s2: rev ? s1.name : s2.name,
km: d.km,
depMin: depMin,
rev: rev
};
}
}
if (bestHit && !seen[b.id]) {
seen[b.id] = 1;
out.push(bestHit);
}
}
out.sort(function (a, b) {
if (a.depMin == null && b.depMin == null) return a.km - b.km;
if (a.depMin == null) return 1;
if (b.depMin == null) return -1;
return a.depMin - b.depMin;
});
var deduped = [], nameSeen = Object.create(null);
for (var di = 0; di < out.length; di++) {
var r = out[di], b2 = r.b;
var tok = String(b2.bus_name || '').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim().split(/\s+/)[0] || '';
var dk = tok + '|' + (r.depMin != null ? r.depMin : ('nt:' + r.s1));
if (tok && r.depMin != null && nameSeen[dk]) {
var prevIdx = nameSeen[dk] - 1;
if (b2.reg_no && !deduped[prevIdx].b.reg_no) deduped[prevIdx] = r;
continue;
}
deduped.push(r);
if (tok && r.depMin != null) nameSeen[dk] = deduped.length;
}
return deduped;
}
function didYouMeanStops(query, store) {
var q = String(query || '').trim().toLowerCase().replace(/[^a-z0-9\s]/g, '');
if (q.length < 4) return [];
var qSkel = skelKey(q);
var pool = [];
if (store && store.list) pool = store.list;
else if (typeof DATA !== 'undefined' && DATA && Array.isArray(DATA.sn)) {
pool = DATA.sn.map(function (n) { return { name: n, count: 1 }; });
}
var hits = [], seen = Object.create(null);
for (var i = 0; i < pool.length; i++) {
var nm = String(pool[i].name || '');
var ln = nm.toLowerCase().replace(/\([^)]*\)/g, '').trim();
if (!ln || ln === q || Math.abs(ln.length - q.length) > 2) continue;
var sameSkel = qSkel.length >= 4 && skelKey(ln) === qSkel;
var ed = editDist(q, ln, 2);
if (sameSkel || ed === 1 || (ed === 2 && q[0] === ln[0])) {
var k = ln;
if (!seen[k]) {
seen[k] = 1;
hits.push({ name: nm, ed: sameSkel ? 0.5 : ed, count: pool[i].count || 1 });
}
}
}
hits.sort(function (a, b) { return a.ed - b.ed || b.count - a.count; });
return hits.slice(0, 3).map(function (h) { return h.name; });
}
function dedupePlaces(list) {
var out = [];
for (var i = 0; i < list.length; i++) {
var x = list[i], keep = true;
for (var j = 0; j < out.length; j++) {
if (haversineKm(x.lat, x.lon, out[j].lat, out[j].lon) < 15) { keep = false; break; }
}
if (keep && out.length < 3) out.push(x);
}
return out;
}
function geocodeWB(query) {
var q = String(query || '').trim();
if (!q || q.length < 2) return Promise.resolve([]);
var cacheKey = GEO_PREFIX + q.toLowerCase();
try {
var raw = localStorage.getItem(cacheKey);
if (raw) {
var obj = JSON.parse(raw);
if (obj && obj.ts && (Date.now() - obj.ts < 7 * 86400 * 1000) && Array.isArray(obj.hits)) {
return Promise.resolve(obj.hits);
}
}
} catch (e) {}
var tryOpenMeteo = function () {
return fetch('https://geocoding-api.open-meteo.com/v1/search?name=' + encodeURIComponent(q) + '&count=5&countryCode=IN&format=json')
.then(function (r2) { return r2.ok ? r2.json() : null; })
.then(function (d2) {
var res = (d2 && Array.isArray(d2.results)) ? d2.results : [];
var om = [];
for (var j = 0; j < res.length; j++) {
var r = res[j];
if (!inWB(r.latitude, r.longitude)) continue;
if (r.admin1 && !/west\s*bengal|bengal/i.test(r.admin1)) continue;
om.push({ lat: r.latitude, lon: r.longitude, label: r.admin2 || 'West Bengal', address: r.name || q, score: 90 });
}
om = dedupePlaces(om);
if (om.length) {
try { localStorage.setItem(cacheKey, JSON.stringify({ ts: Date.now(), hits: om })); } catch (e) {}
}
return om;
}).catch(function () { return []; });
};
var fetchRemote = function () {
var arcUrl = 'https://geocode.arcgis.com/arcgis/rest/services/World/GeocodeServer/findAddressCandidates?SingleLine=' +
encodeURIComponent(q + ', West Bengal, India') +
'&f=json&countryCode=IND&maxLocations=5&outFields=Match_addr,Region,Subregion,City';
var ctrl = (typeof AbortController !== 'undefined') ? new AbortController() : null;
var tm = ctrl ? setTimeout(function () { ctrl.abort(); }, 8500) : null;
return fetch(arcUrl, ctrl ? { signal: ctrl.signal } : undefined)
.then(function (r) { return r.ok ? r.json() : null; })
.then(function (d) {
if (tm) clearTimeout(tm);
var hits = [];
var cands = (d && Array.isArray(d.candidates)) ? d.candidates : [];
for (var i = 0; i < cands.length; i++) {
var c = cands[i];
var loc = c.location || {}, attr = c.attributes || {};
var lat = Number(loc.y), lon = Number(loc.x), sc = Number(c.score || 0);
var reg = String(attr.Region || c.address || '');
if (sc < 93 || !inWB(lat, lon)) continue;
if (attr.Region && !/west\s*bengal|bengal/i.test(reg)) continue;
var dist = String(attr.Subregion || attr.City || '');
hits.push({ lat: lat, lon: lon, label: dist || 'West Bengal', address: c.address || q, score: sc });
}
hits = dedupePlaces(hits);
if (hits.length) {
try { localStorage.setItem(cacheKey, JSON.stringify({ ts: Date.now(), hits: hits })); } catch (e) {}
return hits;
}
return tryOpenMeteo();
})
.catch(function () {
if (tm) clearTimeout(tm);
return tryOpenMeteo();
});
};
return loadRuralPoints().then(function (rList) {
var localHits = lookupRuralPoints(q, rList);
if (localHits.length) return localHits;
return fetchRemote();
}).catch(fetchRemote);
}
function fmtDist(km) {
return km < 1 ? (Math.round(km * 100) * 10) + 'm' : km.toFixed(1) + ' km';
}
function applyGeoPick(stopName, stops, hintEl) {
var inp = document.getElementById('fromInput') || document.querySelector('.search-field input');
if (inp) {
inp.value = stopName;
if (typeof bjSyncClearBtns === 'function') bjSyncClearBtns();
}
if (!hintEl) return;
var chips = stops.map(function (st) {
var on = st.name === stopName ? ' on' : '';
return '<button type="button" class="bj-geo-chip' + on + '" data-stop="' + escHtml(st.name) + '">' +
escHtml(st.name) + ' <span>(' + escHtml(fmtDist(st.km)) + ' · ' + st.count + ')</span></button>';
}).join('');
hintEl.innerHTML = '<span class="bj-geo-lbl"><span class="label-en">Nearest bus stands:</span><span class="label-bn">কাছের বাস স্ট্যান্ড:</span></span> ' +
'<span class="bj-geo-chips">' + chips + '</span>';
hintEl.classList.add('show');
hintEl.querySelectorAll('.bj-geo-chip').forEach(function (btn) {
btn.onclick = function () { applyGeoPick(btn.getAttribute('data-stop'), stops, hintEl); };
});
}
function detectGps(geoBtn, nominatimFallback) {
if (!navigator.geolocation) return;
if (geoBtn) geoBtn.classList.add('is-locating');
navigator.geolocation.getCurrentPosition(function (pos) {
var lat = pos.coords.latitude, lon = pos.coords.longitude;
if (!inWB(lat, lon)) {
if (nominatimFallback) nominatimFallback(lat, lon);
else if (geoBtn) geoBtn.classList.remove('is-locating');
return;
}
loadStopPoints().then(function (store) {
var res = findNearestStops(lat, lon, store, 3);
if (res.stops.length) {
applyGeoPick(res.stops[0].name, res.stops, document.querySelector('.geo-hint'));
if (geoBtn) geoBtn.classList.remove('is-locating');
} else if (nominatimFallback) {
nominatimFallback(lat, lon);
} else if (geoBtn) {
geoBtn.classList.remove('is-locating');
}
}).catch(function () {
if (nominatimFallback) nominatimFallback(lat, lon);
else if (geoBtn) geoBtn.classList.remove('is-locating');
});
}, function () {
if (geoBtn) geoBtn.classList.remove('is-locating');
}, { timeout: 8000 });
}
function busUrlForStop(stopName, mode, otherQ) {
if (mode === 'from' && otherQ) return '#/search?from=' + encodeURIComponent(stopName) + '&to=' + encodeURIComponent(otherQ);
if (mode === 'to' && otherQ) return '#/search?from=' + encodeURIComponent(otherQ) + '&to=' + encodeURIComponent(stopName);
return '#/search?stop=' + encodeURIComponent(stopName);
}
function suggestFormHtml(targetQ) {
return '<button type="button" class="bj-suggest-btn" id="bjOpenSuggestStop">+ <span class="label-en">Suggest missing stoppage</span><span class="label-bn">মিসিং স্টপেজ যোগ করুন</span></button>' +
'<div id="bjSuggestStopBox" class="bj-suggest-form" style="display:none">' +
'<div class="bj-sf-grid">' +
'<input id="bjSsName" type="text" value="' + escHtml(targetQ) + '" placeholder="Stoppage name" maxlength="60">' +
'<input id="bjSsRoad" type="text" placeholder="Nearest highway / town (e.g. NH-19 near Panagarh)" maxlength="80">' +
'<input id="bjSsBus" type="text" placeholder="Bus name / time (optional)" maxlength="70">' +
'<button type="button" class="bj-sf-send" id="bjSendSuggestStop">Submit</button>' +
'</div>' +
'<div id="bjSsDone" class="bj-sf-done" style="display:none"></div>' +
'</div>';
}
function wireSuggestForm(scopeEl) {
var openBtn = scopeEl.querySelector('#bjOpenSuggestStop');
var formBox = scopeEl.querySelector('#bjSuggestStopBox');
var sendBtn = scopeEl.querySelector('#bjSendSuggestStop');
if (openBtn && formBox) {
openBtn.onclick = function () {
var show = formBox.style.display === 'none';
formBox.style.display = show ? 'block' : 'none';
if (show) {
var r = formBox.querySelector('#bjSsRoad');
if (r) r.focus();
}
};
}
if (sendBtn && formBox) {
sendBtn.onclick = function () {
var nm = (formBox.querySelector('#bjSsName') || {}).value || '';
var rd = (formBox.querySelector('#bjSsRoad') || {}).value || '';
var bs = (formBox.querySelector('#bjSsBus') || {}).value || '';
var done = formBox.querySelector('#bjSsDone');
if (!nm.trim() || !rd.trim()) {
if (done) {
done.style.display = 'block';
done.style.color = 'var(--maroon,#a13b2e)';
done.textContent = 'Please enter stoppage name and nearest highway/town.';
}
return;
}
if (typeof sendReport === 'function') {
sendReport({
type: 'add-stop',
bus: bs.trim(),
route: rd.trim(),
note: 'Missing stop: ' + nm.trim() + ' | Near: ' + rd.trim() + (bs.trim() ? ' | Bus: ' + bs.trim() : ''),
page: location.href
});
}
if (done) {
done.style.display = 'block';
done.style.color = 'var(--green,#3f6b42)';
done.textContent = '\u2713 Submitted for team review! Thank you.';
}
};
}
}
function sortHitsByOther(hits, store, otherQ) {
if (!otherQ || !store || !store.byKey || hits.length <= 1) return hits;
var ok = store.byKey[String(otherQ).toLowerCase()];
if (!ok) return hits;
return hits.slice().sort(function (a, b) {
return haversineKm(a.lat, a.lon, ok.lat, ok.lon) - haversineKm(b.lat, b.lon, ok.lat, ok.lon);
});
}
function renderCorridorCards(list, pName, fTime, bType, clk) {
return list.map(function (r, idx) {
var b = r.b;
var tPill = r.depMin != null
? '<span class="time-pill">' + clk + ' ~' + escHtml(fTime(r.depMin)) + '</span>'
: '<span class="time-pill" style="opacity:.7;font-weight:500">' + clk + ' <span class="label-en">Time N/A</span><span class="label-bn">সময় নেই</span></span>';
var viaSeg = escHtml(pName(r.s1)) + ' → ' + escHtml(pName(r.s2));
return '<div class="result-item rc" style="--i:' + (idx % 10) + '" onclick="location.hash=\'#/bus/' + encodeURIComponent(b.id) + '\'">' +
'<div class="ri-main">' +
'<div class="name">' + escHtml(b.bus_name) + ' ' + bType(b.bus_type) + '</div>' +
'<div class="route">' + escHtml(pName(b.origin)) + ' <span class="rarr">→</span> ' + escHtml(pName(b.destination)) + '</div>' +
'<div class="meta"><span class="bj-corr-tag"><span class="label-en">Passes between ' + viaSeg + ' (~' + escHtml(fmtDist(r.km)) + ' off road)</span><span class="label-bn">' + viaSeg + '-এর মাঝে রাস্তা দিয়ে যায়</span></span></div>' +
'</div><div class="rc-right">' + tPill + '</div></div>';
}).join('');
}
function renderFallbackBox(slot, targetQ, hitIdx, hits, store, mode, otherQ, dym) {
var pt = hits && hits[hitIdx] ? hits[hitIdx] : null;
var nearRes = pt ? findNearestStops(pt.lat, pt.lon, store, 4) : { stops: [], within4: true };
var near = nearRes.stops;
var corr = pt ? findCorridorBuses(pt.lat, pt.lon, store, mode, otherQ) : [];
var pName = (typeof pn === 'function') ? pn : function (x) { return x; };
var fTime = (typeof fmtTime === 'function') ? fmtTime : function (m) { return String(m); };
var bType = (typeof busTypeBadge === 'function') ? busTypeBadge : function () { return ''; };
var clk = (typeof icon === 'function') ? icon('clock') : '';
var dymHtml = (dym && dym.length)
? '<div class="bj-didyou"><div class="bj-didyou-lbl"><span class="label-en">Did you mean:</span><span class="label-bn">আপনি কি খুঁজছিলেন:</span></div>' +
'<div class="bj-near-stops">' + dym.map(function (name) {
return '<a class="bj-near-chip" href="' + busUrlForStop(name, mode, otherQ) + '"><b>' + escHtml(pName(name)) + '</b></a>';
}).join('') + '</div></div>'
: '';
var emptyEl = slot.parentElement && slot.parentElement.querySelector('.empty-state');
if (!near.length && !corr.length) {
if (dymHtml && emptyEl) emptyEl.style.display = 'none';
slot.innerHTML = '<div class="bj-near-box">' + dymHtml + suggestFormHtml(targetQ) + '</div>';
wireSuggestForm(slot);
return;
}
if (emptyEl) emptyEl.style.display = 'none';
var distBar = (hits && hits.length > 1)
? '<div class="bj-near-dists">' + hits.map(function (h, i) {
return '<button type="button" class="bj-near-dchip' + (i === hitIdx ? ' on' : '') + '" data-hi="' + i + '">' + escHtml(h.label) + '</button>';
}).join('') + '</div>'
: '';
var farNote = !nearRes.within4
? '<p class="bj-near-note"><span class="label-en">No mapped bus stand within 4 km — showing closest within 10 km:</span><span class="label-bn">৪ কিমির মধ্যে কোনো ম্যাপড স্ট্যান্ড নেই — ১০ কিমির মধ্যে কাছের স্ট্যান্ড:</span></p>'
: '';
var stopsHtml = near.length
? '<div class="bj-near-sec"><div class="bj-near-sub"><span class="label-en">Nearest bus stands (&le; ' + (nearRes.within4 ? '4' : '10') + ' km) to <strong>' + escHtml(targetQ) + '</strong> (' + escHtml(pt.label) + '):</span><span class="label-bn"><strong>' + escHtml(targetQ) + '</strong>-এর কাছের বাস স্ট্যান্ড:</span></div>' +
farNote +
'<div class="bj-near-stops">' + near.map(function (st) {
return '<a class="bj-near-chip" href="' + busUrlForStop(st.name, mode, otherQ) + '">' +
'<b>' + escHtml(pName(st.name)) + '</b> <span class="bj-near-meta">' + escHtml(fmtDist(st.km)) + ' · ' + st.count + ' <span class="label-en">buses</span><span class="label-bn">বাস</span></span></a>';
}).join('') + '</div></div>'
: '';
var shownCorr = corr.slice(0, CORRIDOR_SLICE);
var moreCorrBtn = corr.length > CORRIDOR_SLICE
? '<div style="text-align:center;margin:8px 0 4px"><button type="button" class="see-more-btn" id="bjNearMoreBtn"><span class="label-en">Show all ' + corr.length + ' highway buses</span><span class="label-bn">সব ' + corr.length + 'টি হাইওয়ে বাস দেখুন</span></button></div>'
: '';
var corrHtml = corr.length
? '<div class="bj-near-sec"><div class="bj-near-sub"><span class="label-en">Buses whose highway corridor passes within 2.5 km of <strong>' + escHtml(targetQ) + '</strong> (' + corr.length + '):</span><span class="label-bn"><strong>' + escHtml(targetQ) + '</strong>-এর ২.৫ কিমির মধ্যে রাস্তা দিয়ে যাওয়া বাস (' + corr.length + '):</span></div>' +
'<div id="bjNearCorrList">' + renderCorridorCards(shownCorr, pName, fTime, bType, clk) + '</div>' + moreCorrBtn + '</div>'
: '';
slot.innerHTML =
'<div class="bj-near-box">' +
dymHtml +
'<div class="bj-near-banner">' +
'<strong><span class="label-en">No exact stop listed for “' + escHtml(targetQ) + '”</span><span class="label-bn">“' + escHtml(targetQ) + '” নামে সরাসরি স্টপেজ তথ্য নেই</span></strong>' +
'<p><span class="label-en">Showing nearby bus stands (&le; 4 km) and highway corridor buses. Confirm small halts with the conductor (AC/Express may skip small stops).</span>' +
'<span class="label-bn">কাছের বাস স্ট্যান্ড ও ওই হাইওয়ে দিয়ে যাওয়া বাস দেখানো হচ্ছে। ছোট স্টপে থামবে কিনা কন্ডাক্টরের সাথে যাচাই করুন।</span></p>' +
distBar +
suggestFormHtml(targetQ) +
'</div>' +
stopsHtml + corrHtml +
'</div>';
wireSuggestForm(slot);
var moreBtn = slot.querySelector('#bjNearMoreBtn');
if (moreBtn) {
moreBtn.onclick = function () {
var wrap = slot.querySelector('#bjNearCorrList');
if (wrap) wrap.innerHTML = renderCorridorCards(corr, pName, fTime, bType, clk);
moreBtn.parentNode.removeChild(moreBtn);
};
}
slot.querySelectorAll('.bj-near-dchip').forEach(function (btn) {
btn.onclick = function () {
renderFallbackBox(slot, targetQ, Number(btn.getAttribute('data-hi') || 0), hits, store, mode, otherQ, dym);
};
});
var altEl = document.getElementById('bj-alt-route');
if (altEl && !altEl.querySelector('.bj-suggest-card') && (altEl.getAttribute('data-empty-fallback') === '1' || /No 1-change route found|No listed route/.test(altEl.textContent || ''))) altEl.remove();
if (window.__BJ_SEARCH_CACHE && location.hash.indexOf('#/search') === 0) {
var pg = slot.closest && slot.closest('#app, main, body');
if (pg) window.__BJ_SEARCH_CACHE[location.hash] = pg.innerHTML;
}
}
function resolveEmpty(container, q) {
var slot = container && container.querySelector ? container.querySelector('#bjNearFallback') : null;
if (!slot) return;
var f = String(q.from || '').trim(), t = String(q.to || '').trim(), s = String(q.stop || '').trim();
if (!f && !t && !s) return;
var candCount = typeof bjFindCandidateBuses === 'function'
? bjFindCandidateBuses
: function () { return [1]; };
var targetQ = '', mode = 'single', otherQ = '';
if (f && t) {
var fC = candCount(f).length, tC = candCount(t).length;
if (fC === 0 && tC > 0) { targetQ = f; mode = 'from'; otherQ = t; }
else if (tC === 0 && fC > 0) { targetQ = t; mode = 'to'; otherQ = f; }
else if (fC === 0 && tC === 0) { targetQ = f; mode = 'single'; otherQ = ''; }
else return;
} else {
targetQ = s || f || t;
mode = 'single';
}
if (!targetQ || targetQ.length < 2) return;
slot.innerHTML = '<div class="bj-near-loading"><span class="label-en">Checking nearest bus stands (&le; 4 km) for “' + escHtml(targetQ) + '”…</span><span class="label-bn">“' + escHtml(targetQ) + '”-এর কাছের বাস স্ট্যান্ড খোঁজা হচ্ছে…</span></div>';
loadStopPoints().then(function (store) {
var dym = didYouMeanStops(targetQ, store);
if (dym.length) {
if (!document.body.contains(slot)) return;
renderFallbackBox(slot, targetQ, 0, [], store, mode, otherQ, dym);
return;
}
return geocodeWB(targetQ).then(function (hits) {
if (!document.body.contains(slot)) return;
var sortedHits = sortHitsByOther(hits || [], store, otherQ);
renderFallbackBox(slot, targetQ, 0, sortedHits, store, mode, otherQ, []);
});
}).catch(function () {
if (slot) slot.innerHTML = '';
});
}
window.bjNearStop = {
loadStopPoints: loadStopPoints,
findNearestStops: findNearestStops,
findCorridorBuses: findCorridorBuses,
didYouMeanStops: didYouMeanStops,
geocodeWB: geocodeWB,
detectGps: detectGps,
resolveEmpty: resolveEmpty
};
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
})();;
(function () {
'use strict';
if (window.__bjAltRouteV1) return;
window.__bjAltRouteV1 = true;
if (typeof renderSearch !== 'function' || typeof BUSES === 'undefined') return;
var prevRender = renderSearch;
var hubCache = {};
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
if (typeof window !== 'undefined' && typeof window.requestAnimationFrame === 'function' && !window.__BJ_SYNC_SEARCH) {
await new Promise(function (r) { setTimeout(r, 0); });
if (location.hash !== curHash) return;
}
try { mount(el); } catch (e) {  }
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
document.addEventListener('click', function (e) {
var card = e.target && e.target.closest && e.target.closest('.result-item, .bus-row, .rc, .bus-card');
if (card && location.hash.indexOf('#/search') === 0) {
window.__BJ_SEARCH_SCROLL[location.hash] = window.scrollY || window.pageYOffset || 0;
}
}, { capture: true, passive: true });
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
function findAlt(from, to, now, maxWait, maxTotal) {
maxWait = maxWait || 90; maxTotal = maxTotal || 480;
var toBuses = (typeof bjFindCandidateBuses === 'function') ? bjFindCandidateBuses(to) : Object.values(BUSES);
var fromBuses = (typeof bjFindCandidateBuses === 'function') ? bjFindCandidateBuses(from) : Object.values(BUSES);
var i, b, p;
var hubCacheKey = slug(to);
var HC = hubCache[hubCacheKey];
if (!HC) {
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
var hubIndex = {};
for (i = 0; i < deliverers.length; i++) {
var d = deliverers[i];
var maxPos = (d.b.stoppages || []).length + 2;
for (p = 0; p <= maxPos; p++) {
if (p === (d.b.stoppages || []).length + 1) continue;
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
var best = {};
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
var perHub = {};
Object.keys(best).forEach(function (k) {
var o = best[k], hk = slug(o.hub);
if (!perHub[hk] || o.arrivalRel < perHub[hk].arrivalRel) perHub[hk] = o;
});
Object.keys(perHub).forEach(function (k) { options.push(perHub[k]); });
options.sort(function (x, y) { return x.arrivalRel - y.arrivalRel; });
return options.slice(0, 3);
}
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
})();;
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
})();;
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
})();
