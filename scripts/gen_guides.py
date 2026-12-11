#!/usr/bin/env python3
"""Generate BusJatri's dedicated Travel & Bus Stand Guides hub (/guides/) and 20 unique
well-researched editorial guides (bilingual EN/BN, mobile-first, AdSense-ready).

Also updates sitemap-extra.xml with clean /guides/ and /guides/<slug> URLs.
"""

import html
import json
import os
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from components.header import header_html
from components.footer import footer_html
from components.icons import svg_icon

BASE = "https://busjatri.in"
TODAY = date.today().isoformat()
OUT = ROOT / "guides"

HEAD_DARK = (
    '<script>(function(){try{var t=localStorage.getItem("bj-theme")||localStorage.getItem("seo-theme");'
    'if(t==="dark"||(!t&&window.matchMedia&&window.matchMedia("(prefers-color-scheme:dark)").matches))'
    'document.documentElement.setAttribute("data-theme","dark");}catch(e){}})();</script>\n'
)

GA4 = (
    '<!-- Google tag (gtag.js) - GA4 -->\n'
    '<script async src="https://www.googletagmanager.com/gtag/js?id=G-L4E3D1YX9X"></script>\n'
    "<script>\n"
    "  window.dataLayer = window.dataLayer || [];\n"
    "  function gtag(){dataLayer.push(arguments);}\n"
    "  try{\n"
    "    var _c=localStorage.getItem('bj-consent');\n"
    "    gtag('consent','default',{analytics_storage:_c==='accepted'?'granted':'denied',ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied'});\n"
    "    if(_c==='rejected')window['ga-disable-G-L4E3D1YX9X']=true;\n"
    "  }catch(e){}\n"
    "  gtag('js', new Date());\n"
    "  gtag('config', 'G-L4E3D1YX9X');\n"
    "</script>\n"
)


def esc(s):
    return html.escape(str(s or ""), quote=True)


GUIDES = [
    {
        "slug": "esplanade-babughat-bus-stand-guide",
        "icon": "🏛️",
        "tag_en": "Kolkata Terminals",
        "tag_bn": "কলকাতা টার্মিনাস",
        "title_en": "Esplanade (Dharmatala) & Babughat Bus Stand Boarding Guide",
        "title_bn": "এসপ্ল্যানেড (ধর্মতলা) ও বাবুঘাট বাস স্ট্যান্ড গাইড",
        "seo_title": "Esplanade & Babughat Bus Stand Guide — Boarding Bays & Metro | BusJatri",
        "desc": "Practical boarding guide for Esplanade Dharmatala and Babughat bus stands in Kolkata: Metro gates, SBSTC/NBSTC/WBTC bays, highway routes & commuter tips.",
        "summary_en": "Where SBSTC, NBSTC, WBTC and private coaches depart around Shaheed Minar, Rani Rashmoni Road and Babughat Strand Road — plus the quickest Metro exits.",
        "summary_bn": "শহীদ মিনার, রানি রাসমণি রোড ও বাবুঘাট স্ট্র্যান্ড রোড থেকে SBSTC, NBSTC, WBTC এবং বেসরকারি বাস ধরার সহজ নির্দেশিকা ও মেট্রো রুট।",
        "routes": [
            ("../bus-time-table/kolkata-to-digha", "Kolkata → Digha", "কলকাতা → দীঘা"),
            ("../bus-time-table/esplanade-to-durgapur", "Esplanade → Durgapur", "এসপ্ল্যানেড → দুর্গাপুর"),
            ("../bus-time-table/kolkata-to-haldia", "Kolkata → Haldia", "কলকাতা → হলদিয়া"),
            ("../bus-time-table/kolkata-to-siliguri", "Kolkata → Siliguri", "কলকাতা → শিলিগুড়ি"),
            ("../bus-time-table/buses-from-kolkata", "All Buses from Kolkata", "কলকাতা থেকে সব বাস"),
        ],
        "sections": [
            (
                "Two Adjoining Hubs — Which Stand Should You Walk To?",
                "দুটি সংলগ্ন টার্মিনাস — কোন বাসের জন্য কোথায় যাবেন?",
                "First-time passengers often confuse <strong>Esplanade (Dharmatala)</strong> with <strong>Babughat</strong> because they sit less than a 10-minute walk apart across Maidan. Use <strong>Esplanade (Shaheed Minar / L-20 / Rani Rashmoni Avenue bays)</strong> for most government corporation buses — SBSTC, NBSTC Rocket, and WBTC AC express shuttles to Digha, Burdwan, Durgapur, Asansol, Bakkhali, and Haldia. Walk toward <strong>Babughat (Strand Road beside Eden Gardens &amp; Outram Ghat)</strong> if you are boarding private night sleepers, North Bengal semi-sleepers, or interstate coaches.",
                "প্রথমবার আসা যাত্রীরা অনেক সময় <strong>এসপ্ল্যানেড (ধর্মতলা)</strong> ও <strong>বাবুঘাট</strong> গুলিয়ে ফেলেন। মনে রাখবেন: <strong>এসপ্ল্যানেড (শহীদ মিনার ও রানি রাসমণি রোড সংলগ্ন)</strong> হলো SBSTC, NBSTC এবং WBTC সরকারি এসি ও এক্সপ্রেস বাসের মূল কেন্দ্র (দীঘা, বর্ধমান, দুর্গাপুর, হলদিয়া, বকখালি)। অন্যদিকে প্রাইভেট নাইট স্লিপার, উত্তরবঙ্গ ভলভো ও আন্তঃরাজ্য বাসের বড় অংশ <strong>বাবুঘাট (স্ট্র্যান্ড রোড, ইডেন গার্ডেন্সের পাশে)</strong> থেকে ছাড়ে।",
            ),
            (
                "Nearest Metro Exits & Rail Connections",
                "নিকটতম মেট্রো গেট ও রেল যোগাযোগ",
                "<strong>Esplanade Metro Station</strong> sits directly on top of the Blue Line (Dakshineswar–Kavi Subhash) and Green Line interchange connecting Howrah Maidan and Sealdah. Taking the Shaheed Minar / Dorina Crossing exits puts you within 2–4 minutes of SBSTC reservation counters. From Howrah Railway Station, take the Green Line Metro (5–7 mins under the Hooghly) to Esplanade or hop a BBD Bag / Strand Road bus.",
                "<strong>এসপ্ল্যানেড মেট্রো স্টেশন</strong> ব্লু লাইন ও গ্রিন লাইন (হাওড়া ময়দান–সেক্টর ফাইভ) মেট্রোর সংযোগস্থল। শহীদ মিনার বা ডোরিনা ক্রসিং গেট দিয়ে বেরোলে ২–৪ মিনিটেই SBSTC ও WBTC কাউন্টারে পৌঁছানো যায়। হাওড়া স্টেশন থেকে গ্রিন লাইন মেট্রোতে মাত্র ৫–৭ মিনিটে এসপ্ল্যানেড আসা সম্ভব।",
            ),
            (
                "Peak Crowd Hours & Boarding Precautions",
                "ভিড়ের সময় ও যাত্রী সতর্কতা",
                "Friday evenings (5:00 PM–9:00 PM) and Saturday mornings (6:00 AM–8:30 AM) see long queues along Digha and North Bengal departure bays. Reach at least 25 minutes before departure, double-check the route board (especially whether an express stops at Santragachi or Kolaghat), and only purchase corporation tickets inside official SBSTC/NBSTC/WBTC booths or from uniformed conductors inside the bus.",
                "শুক্রবার সন্ধ্যা ও শনিবার ভোরের দিকে দীঘা ও উত্তরবঙ্গের বাসে সবচেয়ে বেশি ভিড় হয়। অন্তত ২৫ মিনিট আগে পৌঁছান এবং সরকারি বাসের টিকিট কেবল নির্দিষ্ট কাউন্টার বা বাসের ভেতরের কন্ডাক্টরের কাছ থেকেই কাটুন।",
            ),
        ],
        "faqs": [
            ("How far is Babughat from Esplanade Metro Station?", "Babughat Strand Road stand is about 700–900 metres west of Esplanade Metro Gate (8–12 minutes on foot across Eden Gardens side).", "এসপ্ল্যানেড মেট্রো থেকে বাবুঘাটের দূরত্ব কত?", "এসপ্ল্যানেড মেট্রো গেট থেকে হেঁটে প্রায় ৮–১২ মিনিট (প্রায় ৮০০ মিটার পশ্চিমে স্ট্র্যান্ড রোডের ধারে)।"),
            ("Do Kolkata to Digha buses leave from Esplanade?", "Yes, both SBSTC government buses and private morning/night AC coaches to Digha depart frequently from the Esplanade and Babughat bays.", "এসপ্ল্যানেড থেকে কি দীঘার বাস ছাড়ে?", "হ্যাঁ, SBSTC সরকারি এবং বহু প্রাইভেট এসি ও নন-এসি বাস এসপ্ল্যানেড ও বাবুঘাট থেকে ছাড়ে।"),
        ],
    },
    {
        "slug": "karunamoyee-salt-lake-bus-stand-guide",
        "icon": "🚇",
        "tag_en": "Salt Lake Hub",
        "tag_bn": "সল্টলেক হাব",
        "title_en": "Karunamoyee (Salt Lake) Central Bus Terminus & Metro Guide",
        "title_bn": "করুণাময়ী (সল্টলেক) সেন্ট্রাল বাস টার্মিনাস ও মেট্রো গাইড",
        "seo_title": "Karunamoyee Bus Stand Guide — Metro, Sector V & Express Routes | BusJatri",
        "desc": "Complete Karunamoyee Central Bus Terminus (Salt Lake) guide: Green Line Metro transfer, Sector V IT connections, Durgapur, Burdwan, Asansol & Digha buses.",
        "summary_en": "Why Salt Lake, New Town & Sector V commuters prefer Karunamoyee over downtown Kolkata — Metro interchange, SBSTC AC Volvo bays & peak-hour tips.",
        "summary_bn": "সল্টলেক, নিউটাউন ও সেক্টর ফাইভের যাত্রীরা কেন করুণাময়ী ব্যবহার করেন — মেট্রো সংযোগ, দুর্গাপুর-বর্ধমান-আসানসোল এসি বাস ও অফিস টাইম টিপস।",
        "routes": [
            ("../bus-time-table/karunamoyee-to-durgapur", "Karunamoyee → Durgapur", "করুণাময়ী → দুর্গাপুর"),
            ("../bus-time-table/karunamoyee-to-burdwan", "Karunamoyee → Burdwan", "করুণাময়ী → বর্ধমান"),
            ("../bus-time-table/karunamoyee-to-asansol", "Karunamoyee → Asansol", "করুণাময়ী → আসানসোল"),
            ("../bus-time-table/karunamoyee-to-digha", "Karunamoyee → Digha", "করুণাময়ী → দীঘা"),
            ("../bus-time-table/buses-from-karunamoyee", "All Buses from Karunamoyee", "করুণাময়ী থেকে সব বাস"),
        ],
        "sections": [
            (
                "Why Karunamoyee Beats Downtown Traffic for East Kolkata",
                "পূর্ব কলকাতা ও সল্টলেকের জন্য কেন করুণাময়ী সেরা",
                "Located next to Mayukh Bhavan in Salt Lake Sector II, <strong>Karunamoyee Central Bus Terminus (CSTC/SBSTC/NBSTC)</strong> lets eastern Kolkata, New Town, and Sector V passengers board highway coaches without battling central Esplanade traffic. North-bound and GT Road expresses exit quickly via Chingrighata/Ultadanga, Belghoria Expressway, and Bally Bridge onto NH-19.",
                "সল্টলেক সেক্টর-২-এর ময়ূখ ভবনের পাশে অবস্থিত <strong>করুণাময়ী সেন্ট্রাল বাস টার্মিনাস</strong> থেকে উঠলে সেন্ট্রাল কলকাতার যানজট এড়িয়ে সহজেই বেলঘরিয়া এক্সপ্রেসওয়ে হয়ে NH-19 ধরা যায়।",
            ),
            (
                "Green Line Metro & Sector V Connectivity",
                "গ্রিন লাইন মেট্রো ও সেক্টর ফাইভ যোগাযোগ",
                "<strong>Karunamoyee Metro Station</strong> on East–West Green Line opens right outside the bus terminal gates. Software professionals working in Webel More, College More, or New Town Action Area I can reach Karunamoyee within 10–15 minutes and step directly onto SBSTC Volvo, Burdwan, Durgapur, Asansol, Digha, or Siliguri expresses.",
                "টার্মিনাসের ঠিক বাইরেই ইস্ট-ওয়েস্ট গ্রিন লাইনের <strong>করুণাময়ী মেট্রো স্টেশন</strong> রয়েছে। সেক্টর ফাইভ, টেকনোপলিস বা শিয়ালদহ থেকে মাত্র ১০–১৫ মিনিটে পৌঁছে দুর্গাপুর, বর্ধমান, আসানসোল বা দীঘার বাস ধরা যায়।",
            ),
            (
                "Peak Office Rush & Advance Seat Booking",
                "অফিস টাইমের ভিড় ও অগ্রিম সিট বুকিং",
                "Every Friday evening (5:00 PM–8:30 PM) sees heavy weekend migration toward Burdwan, Durgapur, Asansol and Bankura, while Sunday nights bring high return arrivals from districts. Book SBSTC AC Volvo seats in advance on long weekends; on regular weekdays, non-AC express services run at steady intervals from early morning till night.",
                "প্রতি শুক্রবার সন্ধ্যা ৫টা থেকে রাত ৮:৩০ অবধি বর্ধমান, দুর্গাপুর ও আসানসোলের বাসে প্রচণ্ড ভিড় থাকে। ছুটির দিনে ভলভো এসি বাসের সিট আগে বুক করে রাখা নিরাপদ।",
            ),
        ],
        "faqs": [
            ("Can I walk from Karunamoyee Metro to Karunamoyee Bus Stand?", "Yes — the Karunamoyee Green Line Metro station sits right adjacent to the main bus terminal entrance (less than 2 minutes walk).", "করুণাময়ী মেট্রো থেকে বাস স্ট্যান্ড কতটা দূরে?", "মেট্রো স্টেশনের গেট থেকে মাত্র ১–২ মিনিট হাঁটা দূরত্বে করুণাময়ী সেন্ট্রাল বাস টার্মিনাস।"),
            ("Are there late-night buses from Karunamoyee?", "Selected express services toward Durgapur, Asansol and Siliguri depart in the evening/night window; verify exact night timings before arriving late.", "করুণাময়ী থেকে কি রাতের বাস মেলে?", "হ্যাঁ, দুর্গাপুর, আসানসোল ও শিলিগুড়ির কিছু সান্ধ্য ও রাতের এক্সপ্রেস বাস এখান থেকে ছাড়ে।"),
        ],
    },
    {
        "slug": "kolkata-to-digha-bus-travel-guide",
        "icon": "🏖️",
        "tag_en": "Coastal Corridor",
        "tag_bn": "উপকূলীয় রুট",
        "title_en": "Kolkata to Digha, Mandarmani & Contai Bus Travel Guide",
        "title_bn": "কলকাতা থেকে দীঘা, মন্দারমণি ও কাঁথি বাস ভ্রমণ গাইড",
        "seo_title": "Kolkata to Digha Bus Travel Guide — Timings, Stops & Return Tips | BusJatri",
        "desc": "Everything you need for travelling by bus from Kolkata, Barasat, Garia & Karunamoyee to Digha: Kolaghat halts, Old vs New Digha stops & weekend return strategy.",
        "summary_en": "Practical guide covering SBSTC & AC Volvo options, Esplanade vs Santragachi vs Barasat boarding, Kolaghat tea breaks, Mandarmani/Tajpur drop points, and Sunday returns.",
        "summary_bn": "এসপ্ল্যানেড, করুণাময়ী, গড়িয়া ও বারাসাত থেকে দীঘা যাওয়ার বাস, কোলাঘাট বিরতি, মন্দারমণি–তাজপুরের স্টপ এবং রবিবারে ফেরার কৌশল।",
        "routes": [
            ("../bus-time-table/kolkata-to-digha", "Kolkata → Digha", "কলকাতা → দীঘা"),
            ("../bus-time-table/digha-to-kolkata", "Digha → Kolkata", "দীঘা → কলকাতা"),
            ("../bus-time-table/barasat-to-digha", "Barasat → Digha", "বারাসাত → দীঘা"),
            ("../bus-time-table/garia-to-digha", "Garia → Digha", "গড়িয়া → দীঘা"),
            ("../bus-time-table/bankura-to-digha", "Bankura → Digha", "বাঁকুড়া → দীঘা"),
        ],
        "sections": [
            (
                "Choosing the Best Boarding Point Around Kolkata",
                "কলকাতার কোন প্রান্ত থেকে দীঘার বাস ধরবেন",
                "While <strong>Esplanade &amp; Babughat</strong> have the highest bus count, residents of North 24 Parganas and South Kolkata do not need to commute into central Dharmatala. Direct SBSTC and private coaches run from <strong>Barasat (via Airport &amp; Dunlop)</strong>, <strong>Habra</strong>, <strong>Karunamoyee (Salt Lake)</strong>, and <strong>Garia (EM Bypass)</strong>. Boarding at <strong>Santragachi</strong> saves roughly 35–45 minutes of city traffic.",
                "এসপ্ল্যানেড ছাড়াও উত্তর ২৪ পরগনার জন্য <strong>বারাসাত–এয়ারপোর্ট</strong>, হাবড়া, সল্টলেকের জন্য <strong>করুণাময়ী</strong> এবং দক্ষিণ কলকাতার জন্য <strong>গড়িয়া</strong> থেকে সরাসরি দীঘার বাস ছাড়ে।",
            ),
            (
                "Highway Stoppages, Kolaghat Halt & Beach Drops",
                "হাইওয়ে স্টপেজ, কোলাঘাট বিরতি ও সৈকত ড্রপ",
                "Most buses cross Vidyasagar Setu and Kona Expressway onto <strong>NH-16 (Bombay Road)</strong>, making a short tea/breakfast halt near <strong>Kolaghat</strong> before turning south via Nandakumar onto <strong>NH-116B</strong> through Contai (Kanthi). Going to <strong>Mandarmani</strong> or <strong>Tajpur</strong>? Ask the conductor to drop you at <strong>Chawlkhola</strong> or <strong>Balisai</strong> crossing for local trekkers/totos. In Digha, coaches halt at both <strong>Old Digha</strong> and <strong>New Digha</strong> stands.",
                "প্রায় সব বাস কোনা এক্সপ্রেসওয়ে ও NH-16 ধরে <strong>কোলাঘাট</strong>-এ চা-জলখাবারের বিরতি নিয়ে নন্দকুমার ও <strong>কাঁথি</strong> হয়ে যায়। <strong>মন্দারমণি</strong> বা <strong>তাজপুর</strong> যেতে চাইলে কন্ডাক্টরকে বলে <strong>চাউলখোলা</strong> বা <strong>বালিসাই</strong> মোড়ে নামুন।",
            ),
            (
                "Beating Sunday Return Crowds",
                "রবিবার ফেরার ভিড় এড়ানোর উপায়",
                "Between 12:30 PM and 4:30 PM on Sundays, NH-116B near Contai and Kolaghat Toll Plaza slows down considerably. Catching a morning 6:00 AM–9:30 AM return coach from New Digha gives smoother highway speeds, or pick an evening departure after 6:00 PM.",
                "রবিবার দুপুর ১২:৩০ থেকে বিকেল ৪:৩০ পর্যন্ত কাঁথি ও কোলাঘাট টোল প্লাজায় গাড়ির চাপ খুব বেশি থাকে; সকালের বাস বা সন্ধ্যা ৬টার পরের বাস তুলনামূলক স্বস্তিদায়ক।",
            ),
        ],
        "faqs": [
            ("Where should I get down for Mandarmani on a Kolkata–Digha bus?", "Get down at Chawlkhola junction (between Contai and Ramnagar); shared autos and trekkers run from Chawlkhola toward Mandarmani.", "মন্দারমণি যাওয়ার জন্য দীঘা বাসে কোথায় নামতে হয়?", "কাঁথির পরে চাউলখোলা মোড়ে নেমে অটো বা ট্রেকার করে মন্দারমণি যাওয়া যায়।"),
            ("How long does Kolkata to Digha take by bus?", "Typically 4.5 to 5.5 hours depending on Vidyasagar Setu / Kolaghat traffic and whether the service is a non-stop AC coach.", "বাসে কলকাতা থেকে দীঘা যেতে কতক্ষণ লাগে?", "সাধারণত ৪.৫ থেকে ৫.৫ ঘণ্টা সময় লাগে (যানজট ও বিরতির ওপর নির্ভর করে)।"),
        ],
    },
    {
        "slug": "howrah-santragachi-airport-bus-guide",
        "icon": "✈️",
        "tag_en": "Rail & Air Links",
        "tag_bn": "রেল ও এয়ারপোর্ট",
        "title_en": "Howrah Station, Santragachi & Kolkata Airport Bus Transfer Guide",
        "title_bn": "হাওড়া স্টেশন, সাঁতরাগাছি ও কলকাতা এয়ারপোর্ট বাস গাইড",
        "seo_title": "Howrah, Santragachi & Kolkata Airport (VS/AC) Bus Guide | BusJatri",
        "desc": "Seamless rail-to-bus and airport-to-city bus guide: Howrah Station bays, Santragachi NH-16 terminus, and WBTC VS/AC airport shuttles.",
        "summary_en": "How to transfer quickly between Howrah/Santragachi railway platforms, Kolkata Airport terminal gates, and WBTC AC / long-distance bus bays.",
        "summary_bn": "হাওড়া ও সাঁতরাগাছি রেল স্টেশন এবং কলকাতা বিমানবন্দর থেকে শহরের বিভিন্ন প্রান্ত ও দূরপাল্লার বাস ধরার সম্পূর্ণ গাইড।",
        "routes": [
            ("../bus-time-table/howrah-station-to-hiland-willow-picnic-park", "Howrah Station City Routes", "হাওড়া স্টেশন সিটি রুট"),
            ("../bus-time-table/buses-from-howrah-station", "All Buses from Howrah Station", "হাওড়া স্টেশন থেকে বাস"),
            ("../bus-time-table/buses-from-santragachi", "All Buses from Santragachi", "সাঁতরাগাছি থেকে বাস"),
            ("../bus-time-table/buses-from-airport", "All Buses from Airport", "এয়ারপোর্ট থেকে বাস"),
            ("../kolkata-city-bus-timetable", "Kolkata City Timetable", "কলকাতা সিটি টাইমটেবিল"),
        ],
        "sections": [
            (
                "Howrah Station — Railway-to-Bus Bay Orientation",
                "হাওড়া স্টেশন — ট্রেন থেকে নেমে কোথায় বাস পাবেন",
                "As soon as you exit Howrah Old or New Complex, follow signage toward the main bus terminus beside the Hooghly riverfront. WBTC AC shuttles (including airport <strong>VS-1 / VS-2</strong>, Esplanade, Salt Lake, and Garia services) line up along numbered lanes, while inter-district Hooghly, Arambagh, Amta, and Bankura buses board on the adjacent regional bays.",
                "হাওড়া স্টেশনের পুরনো বা নতুন কমপ্লেক্স থেকে বেরোলেই গঙ্গার পাড় বরাবর প্রধান বাস টার্মিনাস দেখা যায়। এখান থেকে বিমানবন্দর (VS সিরিজ), সল্টলেক, গড়িয়া, আরামবাগ ও হুগলির প্রচুর বাস ছাড়ে।",
            ),
            (
                "Santragachi Terminus — The Highway Shortcut",
                "সাঁতরাগাছি টার্মিনাস — হাইওয়ে শর্টকাট",
                "Positioned on Kona Expressway right off NH-16, <strong>Santragachi</strong> is a major pickup halt for Digha, Haldia, Kharagpur, and Medinipur buses as well as a fast feeder for South Eastern Railway passengers arriving on Santragachi/Shalimar bound trains.",
                "কোনা এক্সপ্রেসওয়ের ওপর <strong>সাঁতরাগাছি</strong> সাউথ ইস্টার্ন রেলওয়ে যাত্রীদের জন্য দারুণ পয়েন্ট; এখান থেকে সরাসরি দীঘা, হলদিয়া ও মেদিনীপুরগামী বাস ধরা যায়।",
            ),
            (
                "Kolkata Airport (CCU) WBTC VS & AC Bus Corridors",
                "কলকাতা এয়ারপোর্ট WBTC ভিএস ও এসি বাস রুট",
                "Outside the integrated terminal arrivals level, WBTC operates <strong>AC / VS airport coaches</strong> connecting New Town (Biswa Bangla Gate, Eco Space), Salt Lake (Karunamoyee, Sector V), Howrah Station, Esplanade, and Garia/Tollygunge via VIP Road &amp; EM Bypass. Passengers travelling northward toward Burdwan, Durgapur, or North Bengal can also reach Belghoria Expressway / Airport Gate 1 to catch passing expresses.",
                "বিমানবন্দরের অ্যারাইভাল গেটের বাইরে থেকেই নিউটাউন, সল্টলেক, হাওড়া, এসপ্ল্যানেড ও গড়িয়ার উদ্দেশ্যে WBTC-র এসি ও VS শাটল বাস ছাড়ে।",
            ),
        ],
        "faqs": [
            ("Are there direct buses from Kolkata Airport to Howrah Station?", "Yes — WBTC VS series and AC airport coaches run directly from Kolkata Airport Gate area toward Howrah Station via VIP Road, Ultadanga and Esplanade/MG Road.", "কলকাতা এয়ারপোর্ট থেকে কি হাওড়া স্টেশনের সরাসরি বাস আছে?", "হ্যাঁ, WBTC-র VS সিরিজ ও এসি বাস ভিআইপি রোড ও উল্টোডাঙ্গা হয়ে হাওড়া স্টেশনে যায়।"),
            ("Do long-distance Digha buses stop at Santragachi?", "Yes, many Kolkata–Digha, Haldia and Midnapore express coaches travel via Vidyasagar Setu and Kona Expressway past Santragachi.", "দীঘা বা হলদিয়ার বাস কি সাঁতরাগাছিতে দাঁড়ায়?", "হ্যাঁ, বিদ্যাসাগর সেতু ও কোনা এক্সপ্রেসওয়ে হয়ে যাওয়া বেশিরভাগ বাসই সাঁতরাগাছি হয়ে যায়।"),
        ],
    },
    {
        "slug": "siliguri-tenzing-norgay-north-bengal-guide",
        "icon": "⛰️",
        "tag_en": "North Bengal & Hills",
        "tag_bn": "উত্তরবঙ্গ ও পাহাড়",
        "title_en": "Siliguri Tenzing Norgay Terminus (TNCBT), Dooars & Hills Bus Guide",
        "title_bn": "শিলিগুড়ি তেনজিং নোরগে টার্মিনাস (TNCBT), ডুয়ার্স ও পাহাড় বাস গাইড",
        "seo_title": "Siliguri TNCBT & North Bengal Bus Guide — NBSTC, Dooars & Hills | BusJatri",
        "desc": "Essential Siliguri bus hub guide: TNCBT vs Junction vs NJP transfers, Cooch Behar/Alipurduar NBSTC expresses, Darjeeling/Kalimpong hill routes & Kolkata Volvos.",
        "summary_en": "Navigating Siliguri's Tenzing Norgay Bus Terminus, Siliguri Junction hill stands, NJP railway links, Dooars NH-17 buses, and overnight NH-12 Kolkata sleepers.",
        "summary_bn": "শিলিগুড়ি TNCBT ও জংশন স্ট্যান্ডের পার্থক্য, এনজেপি থেকে যাতায়াত, কোচবিহার–ডুয়ার্স রুট, দার্জিলিং–কালিম্পং পাহাড়ি পথ ও কলকাতা ভলভো গাইড।",
        "routes": [
            ("../bus-time-table/cooch-behar-to-siliguri", "Cooch Behar → Siliguri", "কোচবিহার → শিলিগুড়ি"),
            ("../bus-time-table/siliguri-to-cooch-behar", "Siliguri → Cooch Behar", "শিলিগুড়ি → কোচবিহার"),
            ("../bus-time-table/siliguri-to-darjeeling", "Siliguri → Darjeeling", "শিলিগুড়ি → দার্জিলিং"),
            ("../bus-time-table/siliguri-to-jalpaiguri", "Siliguri → Jalpaiguri", "শিলিগুড়ি → জলপাইগুড়ি"),
            ("../bus-time-table/buses-from-siliguri", "All Buses from Siliguri", "শিলিগুড়ি থেকে সব বাস"),
        ],
        "sections": [
            (
                "TNCBT vs Siliguri Junction vs NJP — Where to Board",
                "TNCBT, শিলিগুড়ি জংশন ও এনজেপি — কোনটার কী ভূমিকা",
                "<strong>Tenzing Norgay Central Bus Terminus (TNCBT)</strong> on Hill Cart Road handles all major plain-land and intercity services: NBSTC Rocket &amp; express buses to Cooch Behar, Alipurduar, Jalpaiguri, Malda, Balurghat, Raiganj, and overnight Volvos to Kolkata. Adjacent <strong>Siliguri Junction</strong> stands host mountain buses &amp; shared Sumos climbing NH-110 to Darjeeling/Kurseong or NH-10 to Kalimpong &amp; Gangtok. Passengers disembarking at <strong>New Jalpaiguri (NJP)</strong> take a 15–20 minute e-rickshaw/auto across Darjeeling More or Sevoke Road to TNCBT.",
                "<strong>তেনজিং নোরগে টার্মিনাস (TNCBT)</strong> থেকে কোচবিহার, আলিপুরদুয়ার, মালদা, রায়গঞ্জ ও কলকাতার বাস ছাড়ে। <strong>শিলিগুড়ি জংশন</strong> এলাকা পাহাড়ি রুটের (দার্জিলিং, কার্শিয়াং, কালিম্পং) কেন্দ্র। <strong>এনজেপি</strong> স্টেশন থেকে ১৫–২০ মিনিটেই অটো/টোটোতে TNCBT আসা যায়।",
            ),
            (
                "Dooars Highway vs Fulbari Bypass Timing Difference",
                "ডুয়ার্স হাইওয়ে বনাম ফুলবাড়ি বাইপাস রুট",
                "Buses heading toward Jalpaiguri, Mainaguri, Dhupguri, Falakata, Alipurduar and Cooch Behar use either the faster <strong>Fulbari–Ghoshpukur–NH-27 corridor</strong> or pass via <strong>Sevoke &amp; Malbazar (NH-17)</strong> through forest stretches. Always confirm the via-alignment if you are alighting in Malbazar, Chalsa, or Madarihat.",
                "কোচবিহার বা আলিপুরদুয়ারগামী বাস দুটি পথে চলে: দ্রুতগতির <strong>ফুলবাড়ি বাইপাস</strong> অথবা বনাঞ্চলঘেরা <strong>সেবক–মালবাজার (ডুয়ার্স NH-17)</strong> রুট। ডুয়ার্সের মাঝের স্টপ হলে কোন রুট দেখে উঠুন।",
            ),
            (
                "Hill Travel & NH-12 Night Coach Tips",
                "পাহাড়ি পথ ও রাতের কলকাতা বাসের পরামর্শ",
                "During monsoon months (June–September) or winter fog (December–January), hill road schedules along NH-110 and NH-10 can shift due to visibility or maintenance blocks. For Kolkata night sleepers leaving TNCBT between 6:00 PM and 9:30 PM, carry warm clothing inside the cabin as AC coaches stay chilly overnight.",
                "বর্ষা ও শীতের কুয়াশায় পাহাড়ি রাস্তার সময় কিছুটা বদলাতে পারে। রাতের কলকাতাগামী এসি স্লিপার বাসে ওঠার সময় সাথে হালকা চাদর বা জ্যাকেট রাখা ভালো।",
            ),
        ],
        "faqs": [
            ("How do I go from NJP Station to Tenzing Norgay Bus Terminus?", "Auto-rickshaws and e-rickshaws operate round the clock outside NJP Station toward Junction / TNCBT (around 5–6 km, 15–25 minutes depending on Hill Cart Road traffic).", "এনজেপি স্টেশন থেকে TNCBT বাস টার্মিনাস কীভাবে যাব?", "এনজেপি স্টেশনের বাইরে থেকেই সারাদিন-রাত অটো ও টোটো মেলে (প্রায় ৫–৬ কিমি, ১৫–২৫ মিনিট)।"),
            ("Do NBSTC buses run directly from Siliguri to Cooch Behar and Malda?", "Yes, NBSTC operates frequent daily services from Siliguri TNCBT to Cooch Behar, Alipurduar, Jalpaiguri, Raiganj, Balurghat and Malda.", "শিলিগুড়ি TNCBT থেকে কি কোচবিহার ও মালদার NBSTC বাস ছাড়ে?", "হ্যাঁ, প্রতিদিন সকাল থেকে সন্ধ্যা পর্যন্ত নিয়মিত NBSTC ও বেসরকারি বাস চলে।"),
        ],
    },
    {
        "slug": "durgapur-asansol-burdwan-gt-road-guide",
        "icon": "🛣️",
        "tag_en": "NH-19 Industrial Belt",
        "tag_bn": "NH-19 শিল্পাঞ্চল",
        "title_en": "Burdwan (Nawabhat / Alisha), Durgapur & Asansol NH-19 Bus Guide",
        "title_bn": "বর্ধমান (নবাহাট / আলিশা), দুর্গাপুর ও আসানসোল বাস গাইড",
        "seo_title": "Burdwan, Durgapur & Asansol Bus Stand Guide (NH-19 GT Road) | BusJatri",
        "desc": "Essential guide to Burdwan Nawabhat vs Alisha stands, Durgapur City Centre vs Station vs Benachity stops, and Asansol NH-19 bus routes.",
        "summary_en": "Stop waiting at the wrong stand in Burdwan or Durgapur — clear guide to Nawabhat, Alisha, City Centre, Benachity/Prantika, and Asansol City Stand.",
        "summary_bn": "বর্ধমান নবাহাট বনাম আলিশা এবং দুর্গাপুর সিটি সেন্টার বনাম স্টেশন ও বেনাচিটি — কোন স্ট্যান্ড থেকে কোন জেলার বাস ছাড়ে তার স্পষ্ট নির্দেশিকা।",
        "routes": [
            ("../bus-time-table/durgapur-to-kolkata", "Durgapur → Kolkata", "দুর্গাপুর → কলকাতা"),
            ("../bus-time-table/burdwan-to-kolkata", "Burdwan → Kolkata", "বর্ধমান → কলকাতা"),
            ("../bus-time-table/asansol-to-kolkata", "Asansol → Kolkata", "আসানসোল → কলকাতা"),
            ("../bus-time-table/barddhaman-nawabhat-bus-stand-to-berhampore", "Nawabhat → Berhampore", "নবাহাট → বহরমপুর"),
            ("../bus-time-table/krishnanagar-to-benachity", "Krishnanagar → Benachity", "কৃষ্ণনগর → বেনাচিটি"),
        ],
        "sections": [
            (
                "Burdwan: Nawabhat vs Alisha — Never Confuse the Two Stands",
                "বর্ধমান: নবাহাট বনাম আলিশা — দুটি আলাদা স্ট্যান্ডের পার্থক্য",
                "Burdwan operates two separate highway terminals miles apart: <strong>Nawabhat Bus Stand</strong> (north side) serves Suri, Bolpur, Rampurhat, Katwa, Berhampore, Nabadwip and Bankura routes, whereas <strong>Alisha / Ullhas More Bus Stand</strong> (along NH-19) handles Kolkata, Karunamoyee, Durgapur, Panskura and Arambagh express services. Always check which stand your timetable specifies before taking an auto from Burdwan Railway Station.",
                "বর্ধমানে দুটি প্রধান স্ট্যান্ড সম্পূর্ণ আলাদা দিকে অবস্থিত: উত্তর দিকের <strong>নবাহাট স্ট্যান্ড</strong> থেকে সিউড়ি, বোলপুর, বহরমপুর, কাটোয়া ও বাঁকুড়ার বাস ছাড়ে, আর NH-19 সংলগ্ন <strong>আলিশা/উল্লাস মোড়</strong> হলো কলকাতা, করুণাময়ী, দুর্গাপুর ও পাঁশকুড়ার কেন্দ্র।",
            ),
            (
                "Durgapur: City Centre vs Prantika/Benachity vs Railway Station",
                "দুর্গাপুর: সিটি সেন্টার বনাম প্রান্তিকা/বেনাচিটি বনাম স্টেশন",
                "<strong>Durgapur City Centre / Gandhi More</strong> is the primary SBSTC depot &amp; AC Volvo bay for Kolkata, Karunamoyee, Burdwan and Siliguri. <strong>Benachity / Prantika</strong> is key for Katwa, Nabadwip, Krishnanagar, and Suri buses, while <strong>Durgapur Railway Station Stand</strong> handles frequent Damodar Barrage shuttles to Barjora, Beliatore, Bankura, and Purulia.",
                "<strong>সিটি সেন্টার</strong> হলো কলকাতা ও করুণাময়ীগামী SBSTC ও ভলভো বাসের প্রধান ডিপো; <strong>বেনাচিটি/প্রান্তিকা</strong> থেকে কৃষ্ণনগর, নবদ্বীপ ও কাটোয়ার বাস ছাড়ে; আর <strong>দুর্গাপুর স্টেশন স্ট্যান্ড</strong> থেকে বাঁকুড়া ও বড়জোড়ার ঘন ঘন বাস মেলে।",
            ),
            (
                "Asansol & Raniganj Highway Pickups",
                "আসানসোল ও রানিগঞ্জ হাইওয়ে পয়েন্ট",
                "From Asansol City Bus Stand (GT Road), services branch west toward Chittaranjan, Dhanbad and Purulia, south across Raniganj Punjabi More toward Bankura, and east along NH-19 through Andal and Durgapur to Kolkata &amp; Nabadwip.",
                "আসানসোল সিটি স্ট্যান্ড থেকে একদিকে চিত্তরঞ্জন, ধানবাদ ও পুরুলিয়া এবং অন্যদিকে রানিগঞ্জ পঞ্জাবি মোড় হয়ে বাঁকুড়া, দুর্গাপুর ও কলকাতার বাস চলে।",
            ),
        ],
        "faqs": [
            ("Where do Berhampore and Suri buses leave from in Burdwan?", "Berhampore, Suri, Bolpur, Katwa and Kalna buses depart from Barddhaman Nawabhat Bus Stand, not Alisha.", "বর্ধমান থেকে বহরমপুর ও সিউড়ির বাস কোন স্ট্যান্ড থেকে ছাড়ে?", "বর্ধমান নবাহাট বাস স্ট্যান্ড থেকেই বহরমপুর, সিউড়ি, বোলপুর ও কাটোয়ার বাস ছাড়ে।"),
            ("Where do I catch Bankura buses in Durgapur?", "Walk right outside Durgapur Railway Station Bus Stand — frequent Bankura buses via Barjora and Beliatore operate throughout the day.", "দুর্গাপুরে বাঁকুড়া যাওয়ার বাস কোথায় পাব?", "দুর্গাপুর রেল স্টেশনের বাইরের বাস স্ট্যান্ড থেকেই বড়জোড়া–বেলিয়াতোড় হয়ে বাঁকুড়ার ঘন ঘন বাস ছাড়ে।"),
        ],
    },
    {
        "slug": "bankura-purulia-jangalmahal-bus-guide",
        "icon": "🌳",
        "tag_en": "Rarh & Jangalmahal",
        "tag_bn": "রাঢ় ও জঙ্গলমহল",
        "title_en": "Bankura, Bishnupur, Purulia & Jangalmahal Bus Travel Guide",
        "title_bn": "বাঁকুড়া, বিষ্ণুপুর, পুরুলিয়া ও জঙ্গলমহল বাস ভ্রমণ গাইড",
        "seo_title": "Bankura, Purulia & Jangalmahal Bus Travel Guide | BusJatri",
        "desc": "Travel guide for Bankura Gobindanagar, Bishnupur, Khatra (Mukutmanipur), Jhargram & Purulia buses: SH-2/SH-9 corridors, Ajodhya Hills & Digha routes.",
        "summary_en": "Practical bus guide across Rarh Bengal & Jangalmahal: Mukutmanipur via Khatra, Bishnupur terracotta circuit, Ajodhya Hills, Jhargram, Durgapur rail transfers & Digha coaches.",
        "summary_bn": "বাঁকুড়া গোবিন্দনগর, খাতড়া (মুকুটমণিপুর), বিষ্ণুপুর, পুরুলিয়া (অযোধ্যা পাহাড়) ও ঝাড়গ্রাম রুটের যাত্রীদের জন্য সম্পূর্ণ বাস ও রুট গাইড।",
        "routes": [
            ("../bus-time-table/bankura-to-durgapur-station", "Bankura → Durgapur Station", "বাঁকুড়া → দুর্গাপুর স্টেশন"),
            ("../bus-time-table/bankura-to-digha", "Bankura → Digha", "বাঁকুড়া → দীঘা"),
            ("../bus-time-table/bankura-to-jhargram", "Bankura → Jhargram", "বাঁকুড়া → ঝাড়গ্রাম"),
            ("../bus-time-table/bankura-to-tarkeshwar", "Bankura → Tarkeshwar", "বাঁকুড়া → তারকেশ্বর"),
            ("../bus-time-table/purulia-to-kolkata", "Purulia → Kolkata", "পুরুলিয়া → কলকাতা"),
        ],
        "sections": [
            (
                "Bankura Gobindanagar — Central Hub of Western Bengal",
                "বাঁকুড়া গোবিন্দনগর — পশ্চিম বাংলার প্রধান কেন্দ্র",
                "Most long-distance and district buses in Bankura operate from <strong>Gobindanagar Central Bus Stand</strong> (with frequent bypass/Satighat pickups). From here, commuters reach <strong>Durgapur Railway Station</strong> in ~75–90 mins across Barjora &amp; Beliatore for faster Howrah rail connections, or catch direct SBSTC/private expresses to Kolkata via Bishnupur &amp; Arambagh.",
                "বাঁকুড়ার প্রায় সব জেলা ও দূরপাল্লার বাস <strong>গোবিন্দনগর সেন্ট্রাল বাস স্ট্যান্ড</strong> থেকে ছাড়ে। দ্রুত কলকাতা যেতে অনেকেই এখান থেকে দেড় ঘণ্টার বাসে দুর্গাপুর স্টেশন গিয়ে ট্রেন ধরেন অথবা বিষ্ণুপুর–আরামবাগ হয়ে সরাসরি কলকাতার বাস নেন।",
            ),
            (
                "Tourism Links: Mukutmanipur, Bishnupur & Ajodhya Hills",
                "ভ্রমণ সংযোগ: মুকুটমণিপুর, বিষ্ণুপুর ও অযোধ্যা পাহাড়",
                "Travelling to <strong>Mukutmanipur Dam</strong>? Board any Bankura–Khatra or Bankura–Jhilimili/Ranibandh bus up to Khatra Stand (~1.5 hours), followed by a 15-minute auto to the dam. Heritage visitors to <strong>Bishnupur</strong> get near-continuous services along SH-2. For <strong>Purulia / Ajodhya Hills</strong>, use Purulia Central Terminus or Manbazar/Baghmundi routes before late afternoon.",
                "<strong>মুকুটমণিপুর</strong> যেতে বাঁকুড়া থেকে খাতড়াগামী বাসে উঠে খাতড়া স্ট্যান্ডে নামুন (প্রায় দেড় ঘণ্টা), সেখান থেকে ১৫ মিনিটে ড্যাম। <strong>বিষ্ণুপুর</strong> যাওয়ার বাস সারাদিন মেলে; আর <strong>অযোধ্যা পাহাড়</strong> যেতে পুরুলিয়া টার্মিনাস থেকে বাঘমুন্ডি/সীরকাবাদ রুটের বাস ধরুন।",
            ),
            (
                "Evening Frequency Alert in Jangalmahal Belts",
                "জঙ্গলমহল এলাকায় সন্ধ্যার বাস সতর্কতা",
                "While main trunk routes (Bankura–Durgapur, Asansol–Purulia, Purulia–Kolkata night buses) run till late, rural forest corridors toward Khatra, Sarenga, Bandwan, Manbazar, and Jhargram taper off sharply after 4:30 PM–5:30 PM. Plan day trips to board return buses by mid-afternoon.",
                "বাঁকুড়া–দুর্গাপুর বা পুরুলিয়া–কলকাতা রুটে রাত পর্যন্ত বাস থাকলেও খাতড়া, সারেঙ্গা, মানবাজার ও ঝাড়গ্রামের অভ্যন্তরীণ রুটে বিকেল ৪:৩০–৫:৩০-এর পর বাস কমে যায়। তাই ফেরার পরিকল্পনা দুপুরের মধ্যেই রাখা নিরাপদ।",
            ),
        ],
        "faqs": [
            ("How can I reach Mukutmanipur from Bankura by bus?", "Take a direct Bankura–Khatra or Bankura–Mukutmanipur bus from Gobindanagar Bus Stand to Khatra (approx. 48 km), then a short local auto to the reservoir.", "বাঁকুড়া থেকে বাসে মুকুটমণিপুর কীভাবে যাব?", "গোবিন্দনগর স্ট্যান্ড থেকে খাতড়া বা মুকুটমণিপুরগামী বাসে খাতড়া নেমে টোটো/অটোয় ড্যামে যাওয়া যায়।"),
            ("Are there direct buses from Bankura to Digha?", "Yes, direct Bankura services and Asansol/Durgapur through-coaches travel daily to Digha via Bishnupur, Midnapore, Kharagpur, Belda and Contai.", "বাঁকুড়া থেকে কি দীঘার সরাসরি বাস আছে?", "হ্যাঁ, প্রতিদিন বাঁকুড়া, দুর্গাপুর ও আসানসোল থেকে বিষ্ণুপুর–মেদিনীপুর–বেলদা–কাঁথি হয়ে দীঘার বাস চলে।"),
        ],
    },
    {
        "slug": "sbstc-nbstc-wbtc-bus-booking-guide",
        "icon": "🎫",
        "tag_en": "Booking & Rules",
        "tag_bn": "টিকিট ও নিয়মাবলী",
        "title_en": "West Bengal Bus Operators Guide: SBSTC, NBSTC, WBTC & Private Coaches",
        "title_bn": "পশ্চিমবঙ্গের বাস ও টিকিট গাইড: SBSTC, NBSTC, WBTC ও বেসরকারি কোচ",
        "seo_title": "WB Bus Guide: SBSTC, NBSTC, WBTC & Private AC Bus Differences | BusJatri",
        "desc": "Understand West Bengal bus types before travelling: SBSTC, NBSTC Rocket, WBTC/CSTC city & AC shuttles vs Private Volvo and rural stage-carriage buses.",
        "summary_en": "Clear comparison of South Bengal (SBSTC), North Bengal (NBSTC), Kolkata (WBTC/CSTC), and Private bus services — ticketing, luggage, concessions & timing rules.",
        "summary_bn": "দক্ষিণবঙ্গ (SBSTC), উত্তরবঙ্গ (NBSTC), কলকাতা (WBTC/CSTC) এবং বেসরকারি ভলভো/লাইন বাসের টিকিট, লাগেজ ও চলাচলের নিয়মাবলী।",
        "routes": [
            ("../bus-time-table/sbstc-buses", "All SBSTC Buses", "সব SBSTC বাস"),
            ("../bus-time-table/nbstc-buses", "All NBSTC Buses", "সব NBSTC বাস"),
            ("../bus-time-table/wbtc-buses", "All WBTC Buses", "সব WBTC বাস"),
            ("../bus-time-table/shyamoli-paribahan-buses", "Shyamoli Coaches", "শ্যামলী বাস"),
            ("../bus-time-table/volvo-ac-buses", "Volvo AC Buses", "ভলভো এসি বাস"),
        ],
        "sections": [
            (
                "1. State Corporations: SBSTC, NBSTC & WBTC",
                "১. সরকারি পরিবহন সংস্থা: SBSTC, NBSTC ও WBTC",
                "<strong>SBSTC (South Bengal State Transport Corporation)</strong> operates primary intercity expresses &amp; AC Volvos across Kolkata, Digha, Burdwan, Durgapur, Asansol, Bankura, Purulia and Midnapore. <strong>NBSTC (North Bengal State Transport)</strong> runs the north-south trunk network including Siliguri, Cooch Behar, Malda, Balurghat and Kolkata Rocket services. <strong>WBTC (incorporating CSTC)</strong> manages Kolkata metro/airport shuttles, AC city routes and short-range regional connects like Haldia or Habra.",
                "<strong>SBSTC</strong> মূলত দক্ষিণবঙ্গ (দীঘা, বর্ধমান, দুর্গাপুর, বাঁকুড়া, পুরুলিয়া), <strong>NBSTC</strong> উত্তরবঙ্গ ও রকেট বাস (শিলিগুড়ি, কোচবিহার, মালদা) এবং <strong>WBTC/CSTC</strong> কলকাতা সিটি, এয়ারপোর্ট ও হলদিয়া/বারাসাতের মতো কাছাকাছি রুটে চলে।",
            ),
            (
                "2. Advance Reservation vs Pay-Inside Boarding",
                "২. অগ্রিম বুকিং বনাম বাসের ভেতর টিকিট",
                "Most <strong>SBSTC/NBSTC AC Volvo</strong> and overnight North Bengal / Digha long-distance coaches allow advance counter or online seat booking through official transport portals. By contrast, ordinary state buses, intra-city WBTC/CSTC shuttles, and district private line buses issue tickets onboard via the conductor immediately after boarding.",
                "দূরপাল্লার এসি ভলভো ও রাতের SBSTC/NBSTC বাসের টিকিট সরকারি পোর্টাল বা টার্মিনাস কাউন্টার থেকে আগে বুক করা যায়। তবে লোকাল এক্সপ্রেস, সিটি বাস ও সাধারণ জেলা বাসে বাসে ওঠার পর কন্ডাক্টরের কাছ থেকেই টিকিট কাটতে হয়।",
            ),
            (
                "3. Luggage, Stoppage & Holiday Timing Etiquette",
                "৩. লাগেজ, স্টপেজ ও ছুটির দিনের সতর্কতা",
                "Stage-carriage private buses stop frequently along district markets and take slightly longer than limited-stop SBSTC/NBSTC expresses, though they cover interior village halts express buses skip. During Durga Puja, Gangasagar Mela, and long weekends, always confirm return departure bays at the destination stand upon arrival.",
                "বেসরকারি লাইন বাস সাধারণত গ্রামীণ ও বাজার স্টপেজে থামে, অন্যদিকে সরকারি এক্সপ্রেস ও ভলভো কম স্টপেজে দ্রুত চলে। দুর্গাপূজা বা ছুটির দিনে গন্তব্যে পৌঁছেই ফেরার বাসের সময় ও প্ল্যাটফর্ম জেনে নেবেন।",
            ),
        ],
        "faqs": [
            ("Do Kolkata city buses like CSTC S-9A require advance booking?", "No — Kolkata intra-city WBTC/CSTC and private stage buses require no advance booking; buy tickets from the conductor onboard.", "কলকাতার CSTC বা সিটি বাসে কি আগে থেকে টিকিট কাটতে হয়?", "না, কলকাতা সিটি বাসে কোনো অগ্রিম বুকিং লাগে না; বাসে উঠে কন্ডাক্টরের কাছ থেকেই টিকিট পাওয়া যায়।"),
            ("How do I book official SBSTC or NBSTC tickets?", "Use the respective official state corporation booking counters at Esplanade, Karunamoyee, TNCBT, Durgapur, or their official websites (sbstconline.co.in / nbstc.in).", "সরকারি SBSTC বা NBSTC বাসের টিকিট কীভাবে বুক করব?", "টার্মিনাস কাউন্টার অথবা অফিসিয়াল ওয়েবসাইট (sbstconline.co.in / nbstc.in) থেকে বুক করা যায়।"),
        ],
    },
    {
        "slug": "bankura-gobindanagar-bus-stand-guide",
        "icon": "🚌",
        "tag_en": "Bankura Stand",
        "tag_bn": "বাঁকুড়া স্ট্যান্ড",
        "title_en": "Bankura (Gobindanagar Central & Machantala) Bus Stand Guide",
        "title_bn": "বাঁকুড়া (গোবিন্দনগর সেন্ট্রাল ও মাচানতলা) বাস স্ট্যান্ড গাইড",
        "seo_title": "Bankura Gobindanagar Bus Stand Guide — Routes & Tips | BusJatri",
        "desc": "Practical boarding guide for Bankura Gobindanagar Central Bus Stand & Machantala crossing: SBSTC bays, Durgapur–Kolkata AC links, Digha & Purulia corridors.",
        "summary_en": "Where SBSTC expresses, private Durgapur shuttles, and Khatra–Mukutmanipur mofussil buses depart in Bankura town — Gobindanagar Stand vs Machantala.",
        "summary_bn": "বাঁকুড়ার গোবিন্দনগর সেন্ট্রাল বাস স্ট্যান্ড বনাম মাচানতলা মোড়: কোথা থেকে কলকাতা, দুর্গাপুর, দীঘা, পুরুলিয়া ও খাতড়ার বাস ছাড়ে।",
        "routes": [
            ("../bus-time-table/buses-from-bankura", "All Buses from Bankura", "বাঁকুড়া থেকে সব বাস"),
            ("../bus-time-table/bankura-to-kolkata", "Bankura → Kolkata", "বাঁকুড়া → কলকাতা"),
            ("../bus-time-table/bankura-to-durgapur", "Bankura → Durgapur", "বাঁকুড়া → দুর্গাপুর"),
            ("../bus-time-table/bankura-to-digha", "Bankura → Digha", "বাঁকুড়া → দীঘা"),
            ("../bus-time-table/bankura-to-purulia", "Bankura → Purulia", "বাঁকুড়া → পুরুলিয়া"),
        ],
        "sections": [
            (
                "Gobindanagar Central Bus Stand vs Machantala Pickups",
                "গোবিন্দনগর সেন্ট্রাল স্ট্যান্ড বনাম মাচানতলা ও সতীঘাট",
                "Nearly all originating long-distance coaches, SBSTC expresses, and rural mofussil lines depart from <strong>Bankura Central Bus Terminus (Gobindanagar / Lalbazar side)</strong> along NH-60. Passengers boarding Durgapur or Asansol transit expresses also wait near <strong>Satighat / Onda</strong> bypass points, whereas town commuters heading to Bishnupur or Khatra frequently board around <strong>Machantala / School Danga</strong> once buses pull out of the main terminus bays.",
                "বাঁকুড়া শহরের <strong>গোবিন্দনগর সেন্ট্রাল বাস স্ট্যান্ড</strong> থেকেই প্রায় সব দূরপাল্লার SBSTC এক্সপ্রেস, কলকাতা, দীঘা ও গ্রামীণ লাইনের বাস ছাড়ে। দুর্গাপুর ও আসানসোলগামী যাত্রীরা সতীঘাট দিকের বাইপাস পয়েন্টেও বাস পান, আর বিষ্ণুপুর বা খাতড়ার লোকাল বাস মাচানতলা ও স্কুলডাঙ্গা হয়ে বেরোয়।",
            ),
            (
                "Key Corridors & Rail Transfer from Bankura Junction",
                "প্রধান বাস রুট ও বাঁকুড়া জংশন সংযোগ",
                "<strong>Bankura Railway Junction</strong> sits roughly 2.5–3 km from Gobindanagar Bus Stand (10 minutes via e-rickshaw / toto). Early morning travelers connect via Bankura–Mejia–Raniganj–Durgapur for GT Road steel-city jobs, while coastal expresses run south via Bishnupur, Joypur, Arambagh or Garhbeta–Midnapore toward Kharagpur and Digha. Afternoon private coaches also fan out toward Khatra, Ranibandh, Taldangra and Purulia.",
                "<strong>বাঁকুড়া রেল জংশন</strong> থেকে গোবিন্দনগর বাস স্ট্যান্ড টোটো বা অটোয় মাত্র ১০ মিনিটের পথ। ভোর থেকেই মেজিয়া–রানিগঞ্জ হয়ে দুর্গাপুর, বিষ্ণুপুর–আরামবাগ হয়ে কলকাতা, এবং গড়বেতা–মেদিনীপুর–বেলদা হয়ে দীঘার বাস চালু হয়ে যায়।",
            ),
            (
                "Summer Heat, Counter Etiquette & Weekend Return Buffers",
                "গরমে ভ্রমণ, কাউন্টার ও ফেরার বাসের সময়",
                "Rarh-Bengal summers push midday temperatures past 42°C, making morning departures (5:00 AM–8:30 AM) and late-evening express windows heavily preferred. For SBSTC AC/Non-AC Digha or Esplanade runs, confirm seat numbers at the Gobindanagar depot enquiry window 20 minutes early, as intermediate stops like Beliatore and Sonamukhi fill quickly during holidays.",
                "রাঢ় বাংলার তীব্র গরমে সকাল ৫টা থেকে সাড়ে ৮টার বাসে সবচেয়ে বেশি ভিড় থাকে। দীঘা বা কলকাতার SBSTC বাসের জন্য অন্তত ২০ মিনিট আগে গোবিন্দনগর ডিপো কাউন্টারে আসন নিশ্চিত করে নিন।",
            ),
        ],
        "faqs": [
            ("How far is Gobindanagar Bus Stand from Bankura Railway Station?", "About 2.5–3 km (around 8–12 minutes by e-rickshaw/auto across Machantala).", "বাঁকুড়া স্টেশন থেকে গোবিন্দনগর বাস স্ট্যান্ড কত দূর?", "প্রায় ২.৫–৩ কিমি; স্টেশন থেকে টোটো বা অটোয় ৮–১২ মিনিটে মাচানতলা হয়ে স্ট্যান্ডে পৌঁছানো যায়।"),
            ("Do Durgapur buses leave frequently from Bankura?", "Yes, high-frequency private expresses and SBSTC shuttles run every 15–25 minutes throughout the day via Barjora and Mejia.", "বাঁকুড়া থেকে দুর্গাপুরের বাস কত ঘন ঘন পাওয়া যায়?", "সারা দিন বড়জোড়া ও মেজিয়া হয়ে প্রতি ১৫–২৫ মিনিট অন্তর দুর্গাপুরের সরকারি ও বেসরকারি বাস চলে।"),
        ],
    },
    {
        "slug": "midnapore-kharagpur-bus-stand-guide",
        "icon": "🚉",
        "tag_en": "Midnapore & KGP",
        "tag_bn": "মেদিনীপুর ও খড়্গপুর",
        "title_en": "Midnapore Central & Kharagpur Chowrangi Bus Stand Guide",
        "title_bn": "মেদিনীপুর সেন্ট্রাল ও খড়্গপুর চৌরঙ্গী বাস স্ট্যান্ড গাইড",
        "seo_title": "Midnapore & Kharagpur Bus Stand Guide — NH-16 & Routes | BusJatri",
        "desc": "Boarding guide for Midnapore Central Bus Stand, Keranitola & Kharagpur Chowrangi NH-16 junction: Jhargram, Digha, Bankura, Garhbeta & Kolkata connections.",
        "summary_en": "How Midnapore Central Stand, Keranitola, and Kharagpur Chowrangi (NH-16) split district mofussil buses from long-distance coastal and Kolkata express coaches.",
        "summary_bn": "মেদিনীপুর সেন্ট্রাল বাস স্ট্যান্ড, কেরানিতলা ও খড়্গপুর চৌরঙ্গী মোড় (NH-16) থেকে ঝাড়গ্রাম, দীঘা, বাঁকুড়া ও কলকাতার বাস ধরার সম্পূর্ণ গাইড।",
        "routes": [
            ("../bus-time-table/buses-from-midnapore", "All Buses from Midnapore", "মেদিনীপুর থেকে সব বাস"),
            ("../bus-time-table/buses-from-midnapore-central-bus-stand", "Midnapore Central Stand", "মেদিনীপুর সেন্ট্রাল স্ট্যান্ড"),
            ("../bus-time-table/bankura-to-midnapore", "Bankura → Midnapore", "বাঁকুড়া → মেদিনীপুর"),
            ("../bus-time-table/buses-from-kharagpur", "All Buses from Kharagpur", "খড়্গপুর থেকে সব বাস"),
            ("../bus-time-table/kharagpur-to-kolkata", "Kharagpur → Kolkata", "খড়্গপুর → কলকাতা"),
        ],
        "sections": [
            (
                "Midnapore Central Terminus & Keranitola Pickups",
                "মেদিনীপুর সেন্ট্রাল স্ট্যান্ড বনাম কেরানিতলা মোড়",
                "Paschim Medinipur's <strong>Midnapore Central Bus Stand</strong> near LIC More acts as the origin terminal for district routes fanning across Keshpur, Chandrakona, Garhbeta, Salboni, Sabang, and Jhargram alongside SBSTC expresses toward Bankura and Digha. City commuters often board outgoing buses at <strong>Keranitola</strong> or <strong>Dharma</strong> along the highway exit toward Kharagpur.",
                "<strong>মেদিনীপুর সেন্ট্রাল বাস স্ট্যান্ড</strong> থেকে কেশপুর, চন্দ্রকোনা, গড়বেতা, শালবনি ও ঝাড়গ্রামের লোকাল বাস এবং বাঁকুড়া–দীঘার এক্সপ্রেস ছাড়ে। খড়্গপুর বা হাইওয়েমুখী যাত্রীদের অনেকে কেরানিতলা ও ধর্মায় বাস ধরেন।",
            ),
            (
                "Kharagpur Chowrangi & Station Highway Interchange",
                "খড়্গপুর চৌরঙ্গী (NH-16) ও রেল স্টেশন সংযোগ",
                "Ten kilometres south across the Kasai bridge lies <strong>Kharagpur Chowrangi</strong> on NH-16 — one of South Bengal's busiest expressway junctions. Here long-distance coaches between Kolkata, Durgapur, Asansol, Balasore, Jhargram and Belda–Digha stop without entering deep into town lanes. Passengers arriving by South Eastern Railway at <strong>Kharagpur Junction</strong> take autos via Kaushallya or Inda directly to Chowrangi in under 10 minutes.",
                "খড়্গপুরের <strong>চৌরঙ্গী মোড় (NH-16)</strong> দক্ষিণবঙ্গের অন্যতম বড় হাইওয়ে জংশন। কলকাতা, দুর্গাপুর, ঝাড়গ্রাম, বেলদা ও ওড়িশা-সীমান্তের প্রায় সব এক্সপ্রেস কোচ চৌরঙ্গী হয়ে যায়। খড়্গপুর স্টেশন থেকে ১০ মিনিটেই চৌরঙ্গী মোড়ে আসা যায়।",
            ),
            (
                "Jangalmahal Rural Lines & Highway Timing Advice",
                "জঙ্গলমহলের গ্রামীণ রুট ও হাইওয়ে টিপস",
                "Interior block routes to Lalgarh, Silda, Belpahari, Goaltore, and Nayagram predominantly operate between <strong>6:00 AM and 4:30 PM</strong>, thinning out sharply after dusk. Keep extra buffer between Kharagpur local train arrivals and late-evening return trips toward Medinipur town as NH-16 freight trucks pick up speed after 8:00 PM.",
                "লালগড়, সিলদা, বেলপাহাড়ি বা গোয়ালতোড়ের মতো জঙ্গলমহল ও গ্রামীণ রুটের বাস মূলত ভোর ৬টা থেকে বিকেল সাড়ে ৪টের মধ্যে চলে; সন্ধ্যার পর সংখ্যা কমে যায়।",
            ),
        ],
        "faqs": [
            ("Where do Kolkata buses stop in Kharagpur?", "Most Kolkata–Kharagpur–Jhargram/Belda expresses stop directly at Chowrangi NH-16 crossing and Kaushallya/Inda bypass points.", "খড়্গপুরে কলকাতাগামী বাস কোথায় দাঁড়ায়?", "বেশিরভাগ এক্সপ্রেস বাস খড়্গপুর চৌরঙ্গী (NH-16) এবং ইন্দা/কৌশল্যা মোড়ে দাঁড়ায়।"),
            ("How long does Midnapore to Digha take by bus?", "Typically 3.5 to 4.5 hours via Kharagpur Bypass, Belda, Egra and Contai depending on halts.", "মেদিনীপুর থেকে বাসে দীঘা যেতে কত সময় লাগে?", "বেলদা, এগরা ও কাঁথি হয়ে যেতে সাধারণত ৩.৫ থেকে ৪.৫ ঘণ্টা সময় লাগে।"),
        ],
    },
    {
        "slug": "haldia-contai-purba-medinipur-bus-guide",
        "icon": "⚓",
        "tag_en": "Haldia & Contai",
        "tag_bn": "হলদিয়া ও কাঁথি",
        "title_en": "Haldia (Durgachak / Ranichak) & Contai (Kanthi) Bus Stand Guide",
        "title_bn": "হলদিয়া (দুর্গাচক / রানীচক) ও কাঁথি সেন্ট্রাল বাস স্ট্যান্ড গাইড",
        "seo_title": "Haldia & Contai Bus Stand Guide — NH-116, Digha & Kolkata | BusJatri",
        "desc": "Commuter guide for Haldia Durgachak/Ranichak, Nandakumar crossing & Contai Central Bus Stand in Purba Medinipur: WBTC/SBSTC AC shuttles, Mecheda & Digha links.",
        "summary_en": "Navigating Purba Medinipur's busiest industrial and coastal bus points — Haldia Township, Durgachak, Nandakumar, and Contai (Kanthi) Central Stand.",
        "summary_bn": "পূর্ব মেদিনীপুরের শিল্পনগরী হলদিয়া (দুর্গাচক ও রানীচক), নন্দকুমার মোড় এবং কাঁথি সেন্ট্রাল বাস স্ট্যান্ড থেকে কলকাতা ও দীঘার বাস ধরার গাইড।",
        "routes": [
            ("../bus-time-table/buses-from-haldia", "All Buses from Haldia", "হলদিয়া থেকে সব বাস"),
            ("../bus-time-table/kolkata-to-haldia", "Kolkata → Haldia", "কলকাতা → হলদিয়া"),
            ("../bus-time-table/haldia-to-digha", "Haldia → Digha", "হলদিয়া → দীঘা"),
            ("../bus-time-table/buses-from-contai", "All Buses from Contai", "কাঁথি থেকে সব বাস"),
            ("../bus-time-table/contai-to-digha", "Contai → Digha", "কাঁথি → দীঘা"),
        ],
        "sections": [
            (
                "Haldia Boarding Zones: Township, Ranichak & Durgachak",
                "হলদিয়া বোর্ডিং পয়েন্ট: টাউনশিপ, রানীচক ও দুর্গাচক",
                "In Haldia, buses do not rely on a single shed alone. Government <strong>WBTC/SBSTC AC expresses</strong> toward Esplanade, Karunamoyee, and Howrah typically originate at <strong>Haldia Township / Chiranjibpur</strong> before making major pickups at <strong>Ranichak (NH-116)</strong> and <strong>Durgachak</strong>, then speeding north via Sutahata, Mahishadal, Nandakumar and Mecheda.",
                "হলদিয়ায় সরকারি <strong>WBTC/SBSTC এসি ও এক্সপ্রেস বাস</strong> মূলত <strong>হলদিয়া টাউনশিপ / চিরঞ্জীবপুর</strong> থেকে ছেড়ে <strong>রানীচক</strong> ও <strong>দুর্গাচক</strong> হয়ে নন্দকুমার ও মেছেদা দিয়ে কলকাতার দিকে যায়।",
            ),
            (
                "Contai (Kanthi) Central Stand & Coastal Highway Links",
                "কাঁথি সেন্ট্রাল স্ট্যান্ড ও উপকূলীয় সংযোগ",
                "Situated along NH-116B, <strong>Contai (Kanthi) Central Bus Stand</strong> connects coastal Purba Medinipur to the rest of South Bengal. All Digha–Kolkata buses pass through Contai, alongside direct services connecting Egra, Nandigram, Khejuri, Ramnagar, Mandarmani crossing (Chawlkhola), and Haldia via Bajkul and Nandakumar.",
                "NH-116B-র ওপর অবস্থিত <strong>কাঁথি সেন্ট্রাল বাস স্ট্যান্ড</strong> সমগ্র পূর্ব মেদিনীপুর উপকূলের সংযোগকেন্দ্র। দীঘা–কলকাতার সব বাস ছাড়াও এখান থেকে এগরা, নন্দীগ্রাম, খেজুরি ও হলদিয়ার বাস মেলে।",
            ),
            (
                "Nandakumar Crossing & Shift-Rush Commuter Advice",
                "নন্দকুমার মোড় ও অফিস টাইমের ভিড়",
                "<strong>Nandakumar</strong> is the major Y-junction where Haldia (NH-116) and Digha/Contai (NH-116B) corridors split. Weekday office commuters should factor extra boarding time at Durgachak between 7:30 AM and 9:30 AM, while coastal Digha travelers switching toward Haldia or Tamluk can hop frequent connectors at Nandakumar or Bajkul.",
                "<strong>নন্দকুমার মোড়ে</strong> হলদিয়া এবং দীঘা/কাঁথির রাস্তা আলাদা হয়। কর্মদিবসে সকাল সাড়ে ৭টা–সাড়ে ৯টার মধ্যে দুর্গাচকে কলকাতা ও তমলুকমুখী বাসে বাড়তি ভিড় থাকে।",
            ),
        ],
        "faqs": [
            ("Where can I catch AC buses from Haldia to Esplanade?", "At Haldia Township terminus, Ranichak More, and Durgachak crossing along NH-116 throughout morning and afternoon slots.", "হলদিয়া থেকে এসপ্ল্যানেডের এসি বাস কোথা থেকে পাওয়া যায়?", "হলদিয়া টাউনশিপ, রানীচক ও দুর্গাচক মোড় থেকে সকাল ও বিকেলে নিয়মিত WBTC/SBSTC এসি বাস মেলে।"),
            ("How do I travel from Haldia to Digha by bus?", "Either take a direct Haldia–Digha coach via Bajkul and Contai, or change at Nandakumar More onto any Kolkata–Digha bus.", "হলদিয়া থেকে দীঘার বাস কীভাবে ধরব?", "হলদিয়া–দীঘা সরাসরি বাস ধরতে পারেন অথবা নন্দকুমার মোড়ে নেমে যেকোনো কলকাতা–দীঘা বাসে উঠতে পারেন।"),
        ],
    },
    {
        "slug": "malda-rathbari-gourkanya-bus-guide",
        "icon": "🥭",
        "tag_en": "Malda Hub",
        "tag_bn": "মালদা টার্মিনাস",
        "title_en": "Malda (Rathbari / Gourkanya) Central Bus Stand Guide",
        "title_bn": "মালদা (রথবাড়ি ও গৌড়কন্যা) সেন্ট্রাল বাস টার্মিনাস গাইড",
        "seo_title": "Malda Rathbari & Gourkanya Bus Stand Guide — NH-12 Routes | BusJatri",
        "desc": "Boarding guide for Malda Central Bus Terminus (Gourkanya / Rathbari) & Malda Town Station transfers: NBSTC Rocket, Siliguri, Balurghat & Kolkata Volvos.",
        "summary_en": "North Bengal's central NH-12 transit gateway — Gourkanya Terminus, Rathbari More pickups, Malda Town Station e-rickshaws, and Farakka–Siliguri buses.",
        "summary_bn": "উত্তরবঙ্গের প্রবেশদ্বার মালদা গৌড়কন্যা টার্মিনাস ও রথবাড়ি মোড়: মালদা টাউন স্টেশন থেকে যাতায়াত, NBSTC রকেট ও কলকাতা–শিলিগুড়ি বাসের তথ্য।",
        "routes": [
            ("../bus-time-table/buses-from-malda", "All Buses from Malda", "মালদা থেকে সব বাস"),
            ("../bus-time-table/kolkata-to-malda", "Kolkata → Malda", "কলকাতা → মালদা"),
            ("../bus-time-table/malda-to-kolkata", "Malda → Kolkata", "মালদা → কলকাতা"),
            ("../bus-time-table/siliguri-to-malda", "Siliguri → Malda", "শিলিগুড়ি → মালদা"),
        ],
        "sections": [
            (
                "Gourkanya Terminus & Rathbari NH-12 Stoppage Split",
                "গৌড়কন্যা টার্মিনাস ও রথবাড়ি মোড়ের পার্থক্য",
                "Long-distance originating coaches, <strong>NBSTC South Bengal / Siliguri expresses</strong>, and inter-district services operate out of <strong>Gourkanya Central Bus Terminus (Netaji More / Bypass side)</strong>, while through-highway night buses passing between Siliguri/Cooch Behar and Kolkata frequently halt near <strong>Rathbari More</strong> or along the NH-12 bypass flyover edge.",
                "<strong>গৌড়কন্যা সেন্ট্রাল বাস টার্মিনাস</strong> থেকে মালদা-সৃষ্ট NBSTC এবং উত্তর/দক্ষিণ দিনাজপুর ও কলকাতার বাস ছাড়ে। অন্যদিকে শিলিগুড়ি–কলকাতা হাইওয়ে রুটের বহু পাসিং নাইট কোচ <strong>রথবাড়ি মোড়</strong> বা NH-12 বাইপাসে যাত্রী তোলে।",
            ),
            (
                "Transferring from Malda Town Railway Station",
                "মালদা টাউন স্টেশন থেকে বাস টার্মিনাস",
                "<strong>Malda Town Station</strong> lies roughly 1.8–2.5 km from Rathbari and Gourkanya Terminus, taking 8–12 minutes by e-rickshaw. From the terminus, frequent NBSTC and private expresses head north toward Gajole, Raiganj, Kaliyaganj, Gangarampur, Balurghat and Siliguri, while south-bound traffic crosses Farakka Barrage toward Berhampore, Krishnagar and Kolkata.",
                "<strong>মালদা টাউন রেল স্টেশন</strong> থেকে রথবাড়ি বা গৌড়কন্যা টার্মিনাস টোটোয় ৮–১২ মিনিটের পথ। এখান থেকে উত্তর দিকে গাজোল, রায়গঞ্জ, বালুরঘাট ও শিলিগুড়ি এবং দক্ষিণ দিকে ফারাক্কা ব্যারাজ পেরিয়ে বহরমপুর ও কলকাতার বাস চলে।",
            ),
            (
                "Farakka Barrage Delays & Night Sleeper Boarding",
                "ফারাক্কা ব্যারাজ ট্রাফিক ও রাতের বাস",
                "Southbound buses crossing <strong>Farakka Barrage</strong> and Kaliachak occasionally face heavy truck bottlenecks during late nights. If catching a midnight Siliguri-to-Kolkata AC coach passing through Malda, re-confirm with the operator's helpline whether pickup is at Rathbari or the Gourkanya bypass.",
                "ফারাক্কা ব্যারাজ ও কালিয়াচক অংশে অনেক সময় পণ্যবাহী ট্রাকের কারণে জ্যাম হয়। রাতের পাসিং ভলভো ধরলে বাসটি রথবাড়ি না বাইপাস হয়ে যাবে তা আগেই ফোন করে জেনে নিন।",
            ),
        ],
        "faqs": [
            ("Are there direct NBSTC and private AC buses from Malda to Kolkata?", "Yes, overnight NBSTC Rocket/AC coaches and private sleepers depart evening slots (8:00 PM–11:00 PM) plus daytime expresses.", "মালদা থেকে কলকাতার সরাসরি NBSTC ও এসি বাস আছে কি?", "হ্যাঁ, রাত ৮টা থেকে ১১টার মধ্যে বেশ কিছু NBSTC রকেট ও প্রাইভেট এসি/স্লিপার বাস এবং দিনে এক্সপ্রেস চলে।"),
            ("How do I travel from Malda to Balurghat or Raiganj?", "Direct morning-to-evening NBSTC and private buses depart Gourkanya Stand every 20–30 minutes via Gajole and Buniadpur/Itahar.", "মালদা থেকে বালুরঘাট বা রায়গঞ্জের বাস কতক্ষণ পরপর মেলে?", "গৌড়কন্যা স্ট্যান্ড থেকে গাজোল হয়ে প্রতি ২০–৩০ মিনিট অন্তর রায়গঞ্জ ও বালুরঘাটের বাস পাওয়া যায়।"),
        ],
    },
    {
        "slug": "cooch-behar-alipurduar-dooars-bus-guide",
        "icon": "🐘",
        "tag_en": "Cooch Behar & APDJ",
        "tag_bn": "কোচবিহার ও আলিপুরদুয়ার",
        "title_en": "Cooch Behar & Alipurduar NBSTC Dooars Bus Guide",
        "title_bn": "কোচবিহার ও আলিপুরদুয়ার NBSTC ডুয়ার্স বাস স্ট্যান্ড গাইড",
        "seo_title": "Cooch Behar & Alipurduar NBSTC Bus Guide — Siliguri & Dooars | BusJatri",
        "desc": "Essential NBSTC hub guide for Cooch Behar Central Terminus & Alipurduar bus stand: Siliguri expresses, Dooars NH-17 corridor, Mathabhanga & Kolkata Rockets.",
        "summary_en": "How North Bengal State Transport's busiest Dooars depots operate — Cooch Behar to Siliguri expresses, Alipurduar forest corridors & overnight Kolkata Rockets.",
        "summary_bn": "উত্তরবঙ্গের অন্যতম ব্যস্ত NBSTC ডিপো কোচবিহার ও আলিপুরদুয়ার থেকে শিলিগুড়ি, ডুয়ার্স হাইওয়ে এবং কলকাতা রকেট বাসের পূর্ণাঙ্গ নির্দেশিকা।",
        "routes": [
            ("../bus-time-table/buses-from-cooch-behar", "All Buses from Cooch Behar", "কোচবিহার থেকে সব বাস"),
            ("../bus-time-table/cooch-behar-to-siliguri", "Cooch Behar → Siliguri", "কোচবিহার → শিলিগুড়ি"),
            ("../bus-time-table/cooch-behar-to-kolkata", "Cooch Behar → Kolkata", "কোচবিহার → কলকাতা"),
            ("../bus-time-table/buses-from-alipurduar", "All Buses from Alipurduar", "আলিপুরদুয়ার থেকে সব বাস"),
            ("../bus-time-table/alipurduar-to-siliguri", "Alipurduar → Siliguri", "আলিপুরদুয়ার → শিলিগুড়ি"),
        ],
        "sections": [
            (
                "Cooch Behar Central Terminus — NBSTC's Primary Depot",
                "কোচবিহার সেন্ট্রাল টার্মিনাস (NBSTC সদর)",
                "Cooch Behar is the operational headquarters of <strong>NBSTC (North Bengal State Transport Corporation)</strong>. Early-morning non-stop and limited-stop expresses toward <strong>Siliguri TNCBT</strong> roll out from 4:30 AM onward via Falakata, Dhupguri and Mainaguri (or Mathabhanga–Jalpaiguri), giving commuters over 30 daily departures plus direct links to Dinhata, Tufanganj, and Boxirhat.",
                "<strong>কোচবিহার সেন্ট্রাল বাস টার্মিনাস</strong> NBSTC-র মূল কেন্দ্র। ভোর সাড়ে ৪টা থেকেই ফালাকাটা–ধূপগুড়ি ও মাথাভাঙ্গা রুটে শিলিগুড়ির ত্রিশটির বেশি এক্সপ্রেস বাস ছাড়াও দিনহাটা ও তুফানগঞ্জের বাস চলে।",
            ),
            (
                "Alipurduar Stand & Eastern Dooars Connectivity",
                "আলিপুরদুয়ার টার্মিনাস ও পূর্ব ডুয়ার্স সংযোগ",
                "<strong>Alipurduar Central Bus Stand</strong> connects eastern Dooars hubs including Hasimara, Birpara, Madarihat (Jaldapara gateway), Kalchini, Jaigaon (Bhutan gate) and Cooch Behar. Both NBSTC expresses and local syndicate coaches link Alipurduar toward Siliguri along the scenic NH-17 tea-garden belt.",
                "<strong>আলিপুরদুয়ার বাস স্ট্যান্ড</strong> থেকে হাসিমারা, জয়গাঁ (ভুটান গেট), মাদারিহাট (জলদাপাড়া), বীরপাড়া এবং কোচবিহার হয়ে শিলিগুড়ির নিয়মিত বাস চলাচল করে।",
            ),
            (
                "Night Kolkata Rockets & Monsoon Highway Buffers",
                "রাতের কলকাতা রকেট ও বর্ষার সময়সূচি",
                "Overnight <strong>NBSTC Rocket &amp; Volvo</strong> departures for Kolkata Esplanade usually leave afternoon-to-evening windows (3:00 PM–7:00 PM), taking 14–16 hours overnight via Siliguri/Gajole/Malda. During June–September monsoon spells, Dooars bridges and forest stretches near Chilapata or Jaldapara can delay arrivals by 30–60 minutes.",
                "কলকাতাগামী NBSTC রকেট ও ভলভো বাসগুলো সাধারণত বিকেল ৩টা থেকে সন্ধ্যার মধ্যে ছাড়ে। বর্ষাকালে (জুন–সেপ্টেম্বর) ডুয়ার্সের জঙ্গল ও নদীর সেতু এলাকায় সামান্য বাড়তি সময় হাতে রাখা উচিত।",
            ),
        ],
        "faqs": [
            ("Which highway do Cooch Behar to Siliguri buses take?", "Most NBSTC expresses run either via Ghoksadanga–Falakata–Dhupguri–Mainaguri (NH-17/27) or via Mathabhanga–Jalpaiguri.", "কোচবিহার থেকে শিলিগুড়ির বাস কোন রাস্তা ধরে যায়?", "বেশিরভাগ বাস ফালাকাটা–ধূপগুড়ি–ময়নাগুড়ি অথবা মাথাভাঙ্গা–জলপাইগুড়ি রুট ধরে শিলিগুড়ি যায়।"),
            ("Can I get buses from Alipurduar to Jaigaon or Jaldapara?", "Yes, frequent daytime local buses and NBSTC services run from Alipurduar stand toward Madarihat (Jaldapara) and Hasimara–Jaigaon.", "আলিপুরদুয়ার থেকে জলদাপাড়া বা জয়গাঁয়ের বাস পাওয়া যায় কি?", "হ্যাঁ, দিনের বেলায় আলিপুরদুয়ার স্ট্যান্ড থেকে মাদারিহাট (জলদাপাড়া) এবং হাসিমারা–জয়গাঁয়ের ঘন ঘন বাস মেলে।"),
        ],
    },
    {
        "slug": "krishnanagar-mayapur-nadia-bus-guide",
        "icon": "🪷",
        "tag_en": "Krishnanagar & Mayapur",
        "tag_bn": "কৃষ্ণনগর ও মায়াপুর",
        "title_en": "Krishnanagar, Nabadwip & Mayapur (Nadia) Bus Stand Guide",
        "title_bn": "কৃষ্ণনগর, নবদ্বীপ ও মায়াপুর (নদিয়া) বাস স্ট্যান্ড গাইড",
        "seo_title": "Krishnanagar, Nabadwip & Mayapur Bus Guide — NH-12 & Ferries | BusJatri",
        "desc": "Practical Nadia transit guide for Krishnanagar Bus Terminus, Nabadwip Ghat & Mayapur Hulor Ghat: Barasat/Esplanade buses, Durgapur links & ferry transfers.",
        "summary_en": "How buses serve Nadia's twin travel networks — NH-12 Krishnanagar–Ranaghat highway expresses plus west-bank Nabadwip & Mayapur pilgrimage coaches.",
        "summary_bn": "নদিয়া জেলার কৃষ্ণনগর বাস টার্মিনাস, রানাঘাট, নবদ্বীপ এবং মায়াপুর হুলোর ঘাট থেকে কলকাতা, দুর্গাপুর ও আসানসোল বাস ধরার সম্পূর্ণ গাইড।",
        "routes": [
            ("../bus-time-table/buses-from-krishnanagar", "All Buses from Krishnanagar", "কৃষ্ণনগর থেকে সব বাস"),
            ("../bus-time-table/krishnanagar-to-kolkata", "Krishnanagar → Kolkata", "কৃষ্ণনগর → কলকাতা"),
            ("../bus-time-table/buses-from-ranaghat", "All Buses from Ranaghat", "রানাঘাট থেকে সব বাস"),
            ("../bus-time-table/buses-from-mayapur", "All Buses from Mayapur", "মায়াপুর থেকে সব বাস"),
            ("../bus-time-table/esplanade-to-mayapur", "Esplanade → Mayapur", "এসপ্ল্যানেড → মায়াপুর"),
        ],
        "sections": [
            (
                "Krishnanagar Bus Terminus & NH-12 Corridor",
                "কৃষ্ণনগর সেন্ট্রাল টার্মিনাস ও NH-12 রুট",
                "<strong>Krishnanagar Central Bus Terminus</strong> (along NH-12 beside Palpara/Town) links central Nadia south toward Ranaghat, Chakdaha, Barasat and Kolkata, north toward Plassey and Berhampore, and east toward Hanskhali, Bagula and Tehatta. Direct cross-river expresses also link Krishnanagar with Burdwan, Durgapur, and Asansol via Nabadwip Gauranga Bridge.",
                "<strong>কৃষ্ণনগর বাস টার্মিনাস</strong> থেকে রানাঘাট ও বারাসাত হয়ে কলকাতা, উত্তরে পলাশী–বহরমপুর এবং গৌরাঙ্গ সেতু পেরিয়ে নবদ্বীপ হয়ে বর্ধমান, দুর্গাপুর ও আসানসোলের বাস ছাড়ে।",
            ),
            (
                "Reaching Mayapur & Nabadwip by Bus + Ferry vs Direct Bridge",
                "মায়াপুর ও নবদ্বীপ যাতায়াত: সরাসরি বাস বনাম ফেরি ঘাট",
                "Direct morning/afternoon expresses from <strong>Kolkata Esplanade</strong> and <strong>Burdwan Nawabhat</strong> reach <strong>Mayapur Hulor Ghat / ISKCON Gate</strong> crossing Gouranga Bridge over the Jalangi/Hooghly rivers. Alternatively, travelers arriving at Krishnanagar take local buses/autos to <strong>Mayapur / Swarupganj Ghat</strong> or board west-bank buses straight into <strong>Nabadwip Town</strong>.",
                "এসপ্ল্যানেড ও বর্ধমান নবাহাট থেকে সরাসরি বাস গৌরাঙ্গ সেতু পেরিয়ে <strong>মায়াপুর হুলোর ঘাট / ইসকন গেট</strong> পর্যন্ত যায়। এ ছাড়া কৃষ্ণনগর থেকে স্বরূপগঞ্জ ঘাট হয়ে নৌকা পার হয়েও নবদ্বীপ ও মায়াপুরে পৌঁছানো যায়।",
            ),
            (
                "Festival Rush: Dol Purnima, Rathayatra & Kartik Month",
                "উৎসবের ভিড়: দোল, রথযাত্রা ও কার্তিক মাস",
                "During Dol/Gaura Purnima, Kartik Damodar month, and winter weekends, traffic queues tighten along Nabadwip Ghat bridge approaches and NH-12 Ranaghat rail crossings. On pilgrimage weekends, secure afternoon return seats from Mayapur/Nabadwip before 3:30 PM as last Esplanade expresses depart mid-afternoon.",
                "দোলপূর্ণিমা, কার্তিক মাস ও শীতের ছুটিতে মায়াপুর–নবদ্বীপ রুটে প্রচণ্ড ভিড় হয়; ফেরার কলকাতা বাস সাধারণত বিকেল সাড়ে ৩টার আগেই সেরে নেওয়া ভালো।",
            ),
        ],
        "faqs": [
            ("Do direct buses run from Esplanade to Mayapur?", "Yes, direct WBTC/private buses operate from Esplanade to Mayapur via Barasat, Ranaghat and Krishnanagar.", "এসপ্ল্যানেড থেকে মায়াপুরের সরাসরি বাস চলে কি?", "হ্যাঁ, বারাসাত, রানাঘাট ও কৃষ্ণনগর হয়ে এসপ্ল্যানেড থেকে মায়াপুরের সরাসরি বাস চলে।"),
            ("Can I get a bus from Krishnanagar to Durgapur or Asansol?", "Yes, several daily morning and noon coaches connect Krishnanagar with Durgapur Benachity and Asansol via Nabadwip and Burdwan.", "কৃষ্ণনগর থেকে দুর্গাপুর বা আসানসোলের বাস আছে?", "হ্যাঁ, নবদ্বীপ ও বর্ধমান হয়ে প্রতিদিন সকালে ও দুপুরে দুর্গাপুর এবং আসানসোলের বাস ছাড়ে।"),
        ],
    },
    {
        "slug": "berhampore-mohana-murshidabad-bus-guide",
        "icon": "🕌",
        "tag_en": "Berhampore Stand",
        "tag_bn": "বহরমপুর মোহনা",
        "title_en": "Berhampore (Mohona) Murshidabad Bus Terminus Guide",
        "title_bn": "বহরমপুর (মোহনা) মুর্শিদাবাদ সেন্ট্রাল বাস টার্মিনাস গাইড",
        "seo_title": "Berhampore Mohona Bus Stand Guide — Murshidabad Routes | BusJatri",
        "desc": "Boarding guide for Berhampore Mohona Bus Terminus & Girija More in Murshidabad: Burdwan Nawabhat, Suri, Bolpur, Krishnanagar, Malda & Kolkata buses.",
        "summary_en": "Murshidabad's mega NH-12 transit hub — Mohona Central Terminus bays, Girija More highway stops, Hazarduari/Lalbagh transfers & Kolkata–Burdwan links.",
        "summary_bn": "মুর্শিদাবাদের প্রধান বাস কেন্দ্র বহরমপুর মোহনা টার্মিনাস: বর্ধমান, সিউড়ি, বোলপুর, কৃষ্ণনগর, মালদা ও কলকাতার বাস ধরার সম্পূর্ণ তথ্য।",
        "routes": [
            ("../bus-time-table/buses-from-berhampore", "All Buses from Berhampore", "বহরমপুর থেকে সব বাস"),
            ("../bus-time-table/buses-from-baharampur", "Baharampur Bus Directory", "বহরমপুর বাস ডিরেক্টরি"),
            ("../bus-time-table/berhampore-to-kolkata", "Berhampore → Kolkata", "বহরমপুর → কলকাতা"),
            ("../bus-time-table/baharampur-to-bolpur", "Berhampore → Bolpur", "বহরমপুর → বোলপুর"),
            ("../bus-time-table/barasat-to-berhampore", "Barasat → Berhampore", "বারাসাত → বহরমপুর"),
        ],
        "sections": [
            (
                "Mohona Central Terminus Bays — All Districts Under One Roof",
                "বহরমপুর মোহনা সেন্ট্রাল টার্মিনাস",
                "<strong>Berhampore Mohona Bus Terminus</strong> along NH-12 is the main transit hub of Murshidabad. Originating SBSTC, NBSTC and private coaches line up in organized bays heading south via Bethuadahari–Krishnanagar–Barasat to Kolkata, southwest via Kandi–Katwa to Burdwan Nawabhat and Durgapur, and west via Kandi–Sainthia to Suri and Bolpur.",
                "NH-12 সংলগ্ন <strong>বহরমপুর মোহনা টার্মিনাস</strong> মুর্শিদাবাদের মূল কেন্দ্র। এখান থেকেই কৃষ্ণনগর–বারাসাত হয়ে কলকাতা, কান্দি–কাটোয়া হয়ে বর্ধমান/দুর্গাপুর এবং সাঁইথিয়া হয়ে সিউড়ি ও বোলপুরের বাস ছাড়ে।",
            ),
            (
                "Lalbagh (Hazarduari), Kandi & Raghunathganj Sub-Corridors",
                "লালবাগ (হাজারদুয়ারি), কান্দি ও জঙ্গিপুর সংযোগ",
                "Tourists visiting <strong>Hazarduari Palace (Lalbagh)</strong> take a short 20-minute local bus or toto north from Berhampore Text More / Khagra, whereas <strong>Bhagirathi Bridge (Kandi / Futisanko road)</strong> connects western blocks like Kandi, Khargram, and Salar with Birbhum and Burdwan without looping via Krishnanagar.",
                "<strong>হাজারদুয়ারি (লালবাগ)</strong> যাওয়ার জন্য বহরমপুর থেকে ১৫–২০ মিনিটে স্থানীয় বাস বা টোটো মেলে। অন্যদিকে ভাগীরথী সেতু পেরিয়ে কান্দি হয়ে বীরভূম ও বর্ধমানের সরাসরি সংযোগ রয়েছে।",
            ),
            (
                "Bypass Coaches vs City Terminus Pickups",
                "বাইপাস কোচ বনাম মোহনা স্ট্যান্ড বোর্ডিং",
                "Note that several overnight <strong>Malda / Siliguri → Kolkata</strong> AC Volvos use the new NH-12 Berhampore Bypass rather than entering Mohona town. Always check whether your ticket says <em>Mohona Terminus</em> or <em>Berhampore Bypass More</em> before waiting at night.",
                "রাতের বহু শিলিগুড়ি/মালদা–কলকাতা এসি ভলভো বাস শহরের ভেতর মোহনা স্ট্যান্ডে না ঢুকে বাইপাস দিয়ে যায় — তাই রাতের টিকিটে বোর্ডিং পয়েন্ট আগে নিশ্চিত করে নিন।",
            ),
        ],
        "faqs": [
            ("How long does Berhampore to Kolkata bus travel take?", "Usually 4.5 to 5.5 hours via Krishnanagar, Ranaghat and Barasat along NH-12 depending on Barasat traffic.", "বহরমপুর থেকে বাসে কলকাতা যেতে কত সময় লাগে?", "NH-12 ধরে কৃষ্ণনগর ও বারাসাত হয়ে সাধারণত ৪.৫ থেকে ৫.৫ ঘণ্টা সময় লাগে।"),
            ("Are there direct buses from Berhampore to Burdwan or Suri?", "Yes, regular daytime buses operate from Mohona Stand to Burdwan (Nawabhat via Katwa/Kandi) and Suri via Kandi–Sainthia.", "বহরমপুর থেকে কি বর্ধমান ও সিউড়ির সরাসরি বাস আছে?", "হ্যাঁ, মোহনা টার্মিনাস থেকে কান্দি–কাটোয়া হয়ে বর্ধমান ও সাঁইথিয়া হয়ে সিউড়ির বাস নিয়মিত চলে।"),
        ],
    },
    {
        "slug": "bolpur-tarapith-suri-birbhum-bus-guide",
        "icon": "🪷",
        "tag_en": "Birbhum Hubs",
        "tag_bn": "বোলপুর ও তারাপীঠ",
        "title_en": "Bolpur–Santiniketan, Suri & Tarapith (Birbhum) Bus Stand Guide",
        "title_bn": "বোলপুর–শান্তিনিকেতন, সিউড়ি ও তারাপীঠ (বীরভূম) বাস গাইড",
        "seo_title": "Bolpur, Suri & Tarapith Bus Stand Guide — Birbhum Routes | BusJatri",
        "desc": "Birbhum bus travel guide covering Bolpur Santiniketan stand, Suri HQ & Tarapith/Rampurhat links: Burdwan Nawabhat, Asansol, Durgapur & Kolkata coaches.",
        "summary_en": "Getting around Birbhum by bus — Bolpur–Ilambazar–Panagarh connectors, Suri central bays, and direct Esplanade/Rampurhat pilgrimage coaches to Tarapith.",
        "summary_bn": "বীরভূমের তিনটি প্রধান কেন্দ্র — বোলপুর (শান্তিনিকেতন), সিউড়ি এবং তারাপীঠ/রামপুরহাট থেকে বর্ধমান, দুর্গাপুর ও কলকাতার বাস ধরার গাইড।",
        "routes": [
            ("../bus-time-table/buses-from-bolpur", "All Buses from Bolpur", "বোলপুর থেকে সব বাস"),
            ("../bus-time-table/buses-from-suri", "All Buses from Suri", "সিউড়ি থেকে সব বাস"),
            ("../bus-time-table/suri-to-kolkata", "Suri → Kolkata", "সিউড়ি → কলকাতা"),
            ("../bus-time-table/buses-from-tarapith", "All Buses from Tarapith", "তারাপীঠ থেকে সব বাস"),
            ("../bus-time-table/esplanade-to-tarapith", "Esplanade → Tarapith", "এসপ্ল্যানেড → তারাপীঠ"),
        ],
        "sections": [
            (
                "Bolpur–Santiniketan Bus Stand & Ilambazar–Panagarh Gateway",
                "বোলপুর বাস স্ট্যান্ড ও ইলামবাজার–পানাগড় রুট",
                "<strong>Bolpur Bus Stand</strong> near Tourist Lodge/Chhatimtala link sits about 1.2 km from Bolpur Shantiniketan Railway Station. Frequent buses run southwest across the Ajay river via <strong>Ilambazar and Panagarh</strong> to connect Durgapur, Asansol and NH-19 Kolkata expresses, while eastward buses serve Bhedia–Guskara–Burdwan Nawabhat and Kirnahar–Katwa.",
                "<strong>বোলপুর বাস স্ট্যান্ড</strong> (শান্তিনিকেতন স্টেশন থেকে প্রায় ১.২ কিমি) থেকে অজয় সেতু পেরিয়ে ইলামবাজার ও পানাগড় হয়ে দুর্গাপুর–আসানসোল এবং গুসকরা হয়ে বর্ধমান নবাহাটের বাস ঘন ঘন মেলে।",
            ),
            (
                "Suri Central Stand & Rampurhat–Tarapith Temple Links",
                "সিউড়ি স্ট্যান্ড এবং রামপুরহাট–তারাপীঠ সংযোগ",
                "Birbhum district HQ <strong>Suri Bus Stand</strong> operates dense SBSTC and private expresses linking Sainthia, Dubrajpur, Bakreswar hot springs, Bolpur, Burdwan Nawabhat, Asansol and Dumka (Jharkhand). Meanwhile, pilgrimage coaches from Kolkata Esplanade, Baruipur, Habra and Haldia run straight to <strong>Tarapith Bus Stand</strong> (~8 km from Rampurhat junction via auto/bus).",
                "বীরভূম সদর <strong>সিউড়ি বাস স্ট্যান্ড</strong> থেকে সাঁইথিয়া, বক্রেশ্বর, বর্ধমান নবাহাট ও দুমকার বাস ছাড়ে। অন্যদিকে এসপ্ল্যানেড, বারুইপুর ও হলদিয়া থেকে সরাসরি তীর্থযাত্রী বাস <strong>তারাপীঠ বাস স্ট্যান্ডে</strong> পৌঁছায়।",
            ),
            (
                "Amavasya & Poush Mela Peak Timings",
                "অমাবস্যা ও উৎসবের দিনের সতর্কতা",
                "During monthly <strong>Amavasya nights</strong> at Tarapith and winter fairs around Santiniketan (Poush Mela / Basanta Utsav), return buses to Kolkata and Durgapur sell out early. If direct Tarapith return seats are full, hop a 15-minute local link to <strong>Rampurhat</strong> or <strong>Nalhati</strong> railway/bus hub for wider connections.",
                "প্রতি অমাবস্যায় তারাপীঠে এবং পৌষমেলা বা বসন্ত উৎসবে শান্তিনিকেতনে প্রচুর ভিড় হয়। ফেরার সরাসরি বাস না পেলে ১৫ মিনিটে রামপুরহাট স্টেশন বা বাস স্ট্যান্ডে এসে বর্ধমান/মালদা রুটের বাস ধরতে পারেন।",
            ),
        ],
        "faqs": [
            ("How can I travel from Kolkata Esplanade to Tarapith by bus?", "Board direct SBSTC or private coaches from Esplanade/Babughat to Tarapith via Burdwan, Panagarh/Ilambazar and Suri/Rampurhat.", "কলকাতা এসপ্ল্যানেড থেকে তারাপীঠের বাস কীভাবে মেলে?", "এসপ্ল্যানেড ও বাবুঘাট থেকে বর্ধমান–সিউড়ি বা পানাগড়–ইলামবাজার হয়ে তারাপীঠের সরাসরি SBSTC ও বেসরকারি বাস ছাড়ে।"),
            ("Do buses go from Bolpur to Durgapur City Centre?", "Yes, frequent private buses travel from Bolpur via Ilambazar, Kanksa and Panagarh directly to Durgapur City Centre & Station.", "বোলপুর থেকে দুর্গাপুরের সরাসরি বাস আছে?", "হ্যাঁ, ইলামবাজার ও পানাগড় হয়ে দুর্গাপুর সিটি সেন্টার ও স্টেশনের নিয়মিত বাস চলে।"),
        ],
    },
    {
        "slug": "barasat-champadali-north-24parganas-guide",
        "icon": "🛣️",
        "tag_en": "Barasat Hub",
        "tag_bn": "বারাসাত চম্পাদালি",
        "title_en": "Barasat (Champadali & Colony More) North 24 Parganas Hub Guide",
        "title_bn": "বারাসাত (চম্পাদালি ও কলোনি মোড়) উত্তর ২৪ পরগনা বাস গাইড",
        "seo_title": "Barasat Champadali & Colony More Bus Guide — NH-12 & Digha | BusJatri",
        "desc": "Commuter guide for Barasat Champadali More & Colony More in North 24 Parganas: Krishnanagar, Berhampore, Digha AC, Basirhat, Habra & Airport connectors.",
        "summary_en": "Navigating North 24 Parganas' mega three-highway fork — Colony More (NH-12 north/south), Champadali More (Taki Road & Jessore Road), and Duckbungalow crossings.",
        "summary_bn": "উত্তর ২৪ পরগনার ব্যস্ততম জংশন বারাসাত চম্পাদালি মোড়, কলোনি মোড় ও ডাকবাংলো মোড় থেকে কৃষ্ণনগর, বহরমপুর, দীঘা, বসিরহাট ও এয়ারপোর্টের বাস গাইড।",
        "routes": [
            ("../bus-time-table/buses-from-barasat", "All Buses from Barasat", "বারাসাত থেকে সব বাস"),
            ("../bus-time-table/barasat-to-digha", "Barasat → Digha", "বারাসাত → দীঘা"),
            ("../bus-time-table/barasat-to-berhampore", "Barasat → Berhampore", "বারাসাত → বহরমপুর"),
            ("../bus-time-table/barasat-to-midnapore", "Barasat → Midnapore", "বারাসাত → মেদিনীপুর"),
            ("../bus-time-table/amta-to-barasat", "Amta → Barasat", "আমতা → বারাসাত"),
        ],
        "sections": [
            (
                "Colony More vs Champadali More vs Duckbungalow — Know Your Corner",
                "কলোনি মোড়, চম্পাদালি ও ডাকবাংলো — কোন দিকের বাস কোথায়?",
                "Because three state corridors meet at Barasat, boarding at the wrong crossing wastes 20 minutes in traffic. Wait at <strong>Colony More (NH-12)</strong> for north-bound expresses toward Ranaghat, Krishnanagar, Berhampore, and North Bengal night buses; stand at <strong>Champadali More / Kacharimoidan</strong> for Basirhat, Hasnabad (Taki Road), Habra, Bangaon (Jessore Road), and central Kolkata AC/CSTC shuttles; and check <strong>Barasat Depot / Duckbungalow</strong> for WBTC/SBSTC morning Digha & Midnapore runs.",
                "বারাসাতে তিনটি বড় হাইওয়ে মেলায় সঠিক মোড় চেনা জরুরি: কৃষ্ণনগর ও বহরমপুর রুট <strong>কলোনি মোড় (NH-12)</strong>; বসিরহাট, হাসনাবাদ, হাবড়া ও বনগাঁ রুট <strong>চম্পাদালি মোড়</strong>; এবং দীঘা/মেদিনীপুরের সরকারি বাস <strong>বারাসাত ডিপো ও ডাকবাংলো মোড়</strong> থেকে ধরা সবচেয়ে সুবিধাজনক।",
            ),
            (
                "Barasat Railway Junction & Airport Belt Links",
                "বারাসাত স্টেশন ও এয়ারপোর্ট সংযোগ",
                "<strong>Barasat Railway Station</strong> sits a 5-minute walk from Champadali More, allowing Sealdah–Bangaon/Hasnabad local train passengers to step straight onto NH-12 buses or Airport–Madhyamgram–Dunlop shuttles via Jessore Road and Belghoria Expressway.",
                "বারাসাত রেল স্টেশন থেকে চম্পাদালি মোড় মাত্র ৫ মিনিটের হাঁটা পথ, ফলে লোকাল ট্রেন থেকে নেমেই এয়ারপোর্ট, ডানলপ বা কৃষ্ণনগরের বাস ধরা যায়।",
            ),
            (
                "Peak Traffic Windows Around Colony More",
                "কলোনি মোড় ও চাঁপাডালি ট্রাফিক সতর্কতা",
                "Morning rush (8:30 AM–11:00 AM) and evening office peaks (5:30 PM–8:30 PM) slow down Jessore Road between Airport Gate 1, Madhyamgram and Barasat. For morning Digha or outstation WBTC departures, arrive 20 minutes ahead at the Barasat depot bay before seats fill.",
                "সকাল সাড়ে ৮টা–১১টা এবং সন্ধ্যা সাড়ে ৫টা–সাড়ে ৮টায় যশোর রোডে (এয়ারপোর্ট–মধ্যমগ্রাম–বারাসাত) যথেষ্ট জ্যাম থাকে — তাই হাতে সময় নিয়ে বেরোন।",
            ),
        ],
        "faqs": [
            ("Do direct buses leave Barasat for Digha?", "Yes, daily morning AC and Non-AC expresses run from Barasat Depot via Madhyamgram, Belghoria Expy, Kona Expy, Kolaghat and Contai to Digha.", "বারাসাত থেকে কি দীঘার সরাসরি বাস ছাড়ে?", "হ্যাঁ, প্রতিদিন সকালে বারাসাত থেকে বেলঘরিয়া–কোনা এক্সপ্রেসওয়ে ও কোলাঘাট হয়ে দীঘার এসি ও নন-এসি বাস চলে।"),
            ("Where do Barasat to Krishnanagar and Berhampore buses stop?", "North-bound NH-12 buses stop directly near Barasat Colony More.", "বারাসাত থেকে কৃষ্ণনগর ও বহরমপুরের বাস কোথা থেকে ছাড়বে?", "NH-12-এর কলোনি মোড় থেকেই কৃষ্ণনগর, নবদ্বীপ ও বহরমপুরের সব বাস পাওয়া যায়।"),
        ],
    },
    {
        "slug": "arambagh-tarakeswar-hooghly-bus-guide",
        "icon": "🛕",
        "tag_en": "Hooghly Rural Hub",
        "tag_bn": "আরামবাগ ও তারকেশ্বর",
        "title_en": "Arambagh & Tarakeswar Hooghly Rural–Suburban Bus Guide",
        "title_bn": "আরামবাগ ও তারকেশ্বর হুগলি গ্রামীণ ও শহরতলি বাস স্ট্যান্ড গাইড",
        "seo_title": "Arambagh & Tarakeswar Bus Stand Guide — Hooghly Routes | BusJatri",
        "desc": "Hooghly rural & temple transit guide for Arambagh Central Stand & Tarakeswar Stand: Kolkata Esplanade, Burdwan, Bishnupur, Ghatal & Kamarpukur buses.",
        "summary_en": "Crossing Hooghly's agricultural and pilgrimage heartland — Arambagh's 4-district hub, Kamarpukur/Jayrambati connectors, and Tarakeswar Rail-to-Bus transfers.",
        "summary_bn": "হুগলি জেলার আরামবাগ সেন্ট্রাল স্ট্যান্ড ও তারকেশ্বর মন্দির সংলগ্ন স্ট্যান্ড থেকে কলকাতা, বর্ধমান, বিষ্ণুপুর, কামারপুকুর ও ঘাটালের বাস গাইড।",
        "routes": [
            ("../bus-time-table/buses-from-arambagh", "All Buses from Arambagh", "আরামবাগ থেকে সব বাস"),
            ("../bus-time-table/arambagh-to-kolkata", "Arambagh → Kolkata", "আরামবাগ → কলকাতা"),
            ("../bus-time-table/arambagh-to-medinipur", "Arambagh → Medinipur", "আরামবাগ → মেদিনীপুর"),
            ("../bus-time-table/buses-from-tarakeswar", "All Buses from Tarakeswar", "তারকেশ্বর থেকে সব বাস"),
            ("../bus-time-table/khatra-to-tarakeswar", "Khatra → Tarakeswar", "খাতড়া → তারকেশ্বর"),
        ],
        "sections": [
            (
                "Arambagh Bus Stand — Bridging Four Bengal Districts",
                "আরামবাগ বাস স্ট্যান্ড: চার জেলার সংযোগস্থল",
                "<strong>Arambagh Central Bus Terminus</strong> along the Dwarakeswar river sits right where Hooghly meets Bankura, Purba Bardhaman, and Paschim Medinipur. High-frequency private and SBSTC expresses connect Kolkata (via Champadanga–Dankuni and Tarakeswar–Baidyabati), Burdwan (via Uchalan–Seharabazar), Kamarpukur–Kotulpur–Bishnupur, and Ghatal–Midnapore.",
                "দ্বারকেশ্বর নদের তীরে <strong>আরামবাগ বাস স্ট্যান্ড</strong> হুগলি, বাঁকুড়া, পূর্ব বর্ধমান ও পশ্চিম মেদিনীপুরের মিলনকেন্দ্র। এখান থেকে চাঁপাডাঙ্গা–ডানকুনি হয়ে কলকাতা, সেহারাবাজার হয়ে বর্ধমান, কামারপুকুর–বিষ্ণুপুর এবং ঘাটাল–মেদিনীপুরের বাস সারা দিন চলে।",
            ),
            (
                "Tarakeswar Temple Terminus & Howrah Train Transfers",
                "তারকেশ্বর স্ট্যান্ড ও হাওড়া লোকাল ট্রেন সংযোগ",
                "Located just steps from Tarakeswar Railway Terminus (Sheoraphuli–Tarakeswar EMU line), <strong>Tarakeswar Bus Stand</strong> transfers thousands of rail commuters daily onto rural buses toward Champadanga, Arambagh, Khanakul, Ghatal, Bankura, and Khatra — skipping highway congestion inside Kolkata.",
                "হাওড়া–তারকেশ্বর লোকাল ট্রেনের শেষ স্টেশনের ঠিক পাশেই <strong>তারকেশ্বর বাস স্ট্যান্ড</strong>। ট্রেন থেকে নেমে যাত্রীরা সহজেই আরামবাগ, খানাকুল, ঘাটাল ও বাঁকুড়ার গ্রামীণ বাস ধরতে পারেন।",
            ),
            (
                "Shravan Mela & Kamarpukur–Joyrambati Pilgrimage Notes",
                "শ্রাবণী মেলা ও কামারপুকুর–জয়রামবাটী রুট",
                "During <strong>Shravan Mondays</strong> (July–August), Tarakeswar approach roads experience strict pilgrim pedestrian diversions, shifting buses slightly outside the main temple gate. Pilgrims heading to <strong>Kamarpukur &amp; Joyrambati</strong> can board any Arambagh–Bishnupur or Arambagh–Midnapore bus stopping directly at Kamarpukur Choti.",
                "শ্রাবণ মাসে সোম-মঙ্গলবারে তারকেশ্বরে অতিরিক্ত ভিড়ের জন্য বাস একটু আগে থামতে পারে। কামারপুকুর ও জয়রামবাটী যাওয়ার জন্য আরামবাগ–বিষ্ণুপুর বা আরামবাগ–মেদিনীপুর রুটের যেকোনো বাস ধরা যায়।",
            ),
        ],
        "faqs": [
            ("How frequent are buses from Arambagh to Kolkata?", "Frequent SBSTC and private expresses run every 15–30 minutes from early morning (5:00 AM) via Champadanga, Singur and Dankuni to Esplanade/Howrah.", "আরামবাগ থেকে কলকাতার বাস কত ঘন ঘন মেলে?", "ভোর ৫টা থেকেই চাঁপাডাঙ্গা ও ডানকুনি হয়ে প্রতি ১৫–৩০ মিনিট অন্তর এসপ্ল্যানেড ও হাওড়ার বাস ছাড়ে।"),
            ("Can I go from Tarakeswar to Bankura or Mukutmanipur by bus?", "Yes, direct through-buses like Khatra–Tarakeswar run via Arambagh and Bishnupur, or you can change smoothly at Arambagh Bus Stand.", "তারকেশ্বর থেকে কি বাঁকুড়া বা খাতড়ার বাস পাওয়া যায়?", "হ্যাঁ, আরামবাগ ও বিষ্ণুপুর হয়ে তারকেশ্বর–খাতড়া সরাসরি বাস চলে, অথবা আরামবাগ স্ট্যান্ড থেকে বদল করা যায়।"),
        ],
    },
    {
        "slug": "bishnupur-mukutmanipur-weekend-bus-guide",
        "icon": "🏺",
        "tag_en": "Bishnupur & Dam",
        "tag_bn": "বিষ্ণুপুর ও মুকুটমণিপুর",
        "title_en": "Bishnupur Terracotta & Mukutmanipur Weekend Tourist Bus Guide",
        "title_bn": "বিষ্ণুপুর পোড়ামাটি ও মুকুটমণিপুর ড্যাম ভ্রমণ বাস গাইড",
        "seo_title": "Bishnupur & Mukutmanipur Bus Guide — Routes & Transfers | BusJatri",
        "desc": "Traveler bus guide for Bishnupur Bus Stand & Khatra–Mukutmanipur Dam in Bankura district: SH-2 Kolkata buses, Digha coaches & last-mile auto transfers.",
        "summary_en": "Planning a heritage or dam weekend by bus — Bishnupur terracotta circuit stops, Kolkata/Arambagh SH-2 timings, and Khatra transfers to Mukutmanipur Dam.",
        "summary_bn": "বিষ্ণুপুরের পোড়ামাটির মন্দির ও মুকুটমণিপুর ড্যাম ভ্রমণের সহজ বাস গাইড: আরামবাগ–কলকাতা SH-2 রুট এবং খাতড়া থেকে ড্যাম যাতায়াত।",
        "routes": [
            ("../bus-time-table/buses-from-bishnupur", "All Buses from Bishnupur", "বিষ্ণুপুর থেকে সব বাস"),
            ("../bus-time-table/bishnupur-to-kolkata", "Bishnupur → Kolkata", "বিষ্ণুপুর → কলকাতা"),
            ("../bus-time-table/bankura-to-bishnupur", "Bankura → Bishnupur", "বাঁকুড়া → বিষ্ণুপুর"),
            ("../bus-time-table/mukutmanipur-to-rasulpur", "Mukutmanipur → Rasulpur", "মুকুটমণিপুর → রসুলপুর"),
            ("../bus-time-table/adra-to-khatra", "Adra → Khatra", "আদ্রা → খাতড়া"),
        ],
        "sections": [
            (
                "Bishnupur Bus Stand — SH-2 Highway & Terracotta Temple Circuit",
                "বিষ্ণুপুর বাস স্ট্যান্ড ও মন্দির পরিক্রমা",
                "Sitting along State Highway 2 between Kotulpur and Bankura, <strong>Bishnupur Bus Stand (Rasmancha / College Road belt)</strong> receives frequent expresses from Kolkata Esplanade (via Arambagh–Kamarpukur), Burdwan, Durgapur and Midnapore. All major terracotta monuments — Rasmancha, Jor Bangla, Shyamrai, and Baluchari weaving clusters — lie within a 10-minute toto ride from the stand.",
                "SH-2-এর ওপর অবস্থিত <strong>বিষ্ণুপুর বাস স্ট্যান্ড</strong> থেকে আরামবাগ–কামারপুকুর হয়ে কলকাতা, মেদিনীপুর ও বাঁকুড়ার নিয়মিত বাস চলে। স্ট্যান্ড থেকেই রাসমঞ্চ, জোড়বাংলা ও শ্যামরায় মন্দিরে ১০ মিনিটে টোটোয় পৌঁছানো যায়।",
            ),
            (
                "Reaching Mukutmanipur Dam via Khatra & Bankura",
                "মুকুটমণিপুর ড্যাম যাতায়াত: খাতড়া ও বাঁকুড়া রুট",
                "While select tourist/direct buses pull straight into <strong>Mukutmanipur Dam</strong> (Kangshabati &amp; Kumari confluence), most regular travelers ride frequent Bankura–Khatra, Adra–Khatra or Kolkata–Khatra expresses up to <strong>Khatra Bus Stand</strong> and hop a short 4 km local auto or trekker up to the dam gates and Ambikanagar view points.",
                "কিছু সরাসরি বাস মুকুটমণিপুর ড্যাম পর্যন্ত গেলেও বেশিরভাগ যাত্রী বাঁকুড়া বা কলকাতা থেকে <strong>খাতড়া বাস স্ট্যান্ডে</strong> নেমে মাত্র ৪ কিমি পথ টোটো বা অটোয় মুকুটমণিপুর ড্যামে যান।",
            ),
            (
                "Winter Picnic Rush & Afternoon Return Windows",
                "শীতের পিকনিক ও বিকেলে ফেরার সময়",
                "Between November and February, Bishnupur Mela and Mukutmanipur weekend tourism peak heavily. Notice that direct long-distance departures back to Kolkata or Burdwan wrap up earlier than metro corridors (typically between 2:00 PM and 4:30 PM, plus overnight coaches from Bankura town).",
                "নভেম্বর থেকে ফেব্রুয়ারি পর্যটনের মরসুমে প্রচুর ভিড় থাকে। মুকুটমণিপুর ও বিষ্ণুপুর থেকে ফেরার দূরপাল্লার সরাসরি বাস সাধারণত বিকেল ২টা থেকে সাড়ে ৪টের মধ্যেই ছাড়ে — তাই আগে থেকে সময় মিলিয়ে নিন।",
            ),
        ],
        "faqs": [
            ("How long is the bus ride from Kolkata to Bishnupur?", "Roughly 4.5 to 5.5 hours via Dankuni, Champadanga, Arambagh and Kamarpukur (~140 km).", "কলকাতা থেকে বাসে বিষ্ণুপুর যেতে কতক্ষণ লাগে?", "ডানকুনি, আরামবাগ ও কামারপুকুর হয়ে প্রায় ৪.৫ থেকে ৫.৫ ঘণ্টা সময় লাগে।"),
            ("Can I travel between Bishnupur and Mukutmanipur in a single day?", "Yes, take a morning Bankura/Taldangra bus from Bishnupur (~35 km to Bankura or via Taldangra–Simlapal to Khatra), then connect 4 km into Mukutmanipur.", "বিষ্ণুপুর থেকে কি দিনে দিনেই মুকুটমণিপুর ঘুরে ফেরা যায়?", "হ্যাঁ, বিষ্ণুপুর থেকে তালডাংরা/সিমলাপাল বা বাঁকুড়া হয়ে খাতড়া নেমে সহজেই মুকুটমণিপুর ঘুরে ফেরা যায়।"),
        ],
    },
    {
        "slug": "airport-newtown-ac-shuttle-bus-guide",
        "icon": "✈️",
        "tag_en": "Airport & New Town",
        "tag_bn": "এয়ারপোর্ট ও নিউটাউন",
        "title_en": "Kolkata Airport (Gate 1 & Terminal) & New Town AC Shuttle Guide",
        "title_bn": "কলকাতা এয়ারপোর্ট (১ নং গেট ও টার্মিনাল) ও নিউটাউন এসি বাস গাইড",
        "seo_title": "Kolkata Airport Gate 1 & New Town AC Bus Guide — VS Routes | BusJatri",
        "desc": "Airport & New Town bus boarding guide: Terminal AC VS shuttles vs Airport Gate 1 highway bays on VIP Road, Belghoria Expy, Sector V, Garia & Howrah links.",
        "summary_en": "Knowing when to wait at Airport Terminal Arrivals vs walking out to Jessore Road Gate 1 — plus New Town Biswa Bangla Gate & Eco Park AC bus links.",
        "summary_bn": "দমদম এয়ারপোর্ট টার্মিনাল এসি শাটল বনাম ১ নং গেট ভিআইপি/যশোর রোডের বাস, এবং নিউটাউন বিশ্ব বাংলা গেট ও ইকো পার্ক বাস গাইড।",
        "routes": [
            ("../bus-time-table/buses-from-airport", "All Buses from Airport", "এয়ারপোর্ট থেকে সব বাস"),
            ("../bus-time-table/buses-from-new-town", "All Buses from New Town", "নিউটাউন থেকে সব বাস"),
            ("../bus-time-table/new-town-to-howrah", "New Town → Howrah", "নিউটাউন → হাওড়া"),
            ("../bus-time-table/airport-gate-1-to-bbd-bag", "Airport Gate 1 → BBD Bag", "এয়ারপোর্ট ১ নং গেট → বিবাদী বাগ"),
            ("../bus-time-table/airport-domestic-terminus-to-garia-bus-stand", "Airport → Garia", "এয়ারপোর্ট → গড়িয়া"),
        ],
        "sections": [
            (
                "Terminal AC Bays vs Airport Gate 1 (Jessore Road)",
                "টার্মিনাল এসি কাউন্টার বনাম এয়ারপোর্ট ১ নং গেট",
                "Flyers with luggage find dedicated <strong>WBTC AC &amp; VS airport shuttles</strong> right outside Arrival Gate 2B/3A (heading toward Howrah Station, Esplanade, Garia via EM Bypass, New Town, and Barasat). Budget commuters with lighter bags often take the quick pedestrian walk to <strong>Airport Gate 1 (VIP Road / Jessore Road junction)</strong> where dozens of private and CSTC/WBTC buses run nonstop every few minutes.",
                "ভারী লাগেজ থাকলে টার্মিনালের অ্যারাইভাল গেটের বাইরে থেকেই <strong>WBTC VS এসি শাটল</strong> (হাওড়া, এসপ্ল্যানেড, গড়িয়া, নিউটাউন) পাওয়া যায়। তবে <strong>এয়ারপোর্ট ১ নং গেটে</strong> এলে কয়েক মিনিট পরপরই প্রায় সব রুটের সরকারি ও বেসরকারি বাস মেলে।",
            ),
            (
                "New Town Biswa Bangla Gate, Eco Park & Sector V Network",
                "নিউটাউন বিশ্ব বাংলা গেট, ইকো পার্ক ও সেক্টর ফাইভ",
                "Passing east down <strong>Major Arterial Road (MAR)</strong>, Airport–New Town–Garia shuttles serve Biswa Bangla Gate (Narkel Bagan), Eco Park Gate 1, Tata Medical Center, Unitech / Candor, and Shapoorji housing before crossing Salt Lake Sector V or Haldiram on VIP Road.",
                "<strong>নিউটাউন মেজর আর্টেরিয়াল রোড</strong> ধরে এসি ও নন-এসি বাস নারকেলবাগান (বিশ্ব বাংলা গেট), ইকো পার্ক, ইউনাইটেড টেক/ডিএলএফ ও সাপুরজি হয়ে সেক্টর ফাইভ ও গড়িয়ার দিকে যায়।",
            ),
            (
                "Late-Night Arrivals & Early Morning Flight Connections",
                "রাতের ফ্লাইট ও ভোরের এয়ারপোর্ট সংযোগ",
                "While Airport Gate 1 highway traffic runs till late evening, scheduled WBTC AC airport shuttles thin down after ~10:30 PM until ~5:30 AM. If landing between midnight and 5:00 AM, check terminal night-desk dispatch timings or exit to VIP Road Kaikhali/Gate 1 for early-morning suburban connectors.",
                "রাত সাড়ে ১০টার পর এয়ারপোর্ট শাটল সংখ্যা কমে আসে এবং ভোর সাড়ে ৫টা থেকে আবার পুরোদমে চলে। মাঝরাতে নামলে টার্মিনাল ডিসপ্যাচ ডেস্ক অথবা কৈখালি/১ নং গেট ভিআইপি রোড থেকে বিকল্প যোগাযোগ দেখে নিতে পারেন।",
            ),
        ],
        "faqs": [
            ("Are there direct buses from Kolkata Airport to Howrah Station?", "Yes, WBTC AC VS-2 and Airport–Howrah shuttles run from the terminal via VIP Road, Ultadanga and Sealdah/Central Avenue to Howrah Station.", "কলকাতা এয়ারপোর্ট থেকে হাওড়া স্টেশনের সরাসরি এসি বাস আছে?", "হ্যাঁ, টার্মিনাল থেকে ভিআইপি রোড ও উল্টোডাঙ্গা হয়ে হাওড়া স্টেশনগামী WBTC এসি শাটল চলে।"),
            ("How do I get from New Town Bus Stand to Sector V or Karunamoyee?", "Multiple WBTC AC and private buses along MAR connect New Town Eco Park/Narkel Bagan straight to College More (Sector V) and Karunamoyee within 15–25 minutes.", "নিউটাউন থেকে সেক্টর ফাইভ বা করুণাময়ী যাওয়ার বাস কতক্ষণ লাগে?", "নারকেলবাগান/ইকো পার্ক থেকে ১৫–২৫ মিনিটেই সেক্টর ফাইভ ও করুণাময়ীগামী অসংখ্য বাস পাওয়া যায়।"),
        ],
    },
]


def render_shell(title, desc, canonical, body_html, schema_json, og_img=None):
    hdr = header_html()
    ftr = footer_html("../")
    og_image_url = og_img or f"{BASE}/og-image.png"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{esc(canonical)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="article">
<meta property="og:url" content="{esc(canonical)}">
<meta property="og:image" content="{esc(og_image_url)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{esc(og_image_url)}">
<meta name="theme-color" content="#b8791f">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="icon" type="image/png" sizes="48x48" href="/favicon.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png" />
<link rel="stylesheet" href="../css/seo.css">
<link rel="stylesheet" href="../css/extras.css">
{HEAD_DARK}{GA4}<style>
.g-wrap{{max-width:820px;margin:0 auto;padding:18px 18px 52px}}
.g-crumb{{display:flex;align-items:center;flex-wrap:wrap;gap:6px;font-size:13px;font-weight:500;line-height:1.4;color:var(--ink-dim,#5e5645);margin:0 0 14px}}
.g-crumb a{{color:var(--amber-ink,#6b4610);text-decoration:none;font-weight:600;display:inline-flex;align-items:center;min-height:30px}}
.g-crumb>span{{display:inline-flex;align-items:center;min-height:30px}}
.g-hero{{background:linear-gradient(135deg,var(--surface,#fffcf4),var(--surface-2,#f6f0e2));border:1px solid var(--line,rgba(33,28,22,.13));border-radius:18px;padding:22px 22px 20px;margin-bottom:20px}}
.g-eyebrow{{display:inline-flex;align-items:center;gap:6px;padding:4px 11px;border-radius:999px;background:var(--amber-soft,#f6e7c6);color:var(--amber-ink,#6b4610);font-size:11.5px;font-weight:700;text-transform:uppercase;letter-spacing:.06em;margin-bottom:10px}}
.g-hero h1{{font-family:var(--font-display,'Fraunces',Georgia,serif);font-size:clamp(1.45rem,3.4vw,2rem);line-height:1.25;margin:0 0 10px;color:var(--ink,#211c16)}}
.g-lead{{font-size:14.5px;line-height:1.65;color:var(--ink-dim,#5e5546);margin:0}}
.g-meta{{font-size:12px;color:var(--ink-dim,#7a7060);margin-top:10px}}
.g-visual{{margin:0 0 18px;background:var(--surface,#fffcf4);border:1px solid var(--line,rgba(33,28,22,.13));border-radius:16px;overflow:hidden}}
.g-visual-row{{display:grid;grid-template-columns:1fr;gap:0}}
@media(min-width:680px){{.g-visual-row.has-photo{{grid-template-columns:280px 1fr;align-items:stretch}}}}
.g-visual img{{display:block;width:100%;height:100%;max-height:210px;object-fit:cover;background:var(--surface-2,#efe6d3)}}
.g-svg-box{{padding:14px 16px;display:flex;flex-direction:column;justify-content:center}}
.g-svg-box svg{{width:100%;height:auto;display:block}}
.g-visual figcaption{{padding:8px 14px;font-size:12px;color:var(--ink-dim,#6f6653);border-top:1px dashed var(--line,rgba(33,28,22,.13));background:var(--surface-2,#efe6d3)}}
.g-sec{{background:var(--surface,#fffcf4);border:1px solid var(--line,rgba(33,28,22,.12));border-radius:15px;padding:18px 20px;margin-bottom:16px}}
.g-sec h2{{font-size:1.12rem;line-height:1.35;margin:0 0 10px;color:var(--ink,#211c16)}}
.g-sec p{{font-size:14.5px;line-height:1.72;color:var(--ink-dim,#4e463a);margin:0}}
.g-sec strong{{color:var(--ink,#211c16)}}
.g-links{{margin:20px 0}}
.g-links h2{{font-size:1rem;margin:0 0 10px;color:var(--ink,#211c16)}}
.g-chip-grid{{display:flex;flex-wrap:wrap;gap:8px}}
.g-chip{{display:inline-flex;align-items:center;gap:6px;background:var(--surface,#fffcf4);border:1px solid var(--line,rgba(33,28,22,.15));border-radius:999px;padding:8px 14px;font-size:13px;font-weight:600;color:var(--ink,#211c16);text-decoration:none;transition:border-color .15s}}
.g-chip:hover{{border-color:var(--amber,#b8791f);color:var(--amber-ink,#6b4610);text-decoration:none}}
.g-filters{{display:flex;flex-wrap:wrap;gap:7px;margin:14px 0 4px}}
.g-flt{{border:1px solid var(--line,rgba(33,28,22,.15));background:var(--surface,#fffcf4);color:var(--ink-dim,#5e5546);border-radius:999px;padding:6px 12px;font-size:12.5px;font-weight:700;cursor:pointer;font-family:inherit;transition:background .14s,border-color .14s,color .14s}}
.g-flt:hover{{border-color:var(--amber,#b8791f);color:var(--ink,#211c16)}}
.g-flt.is-on{{background:var(--amber-soft,#f6e7c6);border-color:var(--amber,#b8791f);color:var(--amber-ink,#6b4610)}}
.g-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px;margin-top:16px}}
.g-card{{display:flex;flex-direction:column;justify-content:space-between;background:var(--surface,#fffcf4);border:1px solid var(--line,rgba(33,28,22,.14));border-radius:16px;padding:0;overflow:hidden;text-decoration:none;color:inherit;transition:transform .16s ease,box-shadow .16s ease,border-color .16s ease}}
.g-card:hover{{transform:translateY(-2px);box-shadow:0 8px 20px rgba(50,35,10,.08);border-color:var(--amber,#b8791f);text-decoration:none}}
.g-card-thumb{{width:100%;aspect-ratio:16/9;overflow:hidden;background:var(--surface-2,#efe6d3);border-bottom:1px solid var(--line,rgba(33,28,22,.1))}}
.g-card-thumb img{{width:100%;height:100%;object-fit:cover;display:block}}
.g-card-body{{padding:14px 16px 6px}}
.g-card-top{{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:8px}}
.g-card-ic{{width:30px;height:30px;border-radius:9px;display:inline-flex;align-items:center;justify-content:center;background:var(--amber-soft,#f6e7c6);color:var(--amber-ink,#6b4610)}}
.g-card-tag{{font-size:11px;font-weight:700;padding:3px 9px;border-radius:999px;background:var(--amber-soft,#f6e7c6);color:var(--amber-ink,#6b4610)}}
.g-card h2{{font-size:1.02rem;line-height:1.35;margin:0 0 8px;color:var(--ink,#211c16)}}
.g-card p{{font-size:13.2px;line-height:1.55;color:var(--ink-dim,#5e5546);margin:0 0 10px}}
.g-card-go{{display:block;padding:0 16px 14px;font-size:12.5px;font-weight:700;color:var(--amber-ink,#6b4610)}}
.g-faq details{{background:var(--surface,#fffcf4);border:1px solid var(--line,rgba(33,28,22,.13));border-radius:12px;margin:8px 0}}
.g-faq summary{{padding:12px 15px;cursor:pointer;font-weight:600;font-size:14px;color:var(--ink,#211c16);list-style:none}}
.g-faq summary::-webkit-details-marker{{display:none}}
.g-faq .gfa{{padding:0 15px 13px;font-size:13.5px;line-height:1.6;color:var(--ink-dim,#554)}}
</style>
<script type="application/ld+json">{schema_json}</script>
</head>
<body>
{hdr}
<main class="g-wrap">
{body_html}
</main>
{ftr}
<script defer src="../js/lang.js"></script>
<script defer src="../js/hdr.js"></script>
<script defer src="/js/cookie-consent.js"></script>
</body>
</html>
"""


REGION_MAP = {
    "esplanade-babughat-bus-stand-guide": "kolkata",
    "karunamoyee-salt-lake-bus-stand-guide": "kolkata",
    "howrah-santragachi-airport-bus-guide": "kolkata",
    "airport-newtown-ac-shuttle-bus-guide": "kolkata",
    "barasat-champadali-north-24parganas-guide": "kolkata",
    "kolkata-to-digha-bus-travel-guide": "south",
    "haldia-contai-purba-medinipur-bus-guide": "south",
    "midnapore-kharagpur-bus-stand-guide": "south",
    "arambagh-tarakeswar-hooghly-bus-guide": "south",
    "durgapur-asansol-burdwan-gt-road-guide": "gtroad",
    "sbstc-nbstc-wbtc-bus-booking-guide": "gtroad",
    "bankura-purulia-jangalmahal-bus-guide": "west",
    "bankura-gobindanagar-bus-stand-guide": "west",
    "bishnupur-mukutmanipur-weekend-bus-guide": "west",
    "krishnanagar-mayapur-nadia-bus-guide": "central",
    "berhampore-mohana-murshidabad-bus-guide": "central",
    "bolpur-tarapith-suri-birbhum-bus-guide": "central",
    "siliguri-tenzing-norgay-north-bengal-guide": "north",
    "malda-rathbari-gourkanya-bus-guide": "north",
    "cooch-behar-alipurduar-dooars-bus-guide": "north",
}

GUIDE_PLACE_IMG = {
    "esplanade-babughat-bus-stand-guide": ("places/kolkata.webp", "Kolkata bus corridor & Esplanade heritage terminus", "কলকাতা ও এসপ্ল্যানেড বাস টার্মিনাস চিত্র"),
    "karunamoyee-salt-lake-bus-stand-guide": ("places/karunamoyee.webp", "Karunamoyee Central Bus Terminus & Salt Lake Sector V metro hub", "করুণাময়ী সেন্ট্রাল বাস টার্মিনাস ও সল্টলেক হাব"),
    "howrah-santragachi-airport-bus-guide": ("places/howrah.webp", "Howrah Station riverfront bus terminus & rail-to-bus transfer bays", "হাওড়া স্টেশন ও নদীর পাড়ের বাস টার্মিনাস"),
    "airport-newtown-ac-shuttle-bus-guide": ("places/airport-newtown.webp", "Kolkata Airport & New Town Biswa Bangla Gate AC shuttle corridor", "কলকাতা এয়ারপোর্ট ও নিউটাউন বিশ্ব বাংলা গেট এসি বাস রুট"),
    "barasat-champadali-north-24parganas-guide": ("places/barasat.webp", "Barasat Champadali & North 24 Parganas highway bus gateway", "বারাসাত চম্পাদালি ও উত্তর ২৪ পরগনা বাস রুট"),
    "kolkata-to-digha-bus-travel-guide": ("places/digha.webp", "Kolkata to Digha coastal route via Kolaghat & Contai", "কলকাতা থেকে দীঘা উপকূলীয় বাস রুট"),
    "haldia-contai-purba-medinipur-bus-guide": ("places/mandarmani.webp", "Purba Medinipur coastal highway — Haldia, Contai & Mandarmani", "পূর্ব মেদিনীপুর উপকূলীয় হাইওয়ে"),
    "arambagh-tarakeswar-hooghly-bus-guide": ("places/arambagh.webp", "Arambagh, Tarakeswar & Hooghly rural Bengal bus corridor", "আরামবাগ, তারকেশ্বর ও হুগলি গ্রামীণ বাস রুট"),
    "durgapur-asansol-burdwan-gt-road-guide": ("places/durgapur.webp", "Durgapur, Asansol & Burdwan NH-19 GT Road express corridor", "দুর্গাপুর, আসানসোল ও বর্ধমান জিটি রোড এক্সপ্রেস রুট"),
    "sbstc-nbstc-wbtc-bus-booking-guide": ("ops/sbstc.webp", "West Bengal state corporation buses — SBSTC, NBSTC & WBTC booking", "পশ্চিমবঙ্গ সরকারি বাস (SBSTC, NBSTC, WBTC) বুকিং"),
    "siliguri-tenzing-norgay-north-bengal-guide": ("places/darjeeling.webp", "North Bengal foothills — Siliguri TNCBT to Darjeeling & Dooars", "শিলিগুড়ি TNCBT থেকে দার্জিলিং ও ডুয়ার্স রুট"),
    "malda-rathbari-gourkanya-bus-guide": ("places/malda.webp", "Malda Rathbari & Gourkanya highway hub on NH-12", "মালদা রথবাড়ি ও গৌড়কন্যা NH-12 বাস হাব"),
    "cooch-behar-alipurduar-dooars-bus-guide": ("places/cooch-behar.webp", "Cooch Behar, Alipurduar & Dooars North Bengal bus network", "কোচবিহার, আলিপুরদুয়ার ও ডুয়ার্স বাস নেটওয়ার্ক"),
    "bankura-gobindanagar-bus-stand-guide": ("places/bankura.webp", "Bankura Gobindanagar bus hub connecting Durgapur & Rarh Bengal", "বাঁকুড়া গোবিন্দনগর বাস স্ট্যান্ড ও রুট"),
    "bankura-purulia-jangalmahal-bus-guide": ("places/purulia.webp", "Purulia & Jangalmahal bus corridor across Ajodhya foothills", "পুরুলিয়া ও জঙ্গলমহল বাস করিডোর"),
    "bishnupur-mukutmanipur-weekend-bus-guide": ("places/bishnupur.webp", "Bishnupur terracotta heritage & Mukutmanipur weekend route", "বিষ্ণুপুর ও মুকুটমণিপুর ভ্রমণ রুট"),
    "bolpur-tarapith-suri-birbhum-bus-guide": ("places/bolpur.webp", "Bolpur Santiniketan, Suri & Tarapith Birbhum bus belt", "বোলপুর শান্তিনিকেতন, সিউড়ি ও তারাপীঠ রুট"),
    "krishnanagar-mayapur-nadia-bus-guide": ("places/mayapur.webp", "Nadia transit corridor — Krishnanagar to Mayapur & Nabadwip", "কৃষ্ণনগর থেকে মায়াপুর ও নবদ্বীপ বাস রুট"),
    "berhampore-mohana-murshidabad-bus-guide": ("places/berhampore.webp", "Berhampore Mohana & Murshidabad Hazarduari highway corridor", "বহরমপুর মোহনা ও মুর্শিদাবাদ বাস করিডোর"),
    "midnapore-kharagpur-bus-stand-guide": ("places/jhargram.webp", "Paschim Medinipur, Kharagpur & Jhargram highway links", "পশ্চিম মেদিনীপুর, খড়্গপুর ও ঝাড়গ্রাম রুট"),
}


def _svg_wrap_lines(lbl, max_chars=15):
    """Split a corridor/stop label cleanly into 1 or 2 short lines without mid-word cuts."""
    s = str(lbl or "").replace("All Buses from ", "").strip()
    s = re.sub(r"\s*\([^)]*\)", "", s).strip() or s
    if "→" in s or "->" in s:
        parts = [p.strip() for p in re.split(r"→|->", s, maxsplit=1)]
        if len(parts) == 2 and parts[0] and parts[1]:
            return [parts[0][:max_chars].strip(), f"→ {parts[1][:max_chars - 2].strip()}"]
    if len(s) <= max_chars:
        return [s]
    words = s.split()
    l1, l2 = [], []
    for w in words:
        cand = (" ".join(l1 + [w])).strip()
        if len(cand) <= max_chars and not l2:
            l1.append(w)
        else:
            l2.append(w)
    if not l1:
        return [s[:max_chars]]
    out = [" ".join(l1)]
    if l2:
        t2 = " ".join(l2)
        if len(t2) > max_chars:
            t2 = l2[0][:max_chars]
        out.append(t2)
    return out


def render_guide_visual(g):
    """Render an authentic copyright-free visual (matching WebP illustration + corridor schematic SVG)."""
    nodes = [l_en for _, l_en, _ in g["routes"][:4]]
    n_cnt = max(1, len(nodes))
    pts_x = [280] if n_cnt == 1 else [82 + round(i * (396 / (n_cnt - 1))) for i in range(n_cnt)]
    node_svg = []
    if len(pts_x) >= 2:
        node_svg.append(
            f'<line x1="{pts_x[0]}" y1="48" x2="{pts_x[-1]}" y2="48" '
            'stroke="var(--amber,#b8791f)" stroke-width="3" stroke-dasharray="6 5" opacity="0.7"/>'
        )
    for x, lbl in zip(pts_x, nodes):
        lines = _svg_wrap_lines(lbl, 15)
        tspans = "".join(
            f'<tspan x="{x}" dy="{"0" if i == 0 else "13"}">{esc(ln)}</tspan>'
            for i, ln in enumerate(lines)
        )
        node_svg.append(
            f'<circle cx="{x}" cy="48" r="6" fill="var(--surface,#fffcf4)" stroke="var(--amber-ink,#6b4610)" stroke-width="2.5"/>'
            f'<text x="{x}" y="72" text-anchor="middle" font-size="10.5" font-weight="600" fill="var(--ink,#211c16)">{tspans}</text>'
        )
    corridor_svg = (
        '<svg viewBox="0 0 560 112" role="img" aria-label="Corridor schematic">'
        f'<text x="14" y="20" font-size="10.5" font-weight="700" letter-spacing="1" fill="var(--amber-ink,#6b4610)">CORRIDOR LINKS · {esc(g["tag_en"].upper())}</text>'
        + "".join(node_svg)
        + "</svg>"
    )

    photo = GUIDE_PLACE_IMG.get(g["slug"])
    if photo:
        rel_fn, cap_en, cap_bn = photo
        return (
            '<figure class="g-visual">'
            '<div class="g-visual-row has-photo">'
            f'<img src="../img/{esc(rel_fn)}" alt="{esc(cap_en)}" width="480" height="270" loading="eager" decoding="async">'
            f'<div class="g-svg-box">{corridor_svg}</div>'
            '</div>'
            f'<figcaption><span class="label-en">{esc(cap_en)}</span><span class="label-bn">{esc(cap_bn)}</span></figcaption>'
            '</figure>'
        )
    return (
        '<figure class="g-visual">'
        f'<div class="g-svg-box">{corridor_svg}</div>'
        f'<figcaption><span class="label-en">{esc(g["title_en"])} — BusJatri route overview</span>'
        f'<span class="label-bn">{esc(g["title_bn"])} — রুট সংযোগ চিত্র</span></figcaption>'
        '</figure>'
    )


def build_index():
    cards = []
    for g in GUIDES:
        reg = REGION_MAP.get(g["slug"], "south")
        photo = GUIDE_PLACE_IMG.get(g["slug"])
        thumb_html = (
            f'<div class="g-card-thumb"><img src="../img/{esc(photo[0])}" alt="{esc(photo[1])}" width="480" height="270" loading="lazy" decoding="async"></div>'
            if photo else ""
        )
        cards.append(f"""<a class="g-card" data-reg="{esc(reg)}" href="{esc(g['slug'])}">
  <div>
    {thumb_html}
    <div class="g-card-body">
      <div class="g-card-top">
        <span class="g-card-ic" aria-hidden="true">{svg_icon(g['icon'], 16)}</span>
        <span class="g-card-tag"><span class="label-en">{esc(g['tag_en'])}</span><span class="label-bn">{esc(g['tag_bn'])}</span></span>
      </div>
      <h2><span class="label-en">{esc(g['title_en'])}</span><span class="label-bn">{esc(g['title_bn'])}</span></h2>
      <p><span class="label-en">{esc(g['summary_en'])}</span><span class="label-bn">{esc(g['summary_bn'])}</span></p>
    </div>
  </div>
  <span class="g-card-go"><span class="label-en">Read Guide &rarr;</span><span class="label-bn">গাইড পড়ুন &rarr;</span></span>
</a>""")

    body = f"""<div class="g-crumb"><a href="../"><span class="label-en">Home</span><span class="label-bn">হোম</span></a> › <span class="label-en">Travel &amp; Bus Stand Guides</span><span class="label-bn">ভ্রমণ ও বাস স্ট্যান্ড গাইড</span></div>
<section class="g-hero">
  <span class="g-eyebrow">{svg_icon("compass", 14)} <span class="label-en">20 West Bengal Bus Stand &amp; Route Guides</span><span class="label-bn">পশ্চিমবঙ্গের ২০টি বাস স্ট্যান্ড ও ভ্রমণ গাইড</span></span>
  <h1><span class="label-en">Bus Stand, Highway &amp; Ticketing Guides</span><span class="label-bn">বাস স্ট্যান্ড, হাইওয়ে ও টিকিট গাইড</span></h1>
  <p class="g-lead"><span class="label-en">Practical boarding bay maps, Metro &amp; railway station transfers, highway stoppages, and corporation rules across West Bengal — covering Kolkata hubs, South Bengal coast, GT Road, Jangalmahal, Nadia–Birbhum &amp; North Bengal.</span><span class="label-bn">কলকাতা, দক্ষিণবঙ্গ, জিটি রোড, জঙ্গলমহল, নদিয়া–মুর্শিদাবাদ–বীরভূম এবং উত্তরবঙ্গের প্রধান বাস টার্মিনাস, মেট্রো/রেল সংযোগ ও টিকিট নিয়মের সম্পূর্ণ ভ্রমণ সহায়িকা।</span></p>
  <div class="g-filters" id="gFilters" role="group" aria-label="Filter guides by region">
    <button type="button" class="g-flt is-on" data-reg="all"><span class="label-en">All (20)</span><span class="label-bn">সব (২০)</span></button>
    <button type="button" class="g-flt" data-reg="kolkata"><span class="label-en">Kolkata &amp; Suburbs</span><span class="label-bn">কলকাতা ও শহরতলি</span></button>
    <button type="button" class="g-flt" data-reg="south"><span class="label-en">Medinipur, Digha &amp; Hooghly</span><span class="label-bn">মেদিনীপুর, দীঘা ও হুগলি</span></button>
    <button type="button" class="g-flt" data-reg="west"><span class="label-en">Bankura, Purulia &amp; Bishnupur</span><span class="label-bn">বাঁকুড়া, পুরুলিয়া ও বিষ্ণুপুর</span></button>
    <button type="button" class="g-flt" data-reg="gtroad"><span class="label-en">GT Road &amp; Booking</span><span class="label-bn">জিটি রোড ও বুকিং</span></button>
    <button type="button" class="g-flt" data-reg="central"><span class="label-en">Nadia, Berhampore &amp; Birbhum</span><span class="label-bn">নদিয়া, বহরমপুর ও বীরভূম</span></button>
    <button type="button" class="g-flt" data-reg="north"><span class="label-en">Malda, Siliguri &amp; Dooars</span><span class="label-bn">মালদা, শিলিগুড়ি ও ডুয়ার্স</span></button>
  </div>
</section>
<section class="g-grid" id="gGrid" aria-label="All West Bengal Bus Guides">
{''.join(cards)}
</section>
<script>(function(){{var f=document.getElementById('gFilters'),g=document.getElementById('gGrid');if(!f||!g)return;f.addEventListener('click',function(e){{var b=e.target.closest('.g-flt');if(!b)return;var reg=b.getAttribute('data-reg');f.querySelectorAll('.g-flt').forEach(function(x){{x.classList.toggle('is-on',x===b);}});g.querySelectorAll('.g-card').forEach(function(c){{c.style.display=(reg==='all'||c.getAttribute('data-reg')===reg)?'flex':'none';}});}});}})();</script>"""

    schema = json.dumps({
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "CollectionPage",
                "name": "West Bengal Bus Stand & Travel Guides | BusJatri",
                "url": f"{BASE}/guides/",
                "description": "Practical West Bengal bus terminal boarding guides, Metro transfers, highway routes & SBSTC/NBSTC/WBTC rules.",
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{BASE}/"},
                    {"@type": "ListItem", "position": 2, "name": "Travel Guides", "item": f"{BASE}/guides/"},
                ],
            },
        ],
    }, ensure_ascii=False)

    return render_shell(
        "West Bengal Bus Stand & Travel Guides (20 Hubs) | BusJatri",
        "Practical bus boarding guides for Esplanade, Karunamoyee, Howrah, Airport, Barasat, Digha, Haldia, Midnapore, Bankura, Siliguri, Malda, Berhampore & more.",
        f"{BASE}/guides/",
        body,
        schema,
    )


def build_guide(g):
    sec_html = []
    for h_en, h_bn, p_en, p_bn in g["sections"]:
        sec_html.append(f"""<section class="g-sec">
  <h2><span class="label-en">{esc(h_en)}</span><span class="label-bn">{esc(h_bn)}</span></h2>
  <p><span class="label-en">{p_en}</span><span class="label-bn">{p_bn}</span></p>
</section>""")

    route_chips = []
    for href, l_en, l_bn in g["routes"]:
        route_chips.append(
            f'<a class="g-chip" href="{esc(href)}">{svg_icon("bus", 14)} <span class="label-en">{esc(l_en)}</span><span class="label-bn">{esc(l_bn)}</span></a>'
        )

    faq_items = []
    faq_entities = []
    for q_en, a_en, q_bn, a_bn in g["faqs"]:
        faq_items.append(f"""<details>
  <summary><span class="label-en">{esc(q_en)}</span><span class="label-bn">{esc(q_bn)}</span></summary>
  <div class="gfa"><span class="label-en">{esc(a_en)}</span><span class="label-bn">{esc(a_bn)}</span></div>
</details>""")
        faq_entities.append({
            "@type": "Question",
            "name": q_en,
            "acceptedAnswer": {"@type": "Answer", "text": a_en},
        })

    other_cards = []
    for o in GUIDES:
        if o["slug"] == g["slug"]:
            continue
        other_cards.append(
            f'<a class="g-chip" href="{esc(o["slug"])}">{svg_icon(o["icon"], 14)} <span class="label-en">{esc(o["tag_en"])}</span><span class="label-bn">{esc(o["tag_bn"])}</span></a>'
        )

    visual_html = render_guide_visual(g)
    body = f"""<div class="g-crumb"><a href="../"><span class="label-en">Home</span><span class="label-bn">হোম</span></a> › <a href="./"><span class="label-en">Travel Guides</span><span class="label-bn">ভ্রমণ গাইড</span></a> › <span class="label-en">{esc(g['tag_en'])}</span><span class="label-bn">{esc(g['tag_bn'])}</span></div>
<article>
<header class="g-hero">
  <span class="g-eyebrow">{svg_icon(g['icon'], 14)} <span class="label-en">{esc(g['tag_en'])}</span><span class="label-bn">{esc(g['tag_bn'])}</span></span>
  <h1><span class="label-en">{esc(g['title_en'])}</span><span class="label-bn">{esc(g['title_bn'])}</span></h1>
  <p class="g-lead"><span class="label-en">{esc(g['summary_en'])}</span><span class="label-bn">{esc(g['summary_bn'])}</span></p>
  <div class="g-meta"><span class="label-en">Updated {TODAY} · West Bengal commuter reference</span><span class="label-bn">আপডেট {TODAY} · পশ্চিমবঙ্গ যাত্রী নির্দেশিকা</span></div>
</header>
{visual_html}
{''.join(sec_html)}
<section class="g-links">
  <h2><span class="label-en">Popular Timetables Covered in This Guide</span><span class="label-bn">এই গাইড সম্পর্কিত জনপ্রিয় রুট</span></h2>
  <div class="g-chip-grid">{''.join(route_chips)}</div>
</section>
<section class="g-faq" aria-label="Frequently Asked Questions">
  <h2 style="font-size:1.05rem;margin:20px 0 8px"><span class="label-en">Quick Questions</span><span class="label-bn">সাধারণ প্রশ্নোত্তর</span></h2>
  {''.join(faq_items)}
</section>
<section class="g-links" style="margin-top:24px">
  <h2><span class="label-en">More West Bengal Bus Guides</span><span class="label-bn">অন্যান্য বাস ও স্ট্যান্ড গাইড</span></h2>
  <div class="g-chip-grid">{''.join(other_cards)}</div>
</section>
</article>"""

    canonical = f"{BASE}/guides/{g['slug']}"
    photo_info = GUIDE_PLACE_IMG.get(g["slug"])
    art_img = f"{BASE}/img/{photo_info[0]}" if photo_info else f"{BASE}/og-image.png"
    schema = json.dumps({
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Article",
                "headline": g["title_en"],
                "description": g["desc"],
                "image": art_img,
                "dateModified": TODAY,
                "datePublished": "2026-12-08",
                "author": {"@type": "Person", "name": "Suvash M"},
                "publisher": {"@type": "Organization", "name": "BusJatri", "url": f"{BASE}/"},
                "mainEntityOfPage": canonical,
            },
            {
                "@type": "FAQPage",
                "mainEntity": faq_entities,
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{BASE}/"},
                    {"@type": "ListItem", "position": 2, "name": "Travel Guides", "item": f"{BASE}/guides/"},
                    {"@type": "ListItem", "position": 3, "name": g["title_en"], "item": canonical},
                ],
            },
        ],
    }, ensure_ascii=False)

    return render_shell(g["seo_title"], g["desc"], canonical, body, schema, og_img=art_img)


def update_sitemap():
    sm_path = ROOT / "sitemap-extra.xml"
    if not sm_path.exists():
        return
    txt = sm_path.read_text(encoding="utf-8")
    urls = [f"{BASE}/guides/"] + [f"{BASE}/guides/{g['slug']}" for g in GUIDES]
    adds = []
    for u in urls:
        if f"<loc>{u}</loc>" not in txt:
            adds.append(f"<url><loc>{u}</loc><lastmod>{TODAY}</lastmod><priority>0.8</priority></url>\n")
    if adds:
        txt = txt.replace("</urlset>", "".join(adds) + "</urlset>")
        sm_path.write_text(txt, encoding="utf-8")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "index.html").write_text(build_index(), encoding="utf-8")
    for g in GUIDES:
        (OUT / f"{g['slug']}.html").write_text(build_guide(g), encoding="utf-8")
    update_sitemap()
    print(f"gen_guides: wrote guides/index.html + {len(GUIDES)} guide pages")


if __name__ == "__main__":
    main()
