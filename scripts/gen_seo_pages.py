#!/usr/bin/env python3
"""
Generate static SEO pages for BusJatri.

Generates:
- bus-time-table/<from>-to-<to>.html
- bus-time-table/buses-from-<place>.html
- bus-time-table/index.html
- sitemap.xml
- robots.txt

Data source:
- data/busjatri_data.json
"""

import json
import math
import re
import os
import html
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
import sys

_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from scripts.components.icons import svg_icon
from scripts.components.brand_icons import brand_icon
from scripts.components.partner_links import stay_partner_section
from scripts.geo.route_geo import (
    _cand_coords,
    calculate_route_distance,
    calculate_fare,
    calculate_approx_time,
    format_duration,
    get_stop_coords,
    haversine_km,
    resolve_od_coords,
)
from scripts.content.route_content import generate_about_route_html, generate_via_guide_html, _pick_guide_link, bn_place as _rc_bn_place


DATA = "data/busjatri_data.json"
OUT = "bus-time-table"

BASE = os.environ.get(
    "SITE_BASE",
    "https://busjatri.in"
).rstrip("/")

SITE_NAME = "BusJatri"
LASTMOD = datetime.now().strftime("%Y-%m-%d")
CSS = "../css/seo.css"


# ------------------------------------------------------------
# LOAD DATA
# ------------------------------------------------------------

with open(DATA, "r", encoding="utf-8") as f:
    data = json.load(f)

BUSES = data.get("buses", [])


# ------------------------------------------------------------
# BENGALI PLACE NAMES
# ------------------------------------------------------------

BN = {
    "Bankura": "বাঁকুড়া",
    "Digha": "দীঘা",
    "Kolkata": "কলকাতা",
    "Medinipur": "মেদিনীপুর",
    "Midnapore": "মেদিনীপুর",
    "Midnapur": "মেদিনীপুর",
    "Bardhaman": "বর্ধমান",
    "Burdwan": "বর্ধমান",
    "Kharagpur": "খড়্গপুর",
    "Siliguri": "শিলিগুড়ি",
    "Jalpaiguri": "জলপাইগুড়ি",
    "Jalpaiguri Bypass": "জলপাইগুড়ি বাইপাস",
    "Sitai": "সিতাই",
    "Silda": "শিলদা",
    "Barjora": "বড়জোড়া",
    "Beliatore": "বেলিয়াতোড়",
    "Adra": "আদ্রা",
    "Arsha": "আর্শা",
    "Baghmundi": "বাঘমুন্ডি",
    "Belda": "বেলদা",
    "Binpur": "বিনপুর",
    "Budbud": "বুদবুদ",
    "Chhatna": "ছাতনা",
    "Chittaranjan": "চিত্তরঞ্জন",
    "Dainhat": "দাঁইহাট",
    "Dantan": "দাঁতন",
    "Debra": "দেবরা",
    "Andal": "অন্ডাল",
    "Darjeeling": "দার্জিলিং",
    "Kalimpong": "কালিম্পং",
    "Kurseong": "কার্শিয়াং",
    "Islampur": "ইসলামপুর",
    "Panitanki": "পানিট্যাঙ্কি",
    "Cooch Behar": "কোচবিহার",
    "Coach Behar": "কোচবিহার",
    "Coochbehar": "কোচবিহার",
    "Koch Bihar": "কোচবিহার",
    "Mainaguri": "ময়নাগুড়ি",
    "Moynaguri": "ময়নাগুড়ি",
    "Dhupguri": "ধূপগুড়ি",
    "Falakata": "ফালাকাটা",
    "Alipurduar": "আলিপুরদুয়ার",
    "Bagdogra": "বাগডোগরা",
    "Fulbari": "ফুলবাড়ি",
    "Fatapukur": "ফাটাপুকুর",
    "Salugara": "সালুগাড়া",
    "Sevoke": "সেবক",
    "Coronation Bridge": "করোনেশন ব্রিজ",
    "Bagrakot": "বাগরাকোট",
    "Oodlabari": "ওদলাবাড়ি",
    "Odlabari": "ওদলাবাড়ি",
    "Damdim": "ডামডিম",
    "Uluberia": "উলুবেড়িয়া",
    "Santiniketan": "শান্তিনিকেতন",
    "Chakdaha": "চাকদহ",
    "Malbazar": "মালবাজার",
    "Kishanganj": "কিশনগঞ্জ",
    "Dalkhola": "ডালখোলা",
    "Itahar": "ইটাহার",
    "Gangarampur": "গঙ্গারামপুর",
    "Buniadpur": "বুনিয়াদপুর",
    "Tapan": "তপন",
    "Samsi": "সামসি",
    "Chanchal": "চাঁচল",
    "Dhubulia": "ধুবুলিয়া",
    "Phulia": "ফুলিয়া",
    "Shantipur": "শান্তিপুর",
    "Beldanga": "বেলডাঙা",
    "Farakka": "ফারাক্কা",
    "Gazole": "গাজোল",
    "Kaliachak": "কালিয়াচক",
    "Sujapur": "সুজাপুর",
    "Baharampur": "বহরমপুর",
    "Berhampore": "বহরমপুর",
    "Berhampur": "বহরমপুর",
    "Madhyamgram": "মধ্যমগ্রাম",
    "Amdanga": "আমডাঙা",
    "Sheikhdighi": "শেখদিঘি",
    "Ahiran": "আহিরণ",
    "Chander": "চাঁদর",
    "Asansol": "আসানসোল",
    "Durgapur": "দুর্গাপুর",
    "Purulia": "পুরুলিয়া",
    "Jhargram": "ঝাড়গ্রাম",
    "Contai": "কাঁথি",
    "Kanthi": "কাঁথি",
    "Tamluk": "তমলুক",
    "Bishnupur": "বিষ্ণুপুর",
    "Khatra": "খাতড়া",
    "Dinhata": "দিনহাটা",
    "Mathabhanga": "মাথাভাঙ্গা",
    "Ghatal": "ঘাটাল",
    "Nabadwip": "নবদ্বীপ",
    "Nabadwip Dham": "নবদ্বীপ ধাম",
    "Arambagh": "আরামবাগ",
    "Arambag": "আরামবাগ",
    "Manbazar": "মানবাজার",
    "Tarkeshwar": "তারকেশ্বর",
    "Tarakeswar": "তারকেশ্বর",
    "Tarakeshwar": "তারকেশ্বর",
    "Mecheda": "মেছেদা",
    "Haldia": "হলদিয়া",
    "Baruipur": "বারুইপুর",
    "Esplanade": "এসপ্ল্যানেড",
    "Howrah": "হাওড়া",
    "Howrah Station": "হাওড়া স্টেশন",
    "Howrah Stn": "হাওড়া স্টেশন",
    "Howrah Maidan": "হাওড়া ময়দান",
    "Howrah Bridge East": "হাওড়া ব্রিজ পূর্ব",
    "Ranaghat": "রানাঘাট",
    "Krishnanagar": "কৃষ্ণনগর",
    "Malda": "মালদা",
    "Raiganj": "রায়গঞ্জ",
    "Balurghat": "বালুরঘাট",
    "Suri": "সিউড়ি",
    "Sainthia": "সাঁইথিয়া",
    "Sainthia Town": "সাঁইথিয়া টাউন",
    "Bolpur": "বোলপুর",
    "Kalna": "কালনা",
    "Guskara": "গুসকরা",
    "Katwa": "কাটোয়া",
    "Bandel": "বান্দেল",
    "Chandannagar": "চন্দননগর",
    "Kalyani": "কল্যাণী",
    "Barasat": "বারাসাত",
    "Barasat Chapadali": "বারাসাত চাপাড়ালি",
    "Barrackpore": "ব্যারাকপুর",
    "Barrackpore Court": "ব্যারাকপুর কোর্ট",
    "Dunlop": "ডানলপ",
    "Garia": "গড়িয়া",
    "Garia Depot": "গড়িয়া ডিপো",
    "Garia Bus Stand": "গড়িয়া বাস স্ট্যান্ড",
    "Jangipur": "জঙ্গীপুর",
    "Salar": "সালার",
    "Kirnahar": "কীর্ণাহার",
    "Ilam Bazar": "ইলাম বাজার",
    "Ilambazar": "ইলাম বাজার",
    "Amtala": "আমতলা",
    "BBD Bag": "বিবিডি বাগ",
    "Bbd Bag": "বিবিডি বাগ",
    "Bbd.bag": "বিবিডি বাগ",
    "Babughat": "বাবুঘাট",
    "Bagnan": "বাগনান",
    "Bandwan": "বান্দোয়ান",
    "Barabazar": "বড়বাজার",
    "Burra Bazar": "বড়বাজার",
    "Barddhaman Alisha Bus Stand": "বর্ধমান আলিশা বাস স্ট্যান্ড",
    "Barddhaman Nawabhat Bus Stand": "বর্ধমান নবাহাট বাস স্ট্যান্ড",
    "Bardhaman (Alisha Bus Stand)": "বর্ধমান (আলিশা বাস স্ট্যান্ড)",
    "Bardhaman (Nawabhat Bus Stand)": "বর্ধমান (নবাহাট বাস স্ট্যান্ড)",
    "Basirhat": "বসিরহাট",
    "Benachity": "বেনাচিটি",
    "Boga": "বোগা",
    "Chandrakona Road": "চন্দ্রকোনা রোড",
    "Chandrakona Town": "চন্দ্রকোনা টাউন",
    "Dakshineswar": "দক্ষিণেশ্বর",
    "Dhamakhali": "ধামাখালি",
    "Dhanbad": "ধানবাদ",
    "Durgapur Station": "দুর্গাপুর স্টেশন",
    "Durgapur (Station)": "দুর্গাপুর (স্টেশন)",
    "Durgapur (City Center)": "দুর্গাপুর (সিটি সেন্টার)",
    "Durgapur City Centre": "দুর্গাপুর সিটি সেন্টার",
    "Durgapur (Bus Stand)": "দুর্গাপুর (বাস স্ট্যান্ড)",
    "Durgapur (Expressway)": "দুর্গাপুর (এক্সপ্রেসওয়ে)",
    "Egra": "এগরা",
    "Fulkusma": "ফুলকুসমা",
    "Habra": "হাবড়া",
    "Habra Depot": "হাবড়া ডিপো",
    "Habra Station": "হাবড়া স্টেশন",
    "Jadavpur": "যাদবপুর",
    "Jadavpur 8B": "যাদবপুর ৮বি",
    "Jadavpore": "যাদবপুর",
    "Karimpur": "করিমপুর",
    "Karunamoyee": "করুণাময়ী",
    "Kolkata (Karunamoyee)": "কলকাতা (করুণাময়ী)",
    "Kolkata (Esplanade)": "কলকাতা (এসপ্ল্যানেড)",
    "Kolkata (Dharmatala)": "কলকাতা (ধর্মতলা)",
    "Kolkata (Babughat)": "কলকাতা (বাবুঘাট)",
    "Kolkata (Santragachi)": "কলকাতা (সাঁতরাগাছি)",
    "Kolkata Stn": "কলকাতা স্টেশন",
    "Kolkata Station": "কলকাতা স্টেশন",
    "Dharmatala": "ধর্মতলা",
    "Santragachi": "সাঁতরাগাছি",
    "Nabanna": "নবান্ন",
    "Newtown": "নিউটাউন",
    "New Town": "নিউ টাউন",
    "Raipur": "রাইপুর",
    "Rajabazar": "রাজাবাজার",
    "Sealdah": "শিয়ালদহ",
    "Sealdah-Rajabazar": "শিয়ালদহ-রাজাবাজার",
    "Sector V": "সেক্টর ফাইভ",
    "Shapoorji": "শাপুরজি",
    "Shyambazar": "শ্যামবাজার",
    "Tatanagar": "টাটানগর",
    "Thakurpukur": "ঠাকুরপুকুর",
    "Ultadanga": "উল্টোডাঙ্গা",
    "Dum Dum": "ডামডাম",
    "Dumdum": "ডামডাম",
    "Dum Dum Stn": "ডামডাম স্টেশন",
    "Airport": "এয়ারপোর্ট",
    "Airport Gate": "এয়ারপোর্ট গেট",
    "Airport Gate-1": "এয়ারপোর্ট গেট",
    "Airport Gate 1": "এয়ারপোর্ট গেট ১",
    "Airport Gate No-3": "এয়ারপোর্ট গেট নং ৩",
    "Airport Gate 3": "এয়ারপোর্ট গেট ৩",
    "Airport Terminal": "এয়ারপোর্ট টার্মিনাল",
    "Ballygunge": "বালিগঞ্জ",
    "Ballygunge Stn": "বালিগঞ্জ স্টেশন",
    "Ballygunge Station": "বালিগঞ্জ স্টেশন",
    "Gariahat": "গড়িয়াহাট",
    "Park Street": "পার্ক স্ট্রিট",
    "Park St": "পার্ক স্ট্রিট",
    "Behala": "বেহালা",
    "Behala Chowrastha": "বেহালা চৌরাস্তা",
    "Behala Chowrasta": "বেহালা চৌরাস্তা",
    "Behala 14 No": "বেহালা ১৪ নম্বর",
    "Joka": "জোকা",
    "Bagbazar": "বাগবাজার",
    "Hazra": "হাজরা",
    "Rashbehari Ave": "রাসবিহারী অ্যাভিনিউ",
    "EM ByPass": "ইএম বাইপাস",
    "Science City": "সায়েন্স সিটি",
    "Ecospace": "ইকোস্পেস",
    "Eco Space": "ইকোস্পেস",
    "Eco space": "ইকোস্পেস",
    "Salt Lake": "সল্টলেক",
    "Saltlake": "সল্টলেক",
    "Saltlake Karunamoyee": "সল্টলেক করুণাময়ী",
    "Naktala": "নাকতলা",
    "Regent Park": "রিজেন্ট পার্ক",
    "Ranikuthi": "রানিকুঠি",
    "Tollygunge": "টালিগঞ্জ",
    "Tollygunge Metro": "টালিগঞ্জ মেট্রো",
    "Sinthi More": "সিন্থি মোড়",
    "Chiria More": "চিড়িয়ামোড়",
    "Paikpara": "পাইকপাড়া",
    "Central Jail": "সেন্ট্রাল জেল",
    "Nager Bazar": "নগরবাজার",
    "Bally Khal": "বালি খাল",
    "Bally": "বালি",
    "Bally Halt": "বালি হল্ট",
    "Ballyhalt": "বালি হল্ট",
    "Belghoria": "বেলঘরিয়া",
    "Baguiati": "বাগুইআটি",
    "Taratala": "তারাতলা",
    "Rajarhat": "রাজারহাট",
    "Bhowanipore": "ভবানীপুর",
    "Malancha": "মালঞ্চ",
    "Kolaghat": "কোলাঘাট",
    "Garhbeta": "গড়বেতা",
    "Nandigram": "নন্দীগ্রাম",
    "Jamuria": "জামুড়িয়া",
    "Sonachura": "সোনাচুড়া",
    "Gopiganj": "গোপীগঞ্জ",
    "Garhbhowanipur": "গড়ভবানীপুর",
    "Barakar": "বরাকর",
    "Tarapith": "তারাপীঠ",
    "Rampurhat": "রামপুরহাট",
    "Kandi": "কান্দি",
    "Memari": "মেমারি",
    "Burdwan Tinkonia": "বর্ধমান তিনকোণিয়া",
    "Barddhaman Tinkonia": "বর্ধমান তিনকোণিয়া",
    "Batanagar": "বাটানগর",
    "Gopiballabpur": "গোপীবল্লভপুর",
    "Mohar": "মোহর",
    "Lalgola": "লালগোলা",
    "Kandra": "কান্দ্রা",
    "Naihati": "নৈহাটি",
    "Dankuni": "ডানকুনি",
    "Rishra": "রিষড়া",
    "Serampore": "শ্রীরামপুর",
    "Bankura (Bypass)": "বাঁকুড়া (বাইপাস)",
    "Bankura (Bus Stand)": "বাঁকুড়া (বাস স্ট্যান্ড)",
    "Bankura (Station)": "বাঁকুড়া (স্টেশন)",
    "Bankura (Pump More)": "বাঁকুড়া (পাম্প মোড়)",
    "Bankura (More)": "বাঁকুড়া (মোড়)",
    "Bankura (Satighat Bridge)": "বাঁকুড়া (সতীঘাট ব্রিজ)",
    "Bishnupur (Bankura)": "বিষ্ণুপুর (বাঁকুড়া)",
    "Kharagpur (Town)": "খড়্গপুর (টাউন)",
    "Kharagpur Station": "খড়্গপুর স্টেশন",
    "Midnapur Central Bus Stand": "মেদিনীপুর সেন্ট্রাল বাস স্ট্যান্ড",
    "Durgachak": "দূর্গাচক",
    "Durgachak Central Bus Stand": "দূর্গাচক সেন্ট্রাল বাস স্ট্যান্ড",
    "Contai Central": "কাঁথি সেন্ট্রাল",
    "Contai Central Bus Stand": "কাঁথি সেন্ট্রাল বাস স্ট্যান্ড",
    "Chetla": "চেতলা",
    "Milk Colony": "মিল্ক কলোনি",
    "Joka Tram Depot": "জোকা ট্রাম ডিপো",
    "Bakshi": "বক্সি",
    "Napara": "নাপাড়া",
    "Sahararhat": "সাহারারহাট",
    "Kaijuri Bazar": "কৈজুরী বাজার",
    "Argoal": "আরগোয়াল",
    "Ramganj": "রামগঞ্জ",
    "Kabilepur": "কবিলেপুর",
    "Balrampur": "বলরামপুর",
    "Ajodhya Hills": "অযোধ্যা পাহাড়",
    "Diamond": "ডায়মন্ড হারবার",
    "Haldia Township": "হলদিয়া টাউনশিপ",
}


# ------------------------------------------------------------
# HELPERS
# ------------------------------------------------------------

def slug(value):
    return re.sub(r"[^a-z0-9]+", "-", str(value or "").lower()).strip("-")


def esc(value):
    return html.escape(str(value or ""), quote=True)


BN_DIGITS = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")


def bn_num(n):
    return str(n).translate(BN_DIGITS)


def _hit(stop, place):
    if not stop or not place:
        return False
    a, b = slug(stop), slug(place)
    return a == b or b in a or a in b


def _clean_url(name):
    """Served URL form. Cloudflare 301s /x.html -> /x and Google indexes the
    clean URL as canonical, so canonicals and sitemap entries must be clean.
    The on-disk filename keeps its .html."""
    return name[:-5] if name.endswith(".html") and name != "index.html" else name


def clean_text(value):
    return re.sub(r"\s+", " ", str(value or "")).strip()


PLACE_ALIAS = {
    # merge spelling variants of the same place so route pages and the
    # sitemap never carry duplicate URLs for the same real route
    "Durgapur (Station)": "Durgapur Station",
    "Kolkata (Esplanade)": "Esplanade",
    "Esplanade (Kolkata)": "Esplanade",
    "Kolkata (Dharmatala)": "Dharmatala",
    "Dharmatala (Kolkata)": "Dharmatala",
    "Kolkata (Karunamoyee)": "Karunamoyee",
}


def norm_place(name):
    t = clean_text(name)
    return PLACE_ALIAS.get(t, t)


# Display-only label for Kolkata metro localities: "Esplanade" -> "Kolkata (Esplanade)".
# Applied to titles / headings / FAQ text on LONG-distance routes only. The URL is
# untouched (the filename still comes from the raw slug), and city routes whose BOTH
# ends sit in the metro area keep their plain names.
KOLKATA_DISPLAY = {
    "Esplanade": "Kolkata (Esplanade)",
    "Dharmatala": "Kolkata (Dharmatala)",
    "Karunamoyee": "Kolkata (Karunamoyee)",
    "Karunamoyee (Salt Lake)": "Kolkata (Karunamoyee Salt Lake)",
    "Saltlake Karunamoyee": "Kolkata (Karunamoyee Salt Lake)",
    "Garia": "Kolkata (Garia)",
    "Garia Bus Stand": "Kolkata (Garia Bus Stand)",
    "Garia Station": "Kolkata (Garia Station)",
    "Tollygunge": "Kolkata (Tollygunge)",
    "Tollygunge Metro": "Kolkata (Tollygunge Metro)",
    "Shyambazar": "Kolkata (Shyambazar)",
    "Sealdah": "Kolkata (Sealdah)",
    "Ballygunge Station": "Kolkata (Ballygunge Station)",
    "Behala Chowrasta": "Kolkata (Behala Chowrasta)",
    "Behala 14 No": "Kolkata (Behala 14 No)",
    "Jadavpur 8B": "Kolkata (Jadavpur 8B)",
    "Salt Lake": "Kolkata (Salt Lake)",
    "Newtown": "Kolkata (Newtown)",
    "Airport Gate 1": "Kolkata (Airport Gate 1)",
    "Airport Terminal": "Kolkata (Airport Terminal)",
    "Airport Gate No-3": "Kolkata (Airport Gate No-3)",
    "Ballyhalt": "Kolkata (Bally Halt)",
    "Belghoria": "Kolkata (Belghoria)",
    "Baguiati": "Kolkata (Baguiati)",
    "Taratala": "Kolkata (Taratala)",
    "Science City": "Kolkata (Science City)",
    "Rajarhat": "Kolkata (Rajarhat)",
    "Dumdum": "Kolkata (Dumdum)",
    "Bhowanipore": "Kolkata (Bhowanipore)",
    "Park Street": "Kolkata (Park Street)",
}

# Everything in the greater-Kolkata area. If the OTHER end of a route is one of
# these, the route is local and we leave the plain name alone.
KOLKATA_AREA = set(KOLKATA_DISPLAY) | {
    "Kolkata", "Howrah", "Howrah Station", "Howrah Maidan",
    "Barasat", "Barasat Chapadali", "Barasat Colony", "Barrackpore",
    "Barrackpore Court", "Barrackpore Station", "Baruipur", "Madhyamgram",
    "Sonarpur", "Bally", "Kolkata Station",
}


def disp_place(name, other):
    """Display label for `name` on a route whose other end is `other`."""
    if name in KOLKATA_DISPLAY and other not in KOLKATA_AREA:
        return KOLKATA_DISPLAY[name]
    return name


SUB_TERMS = {
    "station": "স্টেশন", "stn": "স্টেশন", "bus stand": "বাস স্ট্যান্ড", "bus-stand": "বাস স্ট্যান্ড",
    "bustand": "বাস স্ট্যান্ড", "stand": "স্ট্যান্ড", "bypass": "বাইপাস", "more": "মোড়",
    "chowrasta": "চৌরাস্তা", "chowmatha": "চৌমাথা", "depot": "ডিপো", "court": "কোর্ট",
    "town": "টাউন", "city center": "সিটি সেন্টার", "city centre": "সিটি সেন্টার", "expressway": "এক্সপ্রেসওয়ে",
    "airport": "এয়ারপোর্ট", "terminal": "টার্মিনাল", "gate": "গেট", "bridge": "ব্রিজ",
    "ghat": "ঘাট", "bazar": "বাজার", "pump more": "পাম্প মোড়", "satighat bridge": "সতীঘাট ব্রিজ",
    "alisha bus stand": "আলিশা বাস স্ট্যান্ড", "nawabhat bus stand": "নবাহাট বাস স্ট্যান্ড",
    "chapadali": "চাপাড়ালি", "colony": "কলোনি", "8b": "৮বি", "maidan": "ময়দান",
    "dham": "ধাম", "junction": "জংশন", "jn": "জংশন",
}


def bn_place(name):
    if not name:
        return ""
    n = clean_text(name)
    if n in BN:
        return BN[n]
    m = re.match(r"^(.+?)\s*\((.+?)\)$", n)
    if m:
        base, sub = m.group(1).strip(), m.group(2).strip()
        b_base = bn_place(base)
        b_sub = SUB_TERMS.get(sub.lower(), bn_place(sub))
        return f"{b_base} ({b_sub})"
    for term, bn_term in sorted(SUB_TERMS.items(), key=lambda x: -len(x[0])):
        if n.lower().endswith(" " + term):
            base = n[:-len(term)-1].strip()
            return f"{bn_place(base)} {bn_term}"
    for k, v in BN.items():
        if k.lower() == n.lower():
            return v
    rc = _rc_bn_place(n)
    return rc if rc and rc != n else n


def bn(name):
    return bn_place(name)


def bn_route(origin, destination):
    bo = bn_place(origin)
    bt = bn_place(destination)
    return f"{bo} থেকে {bt}" if bo and bt else None


def bn_time(t_str):
    if not t_str or t_str == "—":
        return "—"
    m = re.match(r"^(\d{1,2}):(\d{2})\s*(AM|PM)?", str(t_str).strip(), re.I)
    if not m:
        return bn_num(t_str)
    h = int(m.group(1))
    mn = m.group(2)
    suf = (m.group(3) or "").upper()
    if not suf:
        return f"{bn_num(h)}:{bn_num(mn)}"
    if suf == "AM":
        p = "রাত" if (h == 12 or h < 4) else ("ভোর" if h < 6 else "সকাল")
    else:
        p = "দুপুর" if (h == 12 or h < 4) else ("বিকেল" if h < 7 else "রাত")
    return f"{p} {bn_num(h)}:{bn_num(mn)}"


def bn_duration(dur_str):
    if not dur_str or dur_str == "—":
        return "—"
    s = str(dur_str)
    hm = re.match(r"^(?:(\d+)\s*h)?\s*(?:(\d+)\s*m)?$", s.strip())
    if hm:
        h, m = hm.group(1), hm.group(2)
        parts = []
        if h:
            parts.append(f"{bn_num(h)} ঘণ্টা")
        if m:
            parts.append(f"{bn_num(m)} মিনিট")
        return " ".join(parts) if parts else bn_num(s)
    return bn_num(s)


def parse_time(value):
    if not value:
        return None

    text = clean_text(value)

    match = re.match(
        r"^(\d{1,2}):(\d{2})\s*(AM|PM)?",
        text,
        re.I,
    )

    if not match:
        return None

    hour = int(match.group(1))
    minute = int(match.group(2))
    suffix = (match.group(3) or "").upper()

    if minute > 59:
        return None

    if suffix == "PM" and hour < 12:
        hour += 12

    if suffix == "AM" and hour == 12:
        hour = 0

    if hour > 23:
        return None

    return hour * 60 + minute


def format_time(minutes):
    if minutes is None:
        return "—"

    hour = (minutes // 60) % 24
    minute = minutes % 60
    suffix = "AM" if hour < 12 else "PM"
    hour12 = hour % 12 or 12

    return f"{hour12}:{minute:02d} {suffix}"


def fmt_duration(minutes):
    if minutes is None:
        return "—"

    hours, mins = divmod(int(minutes), 60)

    if hours:
        return f"{hours}h {mins:02d}m"

    return f"{mins}m"


def calculate_duration(bus, dist_km=None):
    """Return realistic travel duration in minutes, guarding against >68 km/h and <15 km/h artifacts."""
    dep = parse_time(bus.get("departure_time"))
    arr = parse_time(bus.get("arrival_time"))

    if dep is None or arr is None:
        return None

    duration = arr - dep

    if duration < 0:
        duration += 1440

    max_mins = max(1320, int((dist_km / 12.0) * 60.0)) if (dist_km and dist_km > 50) else 1320
    if duration <= 0 or duration >= max_mins:
        return None

    if dist_km and dist_km > 20 and duration < (dist_km / 68.0) * 60.0:
        return None

    if dist_km and dist_km > 12 and duration > (dist_km / 15.0) * 60.0:
        return None

    if dist_km and dist_km <= 12 and duration > 120:
        return None

    return duration


def bus_stops(bus):
    stops = bus.get("stoppages") or []
    result = []

    for stop in stops:
        if isinstance(stop, dict):
            name = clean_text(stop.get("name"))
        else:
            name = clean_text(stop)

        if name and name not in result:
            result.append(name)

    return result


def total_stops(bus):
    explicit = bus.get("total_stoppages")

    if explicit:
        try:
            return int(explicit)
        except (TypeError, ValueError):
            pass

    return len(bus_stops(bus))


def bus_type_label(value):
    text = clean_text(value).lower()

    if any(
        key in text
        for key in ("gov", "sbstc", "nbstc", "wbtc")
    ):
        return "Government"

    if "ac" in text and "non" not in text:
        return "AC"

    if text:
        return clean_text(value)

    return "Bus"


def operator_name(bus):
    value = clean_text(bus.get("operator"))

    if value in ("", "—", "Operator not listed") or not value:
        return ""

    return value


# ------------------------------------------------------------
# ROUTE INDEX
# ------------------------------------------------------------

def route_pairs():
    routes = defaultdict(list)

    for bus in BUSES:
        origin = norm_place(bus.get("origin"))
        destination = norm_place(bus.get("destination"))

        if not origin or not destination:
            continue

        if origin == "—" or destination == "—":
            continue

        if origin == destination:
            continue

        routes[(origin, destination)].append(bus)

    return routes


FWD = route_pairs()

groups = defaultdict(list)

for (origin, destination), buses in FWD.items():
    groups[tuple(sorted([origin, destination]))].extend(buses)

groups = {
    key: buses
    for key, buses in groups.items()
    if len(buses) >= 1
}


THROUGH_BUS_ENABLED = True

# ------------------------------------------------------------------
# Through-bus (segment) coverage
#
# A route page used to list only buses whose origin/destination matched the
# page exactly. That hid every bus that merely passes through both places --
# e.g. an Asansol-Digha service that stops at both Bankura and Raniganj.
#
# buses_for() now also returns those buses, trimmed to the requested segment:
# departure/arrival are taken from the two stops themselves, the stop list is
# the segment only, and the fare is blanked because we only know the fare for
# the full route.
# ------------------------------------------------------------------

_SEQ_CACHE = {}


def _bus_sequence(bus):
    """[(place, time_at_place), ...] in travel order (up direction)."""
    key = id(bus)
    seq = _SEQ_CACHE.get(key)
    if seq is None:
        seq = [(norm_place(bus.get("origin")), bus.get("departure_time"))]
        for s in (bus.get("stoppages") or []):
            seq.append((norm_place(s.get("name")), s.get("up_time")))
        seq.append((norm_place(bus.get("destination")), bus.get("arrival_time")))
        seq = [x for x in seq if x[0] and x[0] != "—"]
        _SEQ_CACHE[key] = seq
    return seq


def _segment_copy(bus, origin, destination):
    """Copy of `bus` trimmed to origin->destination, or None."""
    seq = _bus_sequence(bus)
    if len(seq) < 3:
        return None
    io = next((i for i, (n, _) in enumerate(seq) if n == origin), None)
    if io is None:
        return None
    it = next((i for i in range(io + 1, len(seq)) if seq[i][0] == destination), None)
    if it is None:
        return None
    t_dep = (seq[io][1] or "").strip()
    if not t_dep:
        # no known departure time at the boarding stop -> cannot show it
        return None
    seg = seq[io:it + 1]
    copy = dict(bus)
    copy["origin"] = origin
    copy["destination"] = destination
    copy["departure_time"] = t_dep
    copy["arrival_time"] = (seq[it][1] or "").strip()
    copy["stoppages"] = [{"name": n, "up_time": t} for n, t in seg[1:-1]]
    copy["total_stoppages"] = len(seg)
    copy["fare"] = ""
    copy["_segment"] = True
    copy["_orig_origin"] = clean_text(bus.get("origin"))
    copy["_orig_dest"] = clean_text(bus.get("destination"))
    return copy


_PLACE_INDEX = {}


def _place_index():
    if not _PLACE_INDEX:
        for bus in BUSES:
            for i, (n, _) in enumerate(_bus_sequence(bus)):
                _PLACE_INDEX.setdefault(n, []).append((bus, i))
    return _PLACE_INDEX


_BUSES_FOR_CACHE = {}


def buses_for(origin, destination):
    key = (origin, destination)
    if key in _BUSES_FOR_CACHE:
        return _BUSES_FOR_CACHE[key]

    direct = list(FWD.get(key, []))
    result = direct

    if THROUGH_BUS_ENABLED and origin != destination:
        idx = _place_index()
        starts = idx.get(origin) or []
        if starts:
            end_pos = {}
            for bus, i in (idx.get(destination) or []):
                end_pos.setdefault(id(bus), []).append(i)
            direct_ids = {id(b) for b in direct}
            extra = []
            processed = set()
            for bus, i in starts:
                bid = id(bus)
                if bid in direct_ids or bid in processed:
                    continue
                processed.add(bid)
                later = end_pos.get(id(bus))
                if not later or not any(j > i for j in later):
                    continue
                seg = _segment_copy(bus, origin, destination)
                if seg is not None:
                    extra.append(seg)
            if extra:
                result = direct + extra

    _BUSES_FOR_CACHE[key] = result
    return result


route_meta = {}

for origin, destination in sorted(groups):
    for o, t in (
        (origin, destination),
        (destination, origin),
    ):
        if not o or not t or not slug(o) or not slug(t):
            continue
        buses = buses_for(o, t)

        if buses:
            route_meta[(o, t)] = buses

# Also generate major WB corridor routes powered by pass-through services
# (e.g. Bankura -> Digha has 26 through-buses via Asansol/Durgapur/Suri).
_MAJOR_HUBS = [
    "Kolkata", "Esplanade", "Dharmatala", "Howrah", "Howrah Station",
    "Karunamoyee", "Santragachi", "Digha", "Bankura", "Bishnupur",
    "Durgapur", "Durgapur Station", "Asansol", "Bardhaman", "Medinipur",
    "Kharagpur", "Haldia", "Contai", "Kolaghat", "Mecheda", "Nandakumar",
    "Siliguri", "Cooch Behar", "Jalpaiguri", "Alipurduar", "Malda",
    "Raiganj", "Balurghat", "Berhampore", "Baharampur", "Krishnanagar",
    "Purulia", "Jhargram", "Bolpur", "Suri", "Rampurhat", "Katwa",
    "Kalna", "Arambagh", "Tarakeshwar", "Tamluk", "Barasat", "Baruipur",
    "Diamond Harbour", "Kakdwip", "Namkhana", "Dishergarh",
]
_SECONDARY_HUBS = [
    "Raniganj", "Panagarh", "Budbud", "Andal", "Dankuni", "Bagnan", "Dhulagarh",
    "Uluberia", "Beliatore", "Barjora", "Ramnagar", "Tarapith", "Tarakeswar",
    "Mayapur", "Santiniketan", "Nabadwip", "Ranaghat", "Habra", "Bagdogra",
    "Mainaguri", "Dhupguri", "Falakata", "Islampur", "Khatra", "Sonamukhi",
    "Ilambazar", "Guskara", "Memari", "Pandua", "Chakdaha", "Bongaon", "Basirhat",
]
_SECONDARY_SET = {norm_place(h) for h in _SECONDARY_HUBS}
_REDIR_SRCS = set()
if os.path.exists("_redirects"):
    with open("_redirects", encoding="utf-8") as _rf:
        for _ln in _rf:
            _ln = _ln.strip()
            if _ln and not _ln.startswith("#"):
                _ps = _ln.split()
                if _ps:
                    _REDIR_SRCS.add(_ps[0].lstrip("/").removesuffix(".html"))

_ALL_CORRIDOR_HUBS = list(dict.fromkeys(_MAJOR_HUBS + _SECONDARY_HUBS))
for _h1 in _ALL_CORRIDOR_HUBS:
    for _h2 in _ALL_CORRIDOR_HUBS:
        if _h1 == _h2:
            continue
        _o1, _t1 = norm_place(_h1), norm_place(_h2)
        if not _o1 or not _t1 or _o1 == _t1 or (_o1, _t1) in route_meta:
            continue
        _sl = f"bus-time-table/{slug(_o1)}-to-{slug(_t1)}"
        if _sl in _REDIR_SRCS or not slug(_o1) or not slug(_t1):
            continue
        _thru = buses_for(_o1, _t1)
        _min_need = 4 if ("Dishergarh" in (_o1, _t1)) else (10 if (_o1 in _SECONDARY_SET or _t1 in _SECONDARY_SET) else 5)
        if len(_thru) >= _min_need:
            route_meta[(_o1, _t1)] = _thru


# ------------------------------------------------------------


# VIA COMBOS (computed from stoppages - fully data-driven)
# ------------------------------------------------------------

def via_stops(o, t, bs, min_buses=3, top=2):
    counts = Counter()
    for b in bs:
        seq = [x for x in [clean_text(b.get("origin"))] + [clean_text(s.get("name")) for s in (b.get("stoppages") or [])] + [clean_text(b.get("destination"))] if x and x != "—"]
        io = next((i for i, x in enumerate(seq) if x == o), None)
        it = next((i for i in range(len(seq) - 1, -1, -1) if seq[i] == t), None)
        if io is None or it is None or io >= it:
            continue
        for k in range(io + 1, it):
            cc = seq[k]
            if cc and cc != o and cc != t:
                counts[cc] += 1
    return [cc for cc, nn in counts.most_common() if nn >= min_buses][:top]


VIA = {}

for (o_, t_), bs_ in route_meta.items():
    vv_ = via_stops(o_, t_, bs_)
    if vv_:
        VIA[(o_, t_)] = vv_

# HTML SHELL
# ------------------------------------------------------------




def header_html():
    # Unified header - matches the homepage exactly (logo + Home/Routes + EN/বাংলা + theme).
    # Ids langEn / langBn / themeBtn are the ones js/hdr.js wires, so the switch works
    # the same way on every page.
    return """<header class="header">
  <div class="container header-inner" style="display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px">
    <a href="../" class="logo" style="text-decoration:none;color:inherit;display:flex;align-items:center;gap:8px">
      <img class="brand-logo" src="/logo.png" alt="BusJatri" width="30" height="30" style="width:30px;height:30px;border-radius:50%;object-fit:contain">
      Bus<span>Jatri</span>
    </a>
    <style id="bjHdrCss">.label-bn{display:none!important}body.lang-bn .label-en{display:none!important}body.lang-bn .label-bn{display:inline!important}</style>
    <nav class="bj-nav" style="display:flex;flex-wrap:wrap;gap:6px 8px;align-items:center;font-size:13px;margin-left:auto;justify-content:flex-end">
      <span class="bj-lang" style="display:flex;gap:4px;margin-left:2px">
        <button type="button" id="langEn" class="bj-langbtn" style="background:var(--amber-soft,#f6e7c6);border:1px solid var(--line,#d8cfc0);border-radius:999px;padding:6px 12px;min-height:38px;font-weight:700;font-size:12.5px;cursor:pointer;color:var(--ink,#2b2118);font-family:inherit;line-height:1.2;white-space:nowrap;flex:0 0 auto">EN</button>
        <button type="button" id="langBn" class="bj-langbtn" style="background:transparent;border:1px solid var(--line,#d8cfc0);border-radius:999px;padding:6px 12px;min-height:38px;font-weight:700;font-size:12.5px;cursor:pointer;color:var(--ink,#2b2118);font-family:inherit;line-height:1.2;white-space:nowrap;flex:0 0 auto">বাংলা</button>
      </span>
      <button type="button" id="themeBtn" class="bj-themebtn" aria-label="Toggle dark mode" title="Toggle dark mode" style="width:38px;height:38px;border-radius:50%;border:1px solid var(--line,#d8cfc0);background:transparent;color:var(--ink,#2b2118);display:inline-flex;align-items:center;justify-content:center;cursor:pointer;padding:0;flex:0 0 auto"><svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20.5 14.5A8.5 8.5 0 1 1 9.5 3.5a7 7 0 0 0 11 11z"/></svg></button>
    </nav>
  </div>
</header>"""

# Footer markup lives in ONE place — scripts/components/footer.py (one writer).
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from components.footer import footer_html  # noqa: E402



PLACE_POSTERS = {
    "kolkata": "kolkata.webp",
    "esplanade": "kolkata.webp",
    "dharmatala": "kolkata.webp",
    "babughat": "kolkata.webp",
    "karunamoyee": "karunamoyee.webp",
    "salt lake": "karunamoyee.webp",
    "howrah": "howrah.webp",
    "howrah station": "howrah.webp",
    "santragachi": "howrah.webp",
    "airport": "airport-newtown.webp",
    "new town": "airport-newtown.webp",
    "barasat": "barasat.webp",
    "habra": "barasat.webp",
    "bongaon": "barasat.webp",
    "durgapur": "durgapur.webp",
    "asansol": "durgapur.webp",
    "raniganj": "durgapur.webp",
    "bardhaman": "durgapur.webp",
    "burdwan": "durgapur.webp",
    "panagarh": "durgapur.webp",
    "digha": "digha.webp",
    "mandarmani": "mandarmani.webp",
    "haldia": "mandarmani.webp",
    "contai": "mandarmani.webp",
    "arambagh": "arambagh.webp",
    "tarakeswar": "arambagh.webp",
    "tarkeshwar": "arambagh.webp",
    "bankura": "bankura.webp",
    "bishnupur": "bishnupur.webp",
    "mukutmanipur": "mukutmanipur.webp",
    "purulia": "purulia.webp",
    "bolpur": "bolpur.webp",
    "santiniketan": "bolpur.webp",
    "suri": "bolpur.webp",
    "tarapith": "tarapith.webp",
    "rampurhat": "tarapith.webp",
    "mayapur": "mayapur.webp",
    "krishnanagar": "mayapur.webp",
    "nabadwip": "mayapur.webp",
    "berhampore": "berhampore.webp",
    "malda": "malda.webp",
    "siliguri": "darjeeling.webp",
    "darjeeling": "darjeeling.webp",
    "cooch behar": "cooch-behar.webp",
    "alipurduar": "cooch-behar.webp",
    "jalpaiguri": "cooch-behar.webp",
    "jhargram": "jhargram.webp",
    "midnapore": "jhargram.webp",
    "kharagpur": "jhargram.webp",
}


def pick_place_poster(*places):
    for p in places:
        key = re.sub(r"\([^)]*\)", " ", str(p or "").lower()).strip()
        key = re.sub(r"\s+", " ", key)
        if key in PLACE_POSTERS:
            return PLACE_POSTERS[key]
        first = key.split()[0] if key else ""
        if first in PLACE_POSTERS:
            return PLACE_POSTERS[first]
    return ""


def _svg_stop_lines(lbl, max_chars=15):
    """Wrap stop names cleanly on 1-2 lines for route corridor SVG without mid-word clipping."""
    s = re.sub(r"\s*\([^)]*\)", "", str(lbl or "")).strip() or str(lbl or "").strip()
    if len(s) <= max_chars:
        return [s]
    words = s.split()
    l1, l2 = [], []
    for w in words:
        if len((" ".join(l1 + [w])).strip()) <= max_chars and not l2:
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


def _corridor_geo_points(d_origin, d_destination, stops_seq):
    """Resolve ordered (stop_name, (lat, lon)) pairs clipped strictly to the corridor bbox."""
    seq = [s for s in (stops_seq or []) if s]
    if len(seq) < 3:
        return []
    co, cd = resolve_od_coords(d_origin, d_destination, seq)
    if not (co and cd):
        return []
    od_km = haversine_km(co[0], co[1], cd[0], cd[1])
    if od_km < 8.0:
        return []
    min_lat, max_lat = min(co[0], cd[0]) - 0.4, max(co[0], cd[0]) + 0.4
    min_lon, max_lon = min(co[1], cd[1]) - 0.4, max(co[1], cd[1]) + 0.4
    max_step = max(65.0, od_km * 1.15)
    pts = [(d_origin, co)]
    for s in seq[1:-1]:
        cands = _cand_coords(s)
        if not cands:
            continue
        prev_pt = pts[-1][1]
        in_box = [c for c in cands if min_lat <= c[0] <= max_lat and min_lon <= c[1] <= max_lon]
        if not in_box:
            continue
        best = min(in_box, key=lambda c: haversine_km(prev_pt[0], prev_pt[1], c[0], c[1]) + 0.35 * haversine_km(c[0], c[1], cd[0], cd[1]))
        if haversine_km(prev_pt[0], prev_pt[1], best[0], best[1]) > max_step:
            continue
        if haversine_km(prev_pt[0], prev_pt[1], best[0], best[1]) >= 2.0 and haversine_km(best[0], best[1], cd[0], cd[1]) >= 2.0:
            pts.append((s, best))
    pts.append((d_destination, cd))
    return pts if len(pts) >= 3 else []


def _short_map_label(name, limit=13):
    s = re.sub(r"\s*\([^)]*\)", "", str(name or "")).strip() or str(name or "").strip()
    if len(s) <= limit:
        return s
    return s[: limit - 1].rstrip() + "…"


def render_route_visual(d_origin, d_destination, major_stops=None, timeline_stops=None, dist_km=None):
    geo_pts = _corridor_geo_points(d_origin, d_destination, timeline_stops or ([d_origin] + (major_stops or []) + [d_destination]))
    poster = pick_place_poster(d_destination, d_origin)
    is_geo = len(geo_pts) >= 3

    if is_geo:
        lats = [p[1][0] for p in geo_pts]
        lons = [p[1][1] for p in geo_pts]
        min_lat, max_lat = min(lats), max(lats)
        min_lon, max_lon = min(lons), max(lons)
        cos_lat = math.cos(math.radians((min_lat + max_lat) / 2.0)) or 1.0
        raw_xy = [((lon - min_lon) * cos_lat, max_lat - lat) for (_, (lat, lon)) in geo_pts]
        max_rx = max(x for x, _ in raw_xy) or 1e-4
        max_ry = max(y for _, y in raw_xy) or 1e-4
        # Preserve geography without collapsing pure E-W or N-S corridors into flat lines
        eff_rx = max(max_rx, max_ry * 0.42)
        eff_ry = max(max_ry, max_rx * 0.42)
        W, H = 432.0, 90.0
        ox = 64.0 + (W - (max_rx / eff_rx) * W) * 0.5
        oy = 40.0 + (H - (max_ry / eff_ry) * H) * 0.5
        xy_pts = [
            (
                geo_pts[i][0],
                round(ox + (rx / eff_rx) * W, 1),
                round(oy + (ry / eff_ry) * H, 1),
            )
            for i, (rx, ry) in enumerate(raw_xy)
        ]
        # Smooth path string along actual lat/lon corridor
        path_cmds = [f"M {xy_pts[0][1]} {xy_pts[0][2]}"]
        for i in range(1, len(xy_pts)):
            path_cmds.append(f"L {xy_pts[i][1]} {xy_pts[i][2]}")
        path_d = " ".join(path_cmds)

        # Pick non-overlapping label indices: endpoints + evenly spaced major interior stops
        lbl_idxs = [0, len(xy_pts) - 1]
        interior = []
        for idx in range(1, len(xy_pts) - 1):
            _, x, y = xy_pts[idx]
            if all(math.hypot(x - xy_pts[k][1], y - xy_pts[k][2]) >= 66.0 for k in lbl_idxs + interior):
                interior.append(idx)
                if len(interior) >= 3:
                    break
        lbl_set = set(lbl_idxs + interior)

        svg_parts = [
            '<g opacity="0.26" stroke="var(--amber-ink,#6b4610)" stroke-width="0.7" stroke-dasharray="3 4">',
            '<line x1="24" y1="54" x2="536" y2="54"/><line x1="24" y1="98" x2="536" y2="98"/>',
            '<line x1="150" y1="30" x2="150" y2="146"/><line x1="280" y1="30" x2="280" y2="146"/><line x1="410" y1="30" x2="410" y2="146"/>',
            '</g>',
            f'<text x="14" y="19" font-size="10" font-weight="700" letter-spacing="0.9" fill="var(--amber-ink,#6b4610)">CORRIDOR MAP · {esc(d_origin.upper())} → {esc(d_destination.upper())}</text>',
            (f'<text x="514" y="19" text-anchor="end" font-size="10" font-weight="700" fill="var(--maroon,#a13b2e)">~{round(dist_km)} KM</text>' if dist_km else ''),
            '<text x="542" y="19" text-anchor="end" font-size="9.5" font-weight="700" fill="var(--ink-dim,#5e5645)">N ▲</text>',
            f'<path d="{path_d}" fill="none" stroke="var(--amber-soft,#f6e7c6)" stroke-width="7.5" stroke-linecap="round" stroke-linejoin="round"/>',
            f'<path d="{path_d}" fill="none" stroke="var(--amber,#b8791f)" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>',
            f'<path d="{path_d}" class="bj-geo-flow" fill="none" stroke="var(--surface,#fffcf4)" stroke-width="1.5" stroke-dasharray="5 9" stroke-linecap="round" opacity="0.65"/>',
        ]
        placed_boxes = []
        for idx, (lbl, x, y) in enumerate(xy_pts):
            is_end = (idx == 0 or idx == len(xy_pts) - 1)
            fill = "var(--amber,#b8791f)" if idx == 0 else ("var(--maroon,#a13b2e)" if idx == len(xy_pts) - 1 else "var(--surface,#fffcf4)")
            r = 5.5 if is_end else (4.0 if idx in lbl_set else 2.5)
            sw = 2 if (is_end or idx in lbl_set) else 1.3
            svg_parts.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="var(--amber-ink,#6b4610)" stroke-width="{sw}"/>')
            if idx in lbl_set:
                short_l = _short_map_label(lbl, 14)
                anchor = "start" if x < 98 else ("end" if x > 462 else "middle")
                # Try placing below first unless close to bottom edge or colliding with existing label box
                cand_ys = [y + 16, y - 10] if y < 114 else [y - 10, y + 16]
                ly = cand_ys[0]
                for ty in cand_ys:
                    if 36 <= ty <= 156 and not any(abs(ty - by) < 13 and abs(x - bx) < 78 for bx, by in placed_boxes):
                        ly = ty
                        break
                placed_boxes.append((x, ly))
                svg_parts.append(
                    f'<text x="{x}" y="{ly}" text-anchor="{anchor}" font-size="10.5" font-weight="{"700" if is_end else "600"}" fill="var(--ink,#211c16)">{esc(short_l)}</text>'
                )
        corridor_svg = (
            '<svg viewBox="0 0 560 164" role="img" aria-label="Geo-mapped West Bengal bus corridor">'
            + "".join(svg_parts)
            + "</svg>"
        )
        cap_en = f"Geo-mapped {d_origin} to {d_destination} bus corridor" + (f" (~{round(dist_km)} km by road)" if dist_km else "") + " &amp; key halts"
        cap_bn = f"{bn_place(d_origin)} থেকে {bn_place(d_destination)} ভৌগোলিক বাস রুট ও প্রধান স্টপেজ"
    else:
        nodes = [d_origin]
        for s in (major_stops or [])[:2]:
            if s and s not in nodes and s != d_destination:
                nodes.append(s)
        if d_destination and d_destination != d_origin:
            nodes.append(d_destination)
        n_len = len(nodes)
        pts_x = [280] if n_len == 1 else [82 + round(i * (396 / (n_len - 1))) for i in range(n_len)]
        svg_nodes = []
        if len(pts_x) >= 2:
            svg_nodes.append(
                f'<line x1="{pts_x[0]}" y1="48" x2="{pts_x[-1]}" y2="48" '
                'stroke="var(--amber,#b8791f)" stroke-width="3" stroke-dasharray="6 5" opacity="0.72"/>'
            )
        for idx, (x, lbl) in enumerate(zip(pts_x, nodes)):
            is_end = (idx == 0 or idx == len(pts_x) - 1)
            fill = "var(--amber,#b8791f)" if idx == 0 else ("var(--maroon,#a13b2e)" if idx == len(pts_x) - 1 else "var(--surface,#fffcf4)")
            lines = _svg_stop_lines(lbl, 15)
            tspans = "".join(
                f'<tspan x="{x}" dy="{"0" if i == 0 else "13"}">{esc(ln)}</tspan>'
                for i, ln in enumerate(lines)
            )
            svg_nodes.append(
                f'<circle cx="{x}" cy="48" r="{6 if is_end else 4.5}" fill="{fill}" stroke="var(--amber-ink,#6b4610)" stroke-width="2"/>'
                f'<text x="{x}" y="72" text-anchor="middle" font-size="10.5" font-weight="{"700" if is_end else "600"}" fill="var(--ink,#211c16)">{tspans}</text>'
            )
        corridor_svg = (
            '<svg viewBox="0 0 560 112" role="img" aria-label="Route corridor schematic">'
            f'<text x="14" y="20" font-size="10.5" font-weight="700" letter-spacing="1" fill="var(--amber-ink,#6b4610)">ROUTE CORRIDOR · {esc(d_origin.upper())} → {esc(d_destination.upper())}</text>'
            + "".join(svg_nodes)
            + "</svg>"
        )
        cap_en = f"{d_origin} to {d_destination} highway corridor &amp; key halts"
        cap_bn = f"{bn_place(d_origin)} থেকে {bn_place(d_destination)} বাস রুট ও প্রধান স্টপেজ"
    if poster:
        return (
            '<figure class="bj-route-visual">'
            '<div class="bj-rv-grid has-photo">'
            f'<div class="bj-rv-photo"><img src="../img/places/{esc(poster)}" alt="{esc(d_origin)} to {esc(d_destination)} bus corridor" width="480" height="270" loading="lazy" decoding="async"></div>'
            f'<div class="bj-rv-svg">{corridor_svg}</div>'
            '</div>'
            f'<figcaption class="bj-rv-cap"><span class="label-en">{cap_en}</span><span class="label-bn">{cap_bn}</span></figcaption>'
            '</figure>'
        )
    return (
        '<figure class="bj-route-visual">'
        f'<div class="bj-rv-svg">{corridor_svg}</div>'
        f'<figcaption class="bj-rv-cap"><span class="label-en">{cap_en}</span><span class="label-bn">{cap_bn}</span></figcaption>'
        '</figure>'
    )


_SVG_BLOCK_RE = re.compile(r"<svg\b([^>]*)>(.*?)</svg>", re.S)
_SVG_VB_RE = re.compile(r'\bviewBox="([^"]+)"')


def dedupe_repeated_svgs(html, min_count=3):
    """Collapse repeated identical inline SVG icons into one hidden <symbol> sprite."""
    if not html or 'id="bj-svg-sprite"' in html:
        return html
    matches = []
    counts = {}
    for m in _SVG_BLOCK_RE.finditer(html):
        attrs, inner = m.group(1), m.group(2).strip()
        vb_m = _SVG_VB_RE.search(attrs)
        if not vb_m or not inner or len(inner) < 20 or " id=" in attrs:
            continue
        if any(t in inner for t in ("<use", "<defs", "<linearGradient", "<radialGradient", "<clipPath", "<style", "<animate", " id=")):
            continue
        key = (vb_m.group(1), inner)
        counts[key] = counts.get(key, 0) + 1
        matches.append((m.start(), m.end(), attrs, key))
    hot = {}
    for k, c in counts.items():
        if c >= min_count and (c - 1) * (len(k[1]) - 22) > 40:
            hot[k] = len(hot) + 1
    if not hot:
        return html
    out = []
    last = 0
    for start, end, attrs, key in matches:
        idx = hot.get(key)
        if not idx:
            continue
        out.append(html[last:start])
        out.append(f'<svg{attrs}><use href="#bj-ic{idx}"/></svg>')
        last = end
    out.append(html[last:])
    symbols = "".join(
        f'<symbol id="bj-ic{idx}" viewBox="{vb}">{inner}</symbol>'
        for (vb, inner), idx in hot.items()
    )
    sprite = f'<svg id="bj-svg-sprite" aria-hidden="true" style="position:absolute;width:0;height:0;overflow:hidden"><defs>{symbols}</defs></svg>'
    res = "".join(out)
    m_body = re.search(r"<body\b[^>]*>", res)
    if m_body:
        pos = m_body.end()
        return res[:pos] + "\n" + sprite + res[pos:]
    idx = res.find("</body>")
    return (res[:idx] + sprite + "\n" + res[idx:]) if idx != -1 else (res + sprite)


def shell(title, description, canonical, body, schema="", robots=None, og_img=None):
    robots_tag = f'\n<meta name="robots" content="{esc(robots)}">' if robots else ""
    og_image_url = og_img or f"{BASE}/og-image.png"
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">{robots_tag}
<link rel="canonical" href="{esc(canonical)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{esc(canonical)}">
<meta property="og:image" content="{esc(og_image_url)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(description)}">
<meta name="twitter:image" content="{esc(og_image_url)}">
<meta name="theme-color" content="#b8791f">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="icon" type="image/png" sizes="48x48" href="/favicon.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png" />
<link rel="stylesheet" href="../css/seo.bundle.css">
{schema}
</head>
<body>
{header_html()}
<main class="container seo-main" style="padding-top:18px;padding-bottom:48px;max-width:860px">
{body}
</main>
{footer_html("../")}
<script defer src="../js/seo.bundle.js"></script>
</body>
</html>"""
    return dedupe_repeated_svgs(html)


def jsonld(payload):
    return (
        '<script type="application/ld+json">'
        + json.dumps(payload, ensure_ascii=False)
        + "</script>"
    )


def faq_schema(faqs):
    return jsonld({
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": question,
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": answer,
                },
            }
            for question, answer in faqs
        ],
    })


def breadcrumb_schema(items):
    return jsonld({
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": index,
                "name": name,
                "item": (
                    path
                    if path.startswith("http")
                    else f"{BASE}{path}"
                ),
            }
            for index, (name, path) in enumerate(items, 1)
        ],
    })


def website_schema():
    return jsonld({
        "@context": "https://schema.org",
        "@type": "WebSite",
        "@id": f"{BASE}/#website",
        "name": SITE_NAME,
        "alternateName": ["Bus Jatri", "BusJatri.in", "বাসযাত্রী", "বাস যাত্রী"],
        "url": f"{BASE}/",
    })


def webpage_schema(title, description, canonical, is_route=True):
    return jsonld({
        "@context": "https://schema.org",
        "@type": "WebPage",
        "url": canonical,
        "name": title,
        "description": description,
        "isPartOf": {"@id": f"{BASE}/#website"},
        "publisher": {
            "@type": "Organization",
            "@id": f"{BASE}/#organization",
            "name": SITE_NAME,
            "alternateName": ["Bus Jatri", "বাসযাত্রী"],
            "url": f"{BASE}/",
            "logo": f"{BASE}/og-image.png",
        },
        "speakable": {
            "@type": "SpeakableSpecification",
            "cssSelector": [".seo-voice-ans", ".bj-summary-card", ".bj-faq"] if is_route else [".op-voice-ans", ".op-faq"],
        },
    })


def bustrip_schema(origin, destination, buses, limit=5):
    """Emit Schema.org BusTrip ItemList for top scheduled services on the route."""
    trips = []
    for b in buses:
        dep = clean_text(b.get("departure_time"))
        if not dep or parse_time(dep) is None:
            continue
        name = clean_text(b.get("bus_name")) or f"{origin} to {destination} Bus"
        op = clean_text(b.get("operator"))
        reg = clean_text(b.get("reg_no"))
        trip = {
            "@type": "BusTrip",
            "name": name,
            "departureBusStop": {"@type": "BusStation", "name": origin},
            "arrivalBusStop": {"@type": "BusStation", "name": destination},
            "departureTime": dep,
        }
        arr = clean_text(b.get("arrival_time"))
        if arr and parse_time(arr) is not None and not b.get("is_estimated_arrival"):
            trip["arrivalTime"] = arr
        if op and op not in ("—", "-"):
            trip["provider"] = {"@type": "Organization", "name": op}
        if reg:
            trip["identifier"] = reg
        trips.append(trip)
        if len(trips) >= limit:
            break
    if not trips:
        return ""
    return jsonld({
        "@context": "https://schema.org",
        "@type": "ItemList",
        "itemListElement": [
            {"@type": "ListItem", "position": idx, "item": t}
            for idx, t in enumerate(trips, 1)
        ],
    })


# ------------------------------------------------------------
# ROUTE DATA
# ------------------------------------------------------------

def _svc_first_last(times):
    if not times:
        return None, None
    has_daytime = any(t >= 240 for t in times)
    key = (lambda t: (t + 1440) if (has_daytime and t < 240) else t)
    return min(times, key=key), max(times, key=key)


def route_stats(buses, dist_km=None):
    times = [
        parse_time(bus.get("departure_time"))
        for bus in buses
    ]
    times = [time for time in times if time is not None]

    first, last = _svc_first_last(times)

    durations = [
        calculate_duration(bus, dist_km=dist_km)
        for bus in buses
    ]
    durations = [
        value for value in durations
        if value is not None
    ]

    median_duration = None

    if durations:
        durations.sort()
        median_duration = durations[len(durations) // 2]

    operators = sorted({
        operator_name(bus)
        for bus in buses
        if operator_name(bus)
    })

    return {
        "first": first,
        "last": last,
        "duration": median_duration,
        "operators": operators,
    }


def stoppage_summary(buses):
    counter = Counter()

    for bus in buses:
        seen = set()

        for stop in bus_stops(bus):
            if stop in seen:
                continue

            seen.add(stop)
            counter[stop] += 1

    if not counter:
        return []

    threshold = max(2, len(buses) // 3)

    return [
        name
        for name, count in counter.most_common(12)
        if count >= threshold
    ][:8]


# ------------------------------------------------------------
# ROUTE VISUAL
# ------------------------------------------------------------

def route_stops_html(buses, origin=None, destination=None):
    sequences = []
    for bus in buses:
        stops = bus_stops(bus)
        if stops:
            sequences.append(stops)
    if not sequences:
        return ""
    from collections import Counter as _C
    sc = _C(tuple(s) for s in sequences)

    def _hit(stop, place):
        if not place:
            return False
        a, b = slug(stop), slug(place)
        return a == b or b in a

    def _best(seq):
        # Prefer a sequence that can be trimmed to origin -> destination
        oi = di = None
        if origin:
            for i, st in enumerate(seq):
                if _hit(st, origin):
                    oi = i
                    break
        if destination:
            for i in range(len(seq) - 1, -1, -1):
                if _hit(seq[i], destination):
                    di = i
                    break
        if oi is not None and di is not None and di > oi:
            return 3, list(seq[oi:di + 1])
        if (not origin or _hit(seq[0], origin)) and (not destination or _hit(seq[-1], destination)):
            return 2, list(seq)
        return 0, None

    best = None  # (score, count, seq)
    for seq, count in sc.most_common():
        score, cand = _best(seq)
        if score == 0:
            continue
        if best is None or score > best[0] or (score == best[0] and count > best[1]):
            best = (score, count, cand)
    if best is None:
        return ""
    sequence = best[2]
    if len(sequence) < 2:
        return ""
    # Show origin + destination always: first 8 stops, gap marker, last 2 stops
    if len(sequence) > 10:
        shown = sequence[:8] + [None] + sequence[-2:]
    else:
        shown = list(sequence)
    dots = ""
    for i, stop in enumerate(shown):
        if stop is None:
            dots += '<div class="rm-gap" aria-hidden="true">⋯</div>'
            continue
        end_cls = " end" if i in (0, len(shown)-1) else ""
        dots += f'<div class="rm-stop{end_cls}"><div class="rm-dot"></div><div class="rm-name">{esc(stop)}</div></div>'
    more = '<div class="rm-more">▸ full timetable below</div>' if len(sequence) > 10 else ""
    return f"""<section class="seo-section">
  <h2 class="section-title">Route Map</h2>
  <div class="routemap">
    <div class="rm-track"><div class="rm-line"></div><div class="rm-stops">{dots}</div></div>
    {more}
  </div>
</section>"""


def bus_card(bus, dist_km=None):
    name = clean_text(bus.get("bus_name")) or "Bus service"
    dep = format_time(parse_time(bus.get("departure_time")))
    arr = format_time(parse_time(bus.get("arrival_time")))
    operator = operator_name(bus)
    stops = total_stops(bus)
    duration = calculate_duration(bus, dist_km=dist_km)
    bid = bus.get("id") or ""
    bt_raw = f"{bus.get('bus_type') or ''} {operator or ''} {name}".lower()
    is_govt = any(k in bt_raw for k in ("gov", "sbstc", "nbstc", "wbtc", "cstc"))
    kind_cls = "bj-c-govt" if is_govt else "bj-c-pvt"
    ctag = (
        '<span class="bj-ctag bj-ctag-govt"><span class="label-en">Govt</span><span class="label-bn">সরকারি</span></span>'
        if is_govt
        else '<span class="bj-ctag bj-ctag-pvt"><span class="label-en">Pvt</span><span class="label-bn">বেসরকারি</span></span>'
    )
    if name.lower() in ("bus service", "private", "sbstc", "nbstc", "wbtc") and operator and operator.lower() not in ("private", "government"):
        op_line = esc(operator)
    else:
        op_line = esc(name)
    r_from = clean_text(bus.get("_orig_origin") or bus.get("origin"))
    r_to = clean_text(bus.get("_orig_dest") or bus.get("destination"))
    route_sub = (
        f'<span class="label-en">{esc(r_from)} <span class="rarr">→</span> {esc(r_to)}</span>'
        f'<span class="label-bn">{esc(bn_place(r_from))} <span class="rarr">→</span> {esc(bn_place(r_to))}</span>'
    ) if (r_from and r_to) else ""
    clock = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>'
    board_stop = clean_text(bus.get("origin"))
    if dep == "—":
        _op_bt = f"{bus.get('operator') or ''} {bus.get('bus_type') or ''}".lower()
        _city = (
            "wbtc" in _op_bt
            or "cstc" in _op_bt
            or "mini bus" in _op_bt
            or "city" in _op_bt
            or bool(re.match(r"^(?:[A-Za-z]{1,4}[-\s/]*)?\d{1,3}(?:[A-Za-z]|/[A-Za-z0-9]+)?$", name))
        )
        _label_en = "Freq." if _city else "Time N/A"
        _label_bn = "নিয়মিত" if _city else "সময় নেই"
        dep_html = f'{clock}<div class="depcol"><span class="no-time"><span class="label-en">{_label_en}</span><span class="label-bn">{_label_bn}</span></span></div>'
    else:
        sane_arr = (arr != "—") and (duration is not None or not dist_km or dist_km <= 20)
        if bus.get("_segment") and board_stop:
            small = f'<small><span class="label-en">@ {esc(board_stop)}</span><span class="label-bn">@ {esc(bn_place(board_stop))}</span></small>'
        elif board_stop:
            small = f'<small><span class="label-en">{esc(board_stop)}</span><span class="label-bn">{esc(bn_place(board_stop))}</span></small>'
        elif sane_arr:
            small = f'<small><span class="label-en">{esc(arr)} arr</span><span class="label-bn">{bn_time(arr)}</span></small>'
        else:
            small = ""
        dep_html = f'{clock}<div class="depcol"><span class="dep-t"><span class="label-en">{esc(dep)}</span><span class="label-bn">{bn_time(dep)}</span></span>{small}</div>'
    link = ""
    row_attr = ""
    if bid:
        link = f'<a class="bd-link" href="../#/bus/{esc(bid)}" aria-label="View full timetable for {esc(name)}"><span class="label-en">Details ›</span><span class="label-bn">বিস্তারিত ›</span></a>'
        row_attr = f' onclick="location.href=\'../#/bus/{esc(bid)}\'" style="cursor:pointer"'
    return f"""<div class="bus-row bj-c {kind_cls}"{row_attr}>
  {ctag}
  <div class="dep">{dep_html}</div>
  <div class="bmid">
    <div class="op" data-lang-static="en">{op_line}</div>
    <div class="broute-sub">{route_sub}</div>
  </div>
  <div class="bright">{link}<span class="bchev" aria-hidden="true">›</span></div>
</div>"""


def _board_data(origin, destination):
    """Collect timed departures for board tabs: origin + destination."""
    import json as _j
    tabs = {}
    for place in [origin, destination]:
        key = place.lower()
        if key in tabs:
            continue
        deps = []
        for bus in BUSES:
            bt = clean_text(bus.get("origin", ""))
            if key in bt.lower():
                t = parse_time(bus.get("departure_time"))
                if t is not None:
                    deps.append({
                        "t": t,
                        "n": clean_text(bus.get("bus_name")) or "Bus",
                        "d": clean_text(bus.get("destination")) or "",
                    })
        deps.sort(key=lambda x: x["t"])
        tabs[place] = deps[:12]
    return _j.dumps(tabs, ensure_ascii=False)


def generate_route_page(origin, destination, buses, robots=None):
    filename = f"{slug(origin)}-to-{slug(destination)}.html"
    # display-only labels (URL above stays on the raw slug)
    d_origin = disp_place(origin, destination)
    d_destination = disp_place(destination, origin)
    bn_orig = bn_place(d_origin)
    bn_dest = bn_place(d_destination)
    route_bn = f"{bn_orig} থেকে {bn_dest}"

    # Calibrate route distance first so route_stats rejects >68 km/h arrival artifacts
    _first_st = next(([s.get("name") if isinstance(s, dict) else str(s) for s in (b.get("stoppages") or [])] for b in (buses or []) if len(b.get("stoppages") or []) >= 2), [])
    co, cd = resolve_od_coords(origin, destination, _first_st)
    od_km = round(haversine_km(co[0], co[1], cd[0], cd[1]) * 1.25, 1) if (co and cd) else None

    seq = None
    cand_dists = []
    for b in (buses or []):
        st = b.get("stoppages") or []
        if len(st) >= 2:
            s_names = [s.get("name") if isinstance(s, dict) else str(s) for s in st]
            if seq is None:
                seq = s_names
            d_cand = calculate_route_distance(s_names, origin, destination)
            if d_cand and (not od_km or d_cand >= od_km * 0.9):
                cand_dists.append((d_cand, s_names))

    if cand_dists:
        cand_dists.sort(key=lambda x: x[0])
        dist_km, best_seq = cand_dists[0]
        if best_seq:
            seq = best_seq
    else:
        dist_km = calculate_route_distance(seq or [], origin, destination)

    if od_km:
        if od_km < 10 and dist_km and dist_km > 50 and len(seq or []) >= 5:
            pass  # homonym stand coord (e.g. Barabazar): keep stoppage-chain road distance
        elif not dist_km or dist_km > od_km * 1.32:
            dist_km = round(od_km * 1.1, 1)
        elif dist_km < od_km:
            dist_km = od_km
    if dist_km and dist_km < 5:
        for _b in (buses or []):
            _d0, _a0 = parse_time(_b.get("departure_time")), parse_time(_b.get("arrival_time"))
            if _d0 is not None and _a0 is not None and ((_a0 - _d0) % 1440) > 180:
                dist_km = None  # suppress homonym local distance on a >3h intercity route
                break

    stats = route_stats(buses, dist_km=dist_km)
    first = format_time(stats["first"])
    last = format_time(stats["last"])
    duration = stats["duration"]
    operators = stats["operators"]
    count = len(buses)
    dur_text = fmt_duration(duration) if duration else "—"

    bus_word = "bus" if count == 1 else "buses"
    ops = [o for o in operators if o and o.strip() and o.strip() not in ("—", "-")][:3]

    # High-CTR SEO: exact search query leading, operator/Volvo signal & road distance/duration
    _type_lower = " ".join((b.get("bus_type") or "") for b in buses).lower()
    op_lower = " ".join((b.get("operator") or "") + " " + (b.get("bus_name") or "") for b in buses).lower()
    has_volvo = ("volvo" in op_lower) or ("volvo" in _type_lower)
    has_ac = has_volvo or ("a/c" in _type_lower) or (" ac" in (" " + _type_lower))
    op_tag = ""
    if "sbstc" in op_lower:
        op_tag = "SBSTC, Volvo AC & Pvt" if has_volvo else "SBSTC & Private"
    elif "nbstc" in op_lower:
        op_tag = "NBSTC Rocket & Express" if ("rocket" in op_lower or has_ac) else "NBSTC & Express"
    elif "wbtc" in op_lower or "cstc" in op_lower:
        op_tag = "WBTC AC & Pvt" if has_ac else "WBTC & Private"
    elif has_volvo:
        op_tag = "Volvo AC & Private"
    elif ops:
        op_tag = f"{ops[0]} & Others" if len(ops) > 1 else ops[0]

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

    fare_info = calculate_fare(dist_km) if dist_km else None

    if (not duration or dur_text == "—") and dist_km:
        _est_bt = "AC Express" if (has_ac or "sbstc" in op_lower or "nbstc" in op_lower) else "Ordinary"
        est_mins = calculate_approx_time(dist_km, _est_bt)
        if est_mins:
            dur_text = fmt_duration(est_mins)

    _op_brand = ""
    _op_short = ""
    if "sbstc" in op_lower:
        _op_brand = "SBSTC & Volvo" if has_volvo else "SBSTC & Pvt"
        _op_short = "SBSTC, Volvo" if has_volvo else "SBSTC"
    elif "nbstc" in op_lower:
        _op_brand = "NBSTC & Express"
        _op_short = "NBSTC"
    elif "wbtc" in op_lower or "cstc" in op_lower:
        _op_brand = "WBTC AC & Pvt" if has_ac else "WBTC & Pvt"
        _op_short = "WBTC"
    elif has_volvo:
        _op_brand = "Volvo AC"
        _op_short = "Volvo AC"

    _t_base_full = f"{d_origin} to {d_destination} Bus Time Table"
    _t_base_bt = f"{d_origin} to {d_destination} Bus Time"
    _t_first = f", {first}" if stats["first"] is not None else ""
    _t_cnt = f"{count} Buses{_t_first}" if count > 1 else "Timings & Fare"
    _title_cands = []
    if _op_brand and count > 1:
        _title_cands.append(f"{_t_base_full} ({count} {_op_brand}) | {SITE_NAME}")
        _title_cands.append(f"{_t_base_bt} ({count} {_op_brand}) | {SITE_NAME}")
    if _op_short and count > 1:
        _title_cands.append(f"{_t_base_full} ({count} {_op_short}) | {SITE_NAME}")
        _title_cands.append(f"{_t_base_bt} ({count} {_op_short}) | {SITE_NAME}")
    _title_cands.append(f"{_t_base_full} ({_t_cnt}) | {SITE_NAME}")
    _title_cands.append(f"{_t_base_bt} ({_t_cnt}) | {SITE_NAME}")
    if _op_brand:
        _title_cands.append(f"{_t_base_full}: {_op_brand} | {SITE_NAME}")
        _title_cands.append(f"{_t_base_bt}: {_op_brand} | {SITE_NAME}")
    if _op_short:
        _title_cands.append(f"{_t_base_full} ({_op_short}) | {SITE_NAME}")
        _title_cands.append(f"{_t_base_bt} ({_op_short}) | {SITE_NAME}")
    if count > 1:
        _title_cands.append(f"{_t_base_full} ({count} Buses) | {SITE_NAME}")
        _title_cands.append(f"{_t_base_bt} ({count} Buses) | {SITE_NAME}")
    _title_cands.extend([
        f"{_t_base_full}: Timings & Fare | {SITE_NAME}",
        f"{_t_base_full} | {SITE_NAME}",
        f"{_t_base_bt} | {SITE_NAME}",
    ])
    title = next((c for c in _title_cands if len(c) <= 62), _title_cands[-1])

    _desc_op = f" ({op_tag})" if op_tag else (f" ({', '.join(ops[:2])})" if ops else "")
    _desc_dist = f", ~{dist_km} km (~{dur_text})" if (dist_km and dur_text and dur_text != "—") else (f", ~{dist_km} km" if dist_km else "")
    def _pick_desc(head, tails):
        head = " ".join(str(head or "").split())
        for tail in tails:
            cand = f"{head} {tail}".strip() if tail else head
            if len(cand) <= 148:
                return cand
        return _trim_desc(head, 148)
    if stats["first"] is not None and stats["last"] is not None:
        if count == 1:
            description = _pick_desc(
                f"{d_origin} to {d_destination} bus time table{_desc_op}: 1 bus at {first}{_desc_dist}.",
                ["Stops, fare & return timings.", "Stops & return timings.", "Stops & times."],
            )
        else:
            description = _pick_desc(
                f"{d_origin} to {d_destination} bus time table{_desc_op}: {count} buses, first {first}, last {last}{_desc_dist}.",
                ["Stops, fare & return timings.", "Stops & return timings.", "Stops & times."],
            )
    else:
        _svc_w = "listed service" if count == 1 else "listed services"
        description = _trim_desc(
            f"{d_origin} to {d_destination} bus time table{_desc_op}: {count} {_svc_w}{_desc_dist} with stops & fare on {SITE_NAME}.",
            148,
        )
    canonical = f"{BASE}/bus-time-table/{_clean_url(filename)}"
    major_stops = stoppage_summary(buses)

    faqs = [
        (
            f"What is the first bus from {d_origin} to {d_destination}?",
            f"The first bus departs at {first}." if stats["first"] is not None else "Check the timetable above.",
            f"{bn_orig} থেকে {bn_dest} যাওয়ার প্রথম বাস কখন ছাড়ে?",
            f"{bn_orig} থেকে প্রথম বাস {bn_time(first)}-এ ছাড়ে।" if stats["first"] is not None else "উপরের সময়সূচী দেখুন।",
        ),
        (
            f"What is the last bus from {d_origin} to {d_destination}?",
            f"The last bus departs at {last}." if stats["last"] is not None else "Check the timetable above.",
            f"{bn_orig} থেকে {bn_dest} যাওয়ার শেষ বাস কখন ছাড়ে?",
            f"{bn_orig} থেকে শেষ বাস {bn_time(last)}-এ ছাড়ে।" if stats["last"] is not None else "উপরের সময়সূচী দেখুন।",
        ),
        (
            f"How many buses run from {d_origin} to {d_destination}?",
            f"{count} bus " + ('service is' if count == 1 else 'services are') + " listed on this route.",
            f"{bn_orig} থেকে {bn_dest} মোট কতগুলো বাস চলে?",
            f"এই রুটে মোট {bn_num(count)}টি বাসের সময়সূচী তালিকাভুক্ত রয়েছে।",
        ),
    ]
    if dist_km:
        faqs.append((
            f"What is the distance from {d_origin} to {d_destination} by bus?",
            f"The road distance from {d_origin} to {d_destination} is approximately {dist_km} km.",
            f"বাসে {bn_orig} থেকে {bn_dest}-এর দূরত্ব কত?",
            f"{bn_orig} থেকে {bn_dest}-এর আনুমানিক সড়ক দূরত্ব প্রায় {bn_num(dist_km)} কিমি।",
        ))
    govt_n = sum(1 for b in buses if any(k in ((b.get("bus_type") or "") + " " + (b.get("operator") or "")).lower() for k in ("gov", "sbstc", "nbstc", "wbtc", "cstc")))
    priv_n = max(0, count - govt_n)
    ac_n = sum(1 for b in buses if "ac" in (b.get("bus_type") or "").lower() and "non" not in (b.get("bus_type") or "").lower())
    fare_exp = calculate_fare(dist_km, "Express") if (dist_km and (govt_n > 0 or has_volvo or "express" in op_lower)) else None
    fare_ac = calculate_fare(dist_km, "AC") if (dist_km and (ac_n > 0 or has_ac)) else None
    if fare_info:
        _f_parts_en = [f"Ord {fare_info['label_en']}"]
        _f_parts_bn = [f"সাধারণ {fare_info['label_bn']}"]
        if fare_exp and fare_exp["label_en"] != fare_info["label_en"]:
            _f_parts_en.append(f"Exp {fare_exp['label_en']}")
            _f_parts_bn.append(f"এক্সপ্রেস {fare_exp['label_bn']}")
        if fare_ac:
            _f_parts_en.append(f"AC {fare_ac['label_en']}")
            _f_parts_bn.append(f"এসি {fare_ac['label_bn']}")
        fare_tier_en = " · ".join(_f_parts_en)
        fare_tier_bn = " · ".join(_f_parts_bn)
    else:
        fare_tier_en = "Confirm at stand"
        fare_tier_bn = "কাউন্টারে জানুন"

    if fare_info:
        _faq_f_en = f"Estimated West Bengal stage-carriage fare from {d_origin} to {d_destination} (~{dist_km} km): Ordinary {fare_info['label_en']}"
        _faq_f_bn = f"{bn_orig} থেকে {bn_dest} (~{bn_num(dist_km)} কিমি) বাসের আনুমানিক ভাড়া: সাধারণ বাস {fare_info['label_bn']}"
        if fare_exp:
            _faq_f_en += f", Express/Govt {fare_exp['label_en']}"
            _faq_f_bn += f", এক্সপ্রেস/সরকারি {fare_exp['label_bn']}"
        if fare_ac:
            _faq_f_en += f", AC/Volvo {fare_ac['label_en']}"
            _faq_f_bn += f", এসি/ভলভো {fare_ac['label_bn']}"
        faqs.append((
            f"What is the bus fare from {d_origin} to {d_destination}?",
            _faq_f_en + ".",
            f"{bn_orig} থেকে {bn_dest} বাসের ভাড়া কত?",
            _faq_f_bn + "।",
        ))

    schips = [f'<span class="schip">{svg_icon("bus", 13)} <span class="label-en">{count} bus{"es" if count != 1 else ""}</span><span class="label-bn">{bn_num(count)}টি বাস</span></span>']
    if stats["first"] is not None:
        schips.append(f'<span class="schip hot">{svg_icon("clock", 13)} <span class="label-en">First {esc(first)}</span><span class="label-bn">প্রথম {bn_time(first)}</span></span>')
    if stats["last"] is not None:
        schips.append(f'<span class="schip">{svg_icon("clock", 13)} <span class="label-en">Last {esc(last)}</span><span class="label-bn">শেষ {bn_time(last)}</span></span>')
    if dur_text and dur_text != "—":
        schips.append(f'<span class="schip">{svg_icon("clock", 13)} ~<span class="label-en">{esc(dur_text)}</span><span class="label-bn">{bn_duration(dur_text)}</span></span>')
    if dist_km:
        schips.append(f'<span class="schip">{svg_icon("ruler", 13)} ~<span class="label-en">{dist_km} km</span><span class="label-bn">{bn_num(dist_km)} কিমি</span></span>')
    if fare_info:
        schips.append(f'<span class="schip">{svg_icon("wallet", 13)} <span class="label-en">{esc(fare_info["label_en"])}</span><span class="label-bn">{esc(fare_info["label_bn"])}</span></span>')

    schips_html = "\n    ".join(schips)

    _voice_op = f" ({op_tag})" if op_tag else ""
    _voice_tm = f"First bus departs at {first} and last bus at {last}." if (stats["first"] is not None and stats["last"] is not None) else "Check departure timings below."
    _voice_dur = f" Travel time is ~{dur_text}." if (dur_text and dur_text != "—") else ""
    _voice_en = f"{d_origin} to {d_destination} has {count} daily {bus_word}{_voice_op}. {_voice_tm}{_voice_dur}"
    _voice_tm_bn = f"প্রথম বাস {bn_time(first)}-এ এবং শেষ বাস {bn_time(last)}-এ ছাড়ে।" if (stats["first"] is not None and stats["last"] is not None) else "নিচে সময়সূচি দেখুন।"
    _voice_bn = f"{bn_orig} থেকে {bn_dest} বাসের সময়সূচি (টাইম টেবিল): প্রতিদিন {bn_num(count)}টি বাস চলে। {_voice_tm_bn}"

    hero = f"""<div class="crumbs"><a href="../"><span class="label-en">Home</span><span class="label-bn">হোম</span></a> › <a href="./"><span class="label-en">Bus Timetable</span><span class="label-bn">বাস সময়সূচী</span></a> › <span><span class="label-en">{esc(d_origin)} → {esc(d_destination)}</span><span class="label-bn">{esc(bn_orig)} → {esc(bn_dest)}</span></span></div>
<div class="seo-hero">
  <h1><span class="label-en">{esc(d_origin)} <span class="arr">→</span> {esc(d_destination)}</span><span class="label-bn">{esc(bn_orig)} <span class="arr">→</span> {esc(bn_dest)}</span><span class="h1-sub"><span class="label-en">Bus Timetable, Timings &amp; Fare</span><span class="label-bn">বাসের সময়সূচি, ছাড়ার সময় ও ভাড়া</span></span></h1>
  <div class="stat-chips">
    {schips_html}
  </div>
</div>"""

    _dep_vals = [parse_time(b.get("departure_time")) for b in buses]
    _has_day = any(t is not None and t >= 240 for t in _dep_vals)
    sorted_buses = sorted(
        buses,
        key=lambda b: (lambda t: (0, (t + 1440) if (_has_day and t < 240) else t) if t is not None else (1, 9999))(parse_time(b.get("departure_time"))),
    )
    _page_limit = 20
    _cards_html = []
    for _bi, _b in enumerate(sorted_buses):
        _card = bus_card(_b, dist_km=dist_km)
        if _bi >= _page_limit:
            _card = _card.replace('<div class="bus-row"', '<div class="bus-row bj-extra-row" style="display:none"', 1)
        _cards_html.append(_card)
    _showmore_html = ""
    if len(sorted_buses) > _page_limit:
        _rem = len(sorted_buses) - _page_limit
        _showmore_html = (
            f'<div class="bj-showmore-wrap" id="bjRouteMoreWrap">'
            f'<button type="button" class="bj-showmore-btn" id="bjRouteMoreBtn">'
            f'<span class="label-en">Show 20 more ({_rem} remaining)</span>'
            f'<span class="label-bn">আরও ২০টি বাস দেখুন (বাকি {bn_num(_rem)}টি)</span>'
            f'</button>'
            f'<span class="bj-showmore-meta"><span class="label-en">Showing {min(_page_limit, len(sorted_buses))} of {len(sorted_buses)}</span>'
            f'<span class="label-bn">দেখানো হচ্ছে {bn_num(min(_page_limit, len(sorted_buses)))} / {bn_num(len(sorted_buses))}</span></span>'
            f'</div>'
            f'<script>(function(){{var btn=document.getElementById("bjRouteMoreBtn"),wrap=document.getElementById("bjRouteMoreWrap");'
            f'if(!btn||!wrap)return;var step=20;btn.addEventListener("click",function(){{'
            f'var hidden=document.querySelectorAll(".seo-section .bus-row.bj-extra-row");'
            f'var shown=0;for(var i=0;i<hidden.length&&i<step;i++){{hidden[i].style.display="";hidden[i].classList.remove("bj-extra-row");shown++;}}'
            f'var left=document.querySelectorAll(".seo-section .bus-row.bj-extra-row").length;'
            f'var total=document.querySelectorAll(".seo-section .bus-row").length,vis=total-left;'
            f'if(!left){{wrap.remove();return;}}'
            f'var bEn=btn.querySelector(".label-en"),bBn=btn.querySelector(".label-bn");'
            f'if(bEn)bEn.textContent="Show 20 more ("+left+" remaining)";'
            f'if(bBn)bBn.textContent="আরও ২০টি বাস দেখুন (বাকি "+String(left).replace(/[0-9]/g,function(d){{return"০১২৩৪৫৬৭৮৯"[+d]}})+"টি)";'
            f'var mEn=wrap.querySelector(".bj-showmore-meta .label-en"),mBn=wrap.querySelector(".bj-showmore-meta .label-bn");'
            f'if(mEn)mEn.textContent="Showing "+vis+" of "+total;'
            f'if(mBn)mBn.textContent="দেখানো হচ্ছে "+String(vis).replace(/[0-9]/g,function(d){{return"০১২৩৪৫৬৭৮৯"[+d]}})+" / "+String(total).replace(/[0-9]/g,function(d){{return"০১২৩৪৫৬৭৮৯"[+d]}});'
            f'}});}})();</script>'
        )
    timetable = f"""<section class="seo-section">
  <h2 class="section-title"><span class="label-en">Scheduled Departures</span><span class="label-bn">আজকের বাস সময়সূচী</span></h2>
  {''.join(_cards_html)}
  {_showmore_html}
</section>"""

    route_section = ""  # horizontal "Route Map" removed (2026-10-07) - stoppages are listed below

    major_section = ""
    # Option 1: Vertical Route Timeline Dropdown
    timeline_stops = None
    if seq and len(seq) >= 2:
        oi, di = None, None
        for i, stp in enumerate(seq):
            if _hit(stp, origin):
                oi = i
                break
        for i in range(len(seq) - 1, -1, -1):
            if _hit(seq[i], destination):
                di = i
                break
        if oi is not None and di is not None and di > oi:
            timeline_stops = seq[oi:di + 1]
        else:
            timeline_stops = list(seq)
            if timeline_stops and not _hit(timeline_stops[0], origin):
                timeline_stops.insert(0, d_origin)
            if timeline_stops and not _hit(timeline_stops[-1], destination):
                timeline_stops.append(d_destination)
    elif major_stops:
        clean_maj = [s for s in major_stops if s and not _hit(s, origin) and not _hit(s, destination)]
        if clean_maj:
            timeline_stops = [d_origin] + clean_maj + [d_destination]

    if timeline_stops and len(timeline_stops) >= 2:
        st_count = len(timeline_stops)
        bn_st_count = bn_num(st_count)
        items = []
        for idx, stp in enumerate(timeline_stops):
            s_esc = esc(stp)
            s_bn = esc(bn_place(stp))
            if idx == 0:
                items.append(f'<li class="start"><span class="t-dot"></span><span class="t-name"><span class="label-en">{s_esc}</span><span class="label-bn">{s_bn}</span></span><span class="t-badge"><span class="label-en">Origin</span><span class="label-bn">প্রস্থান</span></span></li>')
            elif idx == st_count - 1:
                items.append(f'<li class="end"><span class="t-dot"></span><span class="t-name"><span class="label-en">{s_esc}</span><span class="label-bn">{s_bn}</span></span><span class="t-badge"><span class="label-en">Destination</span><span class="label-bn">গন্তব্য</span></span></li>')
            else:
                items.append(f'<li><span class="t-dot"></span><span class="t-name"><span class="label-en">{s_esc}</span><span class="label-bn">{s_bn}</span></span></li>')

        timeline_li = "\n        ".join(items)
        major_section = f"""<section class="seo-section via-section">
  <details class="via-dropdown">
    <summary class="via-summary">
      <div class="via-summary-left">
        <span class="via-icon">{svg_icon("map-pin", 16)}</span>
        <div class="via-title-wrap">
          <span class="label-en">Via Stoppages ({st_count} stops)</span>
          <span class="label-bn">ভায়া স্টপেজসমূহ ({bn_st_count}টি স্টপ)</span>
        </div>
      </div>
      <span class="via-arrow">▼</span>
    </summary>
    <div class="via-body">
      <ol class="via-timeline">
        {timeline_li}
      </ol>
    </div>
  </details>
</section>"""

    faq_html = "".join(
        f'<details{" open" if i==0 else ""}><summary><span class="label-en">{esc(q_en)}</span><span class="label-bn">{esc(q_bn)}</span></summary><div class="fa-body"><span class="label-en">{esc(a_en)}</span><span class="label-bn">{esc(a_bn)}</span></div></details>'
        for i, (q_en, a_en, q_bn, a_bn) in enumerate(faqs)
    )
    faq_section = f"""<section class="seo-section">
  <h2 class="section-title"><span class="label-en">Frequently Asked Questions</span><span class="label-bn">সাধারণ প্রশ্নোত্তর (FAQ)</span></h2>
  {faq_html}
</section>"""

    related = [(o, t) for (o, t) in route_meta if o == origin and t != destination]
    related = sorted(related, key=lambda p: -len(route_meta[p]))[:8]
    related_section = ""
    if related:
        links = "".join(
            f'<a class="rel-chip" href="{slug(o)}-to-{slug(t)}"' + (' rel="nofollow"' if len(route_meta[(o, t)]) <= 1 else '') + f'><span class="label-en">{esc(o)} → {esc(t)}</span><span class="label-bn">{esc(bn_place(o))} → {esc(bn_place(t))}</span></a>'
            for o, t in related
        )
        related_section = f"""<section class="seo-section">
  <h2 class="section-title"><span class="label-en">More Routes from {esc(d_origin)}</span><span class="label-bn">{esc(bn_orig)} থেকে অন্যান্য রুট</span></h2>
  <div class="chip-row">{links}</div>
</section>"""

    reverse_section = ""
    if (destination, origin) in route_meta:
        rev_count = len(route_meta[(destination, origin)])
        rev_bus_word = "bus" if rev_count == 1 else "buses"
        rev_file = f"{slug(destination)}-to-{slug(origin)}"
        reverse_section = (
            f'<div class="bj-rev-strip">'
            f'<span class="bj-rev-strip-l">{svg_icon("refresh", 13)} <span class="label-en">Return: {esc(d_destination)} → {esc(d_origin)} ({rev_count} {rev_bus_word})</span>'
            f'<span class="label-bn">ফেরার বাস: {esc(bn_dest)} → {esc(bn_orig)} ({bn_num(rev_count)}টি)</span></span>'
            f'<a class="bj-rev-strip-a" href="{rev_file}">'
            f'<span class="label-en">Return Timetable &rarr;</span><span class="label-bn">সময়সূচী দেখুন &rarr;</span></a></div>'
        )

    about_route_section = generate_about_route_html(
        d_origin, d_destination, sorted_buses, seq, fare_info=fare_info, dist_km=dist_km, dur_text=dur_text
    )

    mix_en = f"{govt_n} Govt · {priv_n} Private" + (f" ({ac_n} AC)" if ac_n else "")
    mix_bn = f"{bn_num(govt_n)}টি সরকারি · {bn_num(priv_n)}টি প্রাইভেট" + (f" ({bn_num(ac_n)}টি এসি)" if ac_n else "")
    fare_en = fare_tier_en
    fare_bn = fare_tier_bn
    time_span_en = f"{first} – {last}" if stats["first"] is not None else "Check list below"
    time_span_bn = f"{bn_time(first)} – {bn_time(last)}" if stats["first"] is not None else "নিচে তালিকা দেখুন"
    dist_dur_en = f"~{dur_text}" + (f" · ~{dist_km} km" if dist_km else "")
    dist_dur_bn = f"~{bn_duration(dur_text)}" + (f" · ~{bn_num(dist_km)} কিমি" if dist_km else "")
    stands_en = ", ".join(major_stops[:4]) if major_stops else f"{d_origin} – {d_destination}"
    stands_bn = ", ".join(bn_place(s) for s in major_stops[:4]) if major_stops else f"{bn_orig} – {bn_dest}"
    def _op_times(pred_fn):
        sub = [b for b in sorted_buses if pred_fn(b)]
        if len(sub) < 2:
            return None
        ts = [parse_time(b.get("departure_time")) for b in sub]
        ts = [t for t in ts if t is not None]
        if ts:
            _f0, _l0 = _svc_first_last(ts)
            return len(sub), format_time(_f0), format_time(_l0)
        return len(sub), None, None

    _sb_st = _op_times(lambda b: "sbstc" in ((b.get("source") or "") + " " + (b.get("bus_type") or "") + " " + (b.get("operator") or "")).lower())
    _nb_st = _op_times(lambda b: "nbstc" in ((b.get("source") or "") + " " + (b.get("bus_type") or "") + " " + (b.get("operator") or "")).lower())
    _wb_st = _op_times(lambda b: any(k in ((b.get("source") or "") + " " + (b.get("bus_type") or "") + " " + (b.get("operator") or "")).lower() for k in ("wbtc", "cstc")))
    _mix_pills = []
    for _lbl, _st, _bn_lbl in (("SBSTC", _sb_st, "SBSTC"), ("NBSTC", _nb_st, "NBSTC"), ("WBTC", _wb_st, "WBTC")):
        if _st:
            _n, _f0, _l0 = _st
            _span_en = f" · {_f0}–{_l0}" if _f0 else ""
            _span_bn = f" · {bn_time(_f0)}–{bn_time(_l0)}" if _f0 else ""
            _mix_pills.append(
                f'<span class="bj-op-pill"><b>{_lbl} ({_n})</b> <span class="label-en">{_span_en}</span><span class="label-bn">{_span_bn}</span></span>'
            )
    if priv_n >= 2 and _mix_pills:
        _mix_pills.append(
            f'<span class="bj-op-pill"><span class="label-en"><b>Pvt ({priv_n})</b></span><span class="label-bn"><b>বেসরকারি ({bn_num(priv_n)})</b></span></span>'
        )
    _mix_strip = f'<div class="bj-sum-split">{"".join(_mix_pills)}</div>' if _mix_pills else ""

    summary_card = f"""<section class="bj-summary-card" aria-label="Route Quick Summary">
  <div class="bj-sum-head">
    <span><span class="label-en">Route Quick Summary</span><span class="label-bn">এক নজরে রুট তথ্য</span></span>
    <span><span class="label-en">{mix_en}</span><span class="label-bn">{mix_bn}</span></span>
  </div>
  <p class="bj-voice-note"><span class="label-en">{esc(_voice_en)}</span><span class="label-bn">{esc(_voice_bn)}</span></p>
  <div class="bj-sum-grid">
    <div class="bj-sum-item"><div class="bj-sum-k"><span class="label-en">First – Last Bus</span><span class="label-bn">প্রথম ও শেষ বাস</span></div><div class="bj-sum-v"><span class="label-en">{esc(time_span_en)}</span><span class="label-bn">{time_span_bn}</span></div></div>
    <div class="bj-sum-item"><div class="bj-sum-k"><span class="label-en">Duration &amp; Distance</span><span class="label-bn">সময় ও দূরত্ব</span></div><div class="bj-sum-v"><span class="label-en">{esc(dist_dur_en)}</span><span class="label-bn">{dist_dur_bn}</span></div></div>
    <div class="bj-sum-item"><div class="bj-sum-k"><span class="label-en">Est. Bus Fare</span><span class="label-bn">আনুমানিক ভাড়া</span></div><div class="bj-sum-v"><span class="label-en">{esc(fare_en)}</span><span class="label-bn">{fare_bn}</span></div></div>
    <div class="bj-sum-item"><div class="bj-sum-k"><span class="label-en">Key Via Stops</span><span class="label-bn">প্রধান স্টপেজ</span></div><div class="bj-sum-v"><span class="label-en">{esc(stands_en)}</span><span class="label-bn">{esc(stands_bn)}</span></div></div>
  </div>
  {_mix_strip}
</section>"""

    _has_sbstc = any(
        "sbstc" in ((b.get("source") or "") + " " + (b.get("bus_type") or "") + " " + (b.get("operator") or "") + " " + (b.get("bus_name") or "")).lower()
        for b in buses
    )
    _has_nbstc = any(
        "nbstc" in ((b.get("source") or "") + " " + (b.get("operator") or "") + " " + (b.get("bus_name") or "")).lower()
        for b in buses
    )
    _has_wbtc = any(
        k in ((b.get("source") or "") + " " + (b.get("operator") or "")).lower()
        for b in buses for k in ("wbtc", "cstc")
    )
    _book_links = []
    if _has_sbstc:
        _ic_sb = brand_icon("sbstc", 18, "bkSb")
        _book_links.append(
            f'<a class="bj-book-btn is-gov" href="https://sbstconline.co.in/reservation-home" target="_blank" rel="noopener nofollow">'
            f'{_ic_sb} <span class="label-en">Book SBSTC Ticket (Official) &nearr;</span>'
            f'<span class="label-bn">SBSTC অফিসিয়াল টিকিট বুকিং &nearr;</span></a>'
            f'<a class="bj-book-btn" href="sbstc-buses">'
            f'{_ic_sb} <span class="label-en">All SBSTC Routes &rsaquo;</span>'
            f'<span class="label-bn">সব SBSTC রুট &rsaquo;</span></a>'
        )
    if _has_nbstc:
        _ic_nb = brand_icon("nbstc", 18, "bkNb")
        _book_links.append(
            f'<a class="bj-book-btn is-gov" href="https://nbstc.in/online-booking.php" target="_blank" rel="noopener nofollow">'
            f'{_ic_nb} <span class="label-en">Book NBSTC Ticket (Official) &nearr;</span>'
            f'<span class="label-bn">NBSTC অফিসিয়াল টিকিট বুকিং &nearr;</span></a>'
            f'<a class="bj-book-btn" href="nbstc-buses">'
            f'{_ic_nb} <span class="label-en">All NBSTC Routes &rsaquo;</span>'
            f'<span class="label-bn">সব NBSTC রুট &rsaquo;</span></a>'
        )
    if _has_wbtc and not (_has_sbstc or _has_nbstc):
        _ic_wb = brand_icon("wbtc", 18, "bkWb")
        _book_links.append(
            f'<a class="bj-book-btn" href="wbtc-buses">'
            f'{_ic_wb} <span class="label-en">All WBTC &amp; AC Bus Routes &rsaquo;</span>'
            f'<span class="label-bn">সব WBTC ও এসি রুট &rsaquo;</span></a>'
        )
    book_bar = (
        f'<div class="bj-book-bar" aria-label="Official ticket booking and operator timetable">{"".join(_book_links)}</div>'
        if _book_links else ""
    )

    route_visual = render_route_visual(
        d_origin,
        d_destination,
        major_stops,
        timeline_stops=timeline_stops,
        dist_km=dist_km,
    )
    route_poster = pick_place_poster(d_destination, d_origin)
    route_og_img = f"{BASE}/img/places/{route_poster}" if route_poster else None
    stay_section = stay_partner_section(
        place=d_destination,
        page_kind="route",
        dist_km=dist_km or 0,
        dur_mins=duration or 0,
    )

    ac_alt_note = ""
    _so_l, _sd_l = slug(origin), slug(destination)
    if _so_l.endswith("-a-c") or _sd_l.endswith("-a-c"):
        _bo_l, _bd_l = re.sub(r"-a-c$", "", _so_l), re.sub(r"-a-c$", "", _sd_l)
        if any(slug(o) == _bo_l and slug(d) == _bd_l for (o, d) in route_meta):
            _base_href = f"{_bo_l}-to-{_bd_l}"
            ac_alt_note = (
                f'<div class="bj-rev-strip" style="border-style:dashed">'
                f'<span class="bj-rev-strip-l"><span class="label-en">AC-tagged sub-route · see full all-bus corridor schedule:</span>'
                f'<span class="label-bn">এই রুটের সব বাস (সরকারি ও এসি) একসাথে দেখুন:</span></span>'
                f'<a class="bj-rev-strip-a" href="{_base_href}"><span class="label-en">All Buses Timetable &rarr;</span><span class="label-bn">সব বাসের সময়সূচী &rarr;</span></a></div>'
            )

    body = hero + book_bar + reverse_section + ac_alt_note + timetable + summary_card + route_visual + route_section + major_section + related_section + stay_section + faq_section + about_route_section

    schema = (
        faq_schema([(q_en, a_en) for q_en, a_en, _, _ in faqs]) + "\n" +
        breadcrumb_schema([("Home", "/"), ("Bus Timetable", "/bus-time-table/"), (f"{d_origin} to {d_destination}", f"/bus-time-table/{_clean_url(filename)}")]) + "\n" +
        webpage_schema(title, description, canonical, is_route=True) +
        ("\n" + _bt_ld if (_bt_ld := bustrip_schema(d_origin, d_destination, sorted_buses)) else "")
    )
    return filename, shell(title, description, canonical, body, schema, robots=robots, og_img=route_og_img)


def generate_place_page(place, buses):
    count = len(buses)
    bengali = bn_place(place)

    destinations = Counter(
        clean_text(bus.get("destination"))
        for bus in buses
        if clean_text(bus.get("destination"))
        and clean_text(bus.get("destination")) != "—"
    )

    top_destinations = destinations.most_common(24)

    filename = f"buses-from-{slug(place)}.html"

    title = f"Buses from {place} 2026: Routes, Timings & Operators | {SITE_NAME}"

    description = (
        f"Buses from {place}: {count} listed services with departure times, "
        f"destinations and operators across West Bengal. Full timings and "
        f"stoppages on {SITE_NAME}."
    )

    canonical = (
        f"{BASE}/bus-time-table/{_clean_url(filename)}"
    )

    route_links = []

    for destination, number in top_destinations:
        route = (place, destination)

        if route not in route_meta:
            continue

        href = (
            f"{slug(place)}-to-{slug(destination)}"
        )

        route_links.append(
            f'<a href="{href}" class="op-card">'
            f'<span class="rt"><span class="label-en">{esc(place)} <span class="arr">→</span> {esc(destination)}</span><span class="label-bn">{esc(bengali)} <span class="arr">→</span> {esc(bn_place(destination))}</span></span>'
            f'<span class="meta">{svg_icon("bus", 13)} <span class="label-en">{number} bus{"es" if number != 1 else ""}</span><span class="label-bn">{bn_num(number)}টি বাস</span></span>'
            f'<span class="go"><span class="label-en">View Schedule ›</span><span class="label-bn">সময়সূচী দেখুন ›</span></span>'
            f'</a>'
        )

    if not route_links:
        route_links = [
            """
<p style="padding:14px;color:var(--ink-dim)">
  <span class="label-en">Route pages are not currently available for the destinations listed in this dataset.</span>
  <span class="label-bn">এই স্থানের জন্য বিস্তারিত রুট পাতা এখনও তৈরি হয়নি।</span>
</p>
"""
        ]

    guide_link = _pick_guide_link(place, place)
    guide_box = ""
    if guide_link:
        g_href, g_en, g_bn = guide_link
        guide_box = (
            '<div style="margin:14px 0 4px">'
            f'<a href="{esc(g_href)}" style="display:inline-flex;align-items:center;gap:8px;padding:9px 14px;border-radius:12px;'
            'background:var(--amber-soft,#f6e7c6);color:var(--amber-ink,#6b4610);font-weight:700;font-size:13px;text-decoration:none">'
            f'{svg_icon("compass", 14)} <span class="label-en">{esc(g_en)} &rarr;</span><span class="label-bn">{esc(g_bn)} &rarr;</span></a></div>'
        )

    dest_spans = []
    for destination, number in destinations.most_common():
        r_key = (place, destination)
        lbl = f'<span class="label-en">{esc(destination)} ({number})</span><span class="label-bn">{esc(bn_place(destination))} ({bn_num(number)})</span>'
        if r_key in route_meta:
            rf = f"{slug(place)}-to-{slug(destination)}"
            rel_attr = ' rel="nofollow"' if number <= 1 else ''
            dest_spans.append(f'<a href="{rf}"{rel_attr} style="color:var(--amber-ink,#6b4610);text-decoration:underline;text-underline-offset:2px">{lbl}</a>')
        else:
            dest_spans.append(lbl)

    body = f"""
<section class="op-hero">

  <div style="
    font-size:13px;
    color:var(--ink-dim);
    margin-bottom:14px;
  ">
    <a href="../"><span class="label-en">Home</span><span class="label-bn">হোম</span></a>
    <span style="margin:0 5px">›</span>
    <a href="./"><span class="label-en">Bus Timetable</span><span class="label-bn">বাস সময়সূচী</span></a>
    <span style="margin:0 5px">›</span>
    <span class="label-en">Buses from {esc(place)}</span><span class="label-bn">{esc(bengali)} থেকে বাস</span>
  </div>

  <h1 style="
    font-size:clamp(1.8rem,5vw,2.5rem);
    line-height:1.2;
    margin:0;
  ">
    <span class="label-en">Buses from {esc(place)}</span><span class="label-bn">{esc(bengali)} থেকে বাস</span>
  </h1>

  <p class="bn-sub" style="
    color:var(--ink-dim);
    line-height:1.7;
    max-width:700px;
    margin-top:8px;
    margin-bottom:0;
  ">
    <span class="label-en">Explore listed bus services departing from {esc(place)}, including destinations, operators and available timetable information.</span>
    <span class="label-bn">{esc(bengali)} থেকে সমস্ত বাস পরিষেবা, গন্তব্য, অপারেটর ও উপলব্ধ সময়সূচী দেখুন।</span>
  </p>
  {guide_box}

</section>

<section class="op-stats">
  <div class="op-stat"><div class="lbl">{svg_icon("bus", 13)} <span class="label-en">Listed services</span><span class="label-bn">তালিকাভুক্ত বাস</span></div><div class="val"><span class="label-en">{count}</span><span class="label-bn">{bn_num(count)}</span></div></div>
  <div class="op-stat"><div class="lbl">{svg_icon("map-pin", 13)} <span class="label-en">Destinations</span><span class="label-bn">গন্তব্য</span></div><div class="val"><span class="label-en">{len(destinations)}</span><span class="label-bn">{bn_num(len(destinations))}</span></div></div>
</section>

<section>

  <h2 class="op-h2">
    <span class="label-en">Popular Bus Routes from {esc(place)}</span><span class="label-bn">{esc(bengali)} থেকে জনপ্রিয় বাস রুট</span>
  </h2>

  <div class="op-grid">
    {''.join(route_links)}
  </div>

</section>

<section style="margin-top:34px">

  <h2 class="op-h2">
    <span class="label-en">All Destinations from {esc(place)}</span><span class="label-bn">{esc(bengali)} থেকে সমস্ত গন্তব্য</span>
  </h2>

  <p style="
    line-height:1.9;
    color:var(--ink-dim);
  ">
    {" · ".join(dest_spans)}
  </p>

</section>
"""

    schema = breadcrumb_schema([
        ("Home", "/"),
        ("Bus Timetable", "/bus-time-table/"),
        (
            f"Buses from {place}",
            f"/bus-time-table/{_clean_url(filename)}",
        ),
    ])

    place_poster = pick_place_poster(place)
    place_og_img = f"{BASE}/img/places/{place_poster}" if place_poster else None

    return filename, shell(
        title,
        description,
        canonical,
        body,
        schema,
        robots="noindex, follow" if len(destinations) <= 2 else None,
        og_img=place_og_img,
    )


# ------------------------------------------------------------
# OUTPUT
# ------------------------------------------------------------

# --- time helpers ---
import re as _re

def _t2m(t):
    """Convert '6:15 AM' to minutes since midnight (375). None if invalid."""
    if not t or not isinstance(t, str):
        return None
    m = _re.match(r'(\d+):(\d+)\s*(AM|PM)', t.strip())
    if not m:
        return None
    h, mn, ap = int(m.group(1)), int(m.group(2)), m.group(3)
    if ap == 'PM' and h != 12:
        h += 12
    if ap == 'AM' and h == 12:
        h = 0
    return h * 60 + mn

def _m2t(m):
    """Convert minutes since midnight to '6:15 AM' format."""
    if m is None:
        return None
    h = m // 60 % 24
    mn = m % 60
    if h == 0:
        h12, ap = 12, 'AM'
    elif h < 12:
        h12, ap = h, 'AM'
    elif h == 12:
        h12, ap = 12, 'PM'
    else:
        h12, ap = h - 12, 'PM'
    return f'{h12}:{mn:02d} {ap}'

def _pick_via_time(dep_min, arr_min, up_min, down_min):
    """Pick the via-stop time that falls between dep and arr. Handle overnight."""
    if dep_min is None or arr_min is None:
        return None
    end = arr_min + 24 * 60 if arr_min < dep_min else arr_min
    for t in [down_min, up_min]:
        if t is None:
            continue
        t_adj = t + 24 * 60 if t < dep_min else t
        if dep_min <= t_adj <= end:
            return t
    return None

def is_valid_via(origin, destination, via_stop, buses):
    seen = set()
    valid_count = 0
    for b in buses:
        seq = [x for x in [clean_text(b.get('origin'))] + [clean_text(s.get('name')) for s in (b.get('stoppages') or [])] + [clean_text(b.get('destination'))] if x and x != '—']
        try:
            io = seq.index(origin)
            ic = seq.index(via_stop, io + 1)
            it = seq.index(destination, ic + 1)
        except ValueError:
            continue
        dep_raw = b.get('departure_time', '')
        arr_raw = b.get('arrival_time', '')
        if _t2m(dep_raw) is None or _t2m(arr_raw) is None:
            continue
        op = operator_name(b)
        key = (op or '').lower()
        if key in seen:
            continue
        seen.add(key)
        valid_count += 1
        if valid_count >= 2:
            return True
    return False

VALID_VIA = {
    (o, d, v)
    for (o, d), vv_ in VIA.items()
    for v in vv_
    if is_valid_via(o, d, v, route_meta.get((o, d), []))
}

def generate_via_page(origin, destination, via_stop, buses):
    filename = f'{slug(origin)}-to-{slug(destination)}-via-{slug(via_stop)}.html'
    via_bn = bn_place(via_stop)
    bn_orig = bn_place(origin)
    bn_dest = bn_place(destination)
    route_bn = f"{bn_orig} থেকে {bn_dest}"
    rows = []
    seen = set()
    for b in buses:
        seq = [x for x in [clean_text(b.get('origin'))] + [clean_text(s.get('name')) for s in (b.get('stoppages') or [])] + [clean_text(b.get('destination'))] if x and x != '—']
        try:
            io = seq.index(origin)
            ic = seq.index(via_stop, io + 1)
            it = seq.index(destination, ic + 1)
        except ValueError:
            continue
        # --- FIX: filter garbage buses (no dep/arr) ---
        dep_raw = b.get('departure_time', '')
        arr_raw = b.get('arrival_time', '')
        dep_min = _t2m(dep_raw)
        arr_min = _t2m(arr_raw)
        if dep_min is None or arr_min is None:
            continue
        op = operator_name(b)
        key = (op or '').lower()
        if key in seen:
            continue
        seen.add(key)
        st = next((s for s in (b.get('stoppages') or []) if clean_text(s.get('name')) == via_stop), {})
        # --- FIX: pick correct via time (not always up_time) ---
        up_min = _t2m(st.get('up_time', ''))
        down_min = _t2m(st.get('down_time', ''))
        via_min = _pick_via_time(dep_min, arr_min, up_min, down_min)
        via_str = _m2t(via_min) if via_min is not None else '—'
        rows.append({'operator': op or '—', 'dep': parse_time(dep_raw), 'via': via_str, 'arr': parse_time(arr_raw), 'stops': total_stops(b), 'bus_type': bus_type_label(b.get('bus_type') or '')})
    rows.sort(key=lambda r: r['dep'] if r['dep'] is not None else 9999)
    n = len(rows)
    if n < 2:
        return None, None
    dep_times = [r['dep'] for r in rows if r['dep'] is not None]
    via_mins = sorted(m for m in (_t2m(r['via']) for r in rows) if m is not None)
    _vf, _vl = _svc_first_last(dep_times)
    first = format_time(_vf) if _vf is not None else '—'
    last = format_time(_vl) if _vl is not None else '—'
    ntot = len(buses)
    _t_via_bt = f'{origin} to {destination} via {via_stop} Bus Time ({n}) | {SITE_NAME}'
    _t_via_bt_s = f'{origin} to {destination} via {via_stop} Bus Time | {SITE_NAME}'
    _t_via_cnt = f'{origin} to {destination} via {via_stop} ({n}) | {SITE_NAME}'
    _t_via_base = f'{origin} to {destination} via {via_stop} | {SITE_NAME}'
    _t_via_short = f'via {via_stop}: {origin} to {destination} Bus Time | {SITE_NAME}'
    _t_via_min = f'via {via_stop}: {origin} to {destination} | {SITE_NAME}'
    title = next(
        (c for c in (_t_via_bt, _t_via_bt_s, _t_via_cnt, _t_via_base, _t_via_short) if len(c) <= 58),
        _t_via_short if len(_t_via_short) <= 64 else _t_via_min,
    )
    _vd1 = f'{origin} to {destination} via {via_stop} bus time: {n} of {ntot} buses stop at {via_stop} (first {first}, last {last}). Stops & timings on {SITE_NAME}.'
    _vd2 = f'{origin} to {destination} via {via_stop} bus time: {n} buses (first {first}, last {last}). Stops & timings on {SITE_NAME}.'
    _vd3 = f'{n} buses from {origin} to {destination} via {via_stop} (first {first}, last {last}). Bus timings on {SITE_NAME}.'
    description = next((d for d in (_vd1, _vd2, _vd3) if len(d) <= 148), _vd3[:148].rsplit(' ', 1)[0].rstrip(' ,;:-') + '.')
    canonical = f'{BASE}/bus-time-table/{_clean_url(filename)}'
    trows = ''
    for r in rows:
        dep_f = format_time(r['dep'])
        via_f = r['via']
        arr_f = format_time(r['arr'])
        type_html = ''
        if r['bus_type']:
            type_html = '<span style="font-size:12px;color:var(--ink-dim)">' + esc(r['bus_type']) + '</span>'
        trows += '<tr><td style="padding:10px 12px;border-bottom:1px solid var(--border)"><span class="op" data-lang-static="en">' + esc(r['operator']) + '</span><br>' + type_html + '</td>'
        trows += '<td style="padding:10px 12px;border-bottom:1px solid var(--border);white-space:nowrap"><span class="label-en">' + dep_f + '</span><span class="label-bn">' + bn_time(dep_f) + '</span></td>'
        trows += '<td style="padding:10px 12px;border-bottom:1px solid var(--border);white-space:nowrap;color:var(--amber)"><span class="label-en">' + via_f + '</span><span class="label-bn">' + bn_time(via_f) + '</span></td>'
        trows += '<td style="padding:10px 12px;border-bottom:1px solid var(--border);white-space:nowrap"><span class="label-en">' + arr_f + '</span><span class="label-bn">' + bn_time(arr_f) + '</span></td>'
        trows += '<td style="padding:10px 12px;border-bottom:1px solid var(--border);text-align:center"><span class="label-en">' + str(r['stops']) + '</span><span class="label-bn">' + bn_num(r['stops']) + '</span></td></tr>'
    faqs = [
        ('How many buses run from ' + origin + ' to ' + destination + ' via ' + via_stop + '?', str(n) + ' of the ' + str(ntot) + ' buses on the ' + origin + ' to ' + destination + ' route pass through ' + via_stop + '.'),
        ('What is the first bus from ' + origin + ' to ' + destination + ' via ' + via_stop + '?', 'The first bus passing through ' + via_stop + ' departs ' + origin + ' at ' + first + '.' if dep_times else 'No reliable departure time available.'),
        ('What is the last bus from ' + origin + ' to ' + destination + ' via ' + via_stop + '?', 'The last bus passing through ' + via_stop + ' departs ' + origin + ' at ' + last + '.' if dep_times else 'No reliable departure time available.'),
        ('Do I have to change buses at ' + via_stop + '?', 'No, these are through-buses. They pass through ' + via_stop + ' on the way from ' + origin + ' to ' + destination + '.'),
    ]
    if via_mins:
        faq_html_inner = '<details style="border:1px solid var(--border);border-radius:10px;padding:12px 16px;margin-bottom:10px"><summary style="cursor:pointer;font-weight:600">' + esc('When do buses reach ' + via_stop + ' from ' + origin + '?') + '</summary><p style="margin:8px 0 0;color:var(--ink-dim);font-size:14px">' + esc('Buses reach ' + via_stop + ' between ' + _m2t(via_mins[0]) + ' and ' + _m2t(via_mins[-1]) + ' depending on departure time.') + '</p></details>'
    else:
        faq_html_inner = ''
    faq_html = ''
    for q, a in faqs:
        faq_html += '<details style="border:1px solid var(--border);border-radius:10px;padding:12px 16px;margin-bottom:10px"><summary style="cursor:pointer;font-weight:600">' + esc(q) + '</summary><p style="margin:8px 0 0;color:var(--ink-dim);font-size:14px">' + esc(a) + '</p></details>'
    faq_html += faq_html_inner
    related_links = '<a href="' + slug(origin) + '-to-' + slug(destination) + '" style="display:block;padding:12px 14px;border-bottom:1px solid var(--border);text-decoration:none"><span class="label-en">Direct ' + esc(origin) + ' to ' + esc(destination) + ' route</span><span class="label-bn">' + esc(bn_orig) + ' থেকে ' + esc(bn_dest) + ' সরাসরি রুট</span> <span style="float:right;color:var(--ink-dim);font-size:13px"><span class="label-en">' + str(ntot) + ' buses</span><span class="label-bn">' + bn_num(ntot) + 'টি বাস</span></span></a>'
    if (origin, via_stop) in route_meta:
        related_links += '<a href="' + slug(origin) + '-to-' + slug(via_stop) + '" style="display:block;padding:12px 14px;border-bottom:1px solid var(--border);text-decoration:none"><span class="label-en">' + esc(origin) + ' to ' + esc(via_stop) + '</span><span class="label-bn">' + esc(bn_orig) + ' থেকে ' + esc(via_bn) + '</span> <span style="float:right;color:var(--ink-dim);font-size:13px"><span class="label-en">' + str(len(route_meta[(origin, via_stop)])) + ' buses</span><span class="label-bn">' + bn_num(len(route_meta[(origin, via_stop)])) + 'টি বাস</span></span></a>'
    if (via_stop, destination) in route_meta:
        related_links += '<a href="' + slug(via_stop) + '-to-' + slug(destination) + '" style="display:block;padding:12px 14px;border-bottom:1px solid var(--border);text-decoration:none"><span class="label-en">' + esc(via_stop) + ' to ' + esc(destination) + '</span><span class="label-bn">' + esc(via_bn) + ' থেকে ' + esc(bn_dest) + '</span> <span style="float:right;color:var(--ink-dim);font-size:13px"><span class="label-en">' + str(len(route_meta[(via_stop, destination)])) + ' buses</span><span class="label-bn">' + bn_num(len(route_meta[(via_stop, destination)])) + 'টি বাস</span></span></a>'
    for c2 in VIA.get((origin, destination), []):
        if c2 != via_stop and (origin, destination, c2) in VALID_VIA:
            related_links += '<a href="' + slug(origin) + '-to-' + slug(destination) + '-via-' + slug(c2) + '" style="display:block;padding:12px 14px;border-bottom:1px solid var(--border);text-decoration:none"><span class="label-en">via ' + esc(c2) + '</span><span class="label-bn">' + esc(bn_place(c2)) + ' হয়ে</span></a>'
    body = '<section style="max-width:760px;margin:0 auto;padding:28px 16px 40px">'
    body += '<div style="font-size:13px;color:var(--ink-dim);margin-bottom:8px"><a href="../" style="color:var(--amber);text-decoration:none"><span class="label-en">Home</span><span class="label-bn">হোম</span></a> / <a href="./" style="color:var(--amber);text-decoration:none"><span class="label-en">Bus Timetable</span><span class="label-bn">বাস সময়সূচী</span></a> / <span class="label-en">' + esc(origin) + ' to ' + esc(destination) + ' via ' + esc(via_stop) + '</span><span class="label-bn">' + esc(bn_orig) + ' থেকে ' + esc(bn_dest) + ' (' + esc(via_bn) + ' হয়ে)</span></div>'
    body += '<h1 style="font-size:1.8rem;margin:0 0 6px"><span class="label-en">' + esc(origin) + ' to ' + esc(destination) + ' via ' + esc(via_stop) + ' Bus Time Table</span><span class="label-bn">' + esc(bn_orig) + ' থেকে ' + esc(bn_dest) + ' (' + esc(via_bn) + ' হয়ে) বাসের সময়সূচী</span></h1>'
    body += '<p style="color:var(--amber);font-weight:600;margin:0 0 4px"><span class="label-en">via ' + esc(via_stop) + '</span><span class="label-bn">' + esc(via_bn) + ' হয়ে</span></p>'
    body += '<p style="color:var(--ink-dim);font-size:13px;margin:0 0 20px"><span class="label-en">Updated ' + LASTMOD + ' - ' + str(n) + ' of ' + str(ntot) + ' buses pass through ' + esc(via_stop) + '</span><span class="label-bn">আপডেট: ' + LASTMOD + ' · ' + bn_num(ntot) + 'টি বাসের মধ্যে ' + bn_num(n) + 'টি বাস ' + esc(via_bn) + ' হয়ে চলাচল করে</span></p>'
    body += '<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-bottom:28px;font-size:13px">'
    body += '<div style="background:var(--panel);border:1px solid var(--border);border-radius:12px;padding:12px;text-align:center"><div style="font-size:1.4rem;font-weight:700"><span class="label-en">' + str(n) + '</span><span class="label-bn">' + bn_num(n) + '</span></div><div style="color:var(--ink-dim)"><span class="label-en">Buses via ' + esc(via_stop) + '</span><span class="label-bn">' + esc(via_bn) + ' হয়ে বাস</span></div></div>'
    body += '<div style="background:var(--panel);border:1px solid var(--border);border-radius:12px;padding:12px;text-align:center"><div style="font-size:1.4rem;font-weight:700"><span class="label-en">' + first + '</span><span class="label-bn">' + bn_time(first) + '</span></div><div style="color:var(--ink-dim)"><span class="label-en">First bus</span><span class="label-bn">প্রথম বাস</span></div></div>'
    body += '<div style="background:var(--panel);border:1px solid var(--border);border-radius:12px;padding:12px;text-align:center"><div style="font-size:1.4rem;font-weight:700"><span class="label-en">' + last + '</span><span class="label-bn">' + bn_time(last) + '</span></div><div style="color:var(--ink-dim)"><span class="label-en">Last bus</span><span class="label-bn">শেষ বাস</span></div></div>'
    body += '</div>'
    body += '<p style="background:var(--panel);border:1px solid var(--border);border-radius:10px;padding:10px 14px;font-size:13.5px;margin:0 0 22px"><span class="label-en">Filtered view: ' + str(n) + ' of ' + str(ntot) + ' buses stopping at ' + esc(via_stop) + '. <a href="' + slug(origin) + '-to-' + slug(destination) + '" style="color:var(--amber);font-weight:600;text-decoration:underline">View all ' + str(ntot) + ' ' + esc(origin) + ' → ' + esc(destination) + ' buses →</a></span><span class="label-bn">' + esc(via_bn) + ' হয়ে ' + bn_num(n) + 'টি বাস দেখানো হচ্ছে। <a href="' + slug(origin) + '-to-' + slug(destination) + '" style="color:var(--amber);font-weight:600;text-decoration:underline">সব ' + bn_num(ntot) + 'টি ' + esc(bn_orig) + ' → ' + esc(bn_dest) + ' বাস দেখুন →</a></span></p>'
    body += '<h2 style="font-size:1.35rem;margin:28px 0 12px"><span class="label-en">' + esc(origin) + ' to ' + esc(destination) + ' - via ' + esc(via_stop) + ' Timings</span><span class="label-bn">' + esc(bn_orig) + ' থেকে ' + esc(bn_dest) + ' (' + esc(via_bn) + ' হয়ে) সময়সূচী</span></h2>'
    body += '<div style="overflow-x:auto;border:1px solid var(--border);border-radius:12px"><table style="width:100%;border-collapse:collapse;font-size:14px"><thead><tr style="background:var(--panel);font-weight:600;font-size:12px;text-transform:uppercase;letter-spacing:.5px"><th style="padding:10px 12px;text-align:left"><span class="label-en">Bus</span><span class="label-bn">বাস</span></th><th style="padding:10px 12px;text-align:left"><span class="label-en">Departure</span><span class="label-bn">ছাড়ার সময়</span></th><th style="padding:10px 12px;text-align:left"><span class="label-en">At ' + esc(via_stop) + '</span><span class="label-bn">' + esc(via_bn) + '-এ</span></th><th style="padding:10px 12px;text-align:left"><span class="label-en">Arrival</span><span class="label-bn">পৌঁছানোর সময়</span></th><th style="padding:10px 12px;text-align:center"><span class="label-en">Stops</span><span class="label-bn">স্টপ</span></th></tr></thead><tbody>' + trows + '</tbody></table></div>'
    via_guide = generate_via_guide_html(
        origin, destination, via_stop, rows,
        via_first=_m2t(via_mins[0]) if via_mins else None,
        via_last=_m2t(via_mins[-1]) if via_mins else None,
        first=first, last=last,
    )
    body += via_guide
    body += '<h2 style="font-size:1.35rem;margin:36px 0 12px"><span class="label-en">FAQ</span><span class="label-bn">সাধারণ প্রশ্ন (FAQ)</span></h2>' + faq_html
    body += '<h2 style="font-size:1.35rem;margin:36px 0 12px"><span class="label-en">Related Routes</span><span class="label-bn">সম্পর্কিত রুট</span></h2><div style="background:var(--panel);border:1px solid var(--border);border-radius:16px;overflow:hidden">' + related_links + '</div>'
    body += '</section>'
    schema = faq_schema(faqs) + chr(10) + breadcrumb_schema([('Home', '/'), ('Bus Timetable', '/bus-time-table/'), (origin + ' to ' + destination + ' via ' + via_stop, '/bus-time-table/' + _clean_url(filename))])
    return filename, shell(title, description, canonical, body, schema, robots="noindex, follow" if n < 6 else None)
    return None

os.makedirs(OUT, exist_ok=True)

sitemap_urls = []
written = []


# Route pages
def _is_ac_suffix_dup(origin, destination):
    so, sd = slug(origin), slug(destination)
    if not (so.endswith("-a-c") or sd.endswith("-a-c")):
        return False
    bo, bd = re.sub(r"-a-c$", "", so), re.sub(r"-a-c$", "", sd)
    return any(slug(o) == bo and slug(d) == bd for (o, d) in route_meta)


for (origin, destination), buses in sorted(route_meta.items()):
    # Protect Google crawl budget: mark thin 0-1 bus route pages (and redundant *-a-c suffix variants) noindex,follow
    # and omit them from sitemap.xml while keeping internal links intact.
    thin = len(buses) <= 1 or _is_ac_suffix_dup(origin, destination)
    filename, content = generate_route_page(
        origin,
        destination,
        buses,
        robots="noindex, follow" if thin else None,
    )

    path = os.path.join(
        OUT,
        filename,
    )

    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

    if not thin:
        sitemap_urls.append(
            f"{BASE}/bus-time-table/{_clean_url(filename)}"
        )

    written.append(filename)


# Place pages
place_buses = defaultdict(list)

for bus in BUSES:
    origin = norm_place(bus.get("origin"))

    if origin and origin != "—":
        place_buses[origin].append(bus)


# A place gets its own page (and a link from the hub) once it has at
# least this many bus services. Below it, the hub keeps the accordion row
# only - a link to a page that does not exist is worse than no link.
PLACE_PAGE_MIN_BUSES = 2

top_places = sorted(
    (
        place
        for place, buses_ in place_buses.items()
        if len(buses_) >= PLACE_PAGE_MIN_BUSES
    ),
    key=lambda place: -len(place_buses[place]),
)


for place in top_places:

    filename, content = generate_place_page(
        place,
        place_buses[place],
    )

    path = os.path.join(
        OUT,
        filename,
    )

    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

    if 'content="noindex' not in content:
        sitemap_urls.append(
            f"{BASE}/bus-time-table/{_clean_url(filename)}"
        )

    written.append(filename)

# Via pages (fully data-driven - computed from stoppages)
via_count = 0
for (origin, destination), vv_ in sorted(VIA.items(), key=lambda kv: -len(route_meta[kv[0]])):
    for via_stop in vv_:
        via_filename, via_content = generate_via_page(origin, destination, via_stop, route_meta[(origin, destination)])
        if via_filename is None:
            continue
        via_path = os.path.join(OUT, via_filename)
        with open(via_path, "w", encoding="utf-8") as f:
            f.write(via_content)
        if 'content="noindex' not in via_content:
            sitemap_urls.append(f"{BASE}/bus-time-table/{_clean_url(via_filename)}")
        written.append(via_filename)
        via_count += 1


# ------------------------------------------------------------
# ROUTE INDEX
# ------------------------------------------------------------

# ============================================================
# BUS TIME TABLE INDEX (v6 — animated all-bus-time-table page)
# ============================================================

# ============================================================
# BUS TIME TABLE INDEX (v6 — animated all-bus-time-table page)
# ============================================================

# ============================================================
# BUS TIME TABLE INDEX (v6 — animated all-bus-time-table page)
# ============================================================

by_origin = defaultdict(list)

for origin, destination in route_meta:
    by_origin[origin].append((origin, destination))


_total_places = len(by_origin)
_total_routes = len(route_meta)
_total_buses = len(BUSES)


# Popular: top 16 by total buses (only linking places that actually have a hub or via/ page)
def _popular_href(p):
    sp = slug(p)
    if len(place_buses.get(p, [])) >= PLACE_PAGE_MIN_BUSES:
        return f"buses-from-{sp}"
    if os.path.exists(os.path.join(OUT, f"buses-from-{sp}.html")):
        return f"buses-from-{sp}"
    if os.path.exists(os.path.join("via", f"{sp}.html")):
        return f"../via/{sp}"
    return None


_popular = [
    kv for kv in sorted(
        by_origin.items(),
        key=lambda kv: -sum(len(route_meta[(o, t)]) for o, t in kv[1]),
    )
    if _popular_href(kv[0])
][:16]

_popular_html = "\n".join(
    f'<a class="place-card" style="--i:{i}" href="{_popular_href(p)}">'
    f'<div class="pc-top"><span class="pc-count">{len(rs)}</span></div>'
    f'<div class="pc-name">{esc(p)}</div>'
    f'<div class="pc-meta">{sum(len(route_meta[(o, t)]) for o, t in rs)} buses daily '
    f'<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">'
    f'<path d="M5 12h14m-6-6 6 6-6 6"/></svg></div></a>'
    for i, (p, rs) in enumerate(_popular)
)


# A-Z groups (static HTML — crawlable place names)
_az_places = sorted(by_origin.keys())

_az_letters = sorted(set(
    (p[0].upper() if p and p[0].isalpha() else "#")
    for p in _az_places
))

_az_groups_html = []
for letter in _az_letters:
    group_places = [
        p for p in _az_places
        if (p[0].upper() if p and p[0].isalpha() else "#") == letter
    ]
    _az_groups_html.append(f'<details class="letter-group reveal" id="L{letter}">')
    _az_groups_html.append(
        f'<summary class="letter-head"><span class="lh-l">{letter}</span>'
        f'<span class="lh-n">{len(group_places)} places</span>'
        f'<svg class="lh-chev" width="16" height="16" viewBox="0 0 24 24" fill="none" '
        f'stroke="currentColor" stroke-width="2"><path d="m6 9 6 6 6-6"/></svg></summary>'
    )
    _az_groups_html.append('<div class="place-list">')
    for p in group_places:
        rs = by_origin[p]
        # Link the place only when it will actually have a page - a hub link to a
        # 404 is worse than the plain accordion row it replaces.
        _name_html = (
            f'<a class="pr-name" href="buses-from-{slug(p)}" onclick="event.stopPropagation()">{esc(p)}</a>'
            if len(place_buses.get(p, [])) >= PLACE_PAGE_MIN_BUSES
            else f'<span class="pr-name">{esc(p)}</span>'
        )
        _routes_s = "s" if len(rs) != 1 else ""
        _az_groups_html.append(
            f'<div class="place-row" data-place="{esc(p)}">'
            f'<div class="pr-head" onclick="togglePlace(this,event)">'
            f'<span class="pr-dots"></span>'
            f'{_name_html}'
            f'<span class="pr-n">{len(rs)} route{_routes_s}</span>'
            f'<svg class="pr-chev" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="m6 9 6 6 6-6"/></svg>'
            f'</div><div class="pr-body"><div class="pr-inner"></div></div></div>'
        )
    _az_groups_html.append('</div></details>')

_az_html = "".join(_az_groups_html)


# Embedded JSON for search: place -> [[to, n], ...]
_btt_json = {}
for p in _az_places:
    _btt_json[p] = [
        [t, len(route_meta[(o, t)])]
        for o, t in sorted(by_origin[p])
    ]

_btt_json_str = json.dumps(_btt_json, ensure_ascii=False, separators=(",", ":"))


# Quick chips
_quick_names = [
    "Esplanade", "Howrah", "Digha", "Kolkata",
    "Bankura", "Siliguri", "Bardhaman", "Durgapur",
]
_quick_html = "".join(
    f'<button class="qchip" onclick="qsearch(\'{esc(n).lower()}\')">{esc(n)}</button>'
    for n in _quick_names
)


# FAQ (bilingual EN/BN)
_faqs = [
    (
        "How many bus routes are listed on BusJatri?",
        f"The timetable covers {_total_routes:,} bus routes connecting {_total_places} places across West Bengal, with {_total_buses:,} listed bus services.",
        "BusJatri-তে মোট কতগুলো বাস ও রুট আছে?",
        f"টাইমটেবিলে পশ্চিমবঙ্গের {_total_places}টি স্থানের {_total_routes:,}টি রুট জুড়ে মোট {bn_num(_total_buses)}টি বাস পরিষেবা তালিকাভুক্ত আছে।",
    ),
    (
        "How do I find a bus time table on this page?",
        "Type a city (e.g. Esplanade, Digha) or a route like 'Raniganj to Asansol' in the search box above, or browse alphabetically with the A-Z index.",
        "এই পাতায় কীভাবে বাসের সময়সূচি খুঁজব?",
        "উপরের সার্চ বক্সে স্থানের নাম (যেমন: এসপ্ল্যানেড, দীঘা) অথবা 'Raniganj to Asansol' লিখুন, কিংবা নিচের A–Z তালিকা দেখুন।",
    ),
    (
        "Which places have the most bus connections?",
        "Esplanade, Howrah Station, Digha, Kolkata, Durgapur and Karunamoyee are the busiest hubs with the widest long-distance and express coverage.",
        "কোন কোন জায়গা থেকে সবচেয়ে বেশি বাস চলে?",
        "এসপ্ল্যানেড, হাওড়া স্টেশন, দীঘা, কলকাতা, দুর্গাপুর ও করুণাময়ী থেকে সবচেয়ে বেশি রুটের বাস ছাড়ে।",
    ),
    (
        "Are the bus timings updated?",
        "Timetable data is refreshed regularly from published SBSTC, WBTC, NBSTC and private operator schedules. Always confirm the current departure at the bus stand.",
        "বাসের সময়সূচি কি নিয়মিত আপডেট হয়?",
        "SBSTC, WBTC, NBSTC ও বেসরকারি বাসের প্রকাশিত সময়সূচি নিয়মিত হালনাগাদ করা হয়। তবে যাত্রার আগে স্ট্যান্ডে যাচাই করে নিন।",
    ),
]
_faq_html = "\n".join(
    f'<div class="faq-item" style="--i:{i}" onclick="this.classList.toggle(\'open\')">'
    f'<div class="faq-q"><span><span class="label-en">{esc(q_en)}</span><span class="label-bn">{esc(q_bn)}</span></span><svg class="chev" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="m6 9 6 6 6-6"/></svg></div>'
    f'<div class="faq-a"><p><span class="label-en">{esc(a_en)}</span><span class="label-bn">{esc(a_bn)}</span></p></div></div>'
    for i, (q_en, a_en, q_bn, a_bn) in enumerate(_faqs)
)


# --- CSS (new classes only — base from seo.css) ---
_btt_css = """<style>
.hero{padding:14px 0 10px;text-align:center}
.hero h1{font-size:clamp(1.55rem,4.8vw,2.25rem);margin-bottom:6px;line-height:1.15}
.tagline{margin:0 auto 12px;font-size:13.5px;max-width:560px}
.hero-nav-row{display:flex;justify-content:center;gap:8px;flex-wrap:wrap;margin:0 0 10px}
.hero-stops-pill{display:inline-flex;align-items:center;gap:6px;padding:7px 14px;border-radius:999px;border:1px solid color-mix(in srgb,var(--amber,#b8791f) 45%,transparent);background:var(--amber-soft);color:var(--amber-ink,#6b4610);font-weight:700;font-size:12.5px;text-decoration:none;min-height:36px;transition:background .15s,border-color .15s}
.hero-stops-pill:hover{border-color:var(--amber);background:var(--amber);color:#fff9ee}
[data-theme="dark"] .hero-stops-pill:hover{color:#241706}
.trust-note{max-width:660px;margin:8px auto 12px;text-align:center}
.stat-chips{margin-bottom:10px;justify-content:center}
.stat-chip strong{font-variant-numeric:tabular-nums}
.live-dot{width:7px;height:7px;border-radius:50%;background:var(--green);display:inline-block;animation:lvPulse 1.8s infinite;flex-shrink:0}
.result-info{font-family:var(--font-mono);font-size:12px;color:var(--ink-dim);padding:10px 4px 0;display:none}
.clear-btn{background:none;border:none;cursor:pointer;color:var(--ink-dim);padding:6px;display:none}
.qchips{display:flex;gap:6px;flex-wrap:wrap;margin-top:10px}
.qchips-l{font-family:var(--font-mono);font-size:11.5px;text-transform:uppercase;letter-spacing:.06em;color:var(--ink-dim);align-self:center;font-weight:600}
.qchip{background:var(--surface-2);border:1px solid var(--line);border-radius:999px;padding:6px 13px;font-size:12.5px;font-weight:600;color:var(--ink-dim);cursor:pointer;font-family:var(--font-body);transition:all .15s;min-height:36px;display:inline-flex;align-items:center}
.qchip:hover{border-color:var(--amber);color:var(--amber);background:var(--amber-soft)}
.place-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:9px}
.place-card{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);padding:13px 14px;cursor:pointer;color:var(--ink);transition:all .15s;animation:fadeUp .4s ease both;animation-delay:calc(var(--i)*35ms);display:flex;flex-direction:column;gap:3px;text-decoration:none}
.place-card:hover{border-color:var(--amber);background:var(--amber-soft);transform:translateY(-2px);box-shadow:var(--shadow-sm)}
.pc-top{display:flex;justify-content:space-between;align-items:center}
.pc-count{font-family:var(--font-mono);font-size:11.5px;font-weight:700;color:var(--amber-ink);background:var(--amber-soft);border-radius:999px;padding:2px 9px;align-self:flex-start}
.pc-name{font-weight:700;font-size:14.5px;line-height:1.25}
.pc-meta{font-size:11.5px;color:var(--ink-dim);display:flex;align-items:center;gap:4px}
.pc-meta svg{transition:transform .15s}
.place-card:hover .pc-meta svg{transform:translateX(3px);color:var(--amber)}
.rm-chip{display:inline-flex;align-items:center;gap:8px;background:var(--surface);border:1px solid var(--line);border-radius:999px;padding:8px 14px;font-size:13px;font-weight:600;color:var(--ink);cursor:pointer;transition:all .15s;animation:fadeUp .3s ease both;text-decoration:none;min-height:40px}
#rmChips{display:flex;flex-wrap:wrap;gap:8px}
.rm-more-btn{display:inline-flex;align-items:center;gap:6px;min-height:40px;padding:7px 14px;border-radius:999px;border:1px dashed var(--amber-ink,#6b4610);background:var(--amber-soft);color:var(--amber-ink);font:700 12.5px var(--font-body);cursor:pointer}
.rm-more-btn:hover{background:var(--surface-2)}
.rm-chip:hover{border-color:var(--amber);background:var(--amber-soft)}
.rm-chip .arr{color:var(--amber-ink);font-family:var(--font-mono)}
.rm-chip .n{font-family:var(--font-mono);font-size:11.5px;color:var(--ink-dim);background:var(--surface-2);border-radius:999px;padding:1px 8px}
.az-nav{display:flex;flex-wrap:wrap;gap:5px;margin-bottom:16px;position:sticky;top:58px;background:color-mix(in srgb,var(--bg) 94%,transparent);backdrop-filter:blur(10px);padding:8px 0;z-index:50;border-bottom:1px solid var(--line)}
.search-box{position:static!important;top:auto!important;padding:12px!important}
.search-row{display:flex;align-items:stretch;gap:8px}
.search-field{flex:1;min-width:0}
.search-go{border:none;border-radius:var(--radius);background:var(--amber-btn,#965d0f);color:#fffcf4;font:700 14px var(--font-body);padding:0 18px;cursor:pointer;min-height:44px;flex:0 0 auto;margin-left:0}
.az-btn{font-family:var(--font-mono);font-size:13px;font-weight:700;color:var(--ink-dim);background:var(--surface);border:1px solid var(--line);border-radius:8px;width:34px;height:34px;display:flex;align-items:center;justify-content:center;cursor:pointer;transition:all .12s}
.az-btn:hover{border-color:var(--amber);color:var(--amber)}
.az-btn.has{color:var(--ink);border-color:var(--line-strong)}
.az-btn.miss{opacity:.35;cursor:default}
.letter-group{margin-bottom:6px;border:1px solid var(--line);border-radius:12px;background:var(--surface);overflow:hidden}
.letter-group>summary{list-style:none;cursor:pointer;display:flex;align-items:center;gap:10px}
.letter-group>summary::-webkit-details-marker{display:none}
.lh-l{min-width:22px}
.lh-n{margin-left:auto;font-size:12px;font-weight:600;color:var(--ink-dim)}
.lh-chev{color:var(--ink-dim);transition:transform .2s;flex:0 0 auto}
.letter-group[open]>summary .lh-chev{transform:rotate(180deg)}
.letter-group>.place-list{padding:2px 0 6px}
.letter-head{font-family:var(--font-display);font-size:1.35rem;font-weight:700;color:var(--amber);padding:12px 4px 8px;position:sticky;top:106px;background:color-mix(in srgb,var(--bg) 94%,transparent);backdrop-filter:blur(8px);z-index:40;border-bottom:1px solid var(--line)}
.place-list{display:flex;flex-direction:column;gap:6px;padding-top:8px}
.place-row{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius-sm);overflow:hidden;animation:fadeUp .35s ease both}
.place-row.open{border-color:var(--amber)}
.pr-head{display:flex;align-items:center;gap:10px;padding:11px 14px;cursor:pointer;user-select:none}
.pr-head:hover{background:var(--surface-2)}
.pr-dots{width:9px;height:9px;border-radius:50%;background:var(--amber);flex-shrink:0}
.pr-name{flex:1;font-weight:700;font-size:14px;text-decoration:none;color:inherit}
.pr-n{font-family:var(--font-mono);font-size:11.5px;color:var(--ink-dim);white-space:nowrap}
.pr-chev{color:var(--ink-dim);transition:transform .25s;flex-shrink:0}
.place-row.open .pr-chev{transform:rotate(180deg)}
.pr-body{max-height:0;overflow:hidden;transition:max-height .3s ease}
.place-row.open .pr-body{max-height:800px}
.pr-inner{padding:4px 14px 12px;border-top:1px dashed var(--line-strong)}
.route-chip{display:inline-flex;align-items:center;gap:6px;background:var(--surface-2);border:1px solid var(--line);border-radius:999px;padding:5px 12px;font-size:12.5px;font-weight:600;color:var(--ink);cursor:pointer;transition:all .13s;margin:3px 4px 3px 0;text-decoration:none;opacity:0}
.route-chip:hover{border-color:var(--amber);background:var(--amber-soft);color:var(--ink)}
.route-chip .arr{color:var(--amber-ink);font-family:var(--font-mono);font-size:11.5px}
.route-chip .n{font-family:var(--font-mono);font-size:11px;color:var(--ink-dim)}
.place-row .route-chip{opacity:0}
.place-row.open .route-chip{animation:popIn .34s cubic-bezier(.22,.61,.36,1) both;animation-delay:calc(min(var(--i),42)*13ms)}
@keyframes popIn{0%{opacity:0;transform:scale(.82) translateY(6px)}100%{opacity:1;transform:none}}
.pr-empty{padding:10px 4px;font-size:12px;color:var(--ink-dim)}
.reveal{opacity:0;transform:translateY(20px);transition:opacity .55s cubic-bezier(.22,.61,.36,1),transform .55s cubic-bezier(.22,.61,.36,1)}
.reveal.in{opacity:1;transform:none}
.empty{padding:34px 16px;text-align:center;color:var(--ink-dim);display:none;animation:fadeUp .3s ease both}
.empty svg{width:34px;height:34px;opacity:.5;margin-bottom:10px}
.empty b{display:block;color:var(--ink);font-size:15px;margin-bottom:3px}
@media(max-width:700px){.az-nav{top:114px;padding:7px 0;gap:5px}.letter-head{position:static;font-size:1.15rem}}
@media(max-width:640px){.place-grid{grid-template-columns:repeat(2,1fr)}.search-row{flex-wrap:wrap}.search-field{flex:1 0 100%}.search-go{flex:1;min-height:42px}.search-field input{font-size:16px}}
@media(prefers-reduced-motion:reduce){.reveal,.eyebrow svg,.live-dot,.place-row .route-chip,.place-card,.tagline,.hero h1{animation:none!important;transition:none!important;opacity:1!important;transform:none!important}}
</style>"""


# --- JS (reads data from embedded JSON at runtime) ---
_btt_js = """<script>
var BTT=JSON.parse(document.getElementById('bttData').textContent);
var ROWS=[],LETTERS="";
(function(){
  var ps=Object.keys(BTT);
  ps.sort(function(a,b){return a.localeCompare(b)});
  for(var i=0;i<ps.length;i++){
    var p=ps[i],L=p[0].toUpperCase();
    if(!/[A-Z]/.test(L))L="#";
    ROWS.push([p,L,BTT[p]]);
    if(LETTERS.indexOf(L)<0)LETTERS+=L;
  }
})();
function slug(s){return(s||'').toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-+|-+$/g,'')}
function renderAZ(){
  var nav=document.getElementById("azNav");nav.innerHTML="";
  LETTERS.split("").sort().forEach(function(L){
    var has=ROWS.some(function(r){return r[1]===L});
    var b=document.createElement("button");
    b.className="az-btn "+(has?"has":"miss");
    b.textContent=L;
    if(has)b.onclick=function(){var el=document.getElementById("L"+L);if(el){el.open=true;el.scrollIntoView({behavior:"smooth",block:"start"})}};
    nav.appendChild(b);
  });
}
function togglePlace(head,e){
  if(e&&e.target.closest("a"))return;
  var row=head.parentElement,inner=row.querySelector(".pr-inner");
  var place=row.getAttribute("data-place");
  if(!inner.children.length){
    var routes=BTT[place]||[];
    inner.innerHTML=routes.map(function(r,ci){
      var href=slug(place)+'-to-'+slug(r[0]);
      return '<a class="route-chip" style="--i:'+ci+'" href="'+href+'"><span class="arr">\\u2192</span><span class="to">'+r[0]+'</span><span class="n">'+r[1]+((r[1]===1)?' bus':' buses')+'</span></a>';
    }).join("")||'<div class="pr-empty"><span class="label-en">No routes</span><span class="label-bn">কোনো রুট নেই</span></div>';
  }
  row.classList.toggle("open");
}
var __bttTimer=null;
function qsearch(q){
  document.getElementById("q").value=q;doSearchNow();
  var t=document.getElementById("routeMatchesSec");
  if(t&&t.style.display!=="none")t.scrollIntoView({behavior:"smooth",block:"start"});
}
function doSearch(){
  if(__bttTimer)clearTimeout(__bttTimer);
  __bttTimer=setTimeout(doSearchNow,90);
}
function doSearchNow(){
  var qRaw=document.getElementById("q").value.trim(),q=qRaw.toLowerCase();
  var isBn=document.body.classList.contains("lang-bn");
  var info=document.getElementById("resultInfo"),empty=document.getElementById("emptyState");
  var rm=document.getElementById("routeMatchesSec"),rmc=document.getElementById("rmChips");
  var pop=document.getElementById("popSection");
  var groups=document.querySelectorAll(".letter-group");
  if(!q){
    groups.forEach(function(g){g.style.display="";g.classList.add("in");g.querySelectorAll(".place-row").forEach(function(r){r.style.display="";r.classList.remove("open")});});
    info.style.display="none";empty.style.display="none";rm.style.display="none";pop.style.display="";
    return;
  }
  pop.style.display="none";
  var twoPart=q.match(/^(.+?)\\s+(?:to|->|-)\\s+(.+)$/i);
  var p1=twoPart?twoPart[1].trim():"",p2=twoPart?twoPart[2].trim():"";
  var shown=0,routeChips=[],firstHead=null;
  groups.forEach(function(g){
    var any=false;
    g.querySelectorAll(".place-row").forEach(function(r){
      var n=r.getAttribute("data-place"),nl=n.toLowerCase();
      var rs=BTT[n]||[];
      if(twoPart){
        var oHit=nl.indexOf(p1)>=0,oRev=nl.indexOf(p2)>=0;
        var rowHit=false;
        if(oHit||oRev){
          rs.forEach(function(rt){
            var dl=rt[0].toLowerCase();
            if(((oHit&&dl.indexOf(p2)>=0)||(oRev&&dl.indexOf(p1)>=0))&&routeChips.length<30){
              rowHit=true;
              var href=slug(n)+'-to-'+slug(rt[0]);
              routeChips.push('<a class="rm-chip" href="'+href+'">'+n+' <span class="arr">\\u2192</span> '+rt[0]+' <span class="n">'+rt[1]+((rt[1]===1)?' bus':' buses')+'</span></a>');
            }
          });
        }
        if(rowHit){any=true;shown++;r.style.display="";}else{r.style.display="none";}
        return;
      }
      var hit=nl.indexOf(q)>=0;
      if(hit){any=true;shown++;r.style.display="";if(!firstHead)firstHead=r.querySelector(".pr-head");}else r.style.display="none";
      rs.forEach(function(rt){
        if(rt[0].toLowerCase().indexOf(q)>=0&&routeChips.length<24){
          var href=slug(n)+'-to-'+slug(rt[0]);
          routeChips.push('<a class="rm-chip" href="'+href+'">'+n+' <span class="arr">\\u2192</span> '+rt[0]+' <span class="n">'+rt[1]+((rt[1]===1)?' bus':' buses')+'</span></a>');
        }
      });
    });
    g.style.display=any?"":"none";
    if(any){g.classList.add("in");if(twoPart||shown<=20)g.open=true;}
  });
  if(shown===1&&firstHead&&!firstHead.parentElement.classList.contains("open")){togglePlace(firstHead);}
  window.__rmAll=routeChips;
  window.__rmExpanded=false;
  if(routeChips.length>10){
    var moreLbl=isBn?("সব "+routeChips.length+"টি রুট দেখুন"):"Show all "+routeChips.length+" routes";
    rmc.innerHTML=routeChips.slice(0,10).join("")+'<button type="button" class="rm-more-btn" id="rmMoreBtn" onclick="bjToggleRmAll()">'+moreLbl+'</button>';
  }else{
    rmc.innerHTML=routeChips.join("");
  }
  rm.style.display=routeChips.length?"":"none";
  info.textContent=isBn?("“"+qRaw+"”: "+shown+"টি স্থান, "+routeChips.length+(routeChips.length>=24?"+":"")+"টি রুট"):("Showing "+shown+" places and "+routeChips.length+(routeChips.length>=24?"+":"")+" routes matching \\u201c"+qRaw+"\\u201d");
  info.style.display="block";
  if(!shown&&!routeChips.length){bjBusSearch(q,rm,rmc,info,empty);}else{empty.style.display="none";}
}
function bjToggleRmAll(){
  var rmc=document.getElementById("rmChips");
  if(!rmc||!window.__rmAll)return;
  var isBn=document.body.classList.contains("lang-bn");
  window.__rmExpanded=!window.__rmExpanded;
  if(window.__rmExpanded){
    var lessLbl=isBn?"কম রুট দেখুন":"Show fewer routes";
    rmc.innerHTML=window.__rmAll.join("")+'<button type="button" class="rm-more-btn" id="rmMoreBtn" onclick="bjToggleRmAll()">'+lessLbl+'</button>';
  }else{
    var moreLbl=isBn?("সব "+window.__rmAll.length+"টি রুট দেখুন"):"Show all "+window.__rmAll.length+" routes";
    rmc.innerHTML=window.__rmAll.slice(0,10).join("")+'<button type="button" class="rm-more-btn" id="rmMoreBtn" onclick="bjToggleRmAll()">'+moreLbl+'</button>';
  }
}
function bjBusSearch(q,rm,rmc,info,empty){
  if(window.__bjBuses){
    var hits=window.__bjBuses.filter(function(b){return (b.bus_name||"").toLowerCase().indexOf(q)>=0;}).slice(0,24);
    if(hits.length){
      var chips=hits.map(function(b){
        return '<a class="rm-chip" href="../#/bus/'+encodeURIComponent(b.id)+'">'+(b.bus_name||"Bus")+(b.departure_time?' <span class="n">'+b.departure_time+'</span>':'')+(b.origin?' <span class="n">'+b.origin+' '+(b.destination||"")+'</span>':'')+'</a>';
      }).join("");
      rmc.innerHTML=chips;
      rm.style.display="";
      info.textContent="Showing "+hits.length+" bus services matching "+q;
      info.style.display="block";
      empty.style.display="none";
      return;
    }
  }
  if(!window.__bjBuses&&window.fetch){
    fetch("../data/app-index.json").then(function(r){return r.json();}).then(function(d){
      window.__bjBuses=(d&&d.buses)?d.buses:[];
      bjBusSearch(q,rm,rmc,info,empty);
    }).catch(function(){});
    return;
  }
  empty.style.display="block";
  var sug=document.getElementById("emptySug");
  if(sug&&window.bjRenderSuggestBox&&sug.getAttribute("data-q")!==q){
    sug.setAttribute("data-q",q);
    window.bjRenderSuggestBox(sug,{route:q});
  }
}
function countUp(el,target,dur){
  var s=performance.now();
  function tk(now){
    var p=Math.min(1,(now-s)/dur);
    var e=1-Math.pow(1-p,3);
    el.textContent=Math.round(target*e).toLocaleString("en-IN");
    if(p<1)requestAnimationFrame(tk);
  }
  requestAnimationFrame(tk);
}
function initAnim(){
  document.querySelectorAll("[data-count]").forEach(function(el){
    var n=parseInt(el.getAttribute("data-count"),10);
    if(window.matchMedia&&window.matchMedia("(prefers-reduced-motion:reduce)").matches){el.textContent=n.toLocaleString("en-IN");return}
    countUp(el,n,1200);
  });
  var q=document.getElementById("q"),cb=document.getElementById("clearBtn");
  if(q&&cb)q.addEventListener("input",function(){cb.style.display=q.value?"flex":"none"});
  if("IntersectionObserver" in window){
    var io=new IntersectionObserver(function(es){
      es.forEach(function(e){if(e.isIntersecting){e.target.classList.add("in");io.unobserve(e.target)}});
    },{rootMargin:"0px 0px -8% 0px"});
    document.querySelectorAll(".reveal").forEach(function(el){io.observe(el)});
  }else{
    document.querySelectorAll(".reveal").forEach(function(el){el.classList.add("in")});
  }
}
(function(){
  try{
    var t=localStorage.getItem("bj-theme")||localStorage.getItem("seo-theme");
    if(t==="dark")document.documentElement.setAttribute("data-theme","dark");
    var l=null;
    try{l=localStorage.getItem("bj-lang")||localStorage.getItem("seo-lang")}catch(e){}
    if(!l&&((navigator.language||"").toLowerCase().indexOf("bn")===0))l="bn";
    if(l==="bn"){
      document.body.classList.add("lang-bn");
      var q=document.getElementById("q");
      if(q)q.placeholder="যেমন: এসপ্ল্যানেড, দীঘা, বাঁকুড়া...";
    }
  }catch(e){}
  renderAZ();
  initAnim();
})();
</script>"""

_index_body = f"""{_btt_css}

<div class="breadcrumb"><a href="../"><span class="label-en">Home</span><span class="label-bn">হোম</span></a><span class="sep">/</span><span><span class="label-en">Bus Time Table</span><span class="label-bn">বাস টাইমটেবিল</span></span></div>

<div class="hero">
  <h1><span class="label-en">West Bengal <span class="accent">Bus Time Table</span></span><span class="label-bn">পশ্চিমবঙ্গ <span class="accent">বাস টাইম টেবিল</span></span></h1>
  <p class="tagline"><span class="label-en">Daily timings across SBSTC, WBTC, NBSTC &amp; private operators.</span><span class="label-bn">SBSTC, WBTC, NBSTC ও বেসরকারি বাসের দৈনিক সময়সূচী।</span></p>
  <div class="hero-nav-row"><a class="hero-stops-pill" href="../via/"><span class="label-en">Browse All Bus Stops A–Z &rarr;</span><span class="label-bn">সব বাস স্টপ তালিকা A–Z &rarr;</span></a><a class="hero-stops-pill" href="../kolkata-city-routes"><span class="label-en">Kolkata City Buses &rarr;</span><span class="label-bn">কলকাতা সিটি বাস &rarr;</span></a></div>
  <div class="stat-chips">
    <span class="stat-chip"><strong data-count="{_total_places}">{_total_places:,}</strong> <span class="label-en">places</span><span class="label-bn">স্থান</span></span>
    <span class="stat-chip"><strong data-count="{_total_routes}">{_total_routes:,}</strong> <span class="label-en">routes</span><span class="label-bn">রুট</span></span>
    <span class="stat-chip"><strong data-count="{_total_buses}">{_total_buses:,}</strong> <span class="label-en">buses</span><span class="label-bn">বাস</span></span>
  </div>
</div>

<div class="search-box">
  <div class="search-row">
    <div class="search-field">
      <label><svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="10.5" cy="10.5" r="6.5"/><path d="m20 20-4.3-4.3"/></svg> <span class="live-dot"></span> <span class="label-en">Search place or route</span><span class="label-bn">স্থান বা রুট খুঁজুন</span></label>
      <input id="q" type="text" placeholder="e.g. Esplanade, Digha, Bankura..." oninput="doSearch()" onkeydown="if(event.key==='Enter')doSearchNow()" autocomplete="off">
    </div>
    <button class="search-go" id="goBtn" type="button" onclick="doSearchNow()"><span class="label-en">Search</span><span class="label-bn">খুঁজুন</span></button>
    <button class="clear-btn" id="clearBtn" onclick="document.getElementById('q').value='';doSearchNow()" title="Clear"><svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M18 6 6 18M6 6l12 12"/></svg></button>
  </div>
  <div class="qchips">
    <span class="qchips-l"><span class="label-en">Quick:</span><span class="label-bn">দ্রুত:</span></span>
    {_quick_html}
  </div>
</div>
<div class="result-info" id="resultInfo"></div>

<div class="ad-zone" id="ad1"></div>

<section class="section" id="routeMatchesSec" style="display:none">
  <h2 class="section-title"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 8a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v2a2 2 0 0 0 0 4v2a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-2a2 2 0 0 0 0-4z"/><path d="M10 6v12" stroke-dasharray="2 3"/></svg> <span class="label-en">Matching Routes</span><span class="label-bn">মিলছে এমন রুট</span></h2>
  <div class="chip-row" id="rmChips"></div>
</section>

<section class="section" id="trunkRoutesSec">
  <h2 class="section-title"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M5 12h14m-6-6 6 6-6 6"/></svg> <span class="label-en">Popular West Bengal Bus Routes &amp; Operators</span><span class="label-bn">জনপ্রিয় পশ্চিমবঙ্গ বাস রুট ও অপারেটর</span></h2>
  <div class="qchips" style="margin-top:0">
    <a class="qchip" href="asansol-to-kolkata">Asansol → Kolkata</a>
    <a class="qchip" href="durgapur-to-kolkata">Durgapur → Kolkata</a>
    <a class="qchip" href="kolkata-to-asansol">Kolkata → Asansol</a>
    <a class="qchip" href="kolkata-to-digha">Kolkata → Digha</a>
    <a class="qchip" href="digha-to-kolkata">Digha → Kolkata</a>
    <a class="qchip" href="asansol-to-karunamoyee">Asansol → Karunamoyee</a>
    <a class="qchip" href="bankura-to-kolkata">Bankura → Kolkata</a>
    <a class="qchip" href="burdwan-to-kolkata">Burdwan → Kolkata</a>
    <a class="qchip" href="siliguri-to-cooch-behar">Siliguri → Cooch Behar</a>
    <a class="qchip" href="cooch-behar-to-siliguri">Cooch Behar → Siliguri</a>
    <a class="qchip" href="alipurduar-to-siliguri">Alipurduar → Siliguri</a>
    <a class="qchip" href="kolkata-to-malda">Kolkata → Malda</a>
    <a class="qchip" href="manbazar-to-purulia">Manbazar → Purulia</a>
    <a class="qchip" href="bankura-to-jhargram">Bankura → Jhargram</a>
    <a class="qchip bj-op-chip-ic" href="sbstc-buses">{brand_icon("sbstc", 20, "bttSb")} SBSTC Bus Timetable</a>
    <a class="qchip bj-op-chip-ic" href="nbstc-buses">{brand_icon("nbstc", 20, "bttNb")} NBSTC Bus Timetable</a>
    <a class="qchip bj-op-chip-ic" href="wbtc-buses">{brand_icon("wbtc", 20, "bttWb")} WBTC Bus Timetable</a>
    <a class="qchip bj-op-chip-ic" href="volvo-ac-buses">{brand_icon("volvo-ac", 20, "bttVo")} Volvo AC Buses</a>
    <a class="qchip bj-op-chip-ic" href="shyamoli-paribahan-buses">{brand_icon("shyamoli", 20, "bttSh")} Shyamoli Paribahan</a>
    <a class="qchip bj-op-chip-ic" href="../kolkata-city-bus-timetable">{brand_icon("kolkata-city", 20, "bttKc")} Kolkata City Bus</a>
  </div>
</section>

<section class="section" id="popSection">
  <h2 class="section-title"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 21s-7-6.1-7-11.3A7 7 0 0 0 5 9.7C5 14.9 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.3"/></svg> <span class="label-en">Popular Starting Places</span><span class="label-bn">জনপ্রিয় ছাড়ার জায়গা</span></h2>
  <div class="place-grid">
{_popular_html}
  </div>
</section>

<section class="section">
  <h2 class="section-title"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 6h18M3 12h18M3 18h12"/></svg> <span class="label-en">All Places &middot; A to Z</span><span class="label-bn">সব জায়গা &middot; A–Z</span></h2>
  <div class="az-nav" id="azNav"></div>
  <div id="azGroups">{_az_html}</div>
  <div class="empty" id="emptyState">
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>
    <b><span class="label-en">No matches found</span><span class="label-bn">কিছু পাওয়া যায়নি</span></b><span class="label-en">Try a different place name or route below</span><span class="label-bn">অন্য নাম লিখুন বা মিসিং বাসের তথ্য দিন</span>
    <div id="emptySug" style="margin-top:14px"></div>
  </div>
</section>

<div class="ad-zone" id="ad2"></div>

<section class="section">
  <h2 class="section-title"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="9"/><path d="M12 11v5.5M12 7.5h.01"/></svg> <span class="label-en">Frequently Asked Questions</span><span class="label-bn">সাধারণ প্রশ্নোত্তর</span></h2>
  <div class="faq-list">
{_faq_html}
  </div>
</section>

<script type="application/json" id="bttData">{_btt_json_str}</script>
{_btt_js}"""


_index_schema = (
    website_schema()
    + "\n"
    + breadcrumb_schema([
        ("Home", "/"),
        ("Bus Timetable", "/bus-time-table/"),
    ])
)


with open(
    os.path.join(OUT, "index.html"),
    "w",
    encoding="utf-8",
) as f:
    f.write(
        shell(
            f"West Bengal Bus Time Table ({_total_buses:,}+ Buses & Stands) | {SITE_NAME}",
            (
                f"West Bengal bus time table: {_total_buses:,}+ buses across {_total_routes:,} routes "
                "& 500+ stands (SBSTC, NBSTC, WBTC, Pvt). Check first–last times & stops."
            ),
            f"{BASE}/bus-time-table/",
            _index_body,
            _index_schema,
        )
    )


# Kolkata city bus (CSTC / WBTC) route pages — cstc-<route>. These were never
# in the sitemap; add them so Google can find the city route pages.
try:
    _cstc = json.load(open("data/cstc_city_bus_timetable.json", encoding="utf-8"))
    _cstc = _cstc.get("routes", _cstc)
    for _r in _cstc:
        _rs = re.sub(r"[^a-z0-9]+", "-", str(_r).lower()).strip("-")
        sitemap_urls.append(f"{BASE}/bus-time-table/cstc-{_rs}")
except FileNotFoundError:
    pass

# ------------------------------------------------------------
# SITEMAP
# ------------------------------------------------------------

sitemap = [
    '<?xml version="1.0" encoding="UTF-8"?>',
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    (
        "<url>"
        f"<loc>{BASE}/</loc>"
        f"<lastmod>{LASTMOD}</lastmod>"
        "<priority>1.0</priority>"
        "</url>"
    ),
    (
        "<url>"
        f"<loc>{BASE}/bus-time-table/</loc>"
        f"<lastmod>{LASTMOD}</lastmod>"
        "<priority>0.9</priority>"
        "</url>"
    ),
]


# URLs that are 301-redirected in _redirects must not appear in the sitemap —
# a sitemap should list only canonical, 200-OK URLs.
_redirected = set()
try:
    with open("_redirects", encoding="utf-8") as _rf:
        for _line in _rf:
            _line = _line.strip()
            if not _line or _line.startswith("#"):
                continue
            _parts = _line.split()
            if len(_parts) < 2:
                continue
            _src = _parts[0]
            _redirected.add(BASE + _src.rstrip("/"))
            if _src.endswith(".html"):
                _redirected.add(BASE + _src[:-5].rstrip("/"))
except FileNotFoundError:
    pass

_seen = set()
for _other_sm in ("sitemap-city.xml", "sitemap-popular.xml"):
    if os.path.exists(_other_sm):
        _seen.update(re.findall(r"<loc>([^<]+)</loc>", open(_other_sm, encoding="utf-8").read()))
for url in sitemap_urls:
    if url in _seen or url.rstrip("/") in _redirected:
        continue
    _seen.add(url)
    sitemap.append(
        "<url>"
        f"<loc>{url}</loc>"
        f"<lastmod>{LASTMOD}</lastmod>"
        "<priority>0.7</priority>"
        "</url>"
    )


sitemap.append("</urlset>")


with open(
    "sitemap.xml",
    "w",
    encoding="utf-8",
) as f:
    f.write("\n".join(sitemap))


# ------------------------------------------------------------
# ROBOTS
# ------------------------------------------------------------

_sm = f"Sitemap: {BASE}/sitemap-index.xml\n" if os.path.exists("sitemap-index.xml") else "".join(
    f"Sitemap: {BASE}/{name}\n"
    for name in ("sitemap.xml", "sitemap-extra.xml", "sitemap-city.xml",
                 "sitemap-popular.xml", "sitemap-via.xml")
    if os.path.exists(name)
)
with open(
    "robots.txt",
    "w",
    encoding="utf-8",
) as f:
    f.write("User-agent: *\n" "Allow: /\n\n" + _sm)


# ------------------------------------------------------------
# CLEANUP: remove zombie pages the generators no longer emit
# (stale via pages + ghost route pages whose data no longer exists)
# ------------------------------------------------------------

import glob as _glob

_live_via = {w for w in written if "-via-" in w}
_fwd_slugs = {f"{slug(o)}-to-{slug(t)}" for (o, t) in route_meta}
_rev_slugs = {f"{slug(t)}-to-{slug(o)}" for (o, t) in route_meta}
_removed = []
for p in _glob.glob(os.path.join(OUT, "*.html")):
    fn = os.path.basename(p)
    if fn == "index.html" or fn.endswith("-buses.html"):
        continue
    if fn.startswith("buses-from-"):
        if fn not in written:
            os.remove(p)
            _removed.append(fn)
        continue
    if "-via-" in fn:
        if fn not in _live_via:
            os.remove(p)
            _removed.append(fn)
        continue
    if "-to-" in fn:
        base = fn[:-5]
        if base not in _fwd_slugs and base not in _rev_slugs:
            os.remove(p)
            _removed.append(fn)

print(f"cleanup: removed {len(_removed)} stale pages")

# ------------------------------------------------------------
# SUMMARY
# ------------------------------------------------------------

print(
    json.dumps(
        {
            "route_pages": len(route_meta),
            "place_pages": len(top_places),
            "via_pages": via_count,
            "total_generated_pages": len(written) + 1,
            "sitemap_urls": len(sitemap_urls) + 2,
            "site_base": BASE,
        },
        ensure_ascii=False,
        indent=2,
    )
)



