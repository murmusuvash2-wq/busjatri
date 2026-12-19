#!/usr/bin/env python3
"""Generate unified, bilingual, content-rich operator & service pages under bus-time-table/:
  - sbstc-buses
  - nbstc-buses
  - wbtc-buses
  - shyamoli-paribahan-buses
  - volvo-ac-buses

Features unified across all 5 pages:
  - Canonical header & footer, dark-mode + EN/BN toggle CSS (.only-en / .only-bn)
  - On-page instant search with From/To autocomplete, Date & Hour filters (#bjOpResults)
  - Scheduled Depot Departure Board (#bjLive) with compact indexed JSON payload
  - Top 18 Popular Routes + Top 40 Destinations (linking to buses-from-<hub> when available)
  - 3 unique researched bilingual editorial sections + relevant /guides/ Stand Guide links
  - 7 tailored bilingual FAQs + single-language FAQPage & BreadcrumbList schema
"""

from collections import Counter
import json
import os
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

from components.footer import footer_html
from components.header import header_html
from components.icons import svg_icon
from components.brand_icons import brand_icon
from content.route_content import bn_num, bn_place, canon_place

PAGES = ROOT / "bus-time-table"
DATA = json.loads((ROOT / "data" / "busjatri_data.json").read_text(encoding="utf-8"))
BASE = "https://busjatri.in"


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", (s or "").lower()).strip("-")


def esc(s):
    return (
        str(s or "")
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def _trim_desc(txt, limit=155):
    txt = " ".join(str(txt or "").split())
    if len(txt) <= limit:
        return txt
    cut = txt[:limit].rsplit(" ", 1)[0].rstrip(" ,;:-&")
    words = cut.split()
    while words and words[-1].lower().strip(".,;:-") in {
        "&", "and", "or", "by", "from", "to", "on", "in", "at", "with", "of", "the", "a",
    }:
        words.pop()
    cut = " ".join(words).rstrip(" ,;:-&")
    return (cut + ".") if cut and not cut.endswith((".", "!", "?")) else (cut or txt[:limit])


def src(b):
    return (b.get("source") or "").lower()


def btype(b):
    return b.get("bus_type") or ""


def _op(b):
    return (b.get("operator") or "").strip().lower()


def is_sbstc(b):
    op = _op(b)
    bn = (b.get("bus_name") or "").lower()
    return (
        "sbstc" in src(b)
        or "sbstc" in btype(b).lower()
        or "sbstc" in op
        or "south bengal state transport" in op
        or "sbstc" in bn
    )


def is_nbstc(b):
    op = _op(b)
    return "nbstc" in src(b) or "nbstc" in op or "north bengal state transport" in op


def is_wbtc(b):
    op = _op(b)
    return "wbtc" in src(b) or "wbtc" in op or "cstc" in op or "calcutta state transport" in op


def is_shyamoli(b):
    return (
        "shyamoli" in src(b)
        or "shyamoli" in (b.get("bus_name") or "").lower()
        or _op(b) == "shyamoli paribahan"
    )


def is_volvo_ac(b):
    t = btype(b).upper()
    return "AC" in t and "NON" not in t


OPERATORS = [
    dict(
        stem="sbstc-buses",
        badge="SBSTC",
        label_en="Bus Time Table & Depot Routes",
        label_bn="বাস সময়সূচি ও ডিপো রুট",
        name="SBSTC",
        bn_short="এসবিএসটিসি",
        title="SBSTC Bus Time Table, Online Booking & Depot Schedules",
        h1_sub_en="South Bengal govt Express & Volvo AC — Kolkata, Digha, Durgapur & Bankura",
        h1_sub_bn="দক্ষিণবঙ্গ সরকারি ও ভলভো এসি বাস — কলকাতা, দীঘা, দুর্গাপুর ও বাঁকুড়া",
        desc="SBSTC (South Bengal State Transport Corporation) bus time table: 650+ govt & Volvo AC routes, first-last timings, depots & official sbstconline booking.",
        ex_from="Kolkata",
        ex_to="Digha",
        pred=is_sbstc,
        type_en="government (South Bengal State Transport Corporation)",
        type_bn="সরকারি (দক্ষিণবঙ্গ রাষ্ট্রীয় পরিবহণ সংস্থা)",
        book_url="https://sbstconline.co.in/reservation-home",
        book_domain="sbstconline.co.in",
        guides=[
            ("../guides/esplanade-babughat-bus-stand-guide", "landmark", "Esplanade & Babughat Boarding", "এসপ্ল্যানেড ও বাবুঘাট বোর্ডিং"),
            ("../guides/karunamoyee-salt-lake-bus-stand-guide", "train", "Karunamoyee Hub Guide", "করুণাময়ী টার্মিনাস গাইড"),
            ("../guides/durgapur-asansol-burdwan-gt-road-guide", "building", "Durgapur & Burdwan Depots", "দুর্গাপুর ও বর্ধমান ডিপো"),
            ("../guides/bankura-gobindanagar-bus-stand-guide", "bus", "Bankura Gobindanagar Stand", "বাঁকুড়া গোবিন্দনগর স্ট্যান্ড"),
        ],
        sections=[
            (
                "South Bengal Network & Key Operating Depots",
                "দক্ষিণবঙ্গে SBSTC নেটওয়ার্ক ও প্রধান ডিপো",
                "<strong>SBSTC (South Bengal State Transport Corporation)</strong> anchors daily public bus connectivity across Paschim/Purba Bardhaman, Bankura, Purulia, Jhargram, Paschim/Purba Medinipur, Birbhum and Kolkata. Major originating depots run from <strong>Durgapur (City Centre / Prantika)</strong>, <strong>Esplanade (Dharmatala)</strong>, <strong>Karunamoyee (Salt Lake)</strong>, <strong>Bankura (Gobindanagar)</strong>, <strong>Midnapore</strong>, <strong>Asansol</strong>, <strong>Burdwan</strong> and <strong>Digha</strong>.",
                "<strong>SBSTC (সাউথ বেঙ্গল স্টেট ট্রান্সপোর্ট কর্পোরেশন)</strong> দক্ষিণবঙ্গের বর্ধমান, দুর্গাপুর, আসানসোল, বাঁকুড়া, পুরুলিয়া, ঝাড়গ্রাম, মেদিনীপুর, বীরভূম ও কলকাতার মধ্যে দৈনিক বাস পরিষেবা চালায়। প্রধান ডিপোগুলো হলো <strong>দুর্গাপুর সিটি সেন্টার</strong>, <strong>এসপ্ল্যানেড</strong>, <strong>করুণাময়ী</strong>, <strong>বাঁকুড়া গোবিন্দনগর</strong>, <strong>মেদিনীপুর</strong> ও <strong>দীঘা</strong>।",
            ),
            (
                "Fleet Categories: Volvo AC, Non-AC Express & Local Stage Coaches",
                "বাসের ধরন: ভলভো এসি, নন-এসি এক্সপ্রেস ও লোকাল বাস",
                "Corridors like Kolkata–Digha, Kolkata–Durgapur–Asansol, and Karunamoyee–Burdwan feature limited-stop <strong>AC Volvo / AC Seater</strong> slots alongside frequent Non-AC Express services. Sub-divisional routes linking Haldia, Arambagh, Khatra, Jhargram, Tarapith and Suri primarily run Non-AC Express and Ordinary stage coaches with broader intermediate halts.",
                "কলকাতা–দীঘা, কলকাতা–দুর্গাপুর এবং করুণাময়ী–বর্ধমানের মতো ব্যস্ত রুটে সীমিত স্টপের <strong>এসি ভলভো ও এসি সিটার</strong> চলে। অন্যদিকে হলদিয়া, আরামবাগ, খাতড়া, ঝাড়গ্রাম, সিউড়ি ও তারাপীঠ রুটে সাধারণ এক্সপ্রেস বাস বেশি চলাচল করে।",
            ),
            (
                "Online Reservation vs Counter Ticketing & Luggage Tips",
                "অনলাইন বুকিং বনাম কাউন্টার টিকিট ও লাগেজ নিয়ম",
                "Reserved AC Volvos and major long-distance express departures from Esplanade, Karunamoyee and Durgapur can be booked ahead on <a href='https://sbstconline.co.in/reservation-home' target='_blank' rel='noopener'>sbstconline.co.in</a> or official depot booths. Ordinary and district-link SBSTC buses issue tickets onboard via uniformed conductors — reach boarding bays 15–20 minutes early on Friday evenings and weekends.",
                "দূরপাল্লার এসি ভলভো ও এক্সপ্রেস বাসের অগ্রিম আসন <a href='https://sbstconline.co.in/reservation-home' target='_blank' rel='noopener'>sbstconline.co.in</a> বা ডিপো কাউন্টার থেকে বুক করা যায়। সাধারণ লোকাল এক্সপ্রেসে বাসের ভেতর কন্ডাক্টরের কাছ থেকেই টিকিট মেলে; ছুটির দিনে অন্তত ২০ মিনিট আগে পৌঁছান।",
            ),
        ],
    ),
    dict(
        stem="nbstc-buses",
        badge="NBSTC",
        label_en="Bus Time Table & Rocket Routes",
        label_bn="বাস সময়সূচি ও রকেট রুট",
        name="NBSTC",
        bn_short="এনবিএসটিসি",
        title="NBSTC Bus Time Table, Rocket Bus & Online Booking",
        h1_sub_en="North Bengal govt & Rocket coaches — Siliguri, Cooch Behar & Malda",
        h1_sub_bn="উত্তরবঙ্গ সরকারি ও রকেট বাস — শিলিগুড়ি, কোচবিহার ও মালদা",
        desc="NBSTC bus time table & Rocket coach schedules: 490+ North Bengal govt buses across Siliguri, Cooch Behar, Alipurduar, Malda & Kolkata + nbstc.in booking.",
        ex_from="Cooch Behar",
        ex_to="Siliguri",
        pred=is_nbstc,
        type_en="government (North Bengal State Transport Corporation)",
        type_bn="সরকারি (উত্তরবঙ্গ রাষ্ট্রীয় পরিবহণ সংস্থা)",
        book_url="https://nbstc.in/online-booking.php",
        book_domain="nbstc.in",
        guides=[
            ("../guides/siliguri-tenzing-norgay-north-bengal-guide", "mountain", "Siliguri TNCBT Hub Guide", "শিলিগুড়ি TNCBT গাইড"),
            ("../guides/cooch-behar-alipurduar-dooars-bus-guide", "trees", "Cooch Behar & Dooars Depots", "কোচবিহার ও আলিপুরদুয়ার ডিপো"),
            ("../guides/malda-rathbari-gourkanya-bus-guide", "compass", "Malda Gourkanya Terminus", "মালদা গৌড়কন্যা টার্মিনাস"),
            ("../guides/sbstc-nbstc-wbtc-bus-booking-guide", "ticket", "WB Govt Bus Ticket Guide", "সরকারি বাস টিকিট গাইড"),
        ],
        sections=[
            (
                "North Bengal Backbone: Cooch Behar HQ to Malda & Kolkata",
                "উত্তরবঙ্গের প্রাণকেন্দ্র: কোচবিহার থেকে শিলিগুড়ি, মালদা ও কলকাতা",
                "<strong>NBSTC (North Bengal State Transport Corporation)</strong> operates the widest public timetable across Cooch Behar, Alipurduar, Jalpaiguri, Darjeeling foothills, Uttar/Dakshin Dinajpur and Malda. Its densest daytime corridors connect <strong>Cooch Behar, Mathabhanga, Dinhata and Balurghat</strong> straight into <strong>Siliguri Tenzing Norgay Bus Terminus (TNCBT)</strong> and Malda Gourkanya.",
                "<strong>NBSTC (নর্থ বেঙ্গল স্টেট ট্রান্সপোর্ট কর্পোরেশন)</strong> কোচবিহার, আলিপুরদুয়ার, জলপাইগুড়ি, শিলিগুড়ি, উত্তর/দক্ষিণ দিনাজপুর ও মালদা জুড়ে সবচেয়ে বড় সরকারি নেটওয়ার্ক চালায়। কোচবিহার, মাথাভাঙ্গা ও বালুরঘাট থেকে শিলিগুড়ি TNCBT-র দিকে সারা দিন ঘন ঘন বাস ছাড়ে।",
            ),
            (
                "Rocket Night Coaches, Dooars Express & Hill Connections",
                "রকেট নাইট সার্ভিস, ডুয়ার্স এক্সপ্রেস ও পাহাড়ি সংযোগ",
                "Overnight <strong>NBSTC Rocket</strong> and AC sleeper/semi-sleeper coaches bridge Cooch Behar, Siliguri, Balurghat and Raiganj with <strong>Kolkata Esplanade</strong> via NH-12 (Malda–Farakka–Berhampore). Inside the Dooars belt, buses traverse NH-17 tea gardens through Falakata, Dhupguri, Birpara and Hasimara, while hill buses link Siliguri with Darjeeling and Kalimpong.",
                "রাতের <strong>NBSTC রকেট</strong> ও এসি বাস কোচবিহার, শিলিগুড়ি, বালুরঘাট ও রায়গঞ্জকে মালদা–ফারাক্কা হয়ে কলকাতা এসপ্ল্যানেডের সাথে যুক্ত করে। ডুয়ার্সে ফালাকাটা, ধূপগুড়ি, বীরপাড়া হয়ে এবং পাহাড়ে দার্জিলিং ও কালিম্পং রুটেও বাস চলে।",
            ),
            (
                "Monsoon, Farakka Crossing & Booking Rules",
                "বর্ষা, ফারাক্কা ট্রাফিক ও টিকিট বুকিং পরামর্শ",
                "Advance reservations for long-distance NBSTC Rocket and AC coaches are available via <a href='https://nbstc.in/online-booking.php' target='_blank' rel='noopener'>nbstc.in</a> and depot counters at TNCBT Siliguri, Cooch Behar and Esplanade. Allow 30–60 minutes buffer during June–September Dooars monsoon spells or overnight Farakka Barrage freight queues.",
                "দূরপাল্লার রকেট ও এসি বাসের টিকিট <a href='https://nbstc.in/online-booking.php' target='_blank' rel='noopener'>nbstc.in</a> বা TNCBT/কোচবিহার/এসপ্ল্যানেড ডিপো কাউন্টার থেকে অগ্রিম কাটা যায়। বর্ষাকালে ডুয়ার্স ও ফারাক্কা ব্যারাজে বাড়তি সময় হাতে নিয়ে যাত্রা করুন।",
            ),
        ],
    ),
    dict(
        stem="wbtc-buses",
        badge="WBTC",
        label_en="Bus Time Table & City AC Routes",
        label_bn="বাস সময়সূচি ও সিটি এসি রুট",
        name="WBTC",
        bn_short="ডব্লিউবিটিসি",
        title="WBTC & CSTC Bus Time Table — AC Volvo, Airport & City Routes",
        h1_sub_en="Kolkata city AC/VS shuttles, Airport & South Bengal routes",
        h1_sub_bn="কলকাতা সিটি এসি, এয়ারপোর্ট শাটল ও দূরপাল্লা বাস",
        desc="WBTC & CSTC bus time table: 1,291+ Kolkata city AC/VS shuttles, New Town electric buses & intercity Haldia, Digha, Mayapur timings on BusJatri.",
        ex_from="Kolkata",
        ex_to="Haldia",
        pred=is_wbtc,
        type_en="government (West Bengal Transport Corporation / CSTC)",
        type_bn="সরকারি (পশ্চিমবঙ্গ পরিবহণ নিগম / CSTC)",
        book_url="https://www.wbtconline.in/",
        book_domain="wbtconline.in",
        guides=[
            ("../guides/airport-newtown-ac-shuttle-bus-guide", "plane", "Airport & New Town AC Guide", "এয়ারপোর্ট ও নিউটাউন এসি গাইড"),
            ("../guides/karunamoyee-salt-lake-bus-stand-guide", "train", "Karunamoyee Salt Lake Hub", "করুণাময়ী সল্টলেক হাব"),
            ("../guides/howrah-santragachi-airport-bus-guide", "train", "Howrah & Santragachi Transfers", "হাওড়া ও সাঁতরাগাছি সংযোগ"),
            ("../guides/esplanade-babughat-bus-stand-guide", "landmark", "Esplanade & Babughat Guide", "এসপ্ল্যানেড ও বাবুঘাট গাইড"),
        ],
        sections=[
            (
                "Kolkata Metro Shuttles, Airport VS/AC & Intercity Network",
                "কলকাতা এসি/ভিএস শাটল, এয়ারপোর্ট ও দূরপাল্লার রুট",
                "<strong>WBTC (incorporating CSTC & CTC)</strong> operates both high-frequency Kolkata city transit and long-distance district routes. Inside Kolkata, electric AC, V-series, S-series and <strong>Airport VS shuttles</strong> link Howrah Station, Sealdah, Esplanade, Garia, Salt Lake Sector V and New Town. Beyond the city, intercity coaches serve <strong>Haldia, Digha, Mayapur, Purulia, Tarapith and Habra</strong>.",
                "<strong>WBTC (CSTC সহ)</strong> কলকাতা শহরের ভেতরে এসি, ইলেকট্রিক, ভি/এস-সিরিজ ও <strong>এয়ারপোর্ট VS শাটল</strong> চালানোর পাশাপাশি হলদিয়া, দীঘা, মায়াপুর, পুরুলিয়া, তারাপীঠ ও হাবড়ার মতো দূরপাল্লার রুটেও সরকারি বাস পরিচালনা করে।",
            ),
            (
                "Fixed Timetable vs Headway Frequency Explained",
                "নির্দিষ্ট সময়সূচি বনাম নিয়মিত বিরতি (Frequency) নিয়ম",
                "Over 800 WBTC intercity and scheduled city trips follow listed departure times, while core intra-city routes (such as AC-9, S-12, VS-2, E-series) run every <strong>10–25 minutes throughout daytime</strong> rather than at a single fixed clock slot — so bus rows without a static time run at regular headway.",
                "দূরপাল্লা ও নির্দিষ্ট WBTC রুটের ছাড়ার সময় এখানে তালিকাভুক্ত রয়েছে। তবে কলকাতা শহরের ব্যস্ত সিটি রুটগুলো (AC-9, S-12, VS-2 ইত্যাদি) একটি নির্দিষ্ট সময়ের বদলে সারা দিন <strong>১০–২৫ মিনিট অন্তর</strong> চলাচল করে।",
            ),
            (
                "City Onboarding vs Outstation Reservation",
                "সিটি বাসের টিকিট বনাম দূরপাল্লার বুকিং",
                "On all Kolkata intra-city WBTC/CSTC routes, buy paper or digital tickets directly from the conductor inside the bus (no advance reservation needed). For long-distance AC coaches (Digha, Purulia, Tarapith, Haldia), check seat availability on <a href='https://www.wbtconline.in/' target='_blank' rel='noopener'>wbtconline.in</a> or Esplanade/Karunamoyee counters.",
                "কলকাতা সিটি রুটে অগ্রিম বুকিং লাগে না — বাসে উঠে কন্ডাক্টরের কাছ থেকেই টিকিট মিলবে। তবে দীঘা বা দূরপাল্লার এসি কোচের আসন <a href='https://www.wbtconline.in/' target='_blank' rel='noopener'>wbtconline.in</a> অথবা এসপ্ল্যানেড/করুণাময়ী কাউন্টার থেকে বুক করা যায়।",
            ),
        ],
    ),
    dict(
        stem="shyamoli-paribahan-buses",
        badge="Shyamoli",
        label_en="Paribahan Bus Time Table & Routes",
        label_bn="পরিবহন বাস সময়সূচি ও রুট",
        name="Shyamoli Paribahan",
        bn_short="শ্যামলী পরিবহন",
        title="Shyamoli Paribahan Bus Time Table, Volvo AC & Sleeper Routes",
        h1_sub_en="AC Volvo & sleeper coaches — Kolkata, Digha & Siliguri",
        h1_sub_bn="এসি ভলভো ও স্লিপার কোচ — কলকাতা, দীঘা ও শিলিগুড়ি",
        desc="Shyamoli Paribahan bus time table: 178+ AC Volvo, semi-sleeper & sleeper schedules across Kolkata, Digha, Siliguri, Durgapur & interstate hubs on BusJatri.",
        ex_from="Kolkata",
        ex_to="Digha",
        pred=is_shyamoli,
        type_en="a private intercity AC coach operator",
        type_bn="একটি বেসরকারি এসি ইন্টারসিটি কোচ অপারেটর",
        book_url="https://www.shyamolibus.com/",
        book_domain="shyamolibus.com",
        guides=[
            ("../guides/esplanade-babughat-bus-stand-guide", "landmark", "Esplanade & Babughat Boarding", "এসপ্ল্যানেড ও বাবুঘাট বোর্ডিং"),
            ("../guides/kolkata-to-digha-bus-travel-guide", "beach", "Kolkata to Digha Coach Guide", "কলকাতা–দীঘা ভ্রমণ গাইড"),
            ("../guides/siliguri-tenzing-norgay-north-bengal-guide", "mountain", "Siliguri TNCBT Overnight Guide", "শিলিগুড়ি TNCBT ও রাতের বাস"),
            ("../guides/durgapur-asansol-burdwan-gt-road-guide", "building", "Durgapur & GT Road Halts", "দুর্গাপুর ও জিটি রোড বিরতি"),
        ],
        sections=[
            (
                "Major Corridors: Coastal Digha, Siliguri & Interstate Links",
                "প্রধান রুট: দীঘা, শিলিগুড়ি, দুর্গাপুর ও আন্তঃরাজ্য সংযোগ",
                "<strong>Shyamoli Paribahan</strong> operates multi-axle AC Volvo, semi-sleeper and sleeper services linking Kolkata with weekend, commercial and interstate corridors — especially high-demand runs to <strong>Digha, Siliguri, Cooch Behar, Durgapur, Asansol, Malda and Puri/Ranchi</strong> alongside regional West Bengal express timings.",
                "<strong>শ্যামলী পরিবহন</strong> মূলত মাল্টি-এক্সেল এসি ভলভো, সেমি-স্লিপার ও স্লিপার কোচ পরিচালনা করে। কলকাতা থেকে দীঘা, শিলিগুড়ি, কোচবিহার, দুর্গাপুর, আসানসোল, মালদা এবং পুরী/রাঁচির মতো আন্তঃরাজ্য রুটে এদের জনপ্রিয় পরিষেবা রয়েছে।",
            ),
            (
                "Kolkata Boarding Bays: Esplanade, Babughat & Bypass Pickups",
                "কলকাতায় বোর্ডিং পয়েন্ট: এসপ্ল্যানেড, বাবুঘাট ও বাইপাস",
                "Verify your pickup point carefully on the booking slip: Southbound Digha/coastal and GT Road coaches frequently depart near <strong>Esplanade (Dharmatala)</strong> or <strong>Karunamoyee</strong>, while North Bengal & interstate night sleepers often stage from <strong>Babughat (Strand Road)</strong> with en-route pickups at Ultadanga, Airport Gate 1, Barasat or Dankuni.",
                "টিকিটে বোর্ডিং পয়েন্ট ভালো করে দেখে নিন: দীঘা বা দুর্গাপুরের কোচ সাধারণত <strong>এসপ্ল্যানেড</strong> ও করুণাময়ী থেকে এবং উত্তরবঙ্গ ও আন্তঃরাজ্য নাইট স্লিপার <strong>বাবুঘাট (স্ট্র্যান্ড রোড)</strong> থেকে ছেড়ে উল্টোডাঙ্গা, এয়ারপোর্ট বা বারাসাতে যাত্রী তোলে।",
            ),
            (
                "Advance Booking, Baggage & Reporting Time",
                "অগ্রিম বুকিং, লাগেজ ও রিপোর্টিং নিয়ম",
                "Because weekend Digha and festival Siliguri departures fill rapidly, reserve seats ahead on <a href='https://www.shyamolibus.com/' target='_blank' rel='noopener'>shyamolibus.com</a> or authorized booking counters. Arrive at least 25 minutes before departure for under-floor luggage tagging, and re-confirm exact pickup gate numbers on night routes.",
                "সপ্তাহান্তে দীঘা বা শিলিগুড়ির সিট দ্রুত ভর্তি হয় — তাই <a href='https://www.shyamolibus.com/' target='_blank' rel='noopener'>shyamolibus.com</a> বা কাউন্টার থেকে আগে বুক করুন এবং অন্তত ২৫ মিনিট আগে বোর্ডিং পয়েন্টে পৌঁছান।",
            ),
        ],
    ),
    dict(
        stem="volvo-ac-buses",
        badge="Volvo AC",
        label_en="Bus Time Table & Routes",
        label_bn="বাস সময়সূচি ও রুট",
        name="Volvo AC",
        bn_short="এসি ভলভো",
        title="Volvo & AC Bus Time Table West Bengal — SBSTC, WBTC & Private",
        h1_sub_en="Govt & private AC coaches across West Bengal",
        h1_sub_bn="পশ্চিমবঙ্গের সরকারি ও বেসরকারি এসি ভলভো বাস",
        desc="Volvo & AC bus time table in West Bengal: 631+ air-conditioned routes across Kolkata, Digha, Siliguri, Durgapur, Haldia & Airport shuttles on BusJatri.",
        ex_from="Kolkata",
        ex_to="Durgapur",
        pred=is_volvo_ac,
        type_en="AC & Volvo coach services across both government (SBSTC/NBSTC/WBTC) and private operators",
        type_bn="সরকারি (SBSTC, NBSTC, WBTC) ও বেসরকারি উভয় সংস্থার এসি ও ভলভো কোচ পরিষেবা",
        book_url="https://sbstconline.co.in/reservation-home",
        book_domain="sbstconline.co.in",
        guides=[
            ("../guides/sbstc-nbstc-wbtc-bus-booking-guide", "ticket", "Govt vs Private AC Guide", "সরকারি বনাম প্রাইভেট এসি গাইড"),
            ("../guides/kolkata-to-digha-bus-travel-guide", "beach", "Kolkata to Digha AC Guide", "কলকাতা–দীঘা এসি বাস গাইড"),
            ("../guides/siliguri-tenzing-norgay-north-bengal-guide", "mountain", "Siliguri Overnight Volvo Guide", "শিলিগুড়ি নাইট ভলভো গাইড"),
            ("../guides/airport-newtown-ac-shuttle-bus-guide", "plane", "Airport & New Town AC Shuttles", "এয়ারপোর্ট ও নিউটাউন এসি বাস"),
        ],
        sections=[
            (
                "All AC Fleets Compared: Govt Volvo vs Private Sleeper vs City AC",
                "সরকারি ভলভো বনাম প্রাইভেট স্লিপার বনাম সিটি এসি তুলনা",
                "This service index brings together every listed air-conditioned coach in West Bengal — spanning <strong>WBTC Airport/New Town VS &amp; AC city shuttles</strong>, <strong>SBSTC &amp; NBSTC Volvo AC highway expresses</strong> (Digha, Durgapur, Asansol, Siliguri, Cooch Behar, Haldia), and <strong>private multi-axle AC sleepers</strong> like Shyamoli Paribahan.",
                "এই তালিকায় পশ্চিমবঙ্গের সব ধরনের শীতাতপ নিয়ন্ত্রিত বাস একত্রিত করা হয়েছে — কলকাতার <strong>WBTC সিটি ও এয়ারপোর্ট এসি শাটল</strong> থেকে শুরু করে <strong>SBSTC/NBSTC ভলভো এক্সপ্রেস</strong> এবং <strong>শ্যামলীসহ বেসরকারি এসি স্লিপার</strong> কোচ।",
            ),
            (
                "Key AC Highway Windows: Morning Expresses & Night Sleepers",
                "এসি বাসের প্রধান সময়: সকালের এক্সপ্রেস ও রাতের স্লিপার",
                "Short-to-medium AC corridors (Kolkata–Durgapur, Esplanade–Haldia, Esplanade–Digha, Burdwan–Karunamoyee) peak between <strong>5:30 AM and 10:30 AM</strong> with 3.5–5 hour runs. Long-haul North Bengal &amp; interstate AC Volvos and 2+1 sleepers depart Kolkata Esplanade/Babughat mainly between <strong>5:30 PM and 10:30 PM</strong>.",
                "দুর্গাপুর, হলদিয়া, বর্ধমান ও দীঘার মতো মাঝারি দূরত্বের এসি বাস <strong>ভোর সাড়ে ৫টা থেকে সকাল সাড়ে ১০টার মধ্যে</strong> সবচেয়ে বেশি ছাড়ে। অন্যদিকে শিলিগুড়ি, মালদা ও কোচবিহারের নাইট এসি/স্লিপার কোচ সন্ধ্যা ৫:৩০ থেকে রাত ১০:৩০-এর মধ্যে ছাড়ে।",
            ),
            (
                "Booking Tips, Seasonal Fares & Airport/City AC Boarding",
                "বুকিং টিপস, মৌসুমী ভাড়া ও এসি বাস বোর্ডিং",
                "Govt corporation AC Volvos (SBSTC/NBSTC/WBTC) run on fixed slab fares and book via <a href='https://sbstconline.co.in/reservation-home' target='_blank' rel='noopener'>sbstconline.co.in</a>, <a href='https://nbstc.in/online-booking.php' target='_blank' rel='noopener'>nbstc.in</a> or <a href='https://www.wbtconline.in/' target='_blank' rel='noopener'>wbtconline.in</a>, while private sleepers follow dynamic weekend pricing. For intra-city WBTC AC/VS routes, pay onboard directly.",
                "সরকারি এসি ভলভো বাস নির্দিষ্ট ভাড়ায় চলে এবং সংশ্লিষ্ট সরকারি পোর্টালে বুক হয়; বেসরকারি এসি স্লিপারে ছুটি বা সাপ্তাহিক ভিড়ে ভাড়া পরিবর্তিত হতে পারে। কলকাতা সিটি এসি/ভিএস বাসে ভেতরেই কন্ডাক্টর টিকিট দেন।",
            ),
        ],
    ),
]


def _hour_options():
    opts = ['<option value="any" selected>Any time</option>']
    for h in range(24):
        disp = f"{h % 12 or 12} {'PM' if h >= 12 else 'AM'}"
        opts.append(f'<option value="{h}">{disp}</option>')
    return "\n".join(opts)


SHARED_CSS = (
    "<style id=\"bjLangToggle\">"
    ".label-bn{display:none!important}"
    "body.lang-bn .label-en{display:none!important}"
    "body.lang-bn .label-bn{display:inline!important}"
    ".only-bn{display:none!important}"
    ".only-en{display:block}"
    "body.lang-bn .only-bn{display:block!important}"
    "body.lang-bn .only-en{display:none!important}"
    ".op-hero{padding:16px 18px!important;margin:4px 0 14px!important}"
    ".op-hero-top{display:grid;grid-template-columns:minmax(0,1fr) 210px;gap:16px;align-items:center}"
    ".op-kicker{display:inline-flex;align-items:center;gap:6px;background:var(--amber-soft,rgba(184,121,31,.14));color:var(--amber-ink,#6b4610);font-weight:700;letter-spacing:.04em;border-radius:999px;padding:3px 10px;font-size:11.5px;margin-bottom:7px}"
    ".op-hero h1{font-size:clamp(1.48rem,4.4vw,2.15rem);line-height:1.15;margin:0;color:var(--ink,#211c16);letter-spacing:-.02em}"
    ".op-sub{color:var(--ink-dim,#5e5645);margin:6px 0 0;font-size:13.5px;line-height:1.45;max-width:48ch}"
    ".op-poster{margin:0;border-radius:12px;overflow:hidden;border:1px solid var(--line,rgba(33,28,22,.14));background:var(--surface-2,#efe6d3);aspect-ratio:16/9;box-shadow:0 3px 10px rgba(33,28,22,.08)}"
    ".op-poster img{width:100%;height:100%;object-fit:cover;display:block}"
    ".op-metrics{display:flex;flex-wrap:wrap;align-items:center;gap:6px 16px;margin-top:12px;padding-top:10px;border-top:1px dashed var(--line,rgba(33,28,22,.15))}"
    ".op-m{display:inline-flex;align-items:center;gap:5px;font-size:12.5px;color:var(--ink-dim,#5e5645);font-weight:600}"
    ".op-m strong{font-family:var(--font-mono,monospace);font-size:13.5px;color:var(--amber-ink,#6b4610);font-variant-numeric:tabular-nums}"
    ".op-m svg{color:var(--amber-ink,#6b4610)}"
    "@media(max-width:640px){.op-hero{padding:13px 14px!important}.op-hero-top{grid-template-columns:minmax(0,1fr) 88px;gap:12px;align-items:start}.op-poster{width:88px;height:66px;aspect-ratio:auto;border-radius:10px;margin-top:2px}.op-sub{font-size:13px}.op-metrics{gap:6px 12px;margin-top:10px;padding-top:8px}.op-m{font-size:12px}}"
    ".bj-op-search{background:var(--surface,#fffcf4);border:1.5px solid var(--line,rgba(33,28,22,.15));border-radius:16px;padding:14px 16px;margin:0 0 14px;box-shadow:0 2px 12px rgba(33,28,22,.05)}"
    ".bj-op-search .lb{font-size:11.5px;letter-spacing:.1em;font-weight:700;color:var(--amber-ink,#6b4610);text-transform:uppercase;margin-bottom:10px}"
    "body.lang-bn .bj-op-search .lb{text-transform:none;letter-spacing:0}"
    ".bj-op-search .row{display:flex;gap:8px;align-items:stretch}"
    ".bj-op-fld{position:relative;flex:1;min-width:0;display:flex}"
    ".bj-op-search input,.bj-op-search select{flex:1;width:100%;min-width:0;min-height:44px;padding:10px 32px 10px 12px;border-radius:10px;border:1.5px solid var(--line,rgba(33,28,22,.18));background:var(--bg,#fbf7ee);color:var(--ink,#211c16);font:inherit;font-size:15px}"
    ".bj-op-search select{padding-right:12px}"
    ".bj-op-clr{position:absolute;right:8px;top:50%;transform:translateY(-50%);border:none;background:none;color:var(--ink-dim,#6f6653);cursor:pointer;font-size:14px;width:24px;height:24px;display:none;align-items:center;justify-content:center;border-radius:50%}"
    ".bj-op-clr.on{display:inline-flex}"
    ".bj-op-clr:hover{background:var(--amber-soft,rgba(184,121,31,.14));color:var(--amber-ink,#6b4610)}"
    ".bj-op-search input:focus,.bj-op-search select:focus{outline:none;border-color:var(--amber,#b8791f)}"
    ".bj-op-search .swap{flex:none;width:44px;min-height:44px;border-radius:10px;border:1.5px solid var(--line,rgba(33,28,22,.18));background:var(--surface,#fffcf4);font-size:16px;cursor:pointer;color:var(--amber-ink,#6b4610);transition:transform .15s,border-color .15s}"
    ".bj-op-search .swap:hover{border-color:var(--amber,#b8791f)}"
    ".bj-dt-row{display:flex;gap:10px;margin-top:10px}"
    ".bj-dt{flex:1;min-width:0}"
    ".bj-dt label{display:block;font-size:11px;letter-spacing:.08em;font-weight:700;color:var(--amber-ink,#6b4610);text-transform:uppercase;margin-bottom:5px}"
    "body.lang-bn .bj-dt label{text-transform:none;letter-spacing:0}"
    ".bj-op-search .go{display:inline-flex;width:100%;min-height:46px;margin-top:11px;background:var(--amber-btn,#965d0f);color:#fffcf4;border:none;border-radius:11px;padding:12px;font:inherit;font-size:15px;font-weight:700;cursor:pointer;align-items:center;justify-content:center;gap:8px;transition:background .15s}"
    ".bj-op-search .go:hover{background:#7d4d0c}"
    "@media(max-width:560px){.bj-op-search .row{flex-direction:column;gap:6px}.bj-op-search .swap{align-self:center;width:36px;height:36px;min-height:36px;border-radius:50%;transform:rotate(90deg);margin:-2px 0}}"
    ".op-res-card{background:var(--surface,#fffcf4);border:1.5px solid var(--line,rgba(33,28,22,.15));border-radius:15px;padding:14px 16px;margin:12px 0 18px}"
    ".op-res-h{font-size:13.5px;font-weight:700;color:var(--amber-ink,#6b4610);margin-bottom:8px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px}"
    ".op-res-all{display:inline-flex;align-items:center;min-height:36px;padding:6px 12px;border-radius:999px;background:var(--surface-2,#efe6d3);border:1px solid var(--line,rgba(33,28,22,.14));font-size:12.5px;font-weight:700;color:var(--amber-ink,#6b4610);text-decoration:none;white-space:nowrap}"
    ".op-res-all:hover{background:var(--amber-soft,rgba(184,121,31,.2))}"
    ".op-res-row{display:flex;gap:10px;align-items:center;padding:11px 8px;border-top:1px dashed var(--line,rgba(33,28,22,.12));cursor:pointer;border-radius:8px;transition:background .12s}"
    ".op-res-row:hover{background:var(--amber-soft,rgba(184,121,31,.1))}"
    ".op-res-row .t{font-family:var(--font-mono,monospace);font-weight:700;font-size:12.5px;color:var(--amber-ink,#6b4610);background:var(--amber-soft,rgba(184,121,31,.13));padding:5px 8px;border-radius:8px;flex:none;min-width:68px;text-align:center;font-variant-numeric:tabular-nums}"
    ".op-res-mid{flex:1;min-width:0;display:flex;flex-direction:column;gap:2px}"
    ".op-res-row .nm{font-weight:700;font-size:13.8px;color:var(--ink,#211c16);line-height:1.3;overflow-wrap:anywhere}"
    ".op-res-row .dst{color:var(--ink-dim,#5e5645);font-size:12.5px;line-height:1.3}"
    ".op-ret-pill{display:inline-block;font-size:11px;font-weight:700;background:var(--maroon-soft,rgba(161,59,46,.13));color:var(--maroon,#a13b2e);padding:1px 6px;border-radius:5px;margin-left:5px;vertical-align:middle}"
    ".op-res-link{font-size:12px;font-weight:700;color:var(--amber-ink,#6b4610);white-space:nowrap;text-decoration:none;padding:6px 12px;min-height:36px;display:inline-flex;align-items:center;border-radius:999px;background:var(--surface-2,#efe6d3);flex:none}"
    ".op-res-link:hover{background:var(--amber-soft,rgba(184,121,31,.2))}"
    ".op-more-btn{width:100%;margin-top:10px;padding:10px;border-radius:10px;border:1px dashed var(--line-strong,rgba(33,28,22,.22));background:var(--surface-2,#efe6d3);color:var(--amber-ink,#6b4610);font:inherit;font-size:13px;font-weight:700;cursor:pointer;min-height:42px}"
    ".op-res-alt{margin-top:10px;padding-top:9px;border-top:1px solid var(--line,rgba(33,28,22,.1));font-size:13px}"
    ".op-ed-grid{display:grid;gap:13px;margin:20px 0 18px}"
    ".op-ed{background:var(--surface,#fffcf4);border:1px solid var(--line,rgba(33,28,22,.13));border-radius:15px;padding:18px 20px}"
    ".op-ed h3{font-size:1.06rem;line-height:1.35;margin:0 0 8px;color:var(--ink,#211c16);letter-spacing:-.01em}"
    ".op-ed p{font-size:14.5px;line-height:1.72;color:var(--ink-dim,#4e463a);margin:0;max-width:68ch}"
    ".op-ed a{color:var(--amber-ink,#6b4610);font-weight:700}"
    ".op-guides{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:10px;margin:10px 0 24px}"
    ".op-gcard{display:flex;align-items:center;gap:9px;background:var(--surface,#fffcf4);border:1px solid var(--line,rgba(33,28,22,.14));border-radius:12px;padding:12px 14px;text-decoration:none;color:var(--ink,#211c16);font-size:13px;font-weight:700;min-height:46px;transition:border-color .15s,transform .15s}"
    ".op-gcard:hover{border-color:var(--amber,#b8791f);color:var(--amber-ink,#6b4610);transform:translateY(-1px);text-decoration:none}"
    ".op-faq{border:1px solid var(--line,rgba(33,28,22,.15));border-radius:13px;background:var(--surface,#fffcf4);margin-bottom:9px;overflow:hidden}"
    ".op-faq[open]{border-color:var(--amber,#b8791f)}"
    ".op-faq summary{list-style:none;cursor:pointer;padding:14px 16px;font-weight:600;font-size:14.5px;line-height:1.45;display:flex;justify-content:space-between;gap:12px;align-items:center}"
    ".op-faq summary::-webkit-details-marker{display:none}"
    ".op-faq summary::after{content:'';width:8px;height:8px;border-right:2px solid var(--amber-ink,#6b4610);border-bottom:2px solid var(--amber-ink,#6b4610);transform:rotate(45deg);transition:transform .2s;flex:none;margin-right:2px}"
    ".op-faq[open] summary::after{transform:rotate(225deg)}"
    ".op-faq .fa-body{padding:0 16px 15px;font-size:14px;line-height:1.7;color:var(--ink-dim,#5e5546);max-width:68ch}"
    ".op-cta{display:inline-flex;gap:8px;align-items:center;background:var(--amber-btn,#965d0f);color:#fffcf4;text-decoration:none;font-weight:700;border-radius:999px;padding:10px 18px;font-size:13.5px;margin-top:10px;min-height:42px}"
    ".bj-ac-i:hover,.bj-ac-i.on{background:var(--amber-soft,rgba(184,121,31,.14));color:var(--amber-ink,#6b4610)}"
    "</style>"
)


OP_HERO_IMG = {
    "sbstc-buses": ("ops/sbstc.webp", "SBSTC South Bengal express bus along rural highway"),
    "wbtc-buses": ("ops/wbtc.webp", "WBTC blue electric AC city bus along Kolkata Maidan"),
    "nbstc-buses": ("ops/nbstc.webp", "NBSTC North Bengal bus climbing misty Dooars tea hills"),
    "shyamoli-paribahan-buses": ("places/durgapur.webp", "Intercity luxury coach on West Bengal NH-19 express corridor"),
    "volvo-ac-buses": ("places/airport-newtown.webp", "Sleek AC express bus on modern West Bengal highway"),
}

OP_HERO_META = {
    "sbstc-buses": ("South Bengal Govt", "দক্ষিণবঙ্গ সরকারি", "SBSTC Buses", "এসবিএসটিসি বাস"),
    "nbstc-buses": ("North Bengal Govt", "উত্তরবঙ্গ সরকারি", "NBSTC Buses", "এনবিএসটিসি বাস"),
    "wbtc-buses": ("Kolkata & State Govt", "কলকাতা ও রাজ্য সরকারি", "WBTC & CSTC Buses", "ডব্লিউবিটিসি বাস"),
    "shyamoli-paribahan-buses": ("Private AC Coach", "বেসরকারি এসি কোচ", "Shyamoli Paribahan", "শ্যামলী পরিবহন"),
    "volvo-ac-buses": ("Govt & Private AC", "সরকারি ও বেসরকারি এসি", "Volvo AC Buses", "ভলভো এসি বাস"),
}


def build_page(op, stems):
    buses = [b for b in DATA["buses"] if op["pred"](b)]
    routes = Counter()
    dests = Counter()
    for b in buses:
        fr = (b.get("origin") or "").strip()
        to = (b.get("destination") or "").strip()
        if fr and to:
            routes[(fr, to)] += 1
        if to:
            dests[to] += 1

    # Top 12 popular routes with EN + BN translation
    top = routes.most_common(12)
    route_rows = []
    for (fr, to), n in top:
        target = f"{slug(fr)}-to-{slug(to)}"
        href = target if target in stems else "./"
        bn_fr, bn_to = bn_place(fr), bn_place(to)
        route_rows.append(
            f'<a href="{href}" class="op-card">'
            f'<span class="rt"><span class="label-en">{esc(fr)} <span class="arr">&rarr;</span> {esc(to)}</span>'
            f'<span class="label-bn">{esc(bn_fr)} <span class="arr">&rarr;</span> {esc(bn_to)}</span></span>'
            f'<span class="meta">{svg_icon("bus", 13)} <span class="label-en">{n} bus{"es" if n != 1 else ""}</span>'
            f'<span class="label-bn">{bn_num(n)}টি বাস</span></span>'
            f'<span class="go"><span class="label-en">View Schedule &rsaquo;</span><span class="label-bn">সময়সূচি দেখুন &rsaquo;</span></span>'
            f"</a>"
        )

    # Smart All Destinations: prefer buses-from-<city> stand hub (or canonical hub) when it exists
    dest_href = {}
    for (fr, to), _ in routes.most_common():
        if to and to not in dest_href:
            for cand in (slug(to), canon_place(to)):
                stand_stem = f"buses-from-{cand}"
                if stand_stem in stems:
                    dest_href[to] = stand_stem
                    break
            if to not in dest_href:
                rt_stem = f"{slug(fr)}-to-{slug(to)}"
                if rt_stem in stems:
                    dest_href[to] = rt_stem

    chips = []
    for i, (name, n) in enumerate(dests.most_common(24)):
        bn_n = bn_place(name)
        lbl = (
            f'<span class="label-en">{esc(name)} ({n})</span>'
            f'<span class="label-bn">{esc(bn_n)} ({bn_num(n)})</span>'
        )
        href = dest_href.get(name)
        if href:
            chips.append(f'<a class="via-chip" style="--i:{min(i, 15)}" href="{href}">{lbl}</a>')
        else:
            chips.append(f'<span class="via-chip" style="--i:{min(i, 15)}">{lbl}</span>')

    # Compact indexed payload for instant on-page search + depot board
    places_set = {}
    places_list = []

    def p_idx(nm):
        nm = (nm or "").strip()
        if nm not in places_set:
            places_set[nm] = len(places_list)
            places_list.append(nm)
        return places_set[nm]

    lv_rows = []
    timed_n = 0
    for b in buses:
        dep = (b.get("departure_time") or "").strip()
        if dep:
            timed_n += 1
        orig_s = (b.get("origin") or "").strip()
        dest_s = (b.get("destination") or "").strip()
        orig_l = orig_s.lower()
        dest_l = dest_s.lower()
        s_idx = []
        for s in (b.get("stoppages") or []):
            snm = (s.get("name") or "").strip()
            if snm and snm.lower() not in (orig_l, dest_l):
                idx = p_idx(snm)
                if not s_idx or s_idx[-1] != idx:
                    s_idx.append(idx)
        has_page = 1 if f"{slug(orig_s)}-to-{slug(dest_s)}" in stems else 0
        row = [
            b.get("id", "") or "",
            b.get("bus_name", "") or "",
            p_idx(orig_s),
            p_idx(dest_s),
            dep,
            s_idx,
            has_page,
        ]
        lv_rows.append(row)

    # Searchable autocomplete stop list: deduplicated origin+destination list (~3-6 KB max!)
    op_stops_sorted = sorted(p for p in places_list if p)
    op_bn_stops = {}
    for p in op_stops_sorted:
        tr = bn_place(p)
        if tr and tr != p:
            op_bn_stops[p] = tr
    for extra in (op["ex_from"], op["ex_to"]):
        tr = bn_place(extra)
        if tr and tr != extra:
            op_bn_stops[extra] = tr
    bn_stops_json = json.dumps(op_bn_stops, ensure_ascii=False)
    op_token = op["stem"].replace("-buses", "")
    op_cfg = {
        "name": op["name"],
        "bn": op["bn_short"],
        "token": op_token,
        "count": len(buses),
        "exFrom": op["ex_from"],
        "exTo": op["ex_to"],
        "places": places_list,
    }

    metrics_html = (
        "<div class='op-metrics' aria-label='Operator summary metrics'>"
        f"<span class='op-m'>{svg_icon('bus', 13)} <strong>{len(buses):,}</strong> <span class='label-en'>Buses</span><span class='label-bn'>টি বাস</span></span>"
        f"<span class='op-m'>{svg_icon('route', 13)} <strong>{len(routes):,}</strong> <span class='label-en'>Routes</span><span class='label-bn'>টি রুট</span></span>"
        f"<span class='op-m'>{svg_icon('clock', 13)} <strong>{timed_n:,}</strong> <span class='label-en'>Timed</span><span class='label-bn'>নির্ধারিত সময়</span></span>"
        "</div>"
    )
    hk_en, hk_bn, h1_en, h1_bn = OP_HERO_META[op["stem"]]

    search_card = f"""<section class="bj-op-search">
  <div class="lb"><span class="label-en">Search {esc(op['name'])} buses</span><span class="label-bn">{esc(op['bn_short'])} বাস খুঁজুন</span></div>
  <div class="row">
    <div class="bj-op-fld"><input id="bjFrom" type="text" placeholder="e.g. {esc(op['ex_from'])}" autocomplete="off"><button type="button" class="bj-op-clr" onclick="bjOpClear('bjFrom')" aria-label="Clear From">&times;</button></div>
    <button class="swap" onclick="bjSwap()" title="Swap" aria-label="Swap From and To" type="button">&rlarr;</button>
    <div class="bj-op-fld"><input id="bjTo" type="text" placeholder="e.g. {esc(op['ex_to'])}" autocomplete="off"><button type="button" class="bj-op-clr" onclick="bjOpClear('bjTo')" aria-label="Clear To">&times;</button></div>
  </div>
  <div class="bj-dt-row">
    <div class="bj-dt"><label for="bjDate" style="display:inline-flex;align-items:center;gap:5px">{svg_icon("calendar", 12)} <span class="label-en">Date</span><span class="label-bn">তারিখ</span></label><input id="bjDate" type="date"></div>
    <div class="bj-dt"><label for="bjHour" style="display:inline-flex;align-items:center;gap:5px">{svg_icon("clock", 12)} <span class="label-en">Time (hour)</span><span class="label-bn">সময় (ঘণ্টা)</span></label><select id="bjHour">{_hour_options()}</select></div>
  </div>
  <button class="go" onclick="bjSearchGo()" type="button">{svg_icon("bus", 16, style="color:#fffcf4;flex:none")} <span class="label-en">Search {esc(op['name'])} Timings</span><span class="label-bn">{esc(op['bn_short'])} বাস খুঁজুন</span></button>
</section>
<div id="bjOpResults"></div>"""

    board_html = (
        "<section id='bjLive' style='margin-top:14px'></section>\n"
        f"<script>window.bjOpStops={json.dumps(op_stops_sorted, ensure_ascii=False)};"
        f"window.bjStops={bn_stops_json};"
        f"window.bjOpCfg={json.dumps(op_cfg, ensure_ascii=False)};"
        f"window.bjOpData={json.dumps(lv_rows, ensure_ascii=False)};</script>\n"
        "<script src='../js/op-board.js' defer></script>"
    )

    ed_cards = []
    for h_en, h_bn, p_en, p_bn in op["sections"]:
        ed_cards.append(
            f"<details class='op-faq op-ed-details'>"
            f"<summary><span class='label-en'>{esc(h_en)}</span><span class='label-bn'>{esc(h_bn)}</span></summary>"
            f"<div class='fa-body'><span class='label-en'>{p_en}</span><span class='label-bn'>{p_bn}</span></div>"
            f"</details>"
        )
    editorial_html = (
        f"<h2 class='op-h2' style='margin-top:26px'><span class='label-en'>{esc(op['name'])} Network &amp; Ticket Guide</span>"
        f"<span class='label-bn'>{esc(op['bn_short'])} নেটওয়ার্ক ও টিকিট তথ্য</span></h2>"
        f"{''.join(ed_cards)}"
    )

    guide_cards = "".join(
        f"<a class='op-gcard' href='{esc(href)}'>{svg_icon(ic, 15)} <span class='label-en'>{esc(en)}</span><span class='label-bn'>{esc(bn)}</span></a>"
        for href, ic, en, bn in op["guides"]
    )
    guides_html = (
        f"<h2 class='op-h2' style='margin-top:22px'><span class='label-en'>Helpful Boarding &amp; Stand Guides</span>"
        f"<span class='label-bn'>প্রয়োজনীয় বাস স্ট্যান্ড ও বোর্ডিং গাইড</span></h2>"
        f"<div class='op-guides'>{guide_cards}</div>"
    )

    top_fr, top_to, top_n = ("", "", 0) if not top else (top[0][0][0], top[0][0][1], top[0][1])
    dest_names = [d for d, _ in dests.most_common(6) if d]
    op_voice_en = (
        f"BusJatri lists {len(buses):,} {op['name']} bus services across {len(routes):,} routes "
        f"({timed_n:,} with scheduled departure times). "
        + (f"Top destinations include {', '.join(dest_names[:5])}. Busiest corridor: {top_fr} to {top_to} ({top_n} buses)." if top_n and dest_names else "")
    )
    op_voice_bn = (
        f"BusJatri-তে {bn_num(len(routes))}টি রুটে মোট {bn_num(len(buses))}টি {op['bn_short']} বাস তালিকাভুক্ত রয়েছে। "
        + (f"প্রধান গন্তব্য: {', '.join(bn_place(d) for d in dest_names[:5])}।" if dest_names else "")
    )
    op_voice_html = (
        f'<p class="op-voice-ans"><span class="label-en">{esc(op_voice_en)}</span>'
        f'<span class="label-bn">{esc(op_voice_bn)}</span></p>'
    )
    cta_btn = (
        f"<br><a class='op-cta' href='../#/search?op={esc(op_token)}'>"
        f"<span class='label-en'>Open all {esc(op['name'])} buses in search &rarr;</span>"
        f"<span class='label-bn'>সার্চে সব {esc(op['bn_short'])} বাস দেখুন &rarr;</span></a>"
    )

    faq_en = [
        (
            f"How many {op['name']} bus services are listed on BusJatri?",
            f"{len(buses)} {op['name']} bus services are listed across {len(routes)} routes in West Bengal.",
        ),
        (
            f"Which is the busiest {op['name']} corridor?",
            f"{top_fr} to {top_to} ({top_n} listed trips) is currently the busiest corridor in our directory." if top_n else "Browse the popular route cards above.",
        ),
        (
            f"Which major cities and hubs do {op['name']} buses cover?",
            f"Key destinations include {', '.join(dest_names)} alongside district market stops." if dest_names else "Check the destination hubs listed above.",
        ),
        (
            f"Is {op['name']} a government or private operator?",
            f"{op['name']} consists of {op['type_en']}.",
        ),
        (
            f"How can I filter {op['name']} buses by departure hour?",
            "Enter From or To in the search card above and pick an hour from the Time selector to view matching departures on this page immediately.",
        ),
        (
            f"Where do I book official {op['name']} tickets?",
            f"Reserved long-distance AC/express seats can be booked via {op['book_domain']}, while ordinary and city stage buses issue tickets onboard via the conductor.",
        ),
        (
            f"Can I see every {op['name']} bus in one live searchable list?",
            f"Yes — tap Search above or open BusJatri search filtered to {op['name']} sorted by upcoming departure time.",
        ),
    ]
    faq_bn = [
        (
            f"BusJatri-তে কতগুলো {op['bn_short']} বাস তালিকাভুক্ত আছে?",
            f"{bn_num(len(routes))}টি রুটে মোট {bn_num(len(buses))}টি {op['bn_short']} বাস পরিষেবা তালিকাভুক্ত রয়েছে।",
        ),
        (
            f"{op['bn_short']}-এর সবচেয়ে ব্যস্ত রুট কোনটি?",
            f"{bn_place(top_fr)} থেকে {bn_place(top_to)} — {bn_num(top_n)}টি বাস তালিকাভুক্ত।" if top_n else "উপরের জনপ্রিয় রুট কার্ডগুলো দেখুন।",
        ),
        (
            f"{op['bn_short']} বাস কোন কোন প্রধান শহরে যায়?",
            f"প্রধান গন্তব্য: {', '.join(bn_place(d) for d in dest_names)} ও সংলগ্ন জেলা স্টপেজ।" if dest_names else "উপরের গন্তব্য তালিকা দেখুন।",
        ),
        (
            f"{op['bn_short']} কি সরকারি না বেসরকারি পরিষেবা?",
            f"{op['bn_short']} হলো {op['type_bn']}।",
        ),
        (
            f"নির্দিষ্ট সময়ের {op['bn_short']} বাস কীভাবে খুঁজব?",
            "উপরের সার্চ বক্সে স্থান লিখে 'সময় (ঘণ্টা)' ড্রপডাউন থেকে সময় বাছাই করলেই এই পাতাতেই তালিকা দেখতে পাবেন।",
        ),
        (
            f"{op['bn_short']} বাসের অগ্রিম টিকিট কোথায় কাটা যায়?",
            f"দূরপাল্লার সংরক্ষিত এসি/এক্সপ্রেস সিটের জন্য {op['book_domain']} ব্যবহার করুন; সাধারণ লোকাল ও সিটি বাসে কন্ডাক্টরের কাছ থেকেই টিকিট পাওয়া যায়।",
        ),
        (
            f"সব {op['bn_short']} বাস একসঙ্গে সার্চে দেখা যাবে কি?",
            "হ্যাঁ, উপরের সার্চ বক্সে বা নিচের লিঙ্কে ট্যাপ করে সব তালিকাভুক্ত বাস একসঙ্গে দেখতে পারবেন।" + cta_btn,
        ),
    ]

    # Answer #7 EN also includes clean CTA button visibly (plain text stays in JSON-LD!)
    faq_en_html = list(faq_en)
    faq_en_html[-1] = (faq_en[-1][0], esc(faq_en[-1][1]) + cta_btn)

    faq_items = "".join(
        f'<details class="op-faq only-en"{" open" if i == 0 else ""}><summary>{esc(q)}</summary>'
        f'<div class="fa-body">{a if i == len(faq_en_html) - 1 else esc(a)}</div></details>'
        for i, (q, a) in enumerate(faq_en_html)
    ) + "".join(
        f'<details class="op-faq only-bn"{" open" if i == 0 else ""}><summary>{esc(q)}</summary>'
        f'<div class="fa-body">{a if i == len(faq_bn) - 1 else esc(a)}</div></details>'
        for i, (q, a) in enumerate(faq_bn)
    )

    faq_section = (
        "<h2 class='op-h2' style='margin-top:26px'><span class='label-en'>Frequently Asked Questions</span>"
        "<span class='label-bn'>সাধারণ প্রশ্নোত্তর</span></h2>" + faq_items
    )

    canonical = f"{BASE}/bus-time-table/{op['stem']}"
    desc_clean = _trim_desc(op["desc"], 155)
    title_full = f"{op['title']} | BusJatri"
    schema_ld = (
        '<script type="application/ld+json">'
        + json.dumps(
            {
                "@context": "https://schema.org",
                "@graph": [
                    {
                        "@type": "BreadcrumbList",
                        "itemListElement": [
                            {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{BASE}/"},
                            {"@type": "ListItem", "position": 2, "name": "Bus Timetable", "item": f"{BASE}/bus-time-table/"},
                            {"@type": "ListItem", "position": 3, "name": f"{op['name']} Buses", "item": canonical},
                        ],
                    },
                    {
                        "@type": "FAQPage",
                        "mainEntity": [
                            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                            for q, a in faq_en
                        ],
                    },
                    {
                        "@type": "WebPage",
                        "url": canonical,
                        "name": title_full,
                        "description": desc_clean,
                        "isPartOf": {"@id": f"{BASE}/#website"},
                        "publisher": {"@type": "Organization", "@id": f"{BASE}/#organization", "name": "BusJatri", "url": f"{BASE}/"},
                        "speakable": {"@type": "SpeakableSpecification", "cssSelector": [".op-hero", ".op-faq"]},
                    },
                ],
            },
            ensure_ascii=False,
        )
        + "</script>"
    )

    popular_html = (
        f"<h2 class='op-h2'><span class='label-en'>Popular {esc(op['name'])} Routes</span>"
        f"<span class='label-bn'>জনপ্রিয় {esc(op['bn_short'])} রুট</span></h2>"
        f"<div class='op-grid'>{''.join(route_rows)}</div>"
    )
    chiprow_html = (
        "<h2 class='op-h2' style='margin-top:26px'><span class='label-en'>All Destinations</span>"
        "<span class='label-bn'>সব গন্তব্য</span></h2>"
        f"<div class='chip-row' aria-label='All destinations'>{''.join(chips)}</div>"
    )

    hdr = header_html()
    ftr = footer_html("../")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="color-scheme" content="light dark">
<title>{esc(title_full)}</title>
<meta name="description" content="{esc(desc_clean)}">
<link rel="canonical" href="{esc(canonical)}">
<meta property="og:title" content="{esc(title_full)}">
<meta property="og:description" content="{esc(desc_clean)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{esc(canonical)}">
<meta property="og:image" content="{BASE}/img/{OP_HERO_IMG.get(op['stem'], ('ops/sbstc.webp', ''))[0]}">
<meta property="og:locale" content="en_IN">
<meta property="og:locale:alternate" content="bn_IN">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{BASE}/img/{OP_HERO_IMG.get(op['stem'], ('ops/sbstc.webp', ''))[0]}">
<meta name="twitter:title" content="{esc(title_full)}">
<meta name="twitter:description" content="{esc(desc_clean)}">
<meta name="theme-color" content="#b8791f">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="icon" type="image/png" sizes="48x48" href="/favicon.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png" />
<link rel="stylesheet" href="../css/seo.bundle.css">
{SHARED_CSS}
{schema_ld}
</head>
<body>
{hdr}
<main class="container seo-main" style="padding-top:18px;padding-bottom:48px;max-width:860px">
<div class="crumbs"><a href="../"><span class="label-en">Home</span><span class="label-bn">হোম</span></a> › <a href="./"><span class="label-en">Bus Timetable</span><span class="label-bn">বাস সময়সূচী</span></a> › <span><span class="label-en">{esc(op['name'])} Buses</span><span class="label-bn">{esc(op['bn_short'])} বাস</span></span></div>
<div class="op-hero">
  <div class="op-hero-top">
    <div class="op-hero-copy">
      <div style="display:flex;align-items:center;gap:12px;margin-bottom:8px">
        {brand_icon(op['stem'], 44, uid_suffix='opHero')}
        <div class="op-kicker" style="margin-bottom:0"><span class="label-en">{esc(hk_en)}</span><span class="label-bn">{esc(hk_bn)}</span></div>
      </div>
      <h1><span class="label-en">{esc(h1_en)}</span><span class="label-bn">{esc(h1_bn)}</span></h1>
      <p class="op-sub"><span class="label-en">{esc(op['h1_sub_en'])}</span><span class="label-bn">{esc(op['h1_sub_bn'])}</span></p>
    </div>
    <figure class="op-poster"><img src="../img/{OP_HERO_IMG[op['stem']][0]}" alt="{esc(OP_HERO_IMG[op['stem']][1])}" width="480" height="270" loading="eager" decoding="async"></figure>
  </div>
  {metrics_html}
</div>
{search_card}
{board_html}
{popular_html}
{chiprow_html}
{editorial_html}
{guides_html}
{faq_section}
</main>
{ftr}
<script defer src="../js/seo.bundle.js"></script>
</body>
</html>
"""


def update_sitemap(stems):
    p = ROOT / "sitemap.xml"
    if not p.exists():
        return
    s = p.read_text(encoding="utf-8")
    add = ""
    for op in OPERATORS:
        url = f"{BASE}/bus-time-table/{op['stem']}"
        if url not in s:
            add += f"<url><loc>{url}</loc><changefreq>weekly</changefreq><priority>0.8</priority></url>"
    if add:
        s = s.replace("</urlset>", add + "</urlset>")
        p.write_text(s, encoding="utf-8")
        print(f"  sitemap: +{len(OPERATORS)} operator pages")
    else:
        print("  sitemap: already up to date")


TTI_MARKER = 'id="bjOpsRow"'


def update_tti():
    p = PAGES / "index.html"
    if not p.exists():
        return
    s = p.read_text(encoding="utf-8")
    if TTI_MARKER not in s:
        print("  tti: operators row not present")
        return
    before = len(s)
    s2 = re.sub(
        r'\n?<h3 class="section-title"[^>]*>Operators</h3>\s*\n?<div class="chip-row" id="bjOpsRow".*?</div>\n',
        "",
        s,
        count=1,
        flags=re.S,
    )
    if TTI_MARKER in s2:
        raise SystemExit("tti: operators row marker still present")
    p.write_text(s2, encoding="utf-8")
    print(f"  tti: operators row removed ({before - len(s2)} bytes)")


def main():
    stems = {p.stem for p in PAGES.glob("*.html")}
    for op in OPERATORS:
        html_out = build_page(op, stems)
        out_path = PAGES / f"{op['stem']}.html"
        out_path.write_text(html_out, encoding="utf-8")
        print(f"  {op['stem']}.html: {len(html_out)//1024} KB")
    update_sitemap(stems)
    update_tti()
    print("operator pages done")


if __name__ == "__main__":
    main()
