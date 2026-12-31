#!/usr/bin/env python3
"""Generate BusJatri's dedicated Travel & Bus Stand Guides hub (/guides/) and 32
editorial commuter guides (bilingual EN/BN, mobile-first, AdSense-ready).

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
from components.partner_links import stay_partner_section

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
        "seo_title": "Esplanade & Babughat Bus Stand Guide — Bays & Metro | BusJatri",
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
                "Two Adjoining Hubs: Which Stand Should You Walk To?",
                "দুটি সংলগ্ন টার্মিনাস: কোন বাসের জন্য কোথায় যাবেন?",
                "First-time passengers often mix up <strong>Esplanade (Dharmatala)</strong> and <strong>Babughat</strong> because both sit within a 10-minute walk across Maidan. Use <strong>Esplanade (Shaheed Minar, L-20, and Rani Rashmoni Avenue bays)</strong> for most government corporation buses: SBSTC, NBSTC Rocket, and WBTC AC express shuttles to Digha, Burdwan, Durgapur, Asansol, Bakkhali, and Haldia. Walk toward <strong>Babughat (Strand Road beside Eden Gardens and Outram Ghat)</strong> if you are boarding private night sleepers, North Bengal semi-sleepers, or interstate coaches toward Jharkhand, Bihar, and Odisha.",
                "প্রথমবার আসা যাত্রীরা অনেক সময় <strong>এসপ্ল্যানেড (ধর্মতলা)</strong> ও <strong>বাবুঘাট</strong> গুলিয়ে ফেলেন। মনে রাখবেন: <strong>এসপ্ল্যানেড (শহীদ মিনার ও রানি রাসমণি রোড সংলগ্ন)</strong> হলো SBSTC, NBSTC এবং WBTC সরকারি এসি ও এক্সপ্রেস বাসের মূল কেন্দ্র (দীঘা, বর্ধমান, দুর্গাপুর, হলদিয়া, বকখালি)। অন্যদিকে প্রাইভেট নাইট স্লিপার, উত্তরবঙ্গ ভলভো ও আন্তঃরাজ্য বাসের বড় অংশ <strong>বাবুঘাট (স্ট্র্যান্ড রোড, ইডেন গার্ডেন্সের পাশে)</strong> থেকে ছাড়ে।",
            ),
            (
                "Nearest Metro Exits & Rail Connections",
                "নিকটতম মেট্রো গেট ও রেল যোগাযোগ",
                "<strong>Esplanade Metro Station</strong> sits directly on the Blue Line (Dakshineswar to Kavi Subhash) and Green Line interchange connecting Howrah Maidan and Sealdah. Taking the Shaheed Minar or Dorina Crossing exit puts you within 2 to 4 minutes of SBSTC reservation counters. From Howrah Railway Station, take the Green Line Metro under the Hooghly (around 6 minutes) to Esplanade or catch a BBD Bag / Strand Road bus.",
                "<strong>এসপ্ল্যানেড মেট্রো স্টেশন</strong> ব্লু লাইন ও গ্রিন লাইন (হাওড়া ময়দান–শিয়ালদহ–সেক্টর ফাইভ) মেট্রোর সংযোগস্থল। শহীদ মিনার বা ডোরিনা ক্রসিং গেট দিয়ে বেরোলে ২ থেকে ৪ মিনিটেই SBSTC ও WBTC কাউন্টারে পৌঁছানো যায়। হাওড়া স্টেশন থেকে গ্রিন লাইন মেট্রোতে মাত্র ৬ মিনিটে এসপ্ল্যানেড আসা সম্ভব।",
            ),
            (
                "Counter Queues, Waiting Bays & Luggage Checks",
                "কাউন্টার লাইন, ওয়েটিং বে ও লাগেজ নিয়ম",
                "State corporation counters around Shaheed Minar open early (around 4:30 AM) for same-day ordinary and non-AC express departures. Keep cash or UPI ready for conductors on unreserved runs, because network drops occasionally inside the crowded Strand Road parking lanes. Over at Babughat, private agents stand outside tin-roofed booking kiosks along Strand Road: always inspect the bus number plate and departure bay board before handing over bags.",
                "শহীদ মিনার চত্বরের সরকারি কাউন্টার ভোর সাড়ে ৪টে নাগাদ খুলে যায়। সাধারণ বা আনরিজার্ভড বাসে ওঠার পর কন্ডাক্টরকেই ভাড়া দিতে হয়, তাই খুচরো টাকা সঙ্গে রাখা ভালো। বাবুঘাটে স্ট্র্যান্ড রোডের ধারের প্রাইভেট কাউন্টার থেকে টিকিট নিলে বাসের নম্বর প্লেট ও ছাড়ার সময় বোর্ডে মিলিয়ে তবেই লাগেজ তুলুন।",
            ),
            (
                "Early Morning First Runs & Night Coach Cutoffs",
                "ভোরের প্রথম বাস ও রাতের শেষ সময়",
                "First departures for Digha, Arambagh, Burdwan, and Tarapith leave Esplanade between 4:45 AM and 5:30 AM, clearing Vidyasagar Setu and Dankuni before office traffic builds. North Bengal NBSTC Rocket and private Siliguri Volvos cluster heavily between 6:30 PM and 9:30 PM. After 10:00 PM, regular South Bengal district service winds down, leaving mostly overnight long-haul coaches.",
                "দীঘা, আরামবাগ, বর্ধমান ও তারাপীঠের প্রথম বাস ভোর ৪:৪৫ থেকে ৫:৩০-এর মধ্যে ছাড়ে, ফলে শহরের জ্যাম ছাড়িয়ে দ্রুত বেরোনো যায়। শিলিগুড়ি ও উত্তরবঙ্গের NBSTC রকেট এবং প্রাইভেট ভলভো বাসগুলো মূলত সন্ধ্যা ৬:৩০ থেকে রাত ৯:৩০-এর মধ্যে ছাড়ে। রাত ১০টার পর দক্ষিণবঙ্গের লোকাল ও এক্সপ্রেস বাস কমে যায়।",
            ),
            (
                "Peak Crowd Hours & Boarding Precautions",
                "ভিড়ের সময় ও যাত্রী সতর্কতা",
                "Friday evenings (5:00 PM to 9:00 PM) and Saturday mornings (6:00 AM to 8:30 AM) see long queues along Digha and North Bengal departure bays. Reach at least 25 minutes before departure, verify the route board (especially whether an express stops at Santragachi or Kolaghat), and buy corporation tickets only inside official SBSTC/NBSTC/WBTC booths or from uniformed conductors inside the bus.",
                "শুক্রবার সন্ধ্যা ও শনিবার ভোরের দিকে দীঘা ও উত্তরবঙ্গের বাসে সবচেয়ে বেশি ভিড় হয়। অন্তত ২৫ মিনিট আগে পৌঁছান এবং সরকারি বাসের টিকিট কেবল নির্দিষ্ট কাউন্টার বা বাসের ভেতরের কন্ডাক্টরের কাছ থেকেই কাটুন।",
            ),
        ],
        "faqs": [
            ("How far is Babughat from Esplanade Metro Station?", "Babughat Strand Road stand is about 700 to 900 metres west of Esplanade Metro Gate (8 to 12 minutes on foot across the Eden Gardens side).", "এসপ্ল্যানেড মেট্রো থেকে বাবুঘাটের দূরত্ব কত?", "এসপ্ল্যানেড মেট্রো গেট থেকে হেঁটে প্রায় ৮ থেকে ১২ মিনিট (প্রায় ৮০০ মিটার পশ্চিমে স্ট্র্যান্ড রোডের ধারে)।"),
            ("Do Kolkata to Digha buses leave from Esplanade?", "Yes, both SBSTC government buses and private morning/night AC coaches to Digha depart frequently from the Esplanade and Babughat bays.", "এসপ্ল্যানেড থেকে কি দীঘার বাস ছাড়ে?", "হ্যাঁ, SBSTC সরকারি এবং বহু প্রাইভেট এসি ও নন-এসি বাস এসপ্ল্যানেড ও বাবুঘাট থেকে ছাড়ে।"),
            ("Which station is faster for reaching Esplanade Bus Stand: Howrah or Sealdah?", "Both connect directly via the Green Line Metro to Esplanade. From Howrah Station it takes around 6 minutes under the river; from Sealdah it takes around 5 minutes.", "হাওড়া না শিয়ালদহ — কোন স্টেশন থেকে এসপ্ল্যানেড যাওয়া সহজ?", "দুটো স্টেশন থেকেই গ্রিন লাইন মেট্রোতে সরাসরি ৫–৭ মিনিটে এসপ্ল্যানেড পৌঁছানো যায়।"),
            ("Can I store luggage at Esplanade or Babughat before a night bus?", "Official cloakroom counters are inside Howrah and Sealdah railway stations rather than the open bus bays, so keep valuables with you if arriving hours early.", "রাতের বাসের আগে এসপ্ল্যানেড বা বাবুঘাটে লাগেজ রাখার জায়গা আছে কি?", "বাস স্ট্যান্ড চত্বরে আলাদা ক্লোকরুম নেই; বেশি সময় হাতে থাকলে হাওড়া বা শিয়ালদহ স্টেশনের ক্লোকরুম ব্যবহার করা নিরাপদ।"),
        ],
    },
    {
        "slug": "karunamoyee-salt-lake-bus-stand-guide",
        "icon": "🚇",
        "tag_en": "Salt Lake Hub",
        "tag_bn": "সল্টলেক হাব",
        "title_en": "Karunamoyee (Salt Lake) Central Bus Terminus & Metro Guide",
        "title_bn": "করুণাময়ী (সল্টলেক) সেন্ট্রাল বাস টার্মিনাস ও মেট্রো গাইড",
        "seo_title": "Karunamoyee Bus Stand Guide: Express & Volvo AC | BusJatri",
        "desc": "Complete Karunamoyee Central Bus Terminus (Salt Lake) guide: Green Line Metro transfer, Sector V IT connections, Durgapur, Burdwan, Asansol & Digha buses.",
        "summary_en": "Why Salt Lake, New Town and Sector V commuters use Karunamoyee instead of downtown Kolkata: Metro interchange, SBSTC AC Volvo bays, and peak-hour tips.",
        "summary_bn": "সল্টলেক, নিউটাউন ও সেক্টর ফাইভের যাত্রীরা কেন করুণাময়ী ব্যবহার করেন: মেট্রো সংযোগ, দুর্গাপুর-বর্ধমান-আসানসোল এসি বাস ও অফিস টাইম টিপস।",
        "routes": [
            ("../bus-time-table/karunamoyee-to-durgapur", "Karunamoyee → Durgapur", "করুণাময়ী → দুর্গাপুর"),
            ("../bus-time-table/karunamoyee-to-burdwan", "Karunamoyee → Burdwan", "করুণাময়ী → বর্ধমান"),
            ("../bus-time-table/karunamoyee-to-asansol", "Karunamoyee → Asansol", "করুণাময়ী → আসানসোল"),
            ("../bus-time-table/karunamoyee-to-digha", "Karunamoyee → Digha", "করুণাময়ী → দীঘা"),
            ("../bus-time-table/buses-from-karunamoyee", "All Buses from Karunamoyee", "করুণাময়ী থেকে সব বাস"),
        ],
        "sections": [
            (
                "Why Karunamoyee Saves Time for East Kolkata",
                "পূর্ব কলকাতা ও সল্টলেকের জন্য কেন করুণাময়ী সুবিধাজনক",
                "Located next to Mayukh Bhavan in Salt Lake Sector II, <strong>Karunamoyee Central Bus Terminus (CSTC/SBSTC/NBSTC)</strong> lets eastern Kolkata, New Town, and Sector V passengers board highway coaches without crossing central Esplanade traffic. North-bound and GT Road expresses exit quickly via Chingrighata, Ultadanga, Belghoria Expressway, and Bally Bridge onto NH-19.",
                "সল্টলেক সেক্টর-২-এর ময়ূখ ভবনের পাশে অবস্থিত <strong>করুণাময়ী সেন্ট্রাল বাস টার্মিনাস</strong> থেকে উঠলে সেন্ট্রাল কলকাতার যানজট এড়িয়ে সহজেই বেলঘরিয়া এক্সপ্রেসওয়ে হয়ে NH-19 ধরা যায়।",
            ),
            (
                "Green Line Metro & Sector V Connectivity",
                "গ্রিন লাইন মেট্রো ও সেক্টর ফাইভ যোগাযোগ",
                "<strong>Karunamoyee Metro Station</strong> on the East-West Green Line opens right outside the bus terminal gates. Software staff working in Webel More, College More, or New Town Action Area I reach Karunamoyee within 10 to 15 minutes and step directly onto SBSTC Volvo, Burdwan, Durgapur, Asansol, Digha, or Siliguri expresses.",
                "টার্মিনাসের ঠিক বাইরেই ইস্ট-ওয়েস্ট গ্রিন লাইনের <strong>করুণাময়ী মেট্রো স্টেশন</strong> রয়েছে। সেক্টর ফাইভ, টেকনোপলিস বা শিয়ালদহ থেকে মাত্র ১০ থেকে ১৫ মিনিটে পৌঁছে দুর্গাপুর, বর্ধমান, আসানসোল বা দীঘার বাস ধরা যায়।",
            ),
            (
                "Terminus Bays, Booking Window & Luggage Waiting",
                "টার্মিনাস বে, বুকিং উইন্ডো ও অপেক্ষার ব্যবস্থা",
                "Inside the gated terminus yard, WBTC city shuttles park on the outer ring near the metro exit while outstation <strong>SBSTC, NBSTC, and Volvo</strong> buses line up along the inner shaded bays. The computerized reservation counter sits beside the main admin building; carry a digital or printed copy of your online ticket when boarding evening AC departures.",
                "টার্মিনাসের ভেতরে মেট্রো গেটের কাছের অংশে সিটি বাস এবং ভেতরের শেডযুক্ত বে-তে দূরপাল্লার <strong>SBSTC, NBSTC ও ভলভো</strong> বাস দাঁড়ায়। সন্ধ্যার এসি বাসের জন্য অনলাইন টিকিটের কপি ফোনে তৈরি রাখুন।",
            ),
            (
                "New Town, Howrah & Garia Feeder Buses",
                "নিউটাউন, হাওড়া ও গড়িয়া সংযোগকারী বাস",
                "Besides long-distance express coaches, Karunamoyee acts as a major interchange for AC city shuttles toward Howrah Station, Ballygunge, Jadavpur, Garia, and New Town Eco Park. Travelers landing at Netaji Subhas Chandra Bose International Airport can reach Karunamoyee via VIP Road or New Town MAR in 25 to 40 minutes.",
                "দূরপাল্লার বাস ছাড়াও করুণাময়ী থেকে হাওড়া স্টেশন, বালিগঞ্জ, যাদবপুর, গড়িয়া ও নিউটাউনের প্রচুর সিটি এসি বাস চলে। এয়ারপোর্ট থেকে নিউটাউন বা ভিআইপি রোড হয়ে ২৫–৪০ মিনিটে এখানে পৌঁছানো যায়।",
            ),
            (
                "Peak Office Rush & Advance Seat Booking",
                "অফিস টাইমের ভিড় ও অগ্রিম সিট বুকিং",
                "Every Friday evening (5:00 PM to 8:30 PM) sees heavy weekend travel toward Burdwan, Durgapur, Asansol, and Bankura, while Sunday nights bring high return arrivals from districts. Book SBSTC AC Volvo seats in advance on long weekends; on regular weekdays, non-AC express services run at steady intervals from early morning till night.",
                "প্রতি শুক্রবার সন্ধ্যা ৫টা থেকে রাত ৮:৩০ অবধি বর্ধমান, দুর্গাপুর ও আসানসোলের বাসে প্রচণ্ড ভিড় থাকে। ছুটির দিনে ভলভো এসি বাসের সিট আগে বুক করে রাখা নিরাপদ।",
            ),
        ],
        "faqs": [
            ("Can I walk from Karunamoyee Metro to Karunamoyee Bus Stand?", "Yes, the Karunamoyee Green Line Metro station sits right adjacent to the main bus terminal entrance (less than 2 minutes on foot).", "করুণাময়ী মেট্রো থেকে বাস স্ট্যান্ড কতটা দূরে?", "মেট্রো স্টেশনের গেট থেকে মাত্র ১ থেকে ২ মিনিট হাঁটা দূরত্বে করুণাময়ী সেন্ট্রাল বাস টার্মিনাস।"),
            ("Are there late-night buses from Karunamoyee?", "Selected express services toward Durgapur, Asansol, and Siliguri depart in the evening/night window; check departure timings before arriving late.", "করুণাময়ী থেকে কি রাতের বাস মেলে?", "হ্যাঁ, দুর্গাপুর, আসানসোল ও শিলিগুড়ির কিছু সান্ধ্য ও রাতের এক্সপ্রেস বাস এখান থেকে ছাড়ে।"),
            ("Does Karunamoyee have direct buses to Digha?", "Yes, morning WBTC and SBSTC express coaches run directly from Karunamoyee to Digha via EM Bypass, Vidyasagar Setu, and NH-16.", "করুণাময়ী থেকে কি দীঘার সরাসরি বাস চলে?", "হ্যাঁ, সকালের দিকে বাইপাস ও বিদ্যাসাগর সেতু হয়ে করুণাময়ী থেকে দীঘার সরাসরি সরকারি বাস ছাড়ে।"),
        ],
    },
    {
        "slug": "kolkata-to-digha-bus-travel-guide",
        "icon": "🏖️",
        "tag_en": "Coastal Corridor",
        "tag_bn": "উপকূলীয় রুট",
        "title_en": "Kolkata to Digha, Mandarmani & Contai Bus Travel Guide",
        "title_bn": "কলকাতা থেকে দীঘা, মন্দারমণি ও কাঁথি বাস ভ্রমণ গাইড",
        "seo_title": "Kolkata to Digha Bus Guide: Timings, Fare & AC | BusJatri",
        "desc": "Kolkata to Digha bus guide (Esplanade, Barasat & Garia): Kolaghat halts, Old vs New Digha stops, SBSTC/Volvo AC timings & return tips.",
        "summary_en": "Practical guide covering SBSTC and AC Volvo options, Esplanade vs Santragachi vs Barasat boarding, Kolaghat tea breaks, Mandarmani drop points, and Sunday returns.",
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
                "While <strong>Esplanade and Babughat</strong> have the highest bus count, residents of North 24 Parganas and South Kolkata do not need to commute into central Dharmatala. Direct SBSTC and private coaches run from <strong>Barasat (via Airport and Dunlop)</strong>, <strong>Habra</strong>, <strong>Karunamoyee (Salt Lake)</strong>, and <strong>Garia (EM Bypass)</strong>. Boarding at <strong>Santragachi</strong> saves roughly 35 to 45 minutes of city traffic.",
                "এসপ্ল্যানেড ছাড়াও উত্তর ২৪ পরগনার জন্য <strong>বারাসাত–এয়ারপোর্ট</strong>, হাবড়া, সল্টলেকের জন্য <strong>করুণাময়ী</strong> এবং দক্ষিণ কলকাতার জন্য <strong>গড়িয়া</strong> থেকে সরাসরি দীঘার বাস ছাড়ে।",
            ),
            (
                "Highway Stoppages, Kolaghat Halt & Beach Drops",
                "হাইওয়ে স্টপেজ, কোলাঘাট বিরতি ও সৈকত ড্রপ",
                "Most buses cross Vidyasagar Setu and Kona Expressway onto <strong>NH-16 (Bombay Road)</strong>, making a short 15-minute tea/breakfast halt near <strong>Kolaghat</strong> before turning south via Nandakumar onto <strong>NH-116B</strong> through Contai (Kanthi). Heading to <strong>Mandarmani</strong> or <strong>Tajpur</strong>? Tell the conductor early so you can step down at <strong>Chawlkhola</strong> or <strong>Balisai</strong> crossing for local trekkers and totos.",
                "প্রায় সব বাস কোনা এক্সপ্রেসওয়ে ও NH-16 ধরে <strong>কোলাঘাট</strong>-এ চা-জলখাবারের বিরতি নিয়ে নন্দকুমার ও <strong>কাঁথি</strong> হয়ে যায়। <strong>মন্দারমণি</strong> বা <strong>তাজপুর</strong> যেতে চাইলে কন্ডাক্টরকে বলে <strong>চাউলখোলা</strong> বা <strong>বালিসাই</strong> মোড়ে নামুন।",
            ),
            (
                "Old Digha vs New Digha Stands: Where Does the Bus End?",
                "ওল্ড দীঘা বনাম নিউ দীঘা স্ট্যান্ড",
                "Most Kolkata coaches drop passengers first along the <strong>Old Digha Sea Beach Gate / Depot</strong> road and then continue 2.5 km west to terminate at <strong>New Digha SBSTC Terminus</strong> near the railway station. Double-check your hotel zone beforehand: staying near Biswa Bangla Park or Amarabati means getting down at New Digha, while Old Digha stays are walkable from the depot stop.",
                "বেশিরভাগ বাস প্রথমে <strong>ওল্ড দীঘা ডিপো ও সৈকত গেটের</strong> কাছে যাত্রী নামিয়ে তারপর প্রায় ২.৫ কিমি এগিয়ে <strong>নিউ দীঘা স্টেশন সংলগ্ন টার্মিনাসে</strong> শেষ হয়। আপনার হোটেল কোন দিকে তা দেখে আগে ঠিক করে নামুন।",
            ),
            (
                "SBSTC Non-AC, Volvo AC & Private Sleeper Comparison",
                "সরকারি নন-এসি, ভলভো এসি বনাম প্রাইভেট বাস",
                "<strong>SBSTC Non-AC express coaches</strong> run every 30 to 45 minutes through the morning at economical state fares and take about 4.5 to 5 hours. <strong>WBTC and SBSTC AC Volvos</strong> cost more, keep fixed air-conditioned halts, and suit families with elderly travelers or summer midday runs. Private late-night coaches departing Babughat between 10:00 PM and 11:30 PM reach Digha right around sunrise.",
                "<strong>SBSTC নন-এসি এক্সপ্রেস</strong> কম ভাড়ায় সকাল থেকেই নিয়মিত চলে (সময় লাগে প্রায় ৪.৫ থেকে ৫ ঘণ্টা)। গরমকালে বা পরিবারের বয়স্কদের সঙ্গে গেলে <strong>ভলভো এসি</strong> বেশি আরামদায়ক। বাবুঘাট থেকে রাত ১০টা–১১:৩০-এর প্রাইভেট বাস ভোরের দিকে দীঘা পৌঁছায়।",
            ),
            (
                "Beating Sunday Return Crowds",
                "রবিবার ফেরার ভিড় এড়ানোর উপায়",
                "Between 12:30 PM and 4:30 PM on Sundays, NH-116B near Contai and Kolaghat Toll Plaza slows down considerably. Catching a morning 6:00 AM to 9:30 AM return coach from New Digha gives smoother highway speeds, or pick an evening departure after 6:00 PM.",
                "রবিবার দুপুর ১২:৩০ থেকে বিকেল ৪:৩০ পর্যন্ত কাঁথি ও কোলাঘাট টোল প্লাজায় গাড়ির চাপ খুব বেশি থাকে; সকালের বাস বা সন্ধ্যা ৬টার পরের বাস তুলনামূলক স্বস্তিদায়ক।",
            ),
        ],
        "faqs": [
            ("Where should I get down for Mandarmani on a Kolkata–Digha bus?", "Get down at Chawlkhola junction (between Contai and Ramnagar); shared autos and trekkers run from Chawlkhola toward Mandarmani.", "মন্দারমণি যাওয়ার জন্য দীঘা বাসে কোথায় নামতে হয়?", "কাঁথির পরে চাউলখোলা মোড়ে নেমে অটো বা ট্রেকার করে মন্দারমণি যাওয়া যায়।"),
            ("How long does Kolkata to Digha take by bus?", "Typically 4.5 to 5.5 hours depending on Vidyasagar Setu / Kolaghat traffic and whether the service is a non-stop AC coach.", "বাসে কলকাতা থেকে দীঘা যেতে কতক্ষণ লাগে?", "সাধারণত ৪.৫ থেকে ৫.৫ ঘণ্টা সময় লাগে (যানজট ও বিরতির ওপর নির্ভর করে)।"),
            ("Can I board a Digha bus from New Digha for my return trip?", "Yes, nearly all SBSTC and private Kolkata coaches start loading passengers at New Digha Terminus before stopping briefly at Old Digha.", "ফেরার সময় নিউ দীঘা থেকে বাসে ওঠা যায়?", "হ্যাঁ, প্রায় সব SBSTC এবং প্রাইভেট বাস নিউ দীঘা টার্মিনাস থেকেই যাত্রী তোলা শুরু করে, তারপর ওল্ড দীঘায় থামে।"),
        ],
    },
    {
        "slug": "howrah-santragachi-airport-bus-guide",
        "icon": "✈️",
        "tag_en": "Rail & Air Links",
        "tag_bn": "রেল ও এয়ারপোর্ট",
        "title_en": "Howrah Station, Santragachi & Kolkata Airport Bus Transfer Guide",
        "title_bn": "হাওড়া স্টেশন, সাঁতরাগাছি ও কলকাতা এয়ারপোর্ট বাস গাইড",
        "seo_title": "Howrah, Santragachi & Airport VS/AC Bus Guide | BusJatri",
        "desc": "Seamless rail-to-bus and airport-to-city bus guide: Howrah Station bays, Santragachi NH-16 terminus, and WBTC VS/AC airport shuttles.",
        "summary_en": "How to transfer quickly between Howrah/Santragachi railway platforms, Kolkata Airport terminal gates, and WBTC AC / long-distance bus bays.",
        "summary_bn": "হাওড়া ও সাঁতরাগাছি রেল স্টেশন এবং কলকাতা বিমানবন্দর থেকে শহরের বিভিন্ন প্রান্ত ও দূরপাল্লার বাস ধরার সম্পূর্ণ গাইড।",
        "routes": [
            ("../bus-time-table/howrah-to-digha", "Howrah → Digha", "হাওড়া → দীঘা"),
            ("../bus-time-table/buses-from-howrah-station", "All Buses from Howrah Station", "হাওড়া স্টেশন থেকে বাস"),
            ("../bus-time-table/buses-from-santragachi", "All Buses from Santragachi", "সাঁতরাগাছি থেকে বাস"),
            ("../bus-time-table/buses-from-airport", "All Buses from Airport", "এয়ারপোর্ট থেকে বাস"),
            ("../kolkata-city-bus-timetable", "Kolkata City Timetable", "কলকাতা সিটি টাইমটেবিল"),
        ],
        "sections": [
            (
                "Howrah Station: Railway-to-Bus Bay Orientation",
                "হাওড়া স্টেশন: ট্রেন থেকে নেমে কোথায় বাস পাবেন",
                "As soon as you exit Howrah Old or New Complex, follow signage toward the main bus terminus beside the Hooghly riverfront. WBTC AC shuttles (including airport <strong>VS-1 and VS-2</strong>, Esplanade, Salt Lake, and Garia services) line up along numbered lanes, while inter-district Hooghly, Arambagh, Amta, and Bankura buses board on the adjacent regional bays.",
                "হাওড়া স্টেশনের পুরনো বা নতুন কমপ্লেক্স থেকে বেরোলেই গঙ্গার পাড় বরাবর প্রধান বাস টার্মিনাস দেখা যায়। এখান থেকে বিমানবন্দর (VS সিরিজ), সল্টলেক, গড়িয়া, আরামবাগ ও হুগলির প্রচুর বাস ছাড়ে।",
            ),
            (
                "Old Complex vs New Complex Subway Shortcuts",
                "পুরনো কমপ্লেক্স বনাম নতুন কমপ্লেক্স সাবওয়ে পথ",
                "Passengers arriving on Platforms 17 to 23 (New Complex, mostly South Eastern trains) should use the pedestrian subway rather than crossing the outer cab ramp with bags: the subway lets you surface directly across from the main CTC/WBTC bus bays and Green Line Metro entrance.",
                "১৭ থেকে ২৩ নম্বর প্ল্যাটফর্মে (নিউ কমপ্লেক্স) নামলে বাইরে ক্যাব র‍্যাম্প না পেরিয়ে যাত্রী সাবওয়ে ব্যবহার করুন; এতে সরাসরি বাস স্ট্যান্ড ও গ্রিন লাইন মেট্রো গেটের সামনে ওঠা যায়।",
            ),
            (
                "Santragachi Terminus: The Highway Shortcut",
                "সাঁতরাগাছি টার্মিনাস: হাইওয়ে শর্টকাট",
                "Positioned on Kona Expressway right off NH-16, <strong>Santragachi</strong> is a fast pickup halt for Digha, Haldia, Kharagpur, and Medinipur buses as well as a convenient feeder for South Eastern Railway passengers arriving on Santragachi or Shalimar trains.",
                "কোনা এক্সপ্রেসওয়ের ওপর <strong>সাঁতরাগাছি</strong> সাউথ ইস্টার্ন রেলওয়ে যাত্রীদের জন্য দারুণ পয়েন্ট; এখান থেকে সরাসরি দীঘা, হলদিয়া ও মেদিনীপুরগামী বাস ধরা যায়।",
            ),
            (
                "Kolkata Airport (CCU) WBTC VS & AC Bus Corridors",
                "কলকাতা এয়ারপোর্ট WBTC ভিএস ও এসি বাস রুট",
                "Outside the integrated terminal arrivals level, WBTC operates <strong>AC and VS airport coaches</strong> connecting New Town (Biswa Bangla Gate, Eco Space), Salt Lake (Karunamoyee, Sector V), Howrah Station, Esplanade, and Garia/Tollygunge via VIP Road and EM Bypass. Passengers travelling north toward Burdwan, Durgapur, or North Bengal can walk out to Belghoria Expressway / Airport Gate 1 to catch passing expresses.",
                "বিমানবন্দরের অ্যারাইভাল গেটের বাইরে থেকেই নিউটাউন, সল্টলেক, হাওড়া, এসপ্ল্যানেড ও গড়িয়ার উদ্দেশ্যে WBTC-র এসি ও VS শাটল বাস ছাড়ে।",
            ),
        ],
        "faqs": [
            ("Are there direct buses from Kolkata Airport to Howrah Station?", "Yes, WBTC VS series and AC airport coaches run directly from Kolkata Airport Gate toward Howrah Station via VIP Road, Ultadanga, and Esplanade/MG Road.", "কলকাতা এয়ারপোর্ট থেকে কি হাওড়া স্টেশনের সরাসরি বাস আছে?", "হ্যাঁ, WBTC-র VS সিরিজ ও এসি বাস ভিআইপি রোড ও উল্টোডাঙ্গা হয়ে হাওড়া স্টেশনে যায়।"),
            ("Do long-distance Digha buses stop at Santragachi?", "Yes, many Kolkata to Digha, Haldia, and Midnapore express coaches travel via Vidyasagar Setu and Kona Expressway past Santragachi.", "দীঘা বা হলদিয়ার বাস কি সাঁতরাগাছিতে দাঁড়ায়?", "হ্যাঁ, বিদ্যাসাগর সেতু ও কোনা এক্সপ্রেসওয়ে হয়ে যাওয়া বেশিরভাগ বাসই সাঁতরাগাছি হয়ে যায়।"),
            ("Does Howrah Bus Stand have night buses to Arambagh or Bankura?", "Regional district buses toward Arambagh, Tarakeswar, and Bankura largely stop departing after 8:30 PM to 9:00 PM; only long-distance mail/overnight services continue later.", "হাওড়া বাস স্ট্যান্ড থেকে রাতে আরামবাগ বা বাঁকুড়ার বাস পাওয়া যায়?", "সাধারণত রাত সাড়ে ৮টা থেকে ৯টার পর আরামবাগ বা বাঁকুড়ার আঞ্চলিক বাস কমতে থাকে।"),
        ],
    },
    {
        "slug": "siliguri-tenzing-norgay-north-bengal-guide",
        "icon": "⛰️",
        "tag_en": "North Bengal & Hills",
        "tag_bn": "উত্তরবঙ্গ ও পাহাড়",
        "title_en": "Siliguri Tenzing Norgay Terminus (TNCBT), Dooars & Hills Bus Guide",
        "title_bn": "শিলিগুড়ি তেনজিং নোরগে টার্মিনাস (TNCBT), ডুয়ার্স ও পাহাড় বাস গাইড",
        "seo_title": "Siliguri TNCBT & North Bengal NBSTC Bus Guide | BusJatri",
        "desc": "Siliguri bus hub guide: TNCBT vs Junction transfers, Cooch Behar/Alipurduar NBSTC expresses, Darjeeling/Kalimpong hills & Kolkata Volvos.",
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
        "seo_title": "Burdwan, Durgapur & Asansol NH-19 Bus Guide | BusJatri",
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
                "Burdwan: Nawabhat vs Alisha (Keep the Stands Clear)",
                "বর্ধমান: নবাহাট বনাম আলিশা স্ট্যান্ডের পার্থক্য",
                "Burdwan operates two separate highway terminals miles apart: <strong>Nawabhat Bus Stand</strong> (north side) serves Suri, Bolpur, Rampurhat, Katwa, Berhampore, Nabadwip, and Bankura routes, whereas <strong>Alisha / Ullhas More Bus Stand</strong> (along NH-19) handles Kolkata, Karunamoyee, Durgapur, Panskura, and Arambagh express services. Always check which stand your timetable specifies before taking an auto from Burdwan Railway Station.",
                "বর্ধমানে দুটি প্রধান স্ট্যান্ড সম্পূর্ণ আলাদা দিকে অবস্থিত: উত্তর দিকের <strong>নবাহাট স্ট্যান্ড</strong> থেকে সিউড়ি, বোলপুর, বহরমপুর, কাটোয়া ও বাঁকুড়ার বাস ছাড়ে, আর NH-19 সংলগ্ন <strong>আলিশা/উল্লাস মোড়</strong> হলো কলকাতা, করুণাময়ী, দুর্গাপুর ও পাঁশকুড়ার কেন্দ্র।",
            ),
            (
                "Durgapur: City Centre vs Prantika/Benachity vs Railway Station",
                "দুর্গাপুর: সিটি সেন্টার বনাম প্রান্তিকা/বেনাচিটি বনাম স্টেশন",
                "<strong>Durgapur City Centre / Gandhi More</strong> is the primary SBSTC depot and AC Volvo bay for Kolkata, Karunamoyee, Burdwan, and Siliguri. <strong>Benachity / Prantika</strong> is key for Katwa, Nabadwip, Krishnanagar, and Suri buses, while <strong>Durgapur Railway Station Stand</strong> handles frequent Damodar Barrage shuttles to Barjora, Beliatore, Bankura, and Purulia.",
                "<strong>সিটি সেন্টার</strong> হলো কলকাতা ও করুণাময়ীগামী SBSTC ও ভলভো বাসের প্রধান ডিপো; <strong>বেনাচিটি/প্রান্তিকা</strong> থেকে কৃষ্ণনগর, নবদ্বীপ ও কাটোয়ার বাস ছাড়ে; আর <strong>দুর্গাপুর স্টেশন স্ট্যান্ড</strong> থেকে বাঁকুড়া ও বড়জোড়ার ঘন ঘন বাস মেলে।",
            ),
            (
                "City Centre SBSTC Counter vs NH-19 Bypass Boarding",
                "সিটি সেন্টার কাউন্টার বনাম NH-19 বাইপাস পয়েন্ট",
                "Reserved SBSTC Volvo coaches originating at Durgapur City Centre make brief highway pickups along <strong>Muchipara, Bidhannagar, and Durgapur More</strong> before hitting express speeds on NH-19. Late-night Kolkata passengers boarding mid-town should wait near the lit Gandhi More shelter rather than unlit highway laybys.",
                "সিটি সেন্টার থেকে ছাড়া সরকারি ভলভো ও এক্সপ্রেস বাসগুলো <strong>মুচিপাড়া ও বিধাননগর</strong> হয়ে NH-19 ধরে। রাতের দিকে বাস ধরলে অন্ধকার হাইওয়ে না দাঁড়িয়ে গান্ধী মোড়ের আলোকিত ছাউনির নিচে অপেক্ষা করাই নিরাপদ।",
            ),
            (
                "Asansol & Raniganj Highway Pickups",
                "আসানসোল ও রানিগঞ্জ হাইওয়ে পয়েন্ট",
                "From Asansol City Bus Stand (GT Road), services branch west toward Chittaranjan, Dhanbad, and Purulia, south across Raniganj Punjabi More toward Bankura, and east along NH-19 through Andal and Durgapur to Kolkata and Nabadwip.",
                "আসানসোল সিটি স্ট্যান্ড থেকে একদিকে চিত্তরঞ্জন, ধানবাদ ও পুরুলিয়া এবং অন্যদিকে রানিগঞ্জ পঞ্জাবি মোড় হয়ে বাঁকুড়া, দুর্গাপুর ও কলকাতার বাস চলে।",
            ),
        ],
        "faqs": [
            ("Where do Berhampore and Suri buses leave from in Burdwan?", "Berhampore, Suri, Bolpur, Katwa, and Kalna buses depart from Barddhaman Nawabhat Bus Stand, not Alisha.", "বর্ধমান থেকে বহরমপুর ও সিউড়ির বাস কোন স্ট্যান্ড থেকে ছাড়ে?", "বর্ধমান নবাহাট বাস স্ট্যান্ড থেকেই বহরমপুর, সিউড়ি, বোলপুর ও কাটোয়ার বাস ছাড়ে।"),
            ("Where do I catch Bankura buses in Durgapur?", "Walk right outside Durgapur Railway Station Bus Stand: frequent Bankura buses via Barjora and Beliatore operate throughout the day.", "দুর্গাপুরে বাঁকুড়া যাওয়ার বাস কোথায় পাব?", "দুর্গাপুর রেল স্টেশনের বাইরের বাস স্ট্যান্ড থেকেই বড়জোড়া ও বেলিয়াতোড় হয়ে বাঁকুড়ার ঘন ঘন বাস ছাড়ে।"),
            ("How long does Burdwan Nawabhat to Berhampore take by bus?", "Around 3.5 to 4.5 hours via Katwa and Kandi depending on bridge and railway level-crossing waits.", "বর্ধমান নবাহাট থেকে বাসে বহরমপুর যেতে কতক্ষণ লাগে?", "কাটোয়া ও কান্দি হয়ে সাধারণত ৩.৫ থেকে ৪.৫ ঘণ্টা সময় লাগে।"),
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
        "seo_title": "SBSTC, NBSTC & WBTC Bus Booking, Fare & Types | BusJatri",
        "desc": "West Bengal bus types & online ticket booking guide: SBSTC, NBSTC Rocket, WBTC/CSTC AC shuttles vs Private Volvo & rural buses.",
        "summary_en": "Comparison of South Bengal (SBSTC), North Bengal (NBSTC), Kolkata (WBTC/CSTC), and Private bus services: ticketing, luggage, concessions, and timing rules.",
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
                "<strong>SBSTC (South Bengal State Transport Corporation)</strong> operates primary intercity expresses and AC Volvos across Kolkata, Digha, Burdwan, Durgapur, Asansol, Bankura, Purulia, and Midnapore. <strong>NBSTC (North Bengal State Transport)</strong> runs the north-south trunk network including Siliguri, Cooch Behar, Malda, Balurghat, and Kolkata Rocket services. <strong>WBTC (incorporating CSTC)</strong> manages Kolkata metro/airport shuttles, AC city routes, and short-range regional connects like Haldia or Habra.",
                "<strong>SBSTC</strong> মূলত দক্ষিণবঙ্গ (দীঘা, বর্ধমান, দুর্গাপুর, বাঁকুড়া, পুরুলিয়া), <strong>NBSTC</strong> উত্তরবঙ্গ ও রকেট বাস (শিলিগুড়ি, কোচবিহার, মালদা) এবং <strong>WBTC/CSTC</strong> কলকাতা সিটি, এয়ারপোর্ট ও হলদিয়া/বারাসাতের মতো কাছাকাছি রুটে চলে।",
            ),
            (
                "2. Advance Reservation vs Pay-Inside Boarding",
                "২. অগ্রিম বুকিং বনাম বাসের ভেতর টিকিট",
                "Most <strong>SBSTC/NBSTC AC Volvo</strong> and overnight North Bengal / Digha long-distance coaches allow advance counter or online seat booking through official transport portals. By contrast, ordinary state buses, intra-city WBTC/CSTC shuttles, and district private line buses issue tickets onboard via the conductor immediately after boarding.",
                "দূরপাল্লার এসি ভলভো ও রাতের SBSTC/NBSTC বাসের টিকিট সরকারি পোর্টাল বা টার্মিনাস কাউন্টার থেকে আগে বুক করা যায়। তবে লোকাল এক্সপ্রেস, সিটি বাস ও সাধারণ জেলা বাসে বাসে ওঠার পর কন্ডাক্টরের কাছ থেকেই টিকিট কাটতে হয়।",
            ),
            (
                "3. Express vs Stage-Carriage Travel Times",
                "৩. এক্সপ্রেস বনাম লোকাল লাইন বাসের সময়ের পার্থক্য",
                "On identical highway mileage (such as Kolkata to Durgapur or Bankura to Burdwan), a limited-stop SBSTC express finishes 30 to 50 minutes ahead of a district stage-carriage private bus because private permits pick up and drop commuters at nearly every market crossing. Check the stopping pattern on your timetable card before choosing if you are catching a train connection.",
                "একই রাস্তায় লিমিটেড-স্টপ সরকারি এক্সপ্রেস বাস সাধারণত প্রাইভেট লাইন বাসের চেয়ে ৩০ থেকে ৫০ মিনিট আগে গন্তব্যে পৌঁছায়, কারণ লাইন বাস প্রতিটি বাজার ও গ্রামীণ মোড়ে দাঁড়ায়। ট্রেন ধরার থাকলে এক্সপ্রেস বেছে নেওয়াই ভালো।",
            ),
            (
                "4. Luggage, Stoppage & Holiday Timing Etiquette",
                "৪. লাগেজ, স্টপেজ ও ছুটির দিনের সতর্কতা",
                "Ordinary day buses carry medium suitcases inside the cabin beside the engine bay or rear racks at no extra fee, while heavy commercial cartons or rooftop loads attract separate freight charges. During Durga Puja, Gangasagar Mela, and long weekends, confirm return departure bays at the destination stand upon arrival.",
                "সাধারণ ব্যাগ ও স্যুটকেস বাসের ভেতরে বা ডিকিতে কোনো বাড়তি চার্জ ছাড়াই নেওয়া যায়, তবে বড় ব্যবসায়িক কার্টনের জন্য আলাদা ভাড়া লাগতে পারে। দুর্গাপূজা বা ছুটির দিনে গন্তব্যে পৌঁছেই ফেরার বাসের সময় ও প্ল্যাটফর্ম জেনে নেবেন।",
            ),
        ],
        "faqs": [
            ("Do Kolkata city buses like CSTC S-9A require advance booking?", "No, Kolkata intra-city WBTC/CSTC and private stage buses require no advance booking; buy tickets from the conductor onboard.", "কলকাতার CSTC বা সিটি বাসে কি আগে থেকে টিকিট কাটতে হয়?", "না, কলকাতা সিটি বাসে কোনো অগ্রিম বুকিং লাগে না; বাসে উঠে কন্ডাক্টরের কাছ থেকেই টিকিট পাওয়া যায়।"),
            ("How do I book official SBSTC or NBSTC tickets?", "Use the respective official state corporation booking counters at Esplanade, Karunamoyee, TNCBT, Durgapur, or their official websites (sbstconline.co.in / nbstc.in).", "সরকারি SBSTC বা NBSTC বাসের টিকিট কীভাবে বুক করব?", "টার্মিনাস কাউন্টার অথবা অফিসিয়াল ওয়েবসাইট (sbstconline.co.in / nbstc.in) থেকে বুক করা যায়।"),
            ("Are senior citizen concessions available on online SBSTC tickets?", "Standard SBSTC online portals generally issue full-fare seats; check the depot counter with valid West Bengal age/ID proof for any current concession scheme.", "অনলাইনে কি সিনিয়র সিটিজেন ছাড় পাওয়া যায়?", "সাধারণ অনলাইন বুকিংয়ে সাধারণত পুরো ভাড়াই লাগে; সরকারি ছাড়ের নিয়ম জানতে বয়স প্রমাণপত্রসহ ডিপো কাউন্টারে যোগাযোগ করুন।"),
        ],
    },
    {
        "slug": "bankura-gobindanagar-bus-stand-guide",
        "icon": "🚌",
        "tag_en": "Bankura Stand",
        "tag_bn": "বাঁকুড়া স্ট্যান্ড",
        "title_en": "Bankura (Gobindanagar Central & Machantala) Bus Stand Guide",
        "title_bn": "বাঁকুড়া (গোবিন্দনগর সেন্ট্রাল ও মাচানতলা) বাস স্ট্যান্ড গাইড",
        "seo_title": "Bankura Gobindanagar Bus Stand Guide: Routes & Tips | BusJatri",
        "desc": "Bankura Gobindanagar Central Bus Stand & Machantala guide: SBSTC bays, Durgapur–Kolkata AC links, Digha & Purulia bus routes.",
        "summary_en": "Where SBSTC expresses, private Durgapur shuttles, and Khatra–Mukutmanipur mofussil buses depart in Bankura town: Gobindanagar Stand vs Machantala.",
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
                "Nearly all originating long-distance coaches, SBSTC expresses, and rural mofussil lines depart from <strong>Bankura Central Bus Terminus (Gobindanagar / Lalbazar side)</strong> along NH-60. Passengers boarding Durgapur or Asansol transit expresses also wait near <strong>Satighat or Onda</strong> bypass points, whereas town commuters heading to Bishnupur or Khatra frequently board around <strong>Machantala / School Danga</strong> once buses pull out of the main terminus bays.",
                "বাঁকুড়া শহরের <strong>গোবিন্দনগর সেন্ট্রাল বাস স্ট্যান্ড</strong> থেকেই প্রায় সব দূরপাল্লার SBSTC এক্সপ্রেস, কলকাতা, দীঘা ও গ্রামীণ লাইনের বাস ছাড়ে। দুর্গাপুর ও আসানসোলগামী যাত্রীরা সতীঘাট দিকের বাইপাস পয়েন্টেও বাস পান, আর বিষ্ণুপুর বা খাতড়ার লোকাল বাস মাচানতলা ও স্কুলডাঙ্গা হয়ে বেরোয়।",
            ),
            (
                "Inside Gobindanagar: Which Wing Faces Your Route?",
                "গোবিন্দনগর স্ট্যান্ডের ভেতরে কোন দিকের বাস কোথায়",
                "Inside the wide open Gobindanagar yard, buses roughly cluster by outgoing highway direction: Durgapur, Raniganj, and Asansol coaches park toward the north lane beside the SBSTC depot building; Khatra, Taldangra, Simlapal, and Purulia buses line the western shed; and Bishnupur, Arambagh, Burdwan, and Kolkata buses align toward the east exit gate.",
                "গোবিন্দনগর স্ট্যান্ডের ভেতরে উত্তর দিকের সারিতে (SBSTC ডিপো লাগোয়া) দুর্গাপুর ও আসানসোলের বাস দাঁড়ায়; পশ্চিম দিকে খাতড়া, তালডাংরা ও পুরুলিয়ার বাস এবং পূর্ব দিকের গেটের কাছে বিষ্ণুপুর, আরামবাগ ও কলকাতার বাস সারি দেয়।",
            ),
            (
                "Key Corridors & Rail Transfer from Bankura Junction",
                "প্রধান বাস রুট ও বাঁকুড়া জংশন সংযোগ",
                "<strong>Bankura Railway Junction</strong> sits roughly 2.5 to 3 km from Gobindanagar Bus Stand (about 10 minutes via e-rickshaw / toto). Early morning travelers connect via Bankura, Mejia, Raniganj, and Durgapur for GT Road steel-city jobs, while coastal expresses run south via Bishnupur, Joypur, Arambagh or Garhbeta–Midnapore toward Kharagpur and Digha.",
                "<strong>বাঁকুড়া রেল জংশন</strong> থেকে গোবিন্দনগর বাস স্ট্যান্ড টোটো বা অটোয় মাত্র ১০ মিনিটের পথ। ভোর থেকেই মেজিয়া–রানিগঞ্জ হয়ে দুর্গাপুর, বিষ্ণুপুর–আরামবাগ হয়ে কলকাতা, এবং গড়বেতা–মেদিনীপুর–বেলদা হয়ে দীঘার বাস চালু হয়ে যায়।",
            ),
            (
                "Summer Heat, Counter Etiquette & Weekend Return Buffers",
                "গরমে ভ্রমণ, কাউন্টার ও ফেরার বাসের সময়",
                "Rarh-Bengal summers push midday temperatures past 42°C, making morning departures (5:00 AM to 8:30 AM) and late-evening express windows preferred. For SBSTC AC/Non-AC Digha or Esplanade runs, confirm seat numbers at the Gobindanagar depot enquiry window 20 minutes early, as intermediate stops like Beliatore and Sonamukhi fill quickly during holidays.",
                "রাঢ় বাংলার তীব্র গরমে সকাল ৫টা থেকে সাড়ে ৮টার বাসে সবচেয়ে বেশি ভিড় থাকে। দীঘা বা কলকাতার SBSTC বাসের জন্য অন্তত ২০ মিনিট আগে গোবিন্দনগর ডিপো কাউন্টারে আসন নিশ্চিত করে নিন।",
            ),
        ],
        "faqs": [
            ("How far is Gobindanagar Bus Stand from Bankura Railway Station?", "About 2.5 to 3 km (around 8 to 12 minutes by e-rickshaw/auto across Machantala).", "বাঁকুড়া স্টেশন থেকে গোবিন্দনগর বাস স্ট্যান্ড কত দূর?", "প্রায় ২.৫–৩ কিমি; স্টেশন থেকে টোটো বা অটোয় ৮–১২ মিনিটে মাচানতলা হয়ে স্ট্যান্ডে পৌঁছানো যায়।"),
            ("Do Durgapur buses leave frequently from Bankura?", "Yes, high-frequency private expresses and SBSTC shuttles run every 15 to 25 minutes throughout the day via Barjora and Mejia.", "বাঁকুড়া থেকে দুর্গাপুরের বাস কত ঘন ঘন পাওয়া যায়?", "সারা দিন বড়জোড়া ও মেজিয়া হয়ে প্রতি ১৫–২৫ মিনিট অন্তর দুর্গাপুরের সরকারি ও বেসরকারি বাস চলে।"),
            ("What time is the last regular bus from Bankura to Khatra or Taldangra?", "Most interior Khatra, Ranibandh, and Taldangra routes wind down between 5:30 PM and 6:45 PM, so avoid relying on late evening connections.", "বাঁকুড়া থেকে খাতড়া বা তালডাংরার শেষ বাস কখন?", "অভ্যন্তরীণ রুটের বেশিরভাগ বাস সন্ধ্যা সাড়ে ৫টা থেকে পৌনে ৭টার মধ্যে বন্ধ হয়ে যায়।"),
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
        "seo_title": "Haldia & Contai Bus Stand Guide — Digha NH-116 | BusJatri",
        "desc": "Purba Medinipur bus guide for Haldia Durgachak, Nandakumar & Contai Central Stand: WBTC/SBSTC AC shuttles, Mecheda & Digha routes.",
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
        "seo_title": "Malda Rathbari & Gourkanya NH-12 Bus Guide | BusJatri",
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
        "seo_title": "Cooch Behar & Alipurduar NBSTC Dooars Guide | BusJatri",
        "desc": "North Bengal NBSTC guide for Cooch Behar Terminus & Alipurduar stand: Siliguri expresses, Dooars NH-17 corridor & Kolkata Rockets.",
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
        "seo_title": "Krishnanagar, Nabadwip & Mayapur Bus Guide | BusJatri",
        "desc": "Practical Nadia transit guide for Krishnanagar Bus Terminus, Nabadwip Ghat & Mayapur Hulor Ghat: Barasat/Esplanade buses, Durgapur links & ferry transfers.",
        "summary_en": "How buses serve Nadia's twin travel networks — NH-12 Krishnanagar–Ranaghat highway expresses plus west-bank Nabadwip & Mayapur pilgrimage coaches.",
        "summary_bn": "নদিয়া জেলার কৃষ্ণনগর বাস টার্মিনাস, রানাঘাট, নবদ্বীপ এবং মায়াপুর হুলোর ঘাট থেকে কলকাতা, দুর্গাপুর ও আসানসোল বাস ধরার সম্পূর্ণ গাইড।",
        "routes": [
            ("../bus-time-table/buses-from-krishnanagar", "All Buses from Krishnanagar", "কৃষ্ণনগর থেকে সব বাস"),
            ("../bus-time-table/krishnanagar-to-kolkata", "Krishnanagar → Kolkata", "কৃষ্ণনগর → কলকাতা"),
            ("../bus-time-table/ranaghat-to-krishnanagar", "Ranaghat → Krishnanagar", "রানাঘাট → কৃষ্ণনগর"),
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
        "seo_title": "Bolpur, Suri & Tarapith Birbhum Bus Guide | BusJatri",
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
        "seo_title": "Barasat Champadali & Colony More Bus Guide | BusJatri",
        "desc": "Commuter guide for Barasat Champadali More & Colony More in North 24 Parganas: Krishnanagar, Berhampore, Digha AC, Basirhat, Habra & Airport connectors.",
        "summary_en": "Navigating North 24 Parganas' mega three-highway fork — Colony More (NH-12 north/south), Champadali More (Taki Road & Jessore Road), and Duckbungalow crossings.",
        "summary_bn": "উত্তর ২৪ পরগনার ব্যস্ততম জংশন বারাসাত চম্পাদালি মোড়, কলোনি মোড় ও ডাকবাংলো মোড় থেকে কৃষ্ণনগর, বহরমপুর, দীঘা, বসিরহাট ও এয়ারপোর্টের বাস গাইড।",
        "routes": [
            ("../bus-time-table/buses-from-barasat", "All Buses from Barasat", "বারাসাত থেকে সব বাস"),
            ("../bus-time-table/barasat-to-digha", "Barasat → Digha", "বারাসাত → দীঘা"),
            ("../bus-time-table/barasat-to-berhampore", "Barasat → Berhampore", "বারাসাত → বহরমপুর"),
            ("../bus-time-table/barasat-to-midnapore", "Barasat → Midnapore", "বারাসাত → মেদিনীপুর"),
            ("../bus-time-table/barasat-to-howrah", "Barasat → Howrah", "বারাসাত → হাওড়া"),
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
        "seo_title": "Bishnupur & Mukutmanipur Weekend Bus Guide | BusJatri",
        "desc": "Traveler bus guide for Bishnupur Bus Stand & Khatra–Mukutmanipur Dam in Bankura district: SH-2 Kolkata buses, Digha coaches & last-mile auto transfers.",
        "summary_en": "Planning a heritage or dam weekend by bus — Bishnupur terracotta circuit stops, Kolkata/Arambagh SH-2 timings, and Khatra transfers to Mukutmanipur Dam.",
        "summary_bn": "বিষ্ণুপুরের পোড়ামাটির মন্দির ও মুকুটমণিপুর ড্যাম ভ্রমণের সহজ বাস গাইড: আরামবাগ–কলকাতা SH-2 রুট এবং খাতড়া থেকে ড্যাম যাতায়াত।",
        "routes": [
            ("../bus-time-table/buses-from-bishnupur", "All Buses from Bishnupur", "বিষ্ণুপুর থেকে সব বাস"),
            ("../bus-time-table/bishnupur-to-kolkata", "Bishnupur → Kolkata", "বিষ্ণুপুর → কলকাতা"),
            ("../bus-time-table/bankura-to-bishnupur", "Bankura → Bishnupur", "বাঁকুড়া → বিষ্ণুপুর"),
            ("../via/mukutmanipur", "Buses via Mukutmanipur", "মুকুটমণিপুর হয়ে বাস"),
            ("../bus-time-table/khatra-to-bankura", "Khatra → Bankura", "খাতড়া → বাঁকুড়া"),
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
        "seo_title": "Kolkata Airport & New Town VS/AC Shuttle Guide | BusJatri",
        "desc": "Airport & New Town bus boarding guide: Terminal AC VS shuttles vs Airport Gate 1 highway bays on VIP Road, Belghoria Expy, Sector V, Garia & Howrah links.",
        "summary_en": "Knowing when to wait at Airport Terminal Arrivals vs walking out to Jessore Road Gate 1 — plus New Town Biswa Bangla Gate & Eco Park AC bus links.",
        "summary_bn": "দমদম এয়ারপোর্ট টার্মিনাল এসি শাটল বনাম ১ নং গেট ভিআইপি/যশোর রোডের বাস, এবং নিউটাউন বিশ্ব বাংলা গেট ও ইকো পার্ক বাস গাইড।",
        "routes": [
            ("../bus-time-table/buses-from-airport", "All Buses from Airport", "এয়ারপোর্ট থেকে সব বাস"),
            ("../bus-time-table/buses-from-new-town", "All Buses from New Town", "নিউটাউন থেকে সব বাস"),
            ("../via/new-town", "Buses via New Town", "নিউটাউন হয়ে বাস"),
            ("../via/airport-gate-1", "Airport Gate 1 Buses", "এয়ারপোর্ট ১ নং গেট বাস"),
            ("../bus-time-table/barasat-to-garia", "Barasat → Garia", "বারাসাত → গড়িয়া"),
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
    {
        "slug": "howrah-sealdah-to-bus-terminals-transfer-guide",
        "icon": "🚉",
        "tag_en": "Rail-to-Bus Transfers",
        "tag_bn": "হাওড়া ও শিয়ালদহ ট্রান্সফার",
        "title_en": "Howrah & Sealdah Station to Esplanade, Babughat & Karunamoyee Guide",
        "title_bn": "হাওড়া ও শিয়ালদহ স্টেশন থেকে এসপ্ল্যানেড, বাবুঘাট ও করুণাময়ী গাইড",
        "seo_title": "Howrah & Sealdah to Bus Stand Metro Transfer | BusJatri",
        "desc": "Step-by-step transfer guide from Howrah and Sealdah railway stations to Esplanade, Babughat, Karunamoyee & Santragachi bus stands by Metro and shuttle.",
        "summary_en": "Step off your train at Howrah or Sealdah and reach Esplanade, Babughat, Karunamoyee, or Santragachi bus bays using Green Line Metro, ferry, or station shuttles.",
        "summary_bn": "ট্রেন থেকে হাওড়া বা শিয়ালদহ স্টেশনে নেমে গ্রিন লাইন মেট্রো, ফেরি বা বাসে কীভাবে এসপ্ল্যানেড, বাবুঘাট ও করুণাময়ী টার্মিনাসে দ্রুত পৌঁছাবেন।",
        "routes": [
            ("../bus-time-table/buses-from-howrah-station", "Buses from Howrah", "হাওড়া স্টেশন থেকে বাস"),
            ("../bus-time-table/buses-from-sealdah", "Buses from Sealdah", "শিয়ালদহ থেকে বাস"),
            ("../bus-time-table/buses-from-esplanade", "Buses from Esplanade", "এসপ্ল্যানেড থেকে বাস"),
            ("../bus-time-table/buses-from-karunamoyee", "Buses from Karunamoyee", "করুণাময়ী থেকে বাস"),
            ("../bus-time-table/howrah-to-barasat", "Howrah → Barasat", "হাওড়া → বারাসাত"),
        ],
        "sections": [
            (
                "Howrah Station to Esplanade & Babughat in 10 Minutes",
                "হাওড়া স্টেশন থেকে এসপ্ল্যানেড ও বাবুঘাট (১০ মিনিটে)",
                "If your long-distance bus leaves from Esplanade or Babughat, the <strong>Green Line Metro</strong> inside Howrah Station complex is faster than road traffic across Howrah Bridge. Enter near the New Complex concourse, take one stop east under the Hooghly River to <strong>Esplanade Metro</strong> (about 6 minutes ride), and exit via Shaheed Minar Gate for SBSTC/NBSTC counters. For Babughat Strand Road private sleepers, either walk 10 minutes west from Esplanade or take a daytime launch ferry from Howrah Fairlie Ferry Ghat straight across to Babughat.",
                "আপনার দূরপাল্লার বাস যদি এসপ্ল্যানেড বা বাবুঘাট থেকে হয়, তবে হাওড়া ব্রিজের জ্যাম এড়াতে স্টেশনের ভেতর থেকেই <strong>গ্রিন লাইন মেট্রো</strong> ধরুন। গঙ্গার নিচ দিয়ে মাত্র এক স্টপেজে (প্রায় ৬ মিনিট) <strong>এসপ্ল্যানেড</strong> পৌঁছে শহীদ মিনার গেট দিয়ে বেরোলেই সরকারি বাস স্ট্যান্ড। বাবুঘাটের ক্ষেত্রে দিনের বেলায় হাওড়া ফেরি ঘাট থেকে লঞ্চেও সরাসরি পার হওয়া যায়।",
            ),
            (
                "Sealdah Station to Karunamoyee (Salt Lake) vs Esplanade",
                "শিয়ালদহ স্টেশন থেকে করুণাময়ী ও এসপ্ল্যানেড",
                "<strong>Sealdah Green Line Metro</strong> runs directly east toward Salt Lake Sector V and west toward Esplanade/Howrah. Heading to <strong>Karunamoyee Bus Terminus</strong> for Durgapur, Asansol, or Burdwan Volvo coaches takes around 15 to 18 minutes by metro with zero road bottlenecks. Avoid taking surface buses down crowded Mahatma Gandhi Road or Moulali during 9:30 AM to 11:30 AM office hours if carrying heavy suitcases.",
                "শিয়ালদহ থেকে <strong>গ্রিন লাইন মেট্রো</strong> সরাসরি পূর্বে সল্টলেক এবং পশ্চিমে এসপ্ল্যানেড/হাওড়া যায়। করুণাময়ী টার্মিনাসে (দুর্গাপুর বা আসানসোল বাসের জন্য) মেট্রোতে পৌঁছাতে মাত্র ১৫ থেকে ১৮ মিনিট লাগে। অফিস টাইমে (সকাল সাড়ে ৯টা–সাড়ে ১১টা) ভারী লাগেজ নিয়ে এমজি রোড বা মৌলালি দিয়ে বাসের বদলে মেট্রোই সেরা।",
            ),
            (
                "Which Highway Buses Start Directly Inside Howrah Terminus?",
                "হাওড়া স্টেশন থেকেই সরাসরি কোন কোন বাস ছাড়ে?",
                "You do not always need to travel to Esplanade. Inside <strong>Howrah Station Bus Terminus</strong> itself, regular daytime WBTC and private coaches depart directly for Arambagh, Tarakeswar, Furfura Sharif, Burdwan, Digha, Haldia, Midnapore, and Bankura via Kona Expressway and NH-16.",
                "সব রুটের জন্য এসপ্ল্যানেড যাওয়ার দরকার হয় না। <strong>হাওড়া স্টেশন বাস টার্মিনাস</strong> থেকেই সরাসরি আরামবাগ, তারকেশ্বর, বর্ধমান, দীঘা, হলদিয়া, মেদিনীপুর ও বাঁকুড়ার অনেক বাস ছাড়ে।",
            ),
            (
                "Late-Night Arrival Plan When Metro Gates Are Closed",
                "রাতের বেলায় মেট্রো বন্ধ থাকলে কী করবেন?",
                "Green Line trains wrap up around 9:45 PM to 10:15 PM depending on day-of-week schedules. If your train pulls in late at Howrah or Sealdah, use prepaid station taxi booths or app-cabs parked inside the station premises rather than negotiating unlit street corners, especially toward Babughat Strand Road.",
                "রাত পৌনে ১০টা থেকে সোয়া ১০টার পর মেট্রো পরিষেবা বন্ধ হয়ে যায়। গভীর রাতে হাওড়া বা শিয়ালদহ নামলে স্টেশনের প্রিপেইড ট্যাক্সি কাউন্টার বা অ্যাপ-ক্যাব নিয়ে বাবুঘাট বা এসপ্ল্যানেডে যাওয়াই নিরাপদ।",
            ),
        ],
        "faqs": [
            ("How long does Howrah to Esplanade take by Green Line Metro?", "About 6 minutes on the train plus 4 to 5 minutes walking between the railway platform and the metro concourse.", "হাওড়া থেকে গ্রিন লাইন মেট্রোতে এসপ্ল্যানেড যেতে কতক্ষণ লাগে?", "ট্রেনে প্রায় ৬ মিনিট এবং স্টেশন থেকে মেট্রো গেটে হাঁটতে আরও ৪–৫ মিনিট লাগে।"),
            ("Can I walk from Sealdah Station to Esplanade Bus Stand?", "It is around 2.5 km down Lenin Sarani or Bowbazar; taking two stops on Green Line Metro or a direct Dharmatala bus is far easier with bags.", "শিয়ালদহ স্টেশন থেকে এসপ্ল্যানেড কি হেঁটে যাওয়া যায়?", "দূরত্ব প্রায় ২.৫ কিমি; ব্যাগপত্র থাকলে গ্রিন লাইন মেট্রো বা ধর্মতলাগামী বাস নেওয়াই সুবিধাজনক।"),
            ("Does Karunamoyee connect directly to Howrah by Metro?", "Yes, the East-West Green Line connects Howrah Maidan and Howrah Station straight through Sealdah to Karunamoyee.", "করুণাময়ী কি মেট্রোর মাধ্যমে সরাসরি হাওড়ার সাথে যুক্ত?", "হ্যাঁ, ইস্ট-ওয়েস্ট গ্রিন লাইন মেট্রোতে হাওড়া স্টেশন ও শিয়ালদহ হয়ে সরাসরি করুণাময়ী যাওয়া যায়।"),
        ],
    },
    {
        "slug": "sbstc-nbstc-wbtc-fare-concession-booking-rules-guide",
        "icon": "🎫",
        "tag_en": "Fares & Refunds",
        "tag_bn": "ভাড়া, রিফান্ড ও নিয়ম",
        "title_en": "SBSTC, NBSTC & WBTC Ticket Fare, Refund & Luggage Rules Guide",
        "title_bn": "SBSTC, NBSTC ও WBTC বাসের ভাড়া, ক্যানসেল ও লাগেজ নিয়ম গাইড",
        "seo_title": "SBSTC, NBSTC & WBTC Fare, Refund & Luggage Rules | BusJatri",
        "desc": "Practical fare, online cancellation, student/senior concession, waiting-time and luggage rules for SBSTC, NBSTC, WBTC and West Bengal private coaches.",
        "summary_en": "How online cancellation charges, counter refunds, luggage limits, AC vs Non-AC fare bands, and seat-hold rules work across WB state bus corporations.",
        "summary_bn": "পশ্চিমবঙ্গের সরকারি SBSTC, NBSTC ও WBTC বাসের টিকিট ক্যানসেলেশন চার্জ, রিফান্ডের নিয়ম, লাগেজ সীমা এবং এসি ও নন-এসি ভাড়ার পার্থক্য।",
        "routes": [
            ("../bus-time-table/sbstc-buses", "All SBSTC Buses", "সব SBSTC বাস"),
            ("../bus-time-table/nbstc-buses", "All NBSTC Buses", "সব NBSTC বাস"),
            ("../bus-time-table/wbtc-buses", "All WBTC Buses", "সব WBTC বাস"),
            ("../bus-time-table/kolkata-to-digha", "Kolkata → Digha", "কলকাতা → দীঘা"),
            ("../bus-time-table/durgapur-to-kolkata", "Durgapur → Kolkata", "দুর্গাপুর → কলকাতা"),
        ],
        "sections": [
            (
                "AC Volvo vs Non-AC Express Fare Bands",
                "এসি ভলভো বনাম নন-এসি এক্সপ্রেস ভাড়ার পার্থক্য",
                "Across West Bengal state corporations, <strong>Non-AC ordinary and express</strong> routes keep regulated per-kilometre tariffs, making 170 to 200 km runs like Kolkata to Durgapur or Digha budget-friendly. <strong>AC Volvo and semi-deluxe coaches</strong> sit in a separate fare tier (typically 1.8x to 2.4x of non-AC fares depending on seasonal demand and corridor), plus nominal online portal convenience fees.",
                "সরকারি নন-এসি এক্সপ্রেস বাসগুলো নির্দিষ্ট সরকারি হারে কম ভাড়ায় চলে। অন্যদিকে <strong>ভলভো এসি ও সেমি-ডিলাক্স কোচের</strong> ভাড়া সাধারণ নন-এসি বাসের তুলনায় প্রায় ১.৮ থেকে ২.৪ গুণ হয় এবং অনলাইন বুকিংয়ে সামান্য সার্ভিস চার্জ যোগ হয়।",
            ),
            (
                "Online Cancellation & Counter Refund Windows",
                "অনলাইন টিকিট ক্যানসেলেশন ও রিফান্ডের নিয়ম",
                "Tickets booked online via official SBSTC or NBSTC portals follow slab-based deduction rules depending on how many hours before departure you cancel. Once a bus chart closes (often 2 hours prior to origin departure), online cancellation locks out. Keep booking reference IDs intact until the refund hits your source UPI/bank account.",
                "অফিসিয়াল পোর্টালে বুক করা টিকিট বাতিল করলে ছাড়ার সময়ের ব্যবধান অনুযায়ী নির্দিষ্ট চার্জ কাটা হয়। বাস ছাড়ার চার্ট তৈরি হয়ে গেলে (সাধারণত ২ ঘণ্টা আগে) আর অনলাইনে টিকিট বাতিল করা যায় না।",
            ),
            (
                "Missed-Bus Policy & En-Route Boarding Holds",
                "বাস মিস করলে বা মাঝপথের স্টপেজ থেকে উঠলে",
                "State drivers hold reserved seats up to the specific pickup point printed on your ticket, not indefinitely past scheduled departure. If you booked from Esplanade but decide to wait at Santragachi instead, inform the counter or conductor before the bus clears the terminal; otherwise unboarded seats may be released to waiting commuters.",
                "টিকিটে লেখা বোর্ডিং পয়েন্ট থেকে বাস ছাড়ার পর রিজার্ভড সিট সাধারণত বেশিক্ষণ ফাঁকা রাখা হয় না। এসপ্ল্যানেডের টিকিট কেটে সাঁতরাগাছি বা দুর্গাপুর বাইপাস থেকে উঠতে চাইলে আগেই ডিপো বা কন্ডাক্টরকে জানিয়ে রাখা জরুরি।",
            ),
            (
                "Luggage Weight, Pets & Child Ticket Norms",
                "লাগেজের ওজন, পোষ্য ও শিশুদের টিকিট নিয়ম",
                "Personal backpacks and medium trolleys travel without extra charge in AC under-floor boots or non-AC cabin racks. Unaccompanied parcels, large gunny sacks, or commercial electronics crates require a luggage slip from the conductor. Live animals are generally barred inside AC coaches and require explicit permit/cage conditions on non-AC buses.",
                "ব্যক্তিগত ব্যাগ বা সাধারণ স্যুটকেস ভলভোর নিচের বক্সে বা বাসের ভেতরে বিনামূল্যে নেওয়া যায়। বড় বস্তা বা বাণিজ্যিক মালপত্রের জন্য কন্ডাক্টরের কাছ থেকে আলাদা লাগেজ রশিদ নিতে হয়।",
            ),
        ],
        "faqs": [
            ("Can I board a state express bus with an SMS or mobile PDF ticket?", "Yes, carry your SMS booking code or mobile e-ticket PDF along with a valid government photo ID matching the passenger name.", "এসএমএস বা মোবাইলের পিডিএফ টিকিট দেখিয়ে কি বাসে ওঠা যায়?", "হ্যাঁ, বুকিং এসএমএস বা পিডিএফ টিকিটের সাথে যাত্রীর বৈধ পরিচয়পত্র সঙ্গে রাখলেই চলবে।"),
            ("Do WBTC Kolkata city buses offer daily passes or smart cards?", "Check official WBTC depot kiosks for current commuter cards; most passengers pay stage-wise cash or UPI directly to the conductor onboard.", "কলকাতা সিটি বাসে কি স্মার্ট কার্ড বা দৈনিক পাস চলে?", "বেশিরভাগ যাত্রী বাসের ভেতরে কন্ডাক্টরের কাছ থেকে নগদ বা ইউপিআই-তে স্টেজ অনুযায়ী টিকিট কাটেন; সরকারি ডিপোতে সাময়িক পাস সংক্রান্ত তথ্য মিলতে পারে।"),
            ("Are children charged full fare on SBSTC and NBSTC buses?", "Children below a lower age/height slab travel without a separate seat, while older children occupying a full seat require a full ticket under corporation tariff rules.", "ছোট শিশুদের জন্য কি পুরো ভাড়া লাগে?", "নিয়ম অনুযায়ী নির্দিষ্ট বয়সের নিচে কোলে বসলে টিকিট লাগে না, তবে আলাদা আসন নিলে নির্ধারিত ভাড়া দিতে হয়।"),
        ],
    },
    {
        "slug": "tarapith-bakreshwar-mayapur-temple-bus-guide",
        "icon": "🛕",
        "tag_en": "Pilgrimage Routes",
        "tag_bn": "তীর্থ ও মন্দির রুট",
        "title_en": "Tarapith, Bakreshwar, Patharchapuri & Mayapur Bus Travel Guide",
        "title_bn": "তারাপীঠ, বক্রেশ্বর, পাথরচাপুড়ি ও মায়াপুর বাস ভ্রমণ গাইড",
        "seo_title": "Tarapith, Bakreshwar & Mayapur Bus Guide | BusJatri",
        "desc": "Pilgrim bus travel guide across Bengal: Kolkata Esplanade/Burdwan routes to Tarapith, Bakreshwar hot springs, Patharchapuri & Mayapur ISKCON.",
        "summary_en": "Direct buses, rail-plus-bus connectors, and festival crowd planning for Bengal's top pilgrimage circuits: Tarapith, Bakreshwar, Patharchapuri, Tarakeswar, and Mayapur.",
        "summary_bn": "কলকাতা ও বর্ধমান থেকে তারাপীঠ, বক্রেশ্বর, পাথরচাপুড়ি, তারকেশ্বর ও মায়াপুর যাওয়ার সরাসরি বাস, স্টপ ও উৎসবের দিনের পরিকল্পনা।",
        "routes": [
            ("../bus-time-table/esplanade-to-tarapith", "Esplanade → Tarapith", "এসপ্ল্যানেড → তারাপীঠ"),
            ("../bus-time-table/buses-from-tarapith", "All Buses from Tarapith", "তারাপীঠ থেকে সব বাস"),
            ("../bus-time-table/esplanade-to-mayapur", "Esplanade → Mayapur", "এসপ্ল্যানেড → মায়াপুর"),
            ("../bus-time-table/buses-from-mayapur", "All Buses from Mayapur", "মায়াপুর থেকে সব বাস"),
            ("../bus-time-table/buses-from-patharchapuri", "Patharchapuri Buses", "পাথরচাপুড়ি বাস"),
        ],
        "sections": [
            (
                "Kolkata & Burdwan Direct Coaches to Tarapith",
                "কলকাতা ও বর্ধমান থেকে তারাপীঠের সরাসরি বাস",
                "Pilgrims skip Rampurhat train waitlists by taking direct <strong>Esplanade or Baruipur to Tarapith</strong> coaches via Burdwan, Panagarh/Ilambazar, and Suri. Morning and afternoon departures drop visitors near the main Tarapith temple stand; during heavy Amavasya or Kaushiki Amavasya nights, buses park outside the outer check-post and e-rickshaws cover the final 1 km.",
                "রামপুরহাট ট্রেনের টিকিট না পেলে এসপ্ল্যানেড বা বারুইপুর থেকে বর্ধমান, ইলামবাজার ও সিউড়ি হয়ে সরাসরি <strong>তারাপীঠ</strong> যাওয়ার সরকারি ও প্রাইভেট বাস মেলে। অমাবস্যা ও কৌশিকী অমাবস্যার রাতে বাস কিছুটা বাইরে থামে, সেখান থেকে টোটোতে মন্দির চত্বর যাওয়া যায়।",
            ),
            (
                "Connecting Bakreshwar Hot Springs & Patharchapuri via Suri",
                "সিউড়ি হয়ে বক্রেশ্বর ও পাথরচাপুড়ি যাতায়াত",
                "<strong>Bakreshwar</strong> (around 24 km west of Suri) and <strong>Patharchapuri</strong> (around 13 km north-west of Suri) both rely on <strong>Suri Central Bus Stand</strong> as their main feeder hub. Direct Suri to Dubrajpur/Bakreshwar buses and Sainthia–Suri–Patharchapuri lines run through daylight hours, while extra special services operate during Shivaratri and annual Urs/Chaitra fairs.",
                "<strong>বক্রেশ্বর</strong> (সিউড়ি থেকে প্রায় ২৪ কিমি) এবং <strong>পাথরচাপুড়ি</strong> (সিউড়ি থেকে প্রায় ১৩ কিমি)—উভয় তীর্থস্থানেরই প্রধান সংযোগকেন্দ্র হলো সিউড়ি বাস স্ট্যান্ড। দিনের বেলায় নিয়মিত লোকাল ও জেলা বাস চলে এবং শিবরাত্রি বা ওরস মেলায় বাড়তি বাস দেওয়া হয়।",
            ),
            (
                "Mayapur & Nabadwip: Bridge Buses vs Swarupganj Boat",
                "মায়াপুর ও নবদ্বীপ: সেতু পেরিয়ে বাস বনাম খেয়া পারাপার",
                "Direct <strong>Esplanade to Mayapur</strong> and <strong>Burdwan to Nabadwip/Mayapur</strong> buses run straight across Gauranga Bridge to Hulor Ghat / ISKCON Gate without needing a river transfer. If your bus only goes to Krishnanagar Stand, hop an auto/bus to Swarupganj Ghat (around 12 km) and cross the Jalangi river by motorized boat straight to Mayapur ghat.",
                "এসপ্ল্যানেড ও বর্ধমান থেকে সরাসরি বাস গৌরাঙ্গ সেতু পেরিয়ে মায়াপুর ইসকন গেট বা হুলোর ঘাটে নামে। কৃষ্ণনগর পর্যন্ত বাসে এলে স্বরূপগঞ্জ ঘাট থেকে নৌকা পার হয়ে সহজেই মায়াপুর পৌঁছানো যায়।",
            ),
            (
                "Early Return Discipline on Pilgrimage Weekends",
                "উৎসব ও ছুটির দিনে ফেরার বাসের সময়সূচি",
                "Unlike metro corridors, temple-town outbound coaches to Kolkata or Durgapur wrap up early. From Mayapur, Tarapith, or Bakreshwar, aim to board return highway buses before 3:30 PM to 4:00 PM; later travelers should first catch a shuttle to Krishnanagar, Rampurhat, or Suri where evening trains and NH-12/NH-14 traffic continue later.",
                "মায়াপুর, তারাপীঠ বা বক্রেশ্বর থেকে কলকাতা বা দুর্গাপুরের সরাসরি ফেরার বাস সাধারণত বিকেল সাড়ে ৩টা–৪টের পর কমে আসে। দেরি হয়ে গেলে স্থানীয় গাড়িতে কৃষ্ণনগর, রামপুরহাট বা সিউড়ি চলে আসাই বুদ্ধিমানের কাজ।",
            ),
        ],
        "faqs": [
            ("How far is Tarapith Temple from Rampurhat Railway Station?", "Around 8 to 9 km; regular auto-rickshaws, totos, and local Suri/Rampurhat buses take 15 to 25 minutes.", "রামপুরহাট স্টেশন থেকে তারাপীঠ মন্দির কত দূর?", "প্রায় ৮–৯ কিমি; অটো, টোটো বা লোকাল বাসে ১৫ থেকে ২৫ মিনিট সময় লাগে।"),
            ("Are there direct buses from Burdwan to Bakreshwar or Patharchapuri?", "Most travelers take frequent Burdwan Nawabhat to Suri buses first, then connect to Bakreshwar or Patharchapuri within 30 to 45 minutes.", "বর্ধমান থেকে কি বক্রেশ্বর বা পাথরচাপুড়ির বাস পাওয়া যায়?", "বর্ধমান নবাহাট থেকে সিউড়িগামী ঘন ঘন বাস ধরে সিউড়ি নেমে ৩০–৪৫ মিনিটে বক্রেশ্বর বা পাথরচাপুড়ি যাওয়া যায়।"),
            ("Do Kolkata–Mayapur buses halt inside Mayapur ISKCON area?", "Yes, direct buses drop near Hulor Ghat / ISKCON Main Gate road before turning back toward Krishnanagar or Nabadwip.", "কলকাতা–মায়াপুর বাস কি ইসকন গেটের কাছে দাঁড়ায়?", "হ্যাঁ, সরাসরি বাসগুলো হুলোর ঘাট বা ইসকন মূল গেটের কাছাকাছি নামিয়ে দেয়।"),
        ],
    },
    {
        "slug": "gangasagar-bakkhali-sundarban-namkhana-bus-guide",
        "icon": "🌊",
        "tag_en": "Sundarbans & Coast",
        "tag_bn": "সুন্দরবন, বকখালি ও সাগর",
        "title_en": "Bakkhali, Namkhana, Gangasagar (Kakdwip) & Canning Bus Guide",
        "title_bn": "বকখালি, নামখানা, গঙ্গাসাগর (কাকদ্বীপ) ও ক্যানিং বাস গাইড",
        "seo_title": "Bakkhali, Namkhana & Gangasagar Bus Guide | BusJatri",
        "desc": "South 24 Parganas coastal & Sundarban bus guide: Esplanade to Bakkhali, Namkhana bridge, Kakdwip Lot 8 Gangasagar ferry & Canning/Godkhali links.",
        "summary_en": "How buses reach Bengal's southern delta coast: direct Esplanade–Bakkhali coaches, Kakdwip Lot 8 transfers for Gangasagar ferry, and Canning–Godkhali Sundarban links.",
        "summary_bn": "এসপ্ল্যানেড থেকে বকখালি ও নামখানার সরাসরি বাস, গঙ্গাসাগরের জন্য কাকদ্বীপ লট ৮ ফেরি ঘাট এবং সুন্দরবনের ক্যানিং–গদখালি রুট গাইড।",
        "routes": [
            ("../bus-time-table/esplanade-to-bakkhali", "Esplanade → Bakkhali", "এসপ্ল্যানেড → বকখালি"),
            ("../bus-time-table/buses-from-bakkhali", "All Buses from Bakkhali", "বকখালি থেকে সব বাস"),
            ("../bus-time-table/esplanade-to-namkhana", "Esplanade → Namkhana", "এসপ্ল্যানেড → নামখানা"),
            ("../bus-time-table/buses-from-namkhana", "All Buses from Namkhana", "নামখানা থেকে সব বাস"),
            ("../bus-time-table/buses-from-canning", "All Buses from Canning", "ক্যানিং থেকে সব বাস"),
        ],
        "sections": [
            (
                "Esplanade to Namkhana & Bakkhali on NH-12",
                "এসপ্ল্যানেড থেকে নামখানা ও বকখালি (NH-12)",
                "Morning and afternoon <strong>WBTC, CSTC, and private coaches</strong> depart Esplanade (Dharmatala) south down Diamond Harbour Road (NH-12) via Thakurpukur, Amtala, Diamond Harbour, Kulpi, Kakdwip, and Namkhana straight to <strong>Bakkhali Sea Beach</strong>. Since the opening of the <strong>Hatania-Doania Bridge</strong> at Namkhana, buses no longer wait for vehicle barges, trimming total travel time down to roughly 4 to 4.5 hours.",
                "এসপ্ল্যানেড থেকে ডায়মন্ড হারবার রোড (NH-12) ধরে আমতলা, ডায়মন্ড হারবার, কুলপি, কাকদ্বীপ ও নামখানা হয়ে সরাসরি <strong>বকখালি</strong> বাস যায়। নামখানায় হাতানিয়া-দোয়ানিয়া সেতু চালু হওয়ায় এখন আর ভেসেলের জন্য অপেক্ষা করতে হয় না—প্রায় ৪ থেকে ৪.৫ ঘণ্টায় পৌঁছানো যায়।",
            ),
            (
                "Gangasagar Transfers via Kakdwip (Lot 8 / Harwood Point)",
                "গঙ্গাসাগর যাতায়াত: কাকদ্বীপ লট ৮ ফেরি ঘাট",
                "Buses cannot drive onto Sagar Island. To reach <strong>Gangasagar Kapil Muni Temple</strong>, take any Esplanade–Kakdwip, Esplanade–Namkhana, or Esplanade–Bakkhali bus and alight at <strong>Kakdwip Lot 8 crossing / Harwood Point</strong>. Walk or take a 5-minute toto down to Lot 8 Ferry Jetty, board the Muriganga river vessel to Kachuberia, and catch a local Sagar Island bus straight to the beach.",
                "গঙ্গাসাগরে সরাসরি বাস যায় না। এসপ্ল্যানেড থেকে কাকদ্বীপ, নামখানা বা বকখালিগামী বাসে উঠে <strong>কাকদ্বীপ লট ৮ মোড়ে</strong> নামুন; সেখান থেকে হারউড পয়েন্ট জেটি হয়ে মুড়িগঙ্গা নদী পার হয়ে কচুবেড়িয়া নেমে সাগরদ্বীপের বাস ধরতে হয়।",
            ),
            (
                "Sundarbans Entry via Canning, Sonakhali & Godkhali",
                "সুন্দরবন প্রবেশপথ: ক্যানিং, সোনাখালি ও গদখালি",
                "For <strong>Sundarbans National Park</strong> boat launches (Gosaba, Pakhiralay, Sajnekhali), travelers either ride Sealdah–Canning local trains or take buses along Baruipur and Basanti Highway toward <strong>Canning Stand</strong> and <strong>Sonakhali / Godkhali Ferry Ghat</strong>. During morning rush along Baruipur and Ghatakpukur, leave extra buffer if matching fixed-departure forest tour boats.",
                "সুন্দরবনের গোসাবা বা পাখিরালয়ের লঞ্চ ধরতে বারুইপুর ও বাসন্তী হাইওয়ে ধরে <strong>ক্যানিং</strong> এবং সেখান থেকে <strong>সোনাখালি বা গদখালি ফেরি ঘাটের</strong> বাস বা ট্রেকার পাওয়া যায়।",
            ),
            (
                "Makar Sankranti (Gangasagar Mela) & Tide Ferry Warnings",
                "গঙ্গাসাগর মেলা ও জোয়ার-ভাটার সতর্কতা",
                "Around <strong>10 to 16 January (Gangasagar Mela)</strong>, private vehicles face tight diversions south of Amtala and Kulpi, while special WBTC Mela buses run round the clock from Outram Ghat / Esplanade to Lot 8 and Namkhana. Outside festival week, Muriganga vessel frequency dips during extreme low tide, so aim to cross back to Kakdwip before sunset.",
                "প্রতি বছর ১০ থেকে ১৬ জানুয়ারি <strong>গঙ্গাসাগর মেলার</strong> সময় আমতলার পর থেকে ট্রাফিক নিয়ন্ত্রণ থাকে এবং আউটরাম ঘাট/এসপ্ল্যানেড থেকে বিশেষ সরকারি মেলা বাস চলে। সাধারণ দিনে ভাটার সময় লঞ্চ কম থাকে, তাই সন্ধ্যার আগেই ফেরার চেষ্টা করা ভালো।",
            ),
        ],
        "faqs": [
            ("Do buses go straight from Kolkata to Bakkhali without ferry changes?", "Yes, since the Hatania-Doania Bridge opened at Namkhana, direct Esplanade to Bakkhali buses run all the way onto the beach terminus.", "কলকাতা থেকে বকখালি যেতে কি এখনও ফেরি পার হতে হয়?", "না, নামখানায় হাতানিয়া-দোয়ানিয়া সেতু চালু হওয়ার পর এসপ্ল্যানেড থেকে সরাসরি বাসেই বকখালি পৌঁছানো যায়।"),
            ("Where do I get off a Kolkata–Namkhana bus for Gangasagar?", "Step down at Kakdwip (Harwood Point / Lot 8 turnoff) and take the river vessel across to Kachuberia on Sagar Island.", "গঙ্গাসাগর যেতে হলে নামখানা বাসে কোথায় নামতে হবে?", "কাকদ্বীপ (লট ৮ মোড় / হারউড পয়েন্ট)-এ নেমে মুড়িগঙ্গা নদী পার হয়ে কচুবেড়িয়া যেতে হয়।"),
            ("When is the last afternoon return bus from Bakkhali to Esplanade?", "Most direct Bakkhali to Esplanade coaches leave before 3:30 PM to 4:30 PM; later passengers take a local shuttle to Kakdwip or Diamond Harbour rail station.", "বকখালি থেকে কলকাতা ফেরার শেষ বাস কখন?", "বেশিরভাগ সরাসরি বাস বিকেল সাড়ে ৩টা থেকে সাড়ে ৪টের মধ্যে ছাড়ে; দেরি হলে কাকদ্বীপ বা ডায়মন্ড হারবার হয়ে ট্রেন ধরা যায়।"),
        ],
    },
    {
        "slug": "purulia-adra-joychandi-bus-stand-guide",
        "icon": "⛰️",
        "tag_en": "Purulia & Hills",
        "tag_bn": "পুরুলিয়া ও অযোধ্যা",
        "title_en": "Purulia Central Terminus, Adra & Ajodhya Hills Bus Guide",
        "title_bn": "পুরুলিয়া সেন্ট্রাল স্ট্যান্ড, আদ্রা ও অযোধ্যা পাহাড় বাস গাইড",
        "seo_title": "Purulia Bus Stand & Ajodhya Hills Route Guide | BusJatri",
        "desc": "Boarding guide for Purulia Central Bus Stand, Adra Junction, Joychandi Pahar & Baghmundi links: Kolkata, Bankura, Asansol & Tata routes.",
        "summary_en": "Where buses start in Purulia town, how to connect from Purulia or Adra railway platforms to Ajodhya foothills, and Tata–Ranchi–Asansol links.",
        "summary_bn": "পুরুলিয়া সেন্ট্রাল বাস স্ট্যান্ড, আদ্রা, জয়চণ্ডী পাহাড় এবং বাঘমুন্ডি/অযোধ্যা পাহাড় যাওয়ার বাস ও দূরপাল্লার রুট গাইড।",
        "routes": [
            ("../bus-time-table/buses-from-purulia", "All Buses from Purulia", "পুরুলিয়া থেকে সব বাস"),
            ("../bus-time-table/purulia-to-kolkata", "Purulia → Kolkata", "পুরুলিয়া → কলকাতা"),
            ("../bus-time-table/purulia-to-bankura", "Purulia → Bankura", "পুরুলিয়া → বাঁকুড়া"),
            ("../bus-time-table/purulia-to-asansol", "Purulia → Asansol", "পুরুলিয়া → আসানসোল"),
            ("../bus-time-table/bankura-to-purulia", "Bankura → Purulia", "বাঁকুড়া → পুরুলিয়া"),
        ],
        "sections": [
            (
                "Purulia Central Terminus & Taxi Stand Split",
                "পুরুলিয়া সেন্ট্রাল টার্মিনাস ও স্ট্যান্ড পরিচিতি",
                "Most originating SBSTC expresses, night coaches to Kolkata Esplanade, and inter-district lines toward Bankura, Asansol, Durgapur, and Jhalda pull out from <strong>Purulia Central Bus Stand (near Court / Ranchi Road side)</strong>. Local block shuttles serving Barabazar, Manbazar, Balarampur, and Hura line up along separate southern bays inside the same yard.",
                "<strong>পুরুলিয়া সেন্ট্রাল বাস স্ট্যান্ড</strong> (কোর্ট / রাঁচি রোড সংলগ্ন) থেকে কলকাতাগামী SBSTC ও রাতের কোচ এবং বাঁকুড়া, আসানসোল, দুর্গাপুর ও ঝালদার বাস ছাড়ে। মানবাজার, বড়বাজার, বলরামপুর ও হুড়ার গ্রামীণ বাস দক্ষিণ দিকের সারিতে দাঁড়ায়।",
            ),
            (
                "Reaching Ajodhya Hills, Charida & Murguma Dam by Bus",
                "অযোধ্যা পাহাড়, চড়িদা ও মুরগুমা ড্যাম যাতায়াত",
                "No heavy highway bus climbs the steep Ajodhya hairpin bends directly every hour. Board any <strong>Purulia to Baghmundi</strong> or <strong>Balarampur</strong> daytime bus down to <strong>Sirkabad</strong> or <strong>Baghmundi market</strong>, then take a shared trekker or Bolero up to Hilltop, Upper Dam, or Charida Mukhosh Gram.",
                "বড় বাস সরাসরি অযোধ্যা পাহাড়ের ওপর ওঠে না। পুরুলিয়া থেকে বাঘমুন্ডি বা বলরামপুরগামী বাসে <strong>সিরকাবাদ</strong> বা <strong>বাঘমুন্ডি বাজারে</strong> নেমে স্থানীয় ট্রেকার বা গাড়িতে পাহাড়ের ওপর ও চড়িদা মুখোশ গ্রামে যাওয়া যায়।",
            ),
            (
                "Adra, Raghunathpur & Joychandi Pahar Cross-Corridors",
                "আদ্রা, রঘুনাথপুর ও জয়চণ্ডী পাহাড় সংযোগ",
                "Visitors stepping off South Eastern Railway trains at <strong>Adra Junction</strong> walk outside the station road for frequent buses running east to Bankura (via Chhatna or Kashipur), north to Barakar and Asansol (via Raghunathpur and Santuri), and west into Purulia town. Stop right at Raghunathpur/Adra crossing for <strong>Joychandi Pahar</strong> and Baranti trekkers.",
                "<strong>আদ্রা জংশন</strong> স্টেশন থেকে বেরিয়েই কাশীপুর/ছাতনা হয়ে বাঁকুড়া, রঘুনাথপুর–সাঁতুড়ি হয়ে আসানসোল এবং পুরুলিয়া শহরের বাস মেলে। জয়চণ্ডী পাহাড় ও বড়ন্তি যেতে রঘুনাথপুর বা আদ্রা মোড়ে নামুন।",
            ),
            (
                "Tatanagar, Ranchi & Overnight Kolkata Cutoff Windows",
                "টাটানগর, রাঁচি ও রাতের কলকাতা বাস",
                "Cross-border Jharkhand buses connect Purulia directly with <strong>Tatanagar (Jamshedpur via Chandil), Dhanbad, and Ranchi (via Jhalda and Silli)</strong>. Keep in mind that rural Purulia corridors wind down around 5:00 PM to 5:45 PM, while overnight Kolkata SBSTC and private sleeper buses depart between 8:00 PM and 10:00 PM.",
                "পুরুলিয়া থেকে চান্ডিল হয়ে টাটানগর, ঝালদা হয়ে রাঁচি এবং ধানবাদের নিয়মিত বাস চলে। গ্রামীণ রুটের বাস বিকেল ৫টা থেকে ৫:৪৫-এর পর কমে গেলেও রাত ৮টা–১০টার মধ্যে কলকাতার নাইট কোচ পাওয়া যায়।",
            ),
        ],
        "faqs": [
            ("How do I go from Purulia Railway Station to Central Bus Stand?", "E-rickshaws (totos) run continuously along Station Road across Chaibasa More in 8 to 12 minutes.", "পুরুলিয়া রেল স্টেশন থেকে বাস স্ট্যান্ড কত দূরে?", "স্টেশন রোড ও চাইবাসা মোড় হয়ে টোটোতে ৮ থেকে ১২ মিনিট লাগে।"),
            ("Are there direct buses from Purulia to Digha?", "Yes, early-morning coaches (around 4:30 AM to 6:00 AM) connect Purulia to Digha via Bankura, Bishnupur, Midnapore, and Contai.", "পুরুলিয়া থেকে কি দীঘার সরাসরি বাস ছাড়ে?", "হ্যাঁ, ভোর ৪:৩০ থেকে ৬টার মধ্যে বাঁকুড়া, মেদিনীপুর ও কাঁথি হয়ে দীঘার বাস ছাড়ে।"),
            ("What time is the last regular bus from Baghmundi or Manbazar back to Purulia?", "Most afternoon return runs leave before 5:00 PM to 5:30 PM; travelers staying later may need hired vehicles back to Purulia or Barakar.", "বাঘমুন্ডি বা মানবাজার থেকে পুরুলিয়া ফেরার শেষ বাস কখন?", "বেশিরভাগ শেষ বাস বিকেল ৫টা থেকে সাড়ে ৫টার মধ্যে ছাড়ে।"),
        ],
    },
    {
        "slug": "jhargram-belpahari-chilkigarh-bus-guide",
        "icon": "🌳",
        "tag_en": "Jhargram Forests",
        "tag_bn": "ঝাড়গ্রাম ও বেলপাহাড়ি",
        "title_en": "Jhargram, Belpahari & Gopiballavpur Forest Corridor Bus Guide",
        "title_bn": "ঝাড়গ্রাম, বেলপাহাড়ি, চিল্কিগড় ও গোপীবল্লভপুর বাস গাইড",
        "seo_title": "Jhargram & Belpahari Bus Guide — Jangalmahal | BusJatri",
        "desc": "Practical Jangalmahal bus guide for Jhargram Central Stand, Belpahari, Kankrajhor, Chilkigarh & Gopiballavpur: Digha, Bankura, Durgapur & Kolkata buses.",
        "summary_en": "How buses connect Jhargram town with Belpahari, Silda, Gopiballavpur, Lodhasuli NH-16 bypass, Durgapur, and Digha across West Bengal's Sal forest belt.",
        "summary_bn": "ঝাড়গ্রাম সেন্ট্রাল বাস স্ট্যান্ড থেকে বেলপাহাড়ি, শিলদা, চিল্কিগড়, গোপীবল্লভপুর, দুর্গাপুর ও দীঘা যাওয়ার বাস ও লোধাশুলি হাইওয়ে পয়েন্ট গাইড।",
        "routes": [
            ("../bus-time-table/buses-from-jhargram", "All Buses from Jhargram", "ঝাড়গ্রাম থেকে সব বাস"),
            ("../bus-time-table/jhargram-to-kolkata", "Jhargram → Kolkata", "ঝাড়গ্রাম → কলকাতা"),
            ("../bus-time-table/jhargram-to-digha", "Jhargram → Digha", "ঝাড়গ্রাম → দীঘা"),
            ("../bus-time-table/jhargram-to-bankura", "Jhargram → Bankura", "ঝাড়গ্রাম → বাঁকুড়া"),
            ("../bus-time-table/belpahari-to-jhargram", "Belpahari → Jhargram", "বেলপাহাড়ি → ঝাড়গ্রাম"),
        ],
        "sections": [
            (
                "Jhargram Central Bus Stand vs Lodhasuli NH-16 Highway",
                "ঝাড়গ্রাম স্ট্যান্ড বনাম লোধাশুলি (NH-16) মোড়",
                "<strong>Jhargram Bus Stand</strong> near Raghunathpur / Five Point Crossing sits under 1 km from Jhargram Railway Station and hosts originating SBSTC expresses to Kolkata, Durgapur, and Digha plus rural buses to Silda, Belpahari, Binpur, and Jamboni. Passengers catching Odisha-bound or fast Kharagpur highway coaches often wait 12 km east at <strong>Lodhasuli More on NH-16</strong>.",
                "রেল স্টেশন থেকে ১ কিমির কম দূরত্বে <strong>ঝাড়গ্রাম বাস স্ট্যান্ড</strong> অবস্থিত, যেখান থেকে কলকাতা, দুর্গাপুর ও দীঘার SBSTC এবং শিলদা ও বেলপাহাড়ির গ্রামীণ বাস ছাড়ে। তবে NH-16-এর দূরপাল্লার এক্সপ্রেস কোচ ধরতে অনেকে ১২ কিমি পূর্বে <strong>লোধাশুলি মোড়ে</strong> যান।",
            ),
            (
                "Belpahari, Banspahari & Chilkigarh Tourist Access",
                "বেলপাহাড়ি, কাঁকড়াঝোর ও চিল্কিগড়ের বাস রুট",
                "To visit <strong>Belpahari, Ghagra falls, Tarafeni barrage, or Khandarani lake</strong>, catch regular morning-to-afternoon buses from Jhargram toward <strong>Belpahari, Silda, or Banspahari</strong> (~1.5 hours). For <strong>Chilkigarh Rajbari and Kanak Durga Temple</strong>, board Jhargram–Jamboni/Gidhni local buses or hire a toto from Jhargram town (~14 km).",
                "<strong>বেলপাহাড়ি, ঘাঘরা জলপ্রপাত বা তারাফেনী</strong> যেতে ঝাড়গ্রাম স্ট্যান্ড থেকে শিলদা–বেলপাহাড়ি–বাঁশপাহাড়ি রুটের বাস ধরুন। <strong>চিল্কিগড় কনকদুর্গা মন্দিরের</strong> জন্য জামবনি বা গিধনি মুখী বাস বা টোটো পাওয়া যায়।",
            ),
            (
                "Subarnarekha Crossing: Nayagram, Gopiballavpur & Baripada",
                "সুবর্ণরেখা পার: গোপীবল্লভপুর, নয়াগ্রাম ও ওড়িশা সীমান্ত",
                "South of the Subarnarekha river bridge, private and SBSTC services run via Hatibari and <strong>Gopiballavpur</strong> toward Nayagram, Kutki, and neighboring <strong>Baripada / Bhubaneswar (Odisha)</strong>. Direct morning buses from Midnapore, Kharagpur, and Durgapur also pass straight through Jhargram into Gopiballavpur.",
                "সুবর্ণরেখা সেতু পেরিয়ে হাতিবাড়ী ও <strong>গোপীবল্লভপুর</strong> হয়ে নয়াগ্রাম এবং ওড়িশার <strong>বারিপদা ও ভুবনেশ্বরের</strong> বাস চলাচল করে। মেদিনীপুর ও দুর্গাপুর থেকেও সরাসরি বাস আসে।",
            ),
            (
                "Strict Daylight Cutoff on Rural Sal-Forest Lines",
                "জঙ্গলপথে সন্ধ্যার পর বাস কমে যাওয়ার সতর্কতা",
                "Forest stretches near Belpahari, Silda, and Lalgarh carry virtually zero public buses after 5:30 PM. Always confirm your last afternoon bus timing before heading toward Kankrajhor or Jhilli Pakhiralaya so you make it back to Jhargram or Kharagpur trains comfortably.",
                "বেলপাহাড়ি, শিলদা ও লালগড়ের জঙ্গলপথে বিকেল সাড়ে ৫টার পর সাধারণত বাস চলে না। কাঁকড়াঝোর বা ঝিল্লি পাখিরালয়ে গেলে বিকেল ৪টের আগেই ফেরার গাড়ি ধরে নেওয়া নিরাপদ।",
            ),
        ],
        "faqs": [
            ("How long does Jhargram to Belpahari take by bus?", "About 1.5 hours (around 42 km via Binpur and Silda) depending on village market stops.", "ঝাড়গ্রাম থেকে বাসে বেলপাহাড়ি যেতে কতক্ষণ লাগে?", "বিনপুর ও শিলদা হয়ে প্রায় দেড় ঘণ্টা সময় লাগে।"),
            ("Are there direct buses from Jhargram to Durgapur?", "Yes, morning SBSTC expresses depart Jhargram Stand directly toward Durgapur Station and City Centre via Lalgarh, Pirakata, and Bishnupur.", "ঝাড়গ্রাম থেকে কি দুর্গাপুরের সরাসরি বাস আছে?", "হ্যাঁ, সকালের দিকে লালগড় ও বিষ্ণুপুর হয়ে দুর্গাপুর স্টেশন ও সিটি সেন্টারগামী সরাসরি SBSTC বাস ছাড়ে।"),
            ("Which highway exit serves Kolkata–Jhargram buses?", "Buses leave NH-16 at Lodhasuli crossing and turn north for 12 km straight into Jhargram town.", "কলকাতা–ঝাড়গ্রাম বাস হাইওয়ের কোন মোড় থেকে ঘোরে?", "NH-16-এর লোধাশুলি মোড় থেকে ১২ কিমি ভেতরে ঢুকে ঝাড়গ্রাম শহরে যায়।"),
        ],
    },
    {
        "slug": "kalna-katwa-purba-bardhaman-bus-guide",
        "icon": "🚌",
        "tag_en": "Kalna & Katwa",
        "tag_bn": "কালনা ও কাটোয়া",
        "title_en": "Kalna & Katwa (Purba Bardhaman Ganga Belt) Bus & Ferry Guide",
        "title_bn": "কালনা ও কাটোয়া (পূর্ব বর্ধমান) বাস স্ট্যান্ড ও ফেরি গাইড",
        "seo_title": "Kalna & Katwa Bus Stand Guide — Burdwan & Kolkata | BusJatri",
        "desc": "Commuter bus guide for Kalna and Katwa stands in Purba Bardhaman: Nababhat expresses, Karunamoyee AC buses, Berhampore, Durgapur & Nabadwip boat links.",
        "summary_en": "Navigating the Hooghly-side agricultural towns of Kalna and Katwa: direct buses to Bardhaman Nababhat, Kolkata Karunamoyee, Durgapur, and Nadia ferries.",
        "summary_bn": "পূর্ব বর্ধমানের কালনা ও কাটোয়া বাস স্ট্যান্ড থেকে বর্ধমান নবাহাট, কলকাতা করুণাময়ী, দুর্গাপুর, বহরমপুর এবং নদী পারাপারের ফেরি সংযোগ গাইড।",
        "routes": [
            ("../bus-time-table/buses-from-kalna", "All Buses from Kalna", "কালনা থেকে সব বাস"),
            ("../bus-time-table/kalna-to-nababhat", "Kalna → Nababhat", "কালনা → নবাহাট"),
            ("../bus-time-table/kalna-to-karunamoyee", "Kalna → Karunamoyee", "কালনা → করুণাময়ী"),
            ("../bus-time-table/buses-from-katwa", "All Buses from Katwa", "কাটোয়া থেকে সব বাস"),
            ("../bus-time-table/katwa-to-bardhaman", "Katwa → Bardhaman", "কাটোয়া → বর্ধমান"),
        ],
        "sections": [
            (
                "Kalna STKK Road Corridor: Burdwan, Digha & Karunamoyee",
                "কালনা STKK রোড রুট: বর্ধমান, দীঘা ও করুণাময়ী",
                "<strong>Kalna Bus Stand</strong> sits along the Bandel–Katwa railway belt and State Highway 6 (STKK Road). Private expresses run nearly every 20 to 30 minutes west toward <strong>Bardhaman (Nababhat Bus Stand) via Satgachia and Hatgobindopur</strong>, while morning WBTC/SBSTC coaches head south via Tribeni, Bandel bypass, and Dunlop directly to <strong>Karunamoyee, Esplanade, and Digha</strong>.",
                "<strong>কালনা বাস স্ট্যান্ড</strong> থেকে সাতগেছিয়া ও হাটগোবিন্দপুর হয়ে প্রতি ২০–৩০ মিনিট অন্তর বর্ধমান নবাহাটের বাস ছাড়ে। এ ছাড়া সকালে ত্রিবেণী ও ডানলপ হয়ে কলকাতা করুণাময়ী, এসপ্ল্যানেড এবং দীঘার সরকারি বাস পাওয়া যায়।",
            ),
            (
                "Katwa Central Stand: Murshidabad, Durgapur & Bolpur Links",
                "কাটোয়া স্ট্যান্ড: বহরমপুর, দুর্গাপুর ও বোলপুর সংযোগ",
                "Further north beside the Ajay–Bhagirathi confluence, <strong>Katwa Bus Stand</strong> channels dense district traffic linking Bardhaman Nababhat (via Kaichar and Bhatar), Durgapur City Centre/Benachity (via Guskara and Panagarh), Bolpur (via Kirnahar), and Berhampore Mohona (via Salar and Kandi).",
                "<strong>কাটোয়া বাস স্ট্যান্ড</strong> থেকে ভাতার হয়ে বর্ধমান নবাহাট, গুসকরা ও পানাগড় হয়ে দুর্গাপুর/বেনাচিটি, কীর্ণাহার হয়ে বোলপুর এবং সালার–কান্দি হয়ে বহরমপুরের প্রচুর বাস চলে।",
            ),
            (
                "Ganga Ferry Shortcuts to Shantipur, Nabadwip & Bethuadahari",
                "শান্তিপুর ও বেথুয়াডহরীর জন্য গঙ্গা ফেরি শর্টকাট",
                "To cross straight into Nadia without looping south via Bandel or north via Gauranga Bridge, take a short motorized launch/barge from <strong>Kalna Ferry Ghat</strong> (toward Nrisinhapur / Shantipur for NH-12 buses) or <strong>Katwa / Ballavpara Ghat</strong> (toward Plassey / Bethuadahari).",
                "লম্বা রাস্তা না ঘুরে নদিয়া যেতে চাইলে <strong>কালনা ফেরি ঘাট</strong> থেকে নৃসিংহপুর/শান্তিপুর অথবা <strong>কাটোয়া ঘাট</strong> থেকে বল্লভপাড়া/বেথুয়াডহরী রুটে লঞ্চ পারাপার সবচেয়ে দ্রুত।",
            ),
            (
                "Railway Line Closures & Harvest Season Traffic",
                "রেল ক্রসিং ও চাষের মরসুমে যানজট সতর্কতা",
                "On the Kalna–Nababhat and Katwa–Burdwan roads, multiple Bandel–Katwa railway level crossings plus potato/paddy tractor movement can add 20 minutes during peak mornings (8:30 AM to 10:30 AM). Keep extra margin when catching a connecting train at Bardhaman Junction.",
                "সকাল সাড়ে ৮টা থেকে সাড়ে ১০টার মধ্যে রেলগেট ও কৃষিপণ্যের গাড়ির কারণে কালনা বা কাটোয়া থেকে বর্ধমান যেতে কিছুটা বাড়তি সময় লাগতে পারে।",
            ),
        ],
        "faqs": [
            ("How often do buses run from Kalna to Bardhaman Nababhat?", "Frequent private line buses depart every 15 to 30 minutes from early morning (around 5:30 AM) until late afternoon/evening via Satgachia.", "কালনা থেকে বর্ধমান নবাহাটের বাস কতক্ষণ পরপর মেলে?", "ভোর সাড়ে ৫টা থেকে সন্ধ্যা পর্যন্ত সাতগেছিয়া হয়ে প্রতি ১৫–৩০ মিনিটে বাস ছাড়ে।"),
            ("Are there direct buses from Katwa to Durgapur?", "Yes, morning and daytime express coaches link Katwa with Durgapur Benachity and City Centre via Guskara and Panagarh.", "কাটোয়া থেকে কি দুর্গাপুরের সরাসরি বাস পাওয়া যায়?", "হ্যাঁ, গুসকরা ও পানাগড় হয়ে কাটোয়া থেকে দুর্গাপুর বেনাচিটি ও সিটি সেন্টারের নিয়মিত বাস চলে।"),
            ("Does Kalna have direct buses to Digha or Esplanade?", "Yes, SBSTC and WBTC scheduled coaches connect Kalna with both Kolkata (Esplanade/Karunamoyee) and Digha.", "কালনা থেকে কি দীঘা বা এসপ্ল্যানেডের সরাসরি বাস আছে?", "হ্যাঁ, সরকারি ও প্রাইভেট রুটের মাধ্যমে কলকাতা ও দীঘার বাস চলাচল করে।"),
        ],
    },
    {
        "slug": "raiganj-balurghat-dinajpur-nbstc-bus-guide",
        "icon": "🚌",
        "tag_en": "Dinajpur & NBSTC",
        "tag_bn": "রায়গঞ্জ ও বালুরঘাট",
        "title_en": "Raiganj & Balurghat (Uttar & Dakshin Dinajpur) NBSTC Bus Guide",
        "title_bn": "রায়গঞ্জ ও বালুরঘাট (উত্তর ও দক্ষিণ দিনাজপুর) NBSTC বাস গাইড",
        "seo_title": "Raiganj & Balurghat Bus Stand Guide — Dinajpur | BusJatri",
        "desc": "Dinajpur NBSTC & private bus stand guide for Raiganj Siliguri More, Balurghat Terminus, Islampur, Buniadpur & Kaliyaganj: Malda, Siliguri & Kolkata Rockets.",
        "summary_en": "Navigating the twin Dinajpur transit districts: Raiganj NH-12 bypass pickups vs Balurghat central NBSTC depot, Hili/Islampur border links & Kolkata night Volvos.",
        "summary_bn": "উত্তর ও দক্ষিণ দিনাজপুরের রায়গঞ্জ (শিলিগুড়ি মোড়), বালুরঘাট টার্মিনাস, বুনিয়াদপুর, ইসলামপুর ও হিলি থেকে মালদা, শিলিগুড়ি ও কলকাতার বাস গাইড।",
        "routes": [
            ("../bus-time-table/buses-from-raiganj", "All Buses from Raiganj", "রায়গঞ্জ থেকে সব বাস"),
            ("../bus-time-table/buses-from-balurghat", "All Buses from Balurghat", "বালুরঘাট থেকে সব বাস"),
            ("../bus-time-table/raiganj-to-siliguri", "Raiganj → Siliguri", "রায়গঞ্জ → শিলিগুড়ি"),
            ("../bus-time-table/balurghat-to-malda", "Balurghat → Malda", "বালুরঘাট → মালদা"),
            ("../bus-time-table/malda-to-raiganj", "Malda → Raiganj", "মালদা → রায়গঞ্জ"),
        ],
        "sections": [
            (
                "Raiganj NBSTC Depot vs Siliguri More (NH-12 Highway)",
                "রায়গঞ্জ NBSTC ডিপো বনাম শিলিগুড়ি মোড় (NH-12)",
                "In Uttar Dinajpur's headquarters, <strong>Raiganj NBSTC Depot / Central Bus Stand</strong> dispatches regular state buses to Balurghat, Malda, Kaliyaganj, Itahar, Islampur, and Kolkata. However, fast passing coaches traveling between Siliguri/Cooch Behar and Kolkata/Berhampore stop primarily around <strong>Siliguri More</strong> along the NH-12 / NH-27 junction without pulling inside town lanes.",
                "<strong>রায়গঞ্জ NBSTC ডিপো ও বাস স্ট্যান্ড</strong> থেকে বালুরঘাট, মালদা, কালিয়াগঞ্জ ও ইসলামপুরের বাস ছাড়ে। তবে শিলিগুড়ি–কলকাতা হাইওয়ের বহু দ্রুতগামী পাসিং বাস <strong>শিলিগুড়ি মোড়ে</strong> দাঁড়ায়।",
            ),
            (
                "Balurghat Terminus: Gangarampur, Buniadpur & Hili Border",
                "বালুরঘাট টার্মিনাস: গঙ্গারামপুর, বুনিয়াদপুর ও হিলি",
                "Sitting at the eastern tip of Dakshin Dinajpur, <strong>Balurghat Central Bus Terminus</strong> operates dense corridor traffic through Patiram, Gangarampur, and <strong>Buniadpur</strong> toward Malda (via Gajole) and Raiganj (via Kushmandi/Itahar), plus frequent half-hour local shuttles east to <strong>Hili check-post</strong> and morning NBSTC Rockets to Esplanade.",
                "দক্ষিণ দিনাজপুরের <strong>বালুরঘাট টার্মিনাস</strong> থেকে গঙ্গারামপুর ও বুনিয়াদপুর হয়ে গাজোল দিয়ে মালদা এবং কালিয়াগঞ্জ/ইটাহার হয়ে রায়গঞ্জের নিয়মিত বাস চলে। পূর্ব দিকে হিলি সীমান্তের বাসও সারাদিন মেলে।",
            ),
            (
                "Islampur & Dalkhola Transit Connections",
                "ইসলামপুর ও ডালখোলা উত্তরবঙ্গ সংযোগ",
                "At the narrow northern corridor above Raiganj, <strong>Dalkhola</strong> connects NH-12 (from Malda) onto NH-27 (from Purnia/Bihar) straight up through <strong>Islampur, Panjipara, and Chopra</strong> to Bagdogra and Siliguri TNCBT. Frequent private expresses cover Raiganj to Siliguri in about 4 to 4.5 hours.",
                "রায়গঞ্জ ছাড়িয়ে <strong>ডালখোলা ও ইসলামপুর</strong> হয়ে বাসগুলো বাগডোগরা ও শিলিগুড়ি TNCBT পৌঁছায় (রায়গঞ্জ থেকে শিলিগুড়ি সাধারণত ৪ থেকে ৪.৫ ঘণ্টা)।",
            ),
            (
                "Dalkhola Crossing Delays & Overnight Rocket Bookings",
                "ডালখোলা ট্রাফিক ও রাতের কলকাতা রকেট বুকিং",
                "Reserve NBSTC Rocket / AC sleeper tickets from Balurghat and Raiganj in advance for evening slots (6:30 PM to 9:30 PM), because daytime train seats on the Balurghat–Malda/Howrah line fill up days ahead. Watch for truck queues at Kishanganj/Dalkhola bypass junctions during foggy winter nights.",
                "রাতের কলকাতাগামী NBSTC রকেট বা এসি স্লিপার বাসের সিট আগে বুক করে রাখা ভালো। শীতের কুয়াশায় ডালখোলা ও কিষাণগঞ্জ হাইওয়েতে সামান্য বাড়তি সময় ধরুন।",
            ),
        ],
        "faqs": [
            ("How long does Raiganj to Siliguri take by bus?", "Typically 4 to 4.5 hours via Dalkhola, Islampur, and Bagdogra along NH-27.", "রায়গঞ্জ থেকে বাসে শিলিগুড়ি যেতে কতক্ষণ লাগে?", "ডালখোলা ও ইসলামপুর হয়ে সাধারণত ৪ থেকে ৪.৫ ঘণ্টা সময় লাগে।"),
            ("Are there direct overnight buses from Balurghat to Kolkata Esplanade?", "Yes, NBSTC Rocket services and private overnight AC/Non-AC sleepers depart Balurghat every evening via Buniadpur, Malda, and Berhampore.", "বালুরঘাট থেকে কলকাতার সরাসরি রাতের বাস আছে?", "হ্যাঁ, প্রতিদিন সন্ধ্যা ও রাতে বুনিয়াদপুর ও মালদা হয়ে NBSTC রকেট এবং প্রাইভেট স্লিপার বাস ছাড়ে।"),
            ("Can I travel directly from Balurghat to Siliguri without changing at Malda?", "Yes, direct morning and daytime buses run via Buniadpur, Raiganj (or Kushmandi), and Islampur straight to Siliguri.", "বালুরঘাট থেকে মালদা না গিয়ে সরাসরি শিলিগুড়ির বাস পাওয়া যায়?", "হ্যাঁ, বুনিয়াদপুর ও রায়গঞ্জ হয়ে সরাসরি শিলিগুড়ির বাস চলে।"),
        ],
    },
    {
        "slug": "habra-bangaon-basirhat-taki-bus-guide",
        "icon": "🧭",
        "tag_en": "Habra, Bangaon & Taki",
        "tag_bn": "হাবড়া, বনগাঁ ও টাকি",
        "title_en": "Habra, Bangaon, Basirhat & Taki Road Border Bus Stand Guide",
        "title_bn": "হাবড়া, বনগাঁ, বসিরহাট ও টাকি রোড সীমান্ত বাস গাইড",
        "seo_title": "Habra, Bangaon & Basirhat Taki Bus Guide | BusJatri",
        "desc": "North 24 Parganas border corridor bus guide for Habra, Bangaon (Petrapole), Basirhat, Hasnabad & Taki: Kolkata, Barasat, Digha & Bakkhali direct buses.",
        "summary_en": "Navigating the Jessore Road (Habra–Bangaon) and Taki Road (Basirhat–Hasnabad) networks: direct WBTC coastal expresses plus Bangladesh border connectors.",
        "summary_bn": "উত্তর ২৪ পরগনার যশোর রোড (হাবড়া–বনগাঁ–পেট্রাপোল) এবং টাকি রোড (বসিরহাট–টাকি–হাসনাবাদ) রুটে কলকাতা, বারাসাত ও দীঘার সরাসরি বাস গাইড।",
        "routes": [
            ("../bus-time-table/buses-from-habra", "All Buses from Habra", "হাবড়া থেকে সব বাস"),
            ("../bus-time-table/buses-from-bangaon", "All Buses from Bangaon", "বনগাঁ থেকে সব বাস"),
            ("../bus-time-table/buses-from-basirhat", "All Buses from Basirhat", "বসিরহাট থেকে সব বাস"),
            ("../bus-time-table/habra-to-digha", "Habra → Digha", "হাবড়া → দীঘা"),
            ("../bus-time-table/buses-from-barasat", "All Buses from Barasat", "বারাসাত → সব বাস"),
        ],
        "sections": [
            (
                "Habra Terminus: Bypassing Kolkata for Digha & Durgapur",
                "হাবড়া স্ট্যান্ড: কলকাতা না ঢুকেই দীঘা ও দুর্গাপুর",
                "<strong>Habra Bus Stand</strong> on Jessore Road connects Sealdah–Bangaon rail commuters directly with long-distance WBTC and private coaches. Morning AC/Non-AC expresses roll straight from Habra via Barasat, Belghoria Expressway, and Kona Expressway to <strong>Digha, Durgapur, Karunamoyee, and Bakkhali</strong> — saving riders the extra trip into Esplanade.",
                "<strong>হাবড়া বাস স্ট্যান্ড</strong> থেকে শিয়ালদহ–বনগাঁ লাইনের যাত্রীরা কলকাতা না গিয়েই সরাসরি বারাসাত ও বেলঘরিয়া এক্সপ্রেসওয়ে হয়ে <strong>দীঘা, দুর্গাপুর, করুণাময়ী ও বকখালির</strong> বাস ধরতে পারেন।",
            ),
            (
                "Bangaon Motiganj Stand & Petrapole International Border",
                "বনগাঁ মতিগঞ্জ স্ট্যান্ড ও পেট্রাপোল সীমান্ত",
                "Along NH-112, <strong>Bangaon Stand / Motiganj</strong> handles busy private routes connecting Chakdaha, Krishnanagar (via Bagdah and Duttafulia), Gobardanga, Barasat, and Howrah. Cross-border Bangladesh travelers heading to <strong>Petrapole ICP (Benapole gate)</strong> take continuous 15-minute local buses or autos from Bangaon Station/Motiganj (~6 km east).",
                "<strong>বনগাঁ (মতিগঞ্জ)</strong> থেকে চাকদহ, বাগদা হয়ে কৃষ্ণনগর, হাবড়া এবং বারাসাত–হাওড়ার প্রচুর বাস চলে। <strong>পেট্রাপোল সীমান্তে (বেনাপোল গেট)</strong> যাওয়ার জন্য বনগাঁ থেকে সারাদিন অটো ও লোকাল বাস পাওয়া যায়।",
            ),
            (
                "Basirhat, Taki & Hasnabad on State Highway 2 (Taki Road)",
                "বসিরহাট, টাকি ও হাসনাবাদ (টাকি রোড)",
                "Branching east from Barasat Champadali along Taki Road, <strong>Basirhat Chowmatha</strong> and <strong>Hasnabad</strong> serve commuters reaching <strong>Ichamati riverfront (Taki)</strong>, Hingalganj/Lebukhali ferry ghats, and Kolkata Esplanade/Science City via Barasat or Malancha–Bantala–IT Park.",
                "বারাসাত চম্পাদালি থেকে টাকি রোড ধরে <strong>বসিরহাট, টাকি (ইছামতী তীর)</strong> ও <strong>হাসনাবাদ</strong> রুটের বাস চলে। মিনাখাঁ–মালঞ্চ–বানতলা হয়ে দ্রুত কলকাতা সাইন্স সিটি ও এসপ্ল্যানেডের বাসও পাওয়া যায়।",
            ),
            (
                "Jessore Road Rail Gate Congestion Windows",
                "যশোর রোডের রেলগেট ট্রাফিক ও সময় বাঁচানোর টিপস",
                "Between Madhyamgram, Barasat, Habra, and Ashoknagar, busy suburban rail gates and narrow highway bottlenecks peak between 8:30 AM and 11:00 AM. When catching long-distance trains at Howrah or Sealdah, use the EMU local train to Dum Dum or Barasat rather than relying solely on road speed.",
                "মধ্যমগ্রাম, বারাসাত ও অশোকনগরের রেলগেটগুলোতে অফিস টাইমে (সকাল সাড়ে ৮টা–১১টা) যথেষ্ট জ্যাম হয়; হাওড়া বা শিয়ালদহে জরুরি ট্রেন থাকলে লোকাল ট্রেন বেছে নেওয়াই ভালো।",
            ),
        ],
        "faqs": [
            ("Are there direct buses from Habra to Digha and Bakkhali?", "Yes, daily morning WBTC/private coaches depart Habra via Barasat and Belghoria Expy to Digha and South 24 Parganas coastal stops.", "হাবড়া থেকে কি দীঘা ও বকখালির সরাসরি বাস আছে?", "হ্যাঁ, প্রতিদিন সকালে বারাসাত ও বেলঘরিয়া এক্সপ্রেসওয়ে হয়ে দীঘা ও বকখালির বাস ছাড়ে।"),
            ("How do I get from Barasat or Esplanade to Basirhat and Taki by bus?", "Catch direct Taki Road buses (via Deganga and Berachampa) at Barasat Champadali More, or Basirhat/Hasnabad coaches from Esplanade/Science City.", "এসপ্ল্যানেড বা বারাসাত থেকে বসিরহাট ও টাকি কীভাবে যাব?", "বারাসাত চম্পাদালি থেকে বেড়াচাঁপা হয়ে সরাসরি টাকি রোডের বাস মেলে, অথবা এসপ্ল্যানেড/সাইন্স সিটি থেকে মালঞ্চ হয়ে বাস ধরা যায়।"),
            ("How far is Petrapole border from Bangaon Bus Stand?", "Around 6 km east of Bangaon town (15 to 20 minutes by auto or local shuttle).", "বনগাঁ থেকে পেট্রাপোল সীমান্ত কত দূরে?", "প্রায় ৬ কিমি পূর্ব দিকে; অটো বা লোকাল বাসে ১৫–২০ মিনিট লাগে।"),
        ],
    },
    {
        "slug": "garia-baruipur-em-bypass-bus-guide",
        "icon": "🚇",
        "tag_en": "Garia & EM Bypass",
        "tag_bn": "গড়িয়া ও বাইপাস",
        "title_en": "Garia, Baruipur & EM Bypass Highway Boarding Bus Guide",
        "title_bn": "গড়িয়া, বারুইপুর ও ইএম বাইপাস হাইওয়ে বাস বোর্ডিং গাইড",
        "seo_title": "Garia, Baruipur & EM Bypass Bus Stand Guide | BusJatri",
        "desc": "South Kolkata commuter bus guide for Garia 6-No Stand, Kavi Subhash/Kavi Nazrul Metro, Ruby/Science City Bypass & Baruipur: Digha, Canning & Barasat buses.",
        "summary_en": "How South Kolkata commuters board Digha, Barasat, Airport, Howrah, and Canning/Sundarban buses from Garia 6-No Stand, Baruipur Terminus, and EM Bypass crossings.",
        "summary_bn": "দক্ষিণ কলকাতার গড়িয়া ৬ নং স্ট্যান্ড, কবি সুভাষ মেট্রো, রুবি–সাইন্স সিটি বাইপাস ও বারুইপুর টার্মিনাস থেকে দীঘা, এয়ারপোর্ট, বারাসাত ও ক্যানিংয়ের বাস গাইড।",
        "routes": [
            ("../bus-time-table/buses-from-garia", "All Buses from Garia", "গড়িয়া থেকে সব বাস"),
            ("../bus-time-table/garia-to-digha", "Garia → Digha", "গড়িয়া → দীঘা"),
            ("../bus-time-table/garia-to-howrah", "Garia → Howrah", "গড়িয়া → হাওড়া"),
            ("../bus-time-table/buses-from-baruipur", "All Buses from Baruipur", "বারুইপুর থেকে সব বাস"),
            ("../bus-time-table/barasat-to-garia", "Barasat → Garia", "বারাসাত → গড়িয়া"),
        ],
        "sections": [
            (
                "Garia 6-No Stand, 5-No (Station) & Kavi Subhash Metro Fork",
                "গড়িয়া ৬ নং স্ট্যান্ড, ৫ নং ও কবি সুভাষ মেট্রো মোড়",
                "South Kolkata's Garia has three close boarding zones: <strong>Garia 6-No WBTC Terminus</strong> (along NSC Bose Road) starts WBTC AC/Non-AC Digha, Airport, Barasat, and Howrah services; <strong>Garia Station / Kavi Subhash (Blue + Orange Line Metro interchange)</strong> connects Sealdah–Sonarpur local train commuters onto EM Bypass shuttles toward Ruby, Science City, Sector V, and New Town; while <strong>Kamalgazi Bypass</strong> acts as the main express pickup toward Baruipur and Canning.",
                "গড়িয়ায় তিনটি কাছাকাছি বোর্ডিং পয়েন্ট আছে: <strong>গড়িয়া ৬ নং ডিপো</strong> থেকে দীঘা, এয়ারপোর্ট, বারাসাত ও হাওড়ার সরকারি বাস ছাড়ে; <strong>গড়িয়া স্টেশন (কবি সুভাষ মেট্রো)</strong> থেকে বাইপাস–সেক্টর ফাইভ ও নিউটাউনের শাটল মেলে; আর <strong>কামালগাজি মোড়</strong> হলো বারুইপুর ও ক্যানিংয়ের হাইওয়ে পয়েন্ট।",
            ),
            (
                "Science City, Ruby More & Chingrighata Bypass Corridors",
                "সাইন্স সিটি, রুবি মোড় ও চিংড়িঘাটা বাইপাস সংযোগ",
                "<strong>EM Bypass</strong> lets travelers jump north to Ultadanga/Airport or east onto Bantala/Basanti Highway without entering central Kolkata. Long-distance Digha and Midnapore AC buses starting from Barasat/Karunamoyee/Garia frequently cross Science City or Maa Flyover onto Vidyasagar Setu.",
                "ইএম বাইপাস (রুবি, সাইন্স সিটি, চিংড়িঘাটা) ব্যবহার করে মধ্য কলকাতার ভিড় এড়িয়ে দ্রুত এয়ারপোর্ট, সল্টলেক, বাসন্তী হাইওয়ে এবং মা ফ্লাইওভার হয়ে বিদ্যাসাগর সেতু ধরা যায়।",
            ),
            (
                "Baruipur New Terminus: Canning, Diamond Harbour & Joynagar",
                "বারুইপুর নতুন টার্মিনাস: ক্যানিং, ডায়মন্ড হারবার ও জয়নগর",
                "Further south, <strong>Baruipur New Bus Terminus (near Bypass / Station Link)</strong> connects rural South 24 Parganas via frequent buses to <strong>Canning (for Sundarbans), Diamond Harbour, Amtala, Joynagar–Majilpur, and Kultali</strong>, alongside direct WBTC AC-14/C-26 city shuttles to Karunamoyee and Howrah.",
                "<strong>বারুইপুর নতুন বাস টার্মিনাস</strong> থেকে ক্যানিং (সুন্দরবন রুট), ডায়মন্ড হারবার, আমতলা ও জয়নগরের ঘন ঘন বাস ছাড়ে, পাশাপাশি করুণাময়ী ও হাওড়ার সরকারি এসি বাসও মেলে।",
            ),
            (
                "Late-Evening Orange Line Metro & Bypass Waiting Tips",
                "রাতের বাইপাস ও মেট্রো ট্রান্সফার পরামর্শ",
                "Since Orange Line trains between Kavi Subhash and Ruby/Hemanta Mukhopadhyay follow shorter weekday hours than Blue Line trains, evening commuters traveling after 8:00 PM rely heavily on EM Bypass WBTC AC buses and Barasat–Garia express routes running down the main carriageway.",
                "কবি সুভাষ–রুবি অরেঞ্জ লাইন মেট্রো তুলনামূলক আগে বন্ধ হওয়ায় রাত ৮টার পর ইএম বাইপাসের এসি ও বারাসাত–গড়িয়া এক্সপ্রেস বাসগুলোই সবচেয়ে নির্ভরযোগ্য মাধ্যম।",
            ),
        ],
        "faqs": [
            ("Do direct Kolkata–Digha buses start from Garia?", "Yes, morning WBTC AC and Non-AC coaches originate at Garia and run via EM Bypass / Vidyasagar Setu to Digha.", "গড়িয়া থেকে কি দীঘার সরাসরি বাস ছাড়ে?", "হ্যাঁ, সকালের দিকে গড়িয়া থেকে বাইপাস ও বিদ্যাসাগর সেতু হয়ে দীঘার এসি এবং নন-এসি সরকারি বাস ছাড়ে।"),
            ("How do I go from Garia Station Metro to Science City or Sector V?", "Take any Orange Line metro toward Ruby or hop EM Bypass WBTC shuttles directly outside Kavi Subhash / Kamalgazi Bypass.", "গড়িয়া স্টেশন (কবি সুভাষ) থেকে সাইন্স সিটি বা সেক্টর ফাইভ কীভাবে যাব?", "অরেঞ্জ লাইন মেট্রো অথবা বাইপাসের সরকারি এসি/নন-এসি বাস ধরেই সরাসরি যাওয়া যায়।"),
            ("Where do Canning and Amtala buses leave from near Baruipur?", "Regular local buses depart Baruipur Stand and Kamalgazi crossing toward Amtala, Diamond Harbour, and Canning.", "বারুইপুর থেকে ক্যানিং ও আমতলার বাস কোথায় পাওয়া যায়?", "বারুইপুর বাস টার্মিনাস এবং কামালগাজি মোড় থেকে ক্যানিং ও আমতলার ঘন ঘন বাস ছাড়ে।"),
        ],
    },
    {
        "slug": "jalpaiguri-mainaguri-lataguri-dooars-bus-guide",
        "icon": "🐘",
        "tag_en": "Jalpaiguri & Dooars",
        "tag_bn": "জলপাইগুড়ি ও লাটাগুড়ি",
        "title_en": "Jalpaiguri Town, Mainaguri & Lataguri (Gorumara) Dooars Bus Guide",
        "title_bn": "জলপাইগুড়ি টাউন, ময়নাগুড়ি ও লাটাগুড়ি (গোরুমারা) ডুয়ার্স বাস গাইড",
        "seo_title": "Jalpaiguri, Mainaguri & Lataguri Dooars Bus Guide | BusJatri",
        "desc": "Dooars bus guide for Jalpaiguri Town Stand, Mainaguri, Dhupguri, Malbazar & Lataguri (Gorumara National Park): Siliguri, Cooch Behar & Haldibari links.",
        "summary_en": "Getting around Dooars towns between Siliguri and Cooch Behar: Jalpaiguri Santipara Stand vs Bypass, Mainaguri–Lataguri Gorumara access & Kolkata night buses.",
        "summary_bn": "শিলিগুড়ি ও কোচবিহারের মাঝে জলপাইগুড়ি শান্তিপাড়া স্ট্যান্ড, ময়নাগুড়ি, ধূপগুড়ি, মালবাজার ও লাটাগুড়ি (গোরুমারা) ডুয়ার্স বাস গাইড।",
        "routes": [
            ("../bus-time-table/buses-from-jalpaiguri", "All Buses from Jalpaiguri", "জলপাইগুড়ি থেকে সব বাস"),
            ("../bus-time-table/jalpaiguri-to-siliguri", "Jalpaiguri → Siliguri", "জলপাইগুড়ি → শিলিগুড়ি"),
            ("../bus-time-table/siliguri-to-jalpaiguri", "Siliguri → Jalpaiguri", "শিলিগুড়ি → জলপাইগুড়ি"),
            ("../bus-time-table/mainaguri-to-siliguri", "Mainaguri → Siliguri", "ময়নাগুড়ি → শিলিগুড়ি"),
            ("../bus-time-table/cooch-behar-to-jalpaiguri", "Cooch Behar → Jalpaiguri", "কোচবিহার → জলপাইগুড়ি"),
        ],
        "sections": [
            (
                "Jalpaiguri Town Terminus vs NH-27 Bypass Highway Pickups",
                "জলপাইগুড়ি টাউন স্ট্যান্ড বনাম এনএইচ-২৭ বাইপাস",
                "<strong>Jalpaiguri Central Bus Terminus (Santipara / Kadamtala side)</strong> originates frequent NBSTC and private coaches running northwest every 15 to 20 minutes to <strong>Siliguri (via Ambari/Fulbari or Gajoldoba canal road)</strong>, south to <strong>Haldibari (Bangladesh border)</strong>, and east across the Teesta bridge toward Mainaguri and Dhupguri. Notice that super-fast Alipurduar–Siliguri buses sometimes keep to the outer <strong>Jalpaiguri NH-27 Bypass (Goshalimore)</strong> instead of entering town.",
                "<strong>জলপাইগুড়ি টাউন বাস স্ট্যান্ড (শান্তিপাড়া/কদমতলা)</strong> থেকে আমবাড়ি–ফুলবাড়ি হয়ে প্রতি ১৫–২০ মিনিটে শিলিগুড়ি, দক্ষিণে হলদিবাড়ি এবং তিস্তা সেতু পেরিয়ে ময়নাগুড়ি ও ধূপগুড়ির বাস ছাড়ে। তবে কিছু হাইওয়ে এক্সপ্রেস ভেতরে না ঢুকে <strong>গোশালা মোড় বাইপাস</strong> দিয়ে চলে যায়।",
            ),
            (
                "Lataguri (Gorumara) & Murti Resort Connections via Mainaguri",
                "ময়নাগুড়ি ও মালবাজার হয়ে লাটাগুড়ি (গোরুমারা) যাতায়াত",
                "Traveling to <strong>Gorumara National Park (Lataguri)</strong> or <strong>Murti</strong>? Board either a Siliguri–Malbazar–Chalsa–Alipurduar bus straight down NH-17 past Lataguri forest gate, or take any NBSTC/private bus to <strong>Mainaguri</strong> (or Kranti/Domohani) and ride 25 minutes north into Lataguri.",
                "<strong>গোরুমারা (লাটাগুড়ি)</strong> বা মূর্তি যেতে হলে শিলিগুড়ি–মালবাজার–চালসা রুটের বাসে সরাসরি লাটাগুড়ি নামা যায়, অথবা <strong>ময়নাগুড়ি</strong> নেমে ২৫ মিনিটের উত্তরে লাটাগুড়ি পৌঁছানো যায়।",
            ),
            (
                "Dhupguri & Falakata: Central Dooars Interchanges",
                "ধূপগুড়ি ও ফালাকাটা: মধ্য ডুয়ার্সের সংযোগস্থল",
                "Further east along NH-27, <strong>Dhupguri</strong> and <strong>Falakata</strong> split traffic between plains expresses to Cooch Behar/Alipurduar and north-heading feeders up to Nathua, Gairkata, Banarhat, Birpara, and Jaldapara (Madarihat).",
                "<strong>ধূপগুড়ি ও ফালাকাটা</strong> মধ্য ডুয়ার্সের বড় জংশন: এখান থেকে কোচবিহার/আলিপুরদুয়ার ছাড়াও বানারহাট, বীরপাড়া ও জলদাপাড়ার সংযোগ মেলে।",
            ),
            (
                "Monsoon Elephant Crossings & Night Coach Tips",
                "বর্ষার জঙ্গল রাস্তা ও রাতের কলকাতা বাস",
                "Because parts of NH-17 pass straight through Chapramari and Gorumara wildlife corridors, heavy fog and elephant-crossing traffic halts slow night traffic down. Morning and daytime travel works best for scenic Dooars transfers, while Kolkata-bound NBSTC Rockets and sleepers leave Jalpaiguri around 5:00 PM to 8:00 PM.",
                "গোরুমারা ও চাপড়ামারি বনাঞ্চলে অনেক সময় বন্যহাতি বা কুয়াশার কারণে গাড়ি থামতে হয়। রাতের কলকাতাগামী বাস সাধারণত বিকেল ৫টা থেকে রাত ৮টার মধ্যে ছাড়ে।",
            ),
        ],
        "faqs": [
            ("How long does Siliguri to Jalpaiguri take by bus?", "About 1 to 1.5 hours (~45 km via Fulbari Canal Road and Ambari).", "শিলিগুড়ি থেকে বাসে জলপাইগুড়ি যেতে কত সময় লাগে?", "ফুলবাড়ি ও আমবাড়ি হয়ে সাধারণত ১ থেকে ১.৫ ঘণ্টা সময় লাগে।"),
            ("Which buses pass directly through Lataguri (Gorumara National Park)?", "Siliguri–Chalsa–Malbazar–Birpara and Siliguri–Alipurduar (via Sevoke/NH-17) buses halt directly at Lataguri.", "লাটাগুড়ি (গোরুমারা) যাওয়ার বাস কোনগুলো?", "সেবক ও মালবাজার হয়ে চালসা/আলিপুরদুয়ারগামী NH-17 রুটের সব বাসই লাটাগুড়ি হয়ে যায়।"),
            ("Where do Haldibari buses start in Jalpaiguri?", "Regular daytime local buses toward Haldibari depart from Jalpaiguri Town Stand via Dewanganj.", "জলপাইগুড়ি থেকে হলদিবাড়ির বাস কোথা থেকে ছাড়ে?", "জলপাইগুড়ি টাউন স্ট্যান্ড থেকে দেওয়ানগঞ্জ হয়ে হলদিবাড়ির নিয়মিত বাস চলে।"),
        ],
    },
    {
        "slug": "interstate-bengal-jharkhand-odisha-sikkim-bus-guide",
        "icon": "🗺️",
        "tag_en": "Interstate Routes",
        "tag_bn": "ভিনরাজ্য ও সীমান্ত রুট",
        "title_en": "West Bengal Interstate Buses: Jharkhand, Odisha, Bihar, Sikkim & Bhutan",
        "title_bn": "পশ্চিমবঙ্গ থেকে ভিনরাজ্য ও সীমান্ত বাস: ঝাড়খণ্ড, ওড়িশা, বিহার ও সিকিম গাইড",
        "seo_title": "WB Interstate Bus Guide: Ranchi, Puri, Gangtok, Delhi | BusJatri",
        "desc": "Interstate bus guide from West Bengal to Jharkhand (Tata, Ranchi, Dhanbad), Odisha (Puri, Bhubaneswar), Bihar, Sikkim (Gangtok), Assam & Phuentsholing.",
        "summary_en": "Where to catch long-distance and cross-border coaches linking West Bengal hubs (Babughat, Asansol, Durgapur, Jhargram, Siliguri) with neighboring states.",
        "summary_bn": "কলকাতা বাবুঘাট, আসানসোল, দুর্গাপুর, ঝাড়গ্রাম ও শিলিগুড়ি থেকে টাটানগর, রাঁচি, পুরী, ভুবনেশ্বর, গ্যাংটক, ইটানগর ও ফুন্টশোলিং যাওয়ার বাস গাইড।",
        "routes": [
            ("../bus-time-table/babughat-to-puri", "Babughat → Puri", "বাবুঘাট → পুরী"),
            ("../bus-time-table/durgapur-to-dhanbad", "Durgapur → Dhanbad", "দুর্গাপুর → ধানবাদ"),
            ("../bus-time-table/bankura-to-tatanagar", "Bankura → Tatanagar", "বাঁকুড়া → টাটানগর"),
            ("../bus-time-table/siliguri-to-gangtok", "Siliguri → Gangtok", "শিলিগুড়ি → গ্যাংটক"),
            ("../bus-time-table/phuentsholing-to-kolkata", "Phuentsholing → Kolkata", "ফুন্টশোলিং → কলকাতা"),
        ],
        "sections": [
            (
                "Jharkhand Links: Tatanagar, Dhanbad, Bokaro, Ranchi & Dumka",
                "ঝাড়খণ্ড রুট: টাটানগর, ধানবাদ, বোকারো, রাঁচি ও দুমকা",
                "Western Bengal's borders with Jharkhand stay busy from 4:30 AM onward. <strong>SBSTC, private day expresses, and Jharkhand coaches</strong> link Bankura, Purulia, and Durgapur directly to <strong>Tatanagar (Jamshedpur)</strong> via Chandil or Ghatshila; Asansol and Durgapur send frequent services west up NH-19 to <strong>Chirkunda, Dhanbad, and Bokaro</strong>; while Bolpur and Suri run regular buses northwest across Masanjore to <strong>Dumka and Deoghar</strong>.",
                "পশ্চিম বাংলার বাঁকুড়া, পুরুলিয়া ও দুর্গাপুর থেকে চান্ডিল ও ঘাটশিলা হয়ে <strong>টাটানগরের</strong> নিয়মিত সরকারি ও বেসরকারি বাস চলে। আসানসোল–দুর্গাপুর থেকে NH-19 ধরে <strong>চিরকুন্ডা, ধানবাদ ও বোকারো</strong> এবং বোলপুর–সিউড়ি থেকে মসানজোড় হয়ে <strong>দুমকা ও দেওঘরের</strong> বাস পাওয়া যায়।",
            ),
            (
                "Odisha Night Coaches: Puri, Bhubaneswar, Cuttack & Baripada",
                "ওড়িশা রুট: পুরী, ভুবনেশ্বর, কটক ও বারিপদা",
                "Overnight luxury AC sleepers and semi-sleepers to <strong>Puri, Bhubaneswar, and Cuttack</strong> depart <strong>Kolkata Babughat (Strand Road)</strong> mostly between 7:30 PM and 10:30 PM, picking up along Vidyasagar Setu, Santragachi, Kharagpur NH-16 bypass, and Jaleswar (with select coaches originating as far inland as Mayapur). Regional daytime coaches also link <strong>Jhargram and Bankura directly with Baripada</strong> via Gopiballavpur.",
                "<strong>পুরী, ভুবনেশ্বর ও কটক</strong> রুটের রাতের এসি স্লিপার ও কোচ মূলত রাত ৭:৩০ থেকে ১০:৩০-এর মধ্যে <strong>কলকাতা বাবুঘাট</strong> থেকে ছেড়ে সাঁতরাগাছি ও খড়্গপুর বাইপাস হয়ে যায়। দিনের বেলায় ঝাড়গ্রাম ও বাঁকুড়া থেকে <strong>বারিপদার</strong> বাসও চলে।",
            ),
            (
                "North Bengal Gateway: Gangtok (Sikkim), Phuentsholing & Northeast",
                "উত্তরবঙ্গ সীমান্ত: গ্যাংটক (সিকিম), ফুন্টশোলিং (ভুটান) ও আসাম",
                "<strong>Siliguri TNCBT and Junction stands</strong> anchor Himalayan and North-East interstate buses: <strong>NBSTC and SNT (Sikkim)</strong> run morning coaches climbing NH-10 to <strong>Rangpo, Singtam, and Gangtok</strong>; evening sleepers head east across the Dooars through Bongaigaon toward <strong>Guwahati, Borapani, and Itanagar (APSTS)</strong>; while border coaches connect <strong>Jaigaon / Phuentsholing (Bhutan Gate)</strong> and Panitanki (Nepal gate) straight to Siliguri and Kolkata.",
                "<strong>শিলিগুড়ি (TNCBT ও জংশন)</strong> থেকে NBSTC ও SNT বাস NH-10 ধরে রংপো–সিংতাম হয়ে <strong>গ্যাংটক</strong> যায়। এ ছাড়া সন্ধ্যা ও রাতে আসামের <strong>গুয়াহাটি, বড়পানি ও ইটানগর (APSTS)</strong> এবং ভুটান সীমান্ত <strong>জয়গাঁ/ফুন্টশোলিং ও পানিট্যাঙ্কি</strong> রুটের সরাসরি বাস মেলে।",
            ),
            (
                "State Check-Posts, Permits & ID Rules on Cross-Border Coaches",
                "ভিনরাজ্য ও সীমান্ত বাসে পরিচয়পত্র ও চেকপোস্ট নিয়ম",
                "Carrying a physical government photo ID (Aadhaar / Voter ID / Passport) is helpful at state toll plazas and mandatory near Indo-Nepal (Panitanki) or Indo-Bhutan (Jaigaon/Phuentsholing) checkpoints. On 15-hour+ interstate runs (such as Kolkata–Delhi, Siliguri–Itanagar, or Siliguri–Bokaro), re-confirm pickup bay numbers 30 minutes prior as long-haul coaches load luggage early.",
                "আন্তঃরাজ্য এবং বিশেষত পানিট্যাঙ্কি বা জয়গাঁ–ফুন্টশোলিং সীমান্ত রুটে ভ্রমণের সময় বৈধ সচিত্র সরকারি পরিচয়পত্র (আধার/ভোটার কার্ড) সঙ্গে রাখা বাধ্যতামূলক। দূরপাল্লার নাইট বাসে অন্তত ৩০ মিনিট আগে স্ট্যান্ডে পৌঁছান।",
            ),
        ],
        "faqs": [
            ("Where do Kolkata to Puri night buses leave from?", "Most overnight Odisha AC sleepers and Dolphin/Shyamoli/OD-registered coaches depart from Babughat (Strand Road), stopping at Santragachi and Kharagpur bypass.", "কলকাতা থেকে পুরী যাওয়ার রাতের বাস কোথা থেকে ছাড়ে?", "বেশিরভাগ এসি স্লিপার ও ওড়িশা রুটের নাইট বাস বাবুঘাট (স্ট্র্যান্ড রোড) থেকে ছেড়ে সাঁতরাগাছি ও খড়্গপুর বাইপাসে যাত্রী তোলে।"),
            ("Can I get a bus from Bankura or Durgapur to Tatanagar?", "Yes, early-morning private and SBSTC coaches connect Bankura (via Purulia/Manbazar) and Durgapur directly to Tatanagar.", "বাঁকুড়া বা দুর্গাপুর থেকে কি টাটানগরের সরাসরি বাস আছে?", "হ্যাঁ, সকাল থেকেই বাঁকুড়া এবং দুর্গাপুর থেকে টাটানগরের নিয়মিত বাস পাওয়া যায়।"),
            ("Are there direct buses from Kolkata to Bhutan Gate (Phuentsholing/Jaigaon)?", "Yes, afternoon/evening coaches run overnight along NH-12 and Dooars linking Kolkata directly with Jaigaon / Phuentsholing.", "কলকাতা থেকে কি জয়গাঁ বা ফুন্টশোলিং (ভুটান গেট)-এর সরাসরি বাস আছে?", "হ্যাঁ, বিকেলে ও সন্ধ্যায় NH-12 ও ডুয়ার্স হয়ে জয়গাঁ/ফুন্টশোলিংয়ের সরাসরি রাতের বাস চলে।"),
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
<link rel="stylesheet" href="../css/seo.bundle.css">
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
<script defer src="../js/seo.bundle.js"></script>
</body>
</html>
"""


REGION_MAP = {
    "esplanade-babughat-bus-stand-guide": "kolkata",
    "karunamoyee-salt-lake-bus-stand-guide": "kolkata",
    "howrah-santragachi-airport-bus-guide": "kolkata",
    "howrah-sealdah-to-bus-terminals-transfer-guide": "kolkata",
    "airport-newtown-ac-shuttle-bus-guide": "kolkata",
    "barasat-champadali-north-24parganas-guide": "kolkata",
    "kolkata-to-digha-bus-travel-guide": "south",
    "gangasagar-bakkhali-sundarban-namkhana-bus-guide": "south",
    "haldia-contai-purba-medinipur-bus-guide": "south",
    "midnapore-kharagpur-bus-stand-guide": "south",
    "arambagh-tarakeswar-hooghly-bus-guide": "south",
    "durgapur-asansol-burdwan-gt-road-guide": "gtroad",
    "sbstc-nbstc-wbtc-bus-booking-guide": "gtroad",
    "sbstc-nbstc-wbtc-fare-concession-booking-rules-guide": "gtroad",
    "bankura-purulia-jangalmahal-bus-guide": "west",
    "bankura-gobindanagar-bus-stand-guide": "west",
    "bishnupur-mukutmanipur-weekend-bus-guide": "west",
    "krishnanagar-mayapur-nadia-bus-guide": "central",
    "berhampore-mohana-murshidabad-bus-guide": "central",
    "bolpur-tarapith-suri-birbhum-bus-guide": "central",
    "tarapith-bakreshwar-mayapur-temple-bus-guide": "central",
    "siliguri-tenzing-norgay-north-bengal-guide": "north",
    "malda-rathbari-gourkanya-bus-guide": "north",
    "cooch-behar-alipurduar-dooars-bus-guide": "north",
    "purulia-adra-joychandi-bus-stand-guide": "west",
    "jhargram-belpahari-chilkigarh-bus-guide": "south",
    "kalna-katwa-purba-bardhaman-bus-guide": "central",
    "raiganj-balurghat-dinajpur-nbstc-bus-guide": "north",
    "habra-bangaon-basirhat-taki-bus-guide": "kolkata",
    "garia-baruipur-em-bypass-bus-guide": "kolkata",
    "jalpaiguri-mainaguri-lataguri-dooars-bus-guide": "north",
    "interstate-bengal-jharkhand-odisha-sikkim-bus-guide": "gtroad",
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
    "howrah-sealdah-to-bus-terminals-transfer-guide": ("places/howrah.webp", "Howrah and Sealdah railway station bus terminal connections", "হাওড়া ও শিয়ালদহ স্টেশন থেকে বাস টার্মিনাস সংযোগ"),
    "sbstc-nbstc-wbtc-fare-concession-booking-rules-guide": ("ops/sbstc.webp", "SBSTC, NBSTC and WBTC fare structure and counter rules", "SBSTC, NBSTC এবং WBTC ভাড়া ও বুকিং নিয়ম"),
    "tarapith-bakreshwar-mayapur-temple-bus-guide": ("places/tarapith.webp", "Tarapith, Mayapur and Birbhum pilgrimage bus routes", "তারাপীঠ, মায়াপুর, বক্রেশ্বর ও পাথরচাপুড়ি বাস রুট"),
    "gangasagar-bakkhali-sundarban-namkhana-bus-guide": ("places/mandarmani.webp", "South 24 Parganas coastal highway to Namkhana, Bakkhali and Kakdwip", "দক্ষিণ ২৪ পরগনা উপকূল রুট: কাকদ্বীপ, নামখানা ও বকখালি"),
    "purulia-adra-joychandi-bus-stand-guide": ("places/purulia.webp", "Purulia Central Bus Stand, Adra & Ajodhya Hills foothills", "পুরুলিয়া সেন্ট্রাল বাস স্ট্যান্ড, আদ্রা ও অযোধ্যা পাহাড়"),
    "jhargram-belpahari-chilkigarh-bus-guide": ("places/jhargram.webp", "Jhargram, Belpahari and Sal forest bus corridor", "ঝাড়গ্রাম, বেলপাহাড়ি ও জঙ্গলমহল বাস করিডোর"),
    "kalna-katwa-purba-bardhaman-bus-guide": ("places/mayapur.webp", "Kalna, Katwa and Bhagirathi river belt transit connections", "কালনা ও কাটোয়া বাস এবং নদী পারাপার সংযোগ"),
    "raiganj-balurghat-dinajpur-nbstc-bus-guide": ("places/malda.webp", "Raiganj NH-12, Balurghat and Dinajpur NBSTC depot hubs", "রায়গঞ্জ, বালুরঘাট ও দিনাজপুর NBSTC বাস হাব"),
    "habra-bangaon-basirhat-taki-bus-guide": ("places/barasat.webp", "Habra, Bangaon and Basirhat border highway bus corridor", "হাবড়া, বনগাঁ ও বসিরহাট সীমান্ত বাস রুট"),
    "garia-baruipur-em-bypass-bus-guide": ("places/kolkata.webp", "Garia 6-No Stand, EM Bypass and Baruipur South Kolkata hubs", "গড়িয়া ৬ নং, ইএম বাইপাস ও বারুইপুর বাস হাব"),
    "jalpaiguri-mainaguri-lataguri-dooars-bus-guide": ("places/cooch-behar.webp", "Jalpaiguri, Mainaguri and Lataguri Gorumara Dooars road links", "জলপাইগুড়ি, ময়নাগুড়ি ও লাটাগুড়ি ডুয়ার্স বাস রুট"),
    "interstate-bengal-jharkhand-odisha-sikkim-bus-guide": ("ops/sbstc.webp", "Interstate and cross-border buses linking West Bengal with neighboring states", "ভিনরাজ্য (ঝাড়খণ্ড, ওড়িশা, বিহার, সিকিম) ও সীমান্ত বাস রুট"),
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
        f'<figcaption><span class="label-en">{esc(g["title_en"])}: BusJatri route overview</span>'
        f'<span class="label-bn">{esc(g["title_bn"])}: রুট সংযোগ চিত্র</span></figcaption>'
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
  <span class="g-eyebrow">{svg_icon("compass", 14)} <span class="label-en">{len(GUIDES)} West Bengal Bus Stand &amp; Route Guides</span><span class="label-bn">পশ্চিমবঙ্গের ৩২টি বাস স্ট্যান্ড ও ভ্রমণ গাইড</span></span>
  <h1><span class="label-en">Bus Stand, Highway &amp; Ticketing Guides</span><span class="label-bn">বাস স্ট্যান্ড, হাইওয়ে ও টিকিট গাইড</span></h1>
  <p class="g-lead"><span class="label-en">Practical boarding bay maps, Metro and railway station transfers, highway stoppages, and corporation rules across West Bengal (covering Kolkata hubs, South Bengal coast, GT Road, Jangalmahal, Nadia–Birbhum, and North Bengal).</span><span class="label-bn">কলকাতা, দক্ষিণবঙ্গ, জিটি রোড, জঙ্গলমহল, নদিয়া–মুর্শিদাবাদ–বীরভূম এবং উত্তরবঙ্গের প্রধান বাস টার্মিনাস, মেট্রো/রেল সংযোগ ও টিকিট নিয়মের সম্পূর্ণ ভ্রমণ সহায়িকা।</span></p>
  <div class="g-filters" id="gFilters" role="group" aria-label="Filter guides by region">
    <button type="button" class="g-flt is-on" data-reg="all"><span class="label-en">All ({len(GUIDES)})</span><span class="label-bn">সব ({len(GUIDES)})</span></button>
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
        f"West Bengal Bus Stand & Travel Guides ({len(GUIDES)} Hubs) | BusJatri",
        "Practical bus boarding guides for Esplanade, Karunamoyee, Howrah, Sealdah, Airport, Digha, Haldia, Tarapith, Gangasagar, Bankura, Siliguri, Malda & more.",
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
  <div class="g-meta"><span class="label-en">By Suvash M · Compiled from WB depot boards &amp; field timetables · Updated {TODAY}</span><span class="label-bn">সংকলন: সুভাষ এম · ডিপো বোর্ড ও মাঠ পর্যায়ের সময়সূচি · আপডেট {TODAY}</span></div>
</header>
{visual_html}
{''.join(sec_html)}
<section class="g-links">
  <h2><span class="label-en">Popular Timetables Covered in This Guide</span><span class="label-bn">এই গাইড সম্পর্কিত জনপ্রিয় রুট</span></h2>
  <div class="g-chip-grid">{''.join(route_chips)}</div>
</section>
{stay_partner_section(page_kind="guide", guide_slug=g["slug"])}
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
