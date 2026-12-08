#!/usr/bin/env python3
"""Generate BusJatri's dedicated Travel & Bus Stand Guides hub (/guides/) and 8 unique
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
]


def render_shell(title, desc, canonical, body_html, schema_json):
    hdr = header_html()
    ftr = footer_html("../")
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
<meta property="og:image" content="{BASE}/og-image.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#b8791f">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="icon" type="image/png" sizes="48x48" href="/favicon.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png" />
<link rel="stylesheet" href="../css/seo.css">
<link rel="stylesheet" href="../css/extras.css">
{HEAD_DARK}{GA4}<style>
.g-wrap{{max-width:820px;margin:0 auto;padding:18px 18px 52px}}
.g-crumb{{font-size:12.5px;color:var(--ink-dim,#6f6653);margin:0 0 14px}}
.g-crumb a{{color:var(--amber-ink,#6b4610);text-decoration:none;font-weight:600}}
.g-hero{{background:linear-gradient(135deg,var(--surface,#fffcf4),var(--surface-2,#f6f0e2));border:1px solid var(--line,rgba(33,28,22,.13));border-radius:18px;padding:22px 22px 20px;margin-bottom:20px}}
.g-eyebrow{{display:inline-flex;align-items:center;gap:6px;padding:4px 11px;border-radius:999px;background:var(--amber-soft,#f6e7c6);color:var(--amber-ink,#6b4610);font-size:11.5px;font-weight:700;text-transform:uppercase;letter-spacing:.06em;margin-bottom:10px}}
.g-hero h1{{font-family:var(--font-display,'Fraunces',Georgia,serif);font-size:clamp(1.45rem,3.4vw,2rem);line-height:1.25;margin:0 0 10px;color:var(--ink,#211c16)}}
.g-lead{{font-size:14.5px;line-height:1.65;color:var(--ink-dim,#5e5546);margin:0}}
.g-meta{{font-size:12px;color:var(--ink-dim,#7a7060);margin-top:10px}}
.g-sec{{background:var(--surface,#fffcf4);border:1px solid var(--line,rgba(33,28,22,.12));border-radius:15px;padding:18px 20px;margin-bottom:16px}}
.g-sec h2{{font-size:1.12rem;line-height:1.35;margin:0 0 10px;color:var(--ink,#211c16)}}
.g-sec p{{font-size:14.5px;line-height:1.72;color:var(--ink-dim,#4e463a);margin:0}}
.g-sec strong{{color:var(--ink,#211c16)}}
.g-links{{margin:20px 0}}
.g-links h2{{font-size:1rem;margin:0 0 10px;color:var(--ink,#211c16)}}
.g-chip-grid{{display:flex;flex-wrap:wrap;gap:8px}}
.g-chip{{display:inline-flex;align-items:center;gap:6px;background:var(--surface,#fffcf4);border:1px solid var(--line,rgba(33,28,22,.15));border-radius:999px;padding:8px 14px;font-size:13px;font-weight:600;color:var(--ink,#211c16);text-decoration:none;transition:border-color .15s}}
.g-chip:hover{{border-color:var(--amber,#b8791f);color:var(--amber-ink,#6b4610);text-decoration:none}}
.g-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px;margin-top:16px}}
.g-card{{display:flex;flex-direction:column;justify-content:space-between;background:var(--surface,#fffcf4);border:1px solid var(--line,rgba(33,28,22,.14));border-radius:16px;padding:18px;text-decoration:none;color:inherit;transition:transform .16s ease,box-shadow .16s ease,border-color .16s ease}}
.g-card:hover{{transform:translateY(-2px);box-shadow:0 8px 20px rgba(50,35,10,.08);border-color:var(--amber,#b8791f);text-decoration:none}}
.g-card-top{{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:8px}}
.g-card-ic{{font-size:22px}}
.g-card-tag{{font-size:11px;font-weight:700;padding:3px 9px;border-radius:999px;background:var(--amber-soft,#f6e7c6);color:var(--amber-ink,#6b4610)}}
.g-card h2{{font-size:1.02rem;line-height:1.35;margin:0 0 8px;color:var(--ink,#211c16)}}
.g-card p{{font-size:13.2px;line-height:1.55;color:var(--ink-dim,#5e5546);margin:0 0 12px}}
.g-card-go{{font-size:12.5px;font-weight:700;color:var(--amber-ink,#6b4610)}}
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


def build_index():
    cards = []
    for g in GUIDES:
        cards.append(f"""<a class="g-card" href="{esc(g['slug'])}">
  <div>
    <div class="g-card-top">
      <span class="g-card-ic" aria-hidden="true">{g['icon']}</span>
      <span class="g-card-tag"><span class="label-en">{esc(g['tag_en'])}</span><span class="label-bn">{esc(g['tag_bn'])}</span></span>
    </div>
    <h2><span class="label-en">{esc(g['title_en'])}</span><span class="label-bn">{esc(g['title_bn'])}</span></h2>
    <p><span class="label-en">{esc(g['summary_en'])}</span><span class="label-bn">{esc(g['summary_bn'])}</span></p>
  </div>
  <span class="g-card-go"><span class="label-en">Read Guide &rarr;</span><span class="label-bn">গাইড পড়ুন &rarr;</span></span>
</a>""")

    body = f"""<div class="g-crumb"><a href="../"><span class="label-en">Home</span><span class="label-bn">হোম</span></a> › <span class="label-en">Travel &amp; Bus Stand Guides</span><span class="label-bn">ভ্রমণ ও বাস স্ট্যান্ড গাইড</span></div>
<section class="g-hero">
  <span class="g-eyebrow">🧭 <span class="label-en">West Bengal Bus Travel Guides</span><span class="label-bn">পশ্চিমবঙ্গ বাস ভ্রমণ গাইড</span></span>
  <h1><span class="label-en">Bus Stand, Highway &amp; Ticketing Guides</span><span class="label-bn">বাস স্ট্যান্ড, হাইওয়ে ও টিকিট গাইড</span></h1>
  <p class="g-lead"><span class="label-en">Practical boarding bay maps, Metro &amp; railway station transfers, highway stoppages, and corporation rules across West Bengal — researched to help commuters beyond raw departure tables.</span><span class="label-bn">পশ্চিমবঙ্গের প্রধান বাস টার্মিনাস, মেট্রো/রেল সংযোগ, হাইওয়ে বিরতি এবং সরকারি-বেসরকারি বাসের টিকিট নিয়মের সম্পূর্ণ ভ্রমণ সহায়িকা।</span></p>
</section>
<section class="g-grid" aria-label="All West Bengal Bus Guides">
{''.join(cards)}
</section>"""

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
        "West Bengal Bus Stand & Travel Guides | BusJatri",
        "Practical bus boarding guides for Esplanade, Karunamoyee, Howrah, Airport, Digha, Siliguri, Durgapur, Bankura & SBSTC/NBSTC buses on BusJatri.",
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
            f'<a class="g-chip" href="{esc(href)}">🚌 <span class="label-en">{esc(l_en)}</span><span class="label-bn">{esc(l_bn)}</span></a>'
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
            f'<a class="g-chip" href="{esc(o["slug"])}">{o["icon"]} <span class="label-en">{esc(o["tag_en"])}</span><span class="label-bn">{esc(o["tag_bn"])}</span></a>'
        )

    body = f"""<div class="g-crumb"><a href="../"><span class="label-en">Home</span><span class="label-bn">হোম</span></a> › <a href="./"><span class="label-en">Travel Guides</span><span class="label-bn">ভ্রমণ গাইড</span></a> › <span class="label-en">{esc(g['tag_en'])}</span><span class="label-bn">{esc(g['tag_bn'])}</span></div>
<article>
<header class="g-hero">
  <span class="g-eyebrow">{g['icon']} <span class="label-en">{esc(g['tag_en'])}</span><span class="label-bn">{esc(g['tag_bn'])}</span></span>
  <h1><span class="label-en">{esc(g['title_en'])}</span><span class="label-bn">{esc(g['title_bn'])}</span></h1>
  <p class="g-lead"><span class="label-en">{esc(g['summary_en'])}</span><span class="label-bn">{esc(g['summary_bn'])}</span></p>
  <div class="g-meta"><span class="label-en">Updated {TODAY} · Researched for West Bengal commuters</span><span class="label-bn">আপডেট {TODAY} · পশ্চিমবঙ্গ যাত্রী নির্দেশিকা</span></div>
</header>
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
    schema = json.dumps({
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Article",
                "headline": g["title_en"],
                "description": g["desc"],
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

    return render_shell(g["seo_title"], g["desc"], canonical, body, schema)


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
