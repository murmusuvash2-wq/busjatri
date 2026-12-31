#!/usr/bin/env python3
"""BusJatri Mobile-First Route Content, Regional Intelligence & Researched SEO Guide Engine.

Generates:
1. "About Route" section (<section class="seo-section about-route">) with accurate
   chronological timings, separated govt/private operators, highway corridor mapping,
   stand/terminal boarding notes, departure-wave cadence, and anti-duplication SEO prose.
2. "Via Corridor Guide" (<section class="seo-section about-route">) for *-via-*.html pages.
3. Supports curated route overrides in content/about-route/<origin-slug>-to-<dest-slug>.json
   (with automatic alias normalization so burdwan/bardhaman, medinipur/midnapore etc. share notes).
4. Maps routes to dedicated BusJatri Travel & Stand Guides (/guides/<slug>).
"""

import hashlib
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.components.icons import svg_icon
from scripts.geo.route_geo import (
    calculate_route_distance,
    calculate_approx_time,
    calculate_fare,
    format_duration,
    get_stop_coords,
    haversine_km,
    resolve_od_coords,
)


def esc(s):
    return html.escape(str(s or ""), quote=True)


BN_DIGITS = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")
TIME_RE = re.compile(r"^\s*(\d{1,2})[:.](\d{2})\s*(AM|PM|am|pm|A\.M\.|P\.M\.)?\s*$")


def bn_num(n):
    return str(n).translate(BN_DIGITS)


def parse_minutes(t):
    """Parse '6:30 AM', '14:20', etc. into minutes from midnight (0..1439) or None."""
    if not t:
        return None
    m = re.search(r"(\d{1,2})[:.](\d{2})\s*(AM|PM|am|pm|A\.M\.|P\.M\.)?", str(t))
    if not m:
        return None
    h, mi = int(m.group(1)), int(m.group(2))
    ap = (m.group(3) or "").replace(".", "").upper()
    if mi > 59:
        return None
    if ap == "AM":
        h = 0 if h == 12 else h
    elif ap == "PM":
        h = 12 if h == 12 else (h + 12 if h < 12 else h)
    if h > 23:
        return None
    return h * 60 + mi


def fmt_12h(mins):
    if mins is None:
        return None
    h24 = (mins // 60) % 24
    m = mins % 60
    ap = "AM" if h24 < 12 else "PM"
    h12 = h24 % 12 or 12
    return f"{h12}:{m:02d} {ap}"


def bn_time_phrase(mins, time_str=None):
    """Return accurate Bengali time with correct part-of-day label (ভোর/সকাল/দুপুর/বিকেল/সন্ধ্যা/রাত)."""
    if mins is None:
        return bn_num(time_str or "")
    h24 = (mins // 60) % 24
    m = mins % 60
    h12 = h24 % 12 or 12
    if 4 <= h24 < 6:
        tod = "ভোর"
    elif 6 <= h24 < 12:
        tod = "সকাল"
    elif 12 <= h24 < 16:
        tod = "দুপুর"
    elif 16 <= h24 < 18:
        tod = "বিকেল"
    elif 18 <= h24 < 20:
        tod = "সন্ধ্যা"
    else:
        tod = "রাত"
    return f"{tod} {bn_num(f'{h12}:{m:02d}')}"


def bn_duration_str(dur_text):
    """Convert '6h 30m', '45 mins', '2 hours' cleanly into Bengali."""
    s = str(dur_text or "").strip()
    if not s or s == "—":
        return "—"
    if any("\u0980" <= ch <= "\u09ff" for ch in s):
        return s
    hm = re.search(r"(\d+)\s*h(?:ours?|rs?)?\s*(?:(\d+)\s*m(?:ins?)?)?", s, re.I)
    if hm:
        h = int(hm.group(1))
        m = int(hm.group(2)) if hm.group(2) else 0
        if m:
            return f"{bn_num(h)} ঘণ্টা {bn_num(m)} মিনিট"
        return f"{bn_num(h)} ঘণ্টা"
    mm = re.search(r"(\d+)\s*m", s, re.I)
    if mm:
        return f"{bn_num(int(mm.group(1)))} মিনিট"
    return bn_num(s)


BN_PLACES = {
    "aantpur": "আন্টপুর", "antpur": "আন্টপুর", "ahiritola": "আহিরীটোলা",
    "alisha": "আলিশা (বর্ধমান)", "alisha-bus-stand": "আলিশা বাস স্ট্যান্ড",
    "amity-university": "অ্যামিটি ইউনিভার্সিটি", "amlasuli": "আমলাশুলি", "amta": "আমতা",
    "anandapur": "আনন্দপুর", "aurangabad-bihar": "ঔরঙ্গাবাদ (বিহার)",
    "2-no-rail-gate": "২ নম্বর রেল গেট", "58-gate": "৫৮ গেট (গড়চুমুক)",
    "baduria": "বাদুড়িয়া", "banduan": "বান্দোয়ান", "basanti-chowmatha": "বাসন্তী চৌমাথা",
    "belgachia": "বেলগাছিয়া", "belpahari": "বেলপাহাড়ি", "bongaon": "বনগাঁ",
    "chinsurah": "চুঁচুড়া", "daspur": "দাসপুর", "delhi": "দিল্লি",
    "dhulagarh": "ধূলাগড়", "dhulian": "ধুলিয়ান", "dhumsai": "ধুমসাই", "dobhi": "ডোভি",
    "chakdaha": "চাকদহ", "santiniketan": "শান্তিনিকেতন", "uluberia": "উলুবেড়িয়া",
    "esplanade-metro": "এসপ্ল্যানেড মেট্রো", "falta": "ফলতা", "gadiara": "গাদিয়াড়া",
    "gadkhali": "গদখালি", "garchumuk": "গড়চুমুক", "ghatakpukur": "ঘটকপুকুর",
    "goaltore": "গোয়ালতোড়", "golf-green": "গল্ফগ্রিন", "gosaba": "গোসাবা",
    "haldia-via-kolkata": "হলদিয়া (ভায়া কলকাতা)", "hingalganj": "হিঙ্গলগঞ্জ",
    "hoomgarh": "হুমগড়", "indas": "ইন্দাস", "itaberia": "ইটাবেড়িয়া",
    "jhalda": "ঝালদা", "jharkhali": "ঝড়খালি", "joypur": "জয়পুর",
    "kamalgazi": "কামালগাজি", "kanksa": "কাঁকসা", "kantakhali": "কাঁটাখালি",
    "kashipur": "কাশীপুর", "kenjakura": "কেঞ্জাকুড়া", "keshiary": "কেশিয়ারি",
    "khardah": "খড়দহ", "kolkata-a-c": "কলকাতা (এসি)", "konnagar": "কোন্নগর",
    "kudghat": "কুঁদঘাট", "kukrahati": "কুঁকড়াহাটি", "lalgarh": "লালগড়",
    "mandarmani": "মন্দারমণি", "mangalkot": "মঙ্গলকোট", "manihara": "মনিহারা",
    "mayapur": "মায়াপুর", "moyna": "ময়না", "mukundapur": "মুকুন্দপুর",
    "narayangarh": "নারায়ণগড়", "nayagram": "নয়াগ্রাম", "pandua": "পাণ্ডুয়া",
    "park-circus": "পার্ক সার্কাস", "parnasree": "পর্ণশ্রী",
    "paarashya": "পারাশ্যা", "parashya": "পারাশ্যা", "jorehira": "জোড়হীরা", "hatjor": "হাটজোড়",
    "patharchapuri": "পাথরচাপুরি", "patharpratima": "পাথরপ্রতিমা", "patrasayer": "পাত্রসায়ের",
    "pingla": "পিংলা", "raghunathpur": "রঘুনাথপুর", "rajchandrapur": "রাজচন্দ্রপুর",
    "ramgarh": "রামগড়", "ramnagar": "রামনগর", "ranchi": "রাঁচি", "ranibandh": "রানীবাঁধ",
    "sabang": "সবং", "sankrail": "সাঁকরাইল", "sarenga": "সারেঙ্গা", "sasaram": "সাসারাম",
    "shikarpur": "শিকারপুর", "shyampur": "শ্যামপুর", "siliguri-courtmore": "শিলিগুড়ি কোর্টমোড়",
    "solpatta": "শোলপাট্টা", "sonakhali": "সোনাখালি", "sonamukhi": "সোনামুখী",
    "titagarh": "টিটাগড়", "unitech-gate-1": "ইউনিটেক গেট ১", "varanasi": "বারাণসী",
    "adra": "আদ্রা", "ahiran": "আহিরণ", "airport": "এয়ারপোর্ট", "airport-gate": "এয়ারপোর্ট গেট",
    "airport-gate-1": "এয়ারপোর্ট গেট ১", "airport-gate-3": "এয়ারপোর্ট গেট ৩",
    "airport-gate-no-3": "এয়ারপোর্ট গেট নং ৩", "airport-terminal": "এয়ারপোর্ট টার্মিনাল",
    "ajodhya-hills": "অযোধ্যা পাহাড়", "alipurduar": "আলিপুরদুয়ার", "amdanga": "আমডাঙা",
    "amtala": "আমতলা", "andal": "অন্ডাল", "arambag": "আরামবাগ", "arambagh": "আরামবাগ",
    "argoal": "আরগোয়াল", "arsha": "আর্শা", "asansol": "আসানসোল", "babughat": "বাবুঘাট",
    "bagbazar": "বাগবাজার", "bagdogra": "বাগডোগরা", "baghmundi": "বাঘমুন্ডি", "bagnan": "বাগনান",
    "bagrakot": "বাগরাকোট", "baguiati": "বাগুইআটি", "baharampur": "বহরমপুর", "bakkhali": "বকখালি",
    "bakshi": "বক্সি", "bally": "বালি", "bally-halt": "বালি হল্ট", "bally-khal": "বালি খাল",
    "ballygunge": "বালিগঞ্জ", "ballygunge-station": "বালিগঞ্জ স্টেশন", "ballygunge-stn": "বালিগঞ্জ স্টেশন",
    "ballyhalt": "বালি হল্ট", "balrampur": "বলরামপুর", "balurghat": "বালুরঘাট", "bandel": "বান্দেল",
    "bandwan": "বান্দোয়ান", "bankura": "বাঁকুড়া", "bankura-bus-stand": "বাঁকুড়া (বাস স্ট্যান্ড)",
    "bankura-bypass": "বাঁকুড়া (বাইপাস)", "bankura-gobindanagar": "বাঁকুড়া (গোবিন্দনগর)",
    "bankura-more": "বাঁকুড়া (মোড়)", "bankura-pump-more": "বাঁকুড়া (পাম্প মোড়)",
    "bankura-satighat-bridge": "বাঁকুড়া (সতীঘাট ব্রিজ)", "bankura-station": "বাঁকুড়া (স্টেশন)",
    "barabazar": "বড়বাজার", "barakar": "বরাকর", "barasat": "বারাসাত",
    "barasat-chapadali": "বারাসাত চাপাড়ালি", "barddhaman": "বর্ধমান",
    "barddhaman-alisha-bus-stand": "বর্ধমান আলিশা বাস স্ট্যান্ড",
    "barddhaman-nawabhat-bus-stand": "বর্ধমান নবাহাট বাস স্ট্যান্ড",
    "barddhaman-tinkonia": "বর্ধমান তিনকোণিয়া", "bardhaman": "বর্ধমান",
    "bardhaman-alisha-bus-stand": "বর্ধমান (আলিশা বাস স্ট্যান্ড)",
    "bardhaman-nawabhat-bus-stand": "বর্ধমান (নবাহাট বাস স্ট্যান্ড)",
    "barjora": "বড়জোড়া", "barrackpore": "ব্যারাকপুর", "barrackpore-court": "ব্যারাকপুর কোর্ট",
    "baruipur": "বারুইপুর", "basirhat": "বসিরহাট", "batanagar": "বাটানগর", "bbd-bag": "বিবিডি বাগ",
    "behala": "বেহালা", "behala-14-no": "বেহালা ১৪ নম্বর", "behala-chowrasta": "বেহালা চৌরাস্তা",
    "behala-chowrastha": "বেহালা চৌরাস্তা", "belda": "বেলদা", "beldanga": "বেলডাঙা",
    "belghoria": "বেলঘরিয়া", "beliatore": "বেলিয়াতোড়", "benachity": "বেনাচিটি",
    "berhampore": "বহরমপুর", "berhampur": "বহরমপুর", "bhowanipore": "ভবানীপুর", "binpur": "বিনপুর",
    "bishnupur": "বিষ্ণুপুর", "bishnupur-bankura": "বিষ্ণুপুর (বাঁকুড়া)", "boga": "বোগা",
    "bolpur": "বোলপুর", "budbud": "বুদবুদ", "buniadpur": "বুনিয়াদপুর", "burdwan": "বর্ধমান",
    "burdwan-tinkonia": "বর্ধমান তিনকোণিয়া", "burra-bazar": "বড়বাজার", "canning": "ক্যানিং",
    "central-jail": "সেন্ট্রাল জেল", "chanchal": "চাঁচল", "chandannagar": "চন্দননগর",
    "chander": "চাঁদর", "chandrakona-road": "চন্দ্রকোনা রোড", "chandrakona-town": "চন্দ্রকোনা টাউন",
    "chetla": "চেতলা", "chhatna": "ছাতনা", "chiria-more": "চিড়িয়ামোড়",
    "chittaranjan": "চিত্তরঞ্জন", "coach-behar": "কোচবিহার", "contai": "কাঁথি",
    "contai-central": "কাঁথি সেন্ট্রাল", "contai-central-bus-stand": "কাঁথি সেন্ট্রাল বাস স্ট্যান্ড",
    "cooch-behar": "কোচবিহার", "coochbehar": "কোচবিহার", "coronation-bridge": "করোনেশন ব্রিজ",
    "dainhat": "দাঁইহাট", "dakshineswar": "দক্ষিণেশ্বর", "dalkhola": "ডালখোলা",
    "damdim": "ডামডিম", "dankuni": "ডানকুনি", "dantan": "দাঁতন", "darjeeling": "দার্জিলিং",
    "debra": "দেবরা", "dhamakhali": "ধামাখালি", "dhanbad": "ধানবাদ", "dharmatala": "ধর্মতলা",
    "dhubulia": "ধুবুলিয়া", "dhupguri": "ধূপগুড়ি", "diamond": "ডায়মন্ড হারবার",
    "diamond-harbour": "ডায়মন্ড হারবার", "digha": "দীঘা", "dinhata": "দিনহাটা",
    "dum-dum": "ডামডাম", "dum-dum-stn": "ডামডাম স্টেশন", "dumdum": "ডামডাম", "dunlop": "ডানলপ",
    "durgachak": "দূর্গাচক", "durgachak-central-bus-stand": "দূর্গাচক সেন্ট্রাল বাস স্ট্যান্ড",
    "durgapur": "দুর্গাপুর", "durgapur-bus-stand": "দুর্গাপুর (বাস স্ট্যান্ড)",
    "durgapur-city-center": "দুর্গাপুর (সিটি সেন্টার)", "durgapur-city-centre": "দুর্গাপুর সিটি সেন্টার",
    "durgapur-expressway": "দুর্গাপুর (এক্সপ্রেসওয়ে)", "durgapur-station": "দুর্গাপুর (স্টেশন)",
    "eco-space": "ইকোস্পেস", "ecospace": "ইকোস্পেস", "egra": "এগরা", "em-bypass": "ইএম বাইপাস",
    "esplanade": "এসপ্ল্যানেড", "falakata": "ফালাকাটা", "farakka": "ফারাক্কা",
    "fatapukur": "ফাটাপুকুর", "fulbari": "ফুলবাড়ি", "fulkusma": "ফুলকুসমা",
    "gangarampur": "গঙ্গারামপুর", "garhbeta": "গড়বেতা", "garhbhowanipur": "গড়ভবানীপুর",
    "garia": "গড়িয়া", "garia-bus-stand": "গড়িয়া বাস স্ট্যান্ড", "garia-depot": "গড়িয়া ডিপো",
    "gariahat": "গড়িয়াহাট", "gazole": "গাজোল", "ghatal": "ঘাটাল", "gopiballabpur": "গোপীবল্লভপুর",
    "gopiganj": "গোপীগঞ্জ", "guskara": "গুসকরা", "habra": "হাবড়া", "habra-depot": "হাবড়া ডিপো",
    "habra-station": "হাবড়া স্টেশন", "haldia": "হলদিয়া", "haldia-township": "হলদিয়া টাউনশিপ",
    "hasnabad": "হাসনাবাদ", "hazra": "হাজরা", "howrah": "হাওড়া",
    "howrah-bridge-east": "হাওড়া ব্রিজ পূর্ব", "howrah-maidan": "হাওড়া ময়দান",
    "howrah-station": "হাওড়া স্টেশন", "howrah-stn": "হাওড়া স্টেশন", "ilam-bazar": "ইলাম বাজার",
    "ilambazar": "ইলাম বাজার", "islampur": "ইসলামপুর", "itahar": "ইটাহার",
    "jadavpore": "যাদবপুর", "jadavpur": "যাদবপুর", "jadavpur-8b": "যাদবপুর ৮বি",
    "jalpaiguri": "জলপাইগুড়ি", "jalpaiguri-bypass": "জলপাইগুড়ি বাইপাস", "jamuria": "জামুড়িয়া",
    "jangipur": "জঙ্গীপুর", "jhargram": "ঝাড়গ্রাম", "joka": "জোকা",
    "joka-tram-depot": "জোকা ট্রাম ডিপো", "kabilepur": "কবিলেপুর", "kaijuri-bazar": "কৈজুরী বাজার",
    "kakdwip": "কাকদ্বীপ", "kaliachak": "কালিয়াচক", "kalimpong": "কালিম্পং", "kalna": "কালনা",
    "kalyani": "কল্যাণী", "kandi": "কান্দি", "kandra": "কান্দ্রা", "kanthi": "কাঁথি",
    "karimpur": "করিমপুর", "karunamoyee": "করুণাময়ী", "katwa": "কাটোয়া",
    "kharagpur": "খড়্গপুর", "kharagpur-station": "খড়্গপুর স্টেশন",
    "kharagpur-town": "খড়্গপুর (টাউন)", "khatra": "খাতড়া", "kirnahar": "কীর্ণাহার",
    "kishanganj": "কিশনগঞ্জ", "koch-bihar": "কোচবিহার", "kolaghat": "কোলাঘাট",
    "kolkata": "কলকাতা", "kolkata-babughat": "কলকাতা (বাবুঘাট)",
    "kolkata-dharmatala": "কলকাতা (ধর্মতলা)", "kolkata-esplanade": "কলকাতা (এসপ্ল্যানেড)",
    "kolkata-karunamoyee": "কলকাতা (করুণাময়ী)", "kolkata-santragachi": "কলকাতা (সাঁতরাগাছি)",
    "kolkata-station": "কলকাতা স্টেশন", "kolkata-stn": "কলকাতা স্টেশন",
    "krishnanagar": "কৃষ্ণনগর", "kurseong": "কার্শিয়াং", "lalgola": "লালগোলা",
    "madhyamgram": "মধ্যমগ্রাম", "mainaguri": "ময়নাগুড়ি", "malancha": "মালঞ্চ",
    "malbazar": "মালবাজার", "malda": "মালদা", "manbazar": "মানবাজার",
    "mathabhanga": "মাথাভাঙ্গা", "mecheda": "মেছেদা", "medinipur": "মেদিনীপুর",
    "memari": "মেমারি", "midnapore": "মেদিনীপুর", "midnapur": "মেদিনীপুর",
    "midnapur-central-bus-stand": "মেদিনীপুর সেন্ট্রাল বাস স্ট্যান্ড", "milk-colony": "মিল্ক কলোনি",
    "mohar": "মোহর", "moynaguri": "ময়নাগুড়ি", "mukutmanipur": "মুকুটমণিপুর",
    "nababhat": "নবাবহাট", "nabadwip": "নবদ্বীপ", "nabadwip-dham": "নবদ্বীপ ধাম",
    "nabanna": "নবান্ন", "nager-bazar": "নগরবাজার", "naihati": "নৈহাটি", "naktala": "নাকতলা",
    "namkhana": "নামখানা", "nandigram": "নন্দীগ্রাম", "napara": "নাপাড়া",
    "new-digha": "নিউ দীঘা", "new-town": "নিউ টাউন", "newtown": "নিউটাউন",
    "odlabari": "ওদলাবাড়ি", "oodlabari": "ওদলাবাড়ি", "paikpara": "পাইকপাড়া",
    "panagarh": "পানাগড়", "panitanki": "পানিট্যাঙ্কি", "panskura": "পাঁশকুড়া",
    "panshkura": "পাঁশকুড়া", "park-st": "পার্ক স্ট্রিট", "park-street": "পার্ক স্ট্রিট",
    "phulia": "ফুলিয়া", "puri": "পুরী", "purulia": "পুরুলিয়া", "raiganj": "রায়গঞ্জ",
    "raipur": "রাইপুর", "rajabazar": "রাজাবাজার", "rajarhat": "রাজারহাট", "ramganj": "রামগঞ্জ",
    "rampurhat": "রামপুরহাট", "ranaghat": "রানাঘাট", "raniganj": "রানিগঞ্জ",
    "ranikuthi": "রানিকুঠি", "rashbehari-ave": "রাসবিহারী অ্যাভিনিউ", "regent-park": "রিজেন্ট পার্ক",
    "rishra": "রিষড়া", "sahararhat": "সাহারারহাট", "sainthia": "সাঁইথিয়া",
    "sainthia-town": "সাঁইথিয়া টাউন", "salar": "সালার", "salt-lake": "সল্টলেক",
    "saltlake": "সল্টলেক", "saltlake-karunamoyee": "সল্টলেক করুণাময়ী", "salugara": "সালুগাড়া",
    "samsi": "সামসি", "santragachi": "সাঁতরাগাছি", "science-city": "সায়েন্স সিটি",
    "sealdah": "শিয়ালদহ", "sealdah-rajabazar": "শিয়ালদহ-রাজাবাজার", "sector-v": "সেক্টর ফাইভ",
    "serampore": "শ্রীরামপুর", "sevoke": "সেবক", "shaktigarh": "শক্তিগড়",
    "shantipur": "শান্তিপুর", "shapoorji": "শাপুরজি", "sheikhdighi": "শেখদিঘি",
    "shyambazar": "শ্যামবাজার", "silda": "শিলদা", "siliguri": "শিলিগুড়ি",
    "siliguri-tncbt": "শিলিগুড়ি (টিএনসিবিটি)", "sinthi-more": "সিন্থি মোড়", "sitai": "সিতাই",
    "sonachura": "সোনাচুড়া", "sujapur": "সুজাপুর", "suri": "সিউড়ি", "taki": "টাকি",
    "tamluk": "তমলুক", "tapan": "তপন", "tarakeshwar": "তারকেশ্বর", "tarakeswar": "তারকেশ্বর",
    "tarapith": "তারাপীঠ", "taratala": "তারাতলা", "tarkeshwar": "তারকেশ্বর",
    "tatanagar": "টাটানগর", "thakurpukur": "ঠাকুরপুকুর", "tollygunge": "টালিগঞ্জ",
    "tollygunge-metro": "টালিগঞ্জ মেট্রো", "ultadanga": "উল্টোডাঙ্গা",
    "dishergarh": "দিশেরগড়", "sutaboi": "সুতাবই", "baisnabghata": "বৈষ্ণবঘাটা",
    "kestopur": "কেষ্টপুর", "jorehira": "জোড়হীরা", "chhatna": "ছাতনা",
    "saltora": "শালতোড়া", "tiluri": "তিলুড়ি", "madhukunda": "মধুকুণ্ডা",
}


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", str(s or "").lower()).strip("-")


# Canonical lookup aliases for place intel & override matching
PLACE_CANON = {
    "esplanade": "kolkata-esplanade", "dharmatala": "kolkata-esplanade",
    "kolkata-dharmatala": "kolkata-esplanade", "kolkata": "kolkata",
    "kolkata-a-c": "kolkata", "babughat": "babughat", "kolkata-babughat": "babughat",
    "karunamoyee": "karunamoyee", "kolkata-karunamoyee": "karunamoyee",
    "saltlake-karunamoyee": "karunamoyee", "salt-lake": "karunamoyee", "saltlake": "karunamoyee",
    "howrah-stn": "howrah-station", "howrah": "howrah-station",
    "kolkata-santragachi": "santragachi",
    "airport-gate": "airport", "airport-gate-1": "airport", "airport-gate-3": "airport",
    "airport-gate-no-3": "airport", "airport-terminal": "airport", "kolkata-airport": "airport",
    "bardhaman": "burdwan", "barddhaman": "burdwan",
    "barddhaman-nawabhat-bus-stand": "nababhat", "bardhaman-nawabhat-bus-stand": "nababhat",
    "barddhaman-alisha-bus-stand": "alisha", "bardhaman-alisha-bus-stand": "alisha",
    "durgapur-city-center": "durgapur", "durgapur-city-centre": "durgapur",
    "durgapur-station": "durgapur-station", "durgapur-bus-stand": "durgapur",
    "benachity": "benachity",
    "midnapore": "medinipur", "midnapur": "medinipur", "midnapur-central-bus-stand": "medinipur",
    "contai-central": "contai", "contai-central-bus-stand": "contai", "kanthi": "contai",
    "siliguri-tncbt": "siliguri", "siliguri-junction": "siliguri",
    "coochbehar": "cooch-behar", "coach-behar": "cooch-behar", "koch-bihar": "cooch-behar",
    "berhampore": "baharampur", "berhampur": "baharampur",
    "tarakeswar": "tarkeshwar", "tarakeshwar": "tarkeshwar",
    "arambag": "arambagh", "panshkura": "panskura",
    "barasat-chapadali": "barasat", "habra-depot": "habra", "habra-station": "habra",
    "haldia-township": "haldia", "durgachak": "haldia", "durgachak-central-bus-stand": "haldia",
    "garia-bus-stand": "garia", "garia-depot": "garia",
    "new-digha": "digha", "old-digha": "digha", "digha-border-bus-stand": "digha",
    "bankura-bus-stand": "bankura", "bankura-gobindanagar": "bankura",
    "bishnupur-bankura": "bishnupur", "sainthia-town": "sainthia",
    "kharagpur-station": "kharagpur", "kharagpur-town": "kharagpur",
    "sealdah-rajabazar": "sealdah", "jadavpore": "jadavpur", "jadavpur-8b": "jadavpur",
    "tollygunge-metro": "tollygunge", "dumdum": "dum-dum", "dum-dum-stn": "dum-dum",
    "ecospace": "new-town", "eco-space": "new-town", "shapoorji": "new-town", "sector-v": "karunamoyee",
}


def canon_place(name):
    s = slug(name)
    if s in PLACE_CANON:
        return PLACE_CANON[s]
    base = re.sub(r"-(station|stn|bus-stand|bustand|depot|more|terminal|bypass|a-c)$", "", s)
    return PLACE_CANON.get(base, s)


# Stand / hub / district intelligence for 80+ West Bengal terminals & towns
# Each entry: (stand_label_en, stand_label_bn, board_tip_en, board_tip_bn, tag, guide_slug)
PLACE_PROFILES = {
    "kolkata": ("Central Kolkata terminals (Esplanade / Babughat)", "কলকাতা টার্মিনাল (এসপ্ল্যানেড / বাবুঘাট)",
                "Board long-distance buses near Esplanade (Metro exit Gate 1/2) or Babughat strand bay; Salt Lake routes also depart from Karunamoyee.",
                "দীর্ঘ দূরত্বের বাস এসপ্ল্যানেড (মেট্রো গেট ১/২ সংলগ্ন) বা বাবুঘাট থেকে ছাড়ে; সল্টলেকের দিক থেকে গেলে করুণাময়ী থেকেও বাস মেলে।",
                "metro-hub", "esplanade-babughat-bus-stand-guide"),
    "kolkata-esplanade": ("Esplanade / Dharmatala Bus Terminus", "এসপ্ল্যানেড / ধর্মতলা বাস টার্মিনাস",
                "Check the SBSTC/NBSTC reservation counter bays along Rani Rashmoni Avenue / Shaheed Minar side; reach directly via Blue or Green Line Metro.",
                "শহীদ মিনার ও রানি রাসমণি রোডের পাশে SBSTC/NBSTC কাউন্টার বে থেকে বাস ছাড়ে; ব্লু বা গ্রিন লাইন মেট্রোতে সহজেই পৌঁছানো যায়।",
                "metro-hub", "esplanade-babughat-bus-stand-guide"),
    "babughat": ("Babughat Bus Stand (Strand Road)", "বাবুঘাট বাস স্ট্যান্ড (স্ট্র্যান্ড রোড)",
                "Private night coaches and intercity buses line up beside Strand Road near Eden Gardens and Howrah Ferry Ghat.",
                "ইডেন গার্ডেন্স ও স্ট্র্যান্ড রোড সংলগ্ন বাবুঘাট থেকে প্রাইভেট ইন্টারসিটি ও নাইট কোচ ছাড়ে।",
                "metro-hub", "esplanade-babughat-bus-stand-guide"),
    "karunamoyee": ("Karunamoyee Central Bus Terminus (Salt Lake)", "করুণাময়ী সেন্ট্রাল বাস টার্মিনাস (সল্টলেক)",
                "Connected directly to Karunamoyee Metro station (Green Line); serves IT commuters from Sector V/New Town alongside Durgapur, Burdwan, Asansol & Digha express bays.",
                "গ্রিন লাইন মেট্রোর করুণাময়ী স্টেশনের ঠিক পাশে এই টার্মিনাস; সেক্টর ফাইভ ও নিউটাউন যাত্রীদের জন্য দুর্গাপুর, বর্ধমান, আসানসোল ও দীঘার বাস এখান থেকে সহজে মেলে।",
                "metro-hub", "karunamoyee-salt-lake-bus-stand-guide"),
    "howrah-station": ("Howrah Station Bus Terminus", "হাওড়া স্টেশন বাস টার্মিনাস",
                "Located right outside the Old & New Railway Complexes (Metro Green Line terminal), ideal for immediate train-to-bus transfers toward Hooghly, Midnapore, Bankura & Kolkata corridors.",
                "হাওড়া রেল স্টেশনের বাইরে (গ্রিন লাইন মেট্রো সংলগ্ন) অবস্থিত হওয়ায় ট্রেন থেকে নেমে সরাসরি হুগলি, মেদিনীপুর ও বাঁকুড়ার বাস ধরা যায়।",
                "rail-hub", "howrah-santragachi-airport-bus-guide"),
    "santragachi": ("Santragachi Bus Terminus (NH-16 / Kona Expy)", "সাঁতরাগাছি বাস টার্মিনাস (কোনা এক্সপ্রেসওয়ে)",
                "Sits near Santragachi Junction on Kona Expressway, bypassing central Kolkata traffic for Midnapore, Kharagpur, Haldia & Digha buses.",
                "সাঁতরাগাছি জংশন ও কোনা এক্সপ্রেসওয়ের কাছে হওয়ায় শহরের যানজট এড়িয়ে মেদিনীপুর, হলদিয়া ও দীঘার বাস তাড়াতাড়ি হাইওয়েতে ওঠে।",
                "rail-hub", "howrah-santragachi-airport-bus-guide"),
    "airport": ("Netaji Subhas Chandra Bose Airport / VIP Road", "কলকাতা এয়ারপোর্ট / ভিআইপি রোড",
                "WBTC VS & AC airport shuttles operate from Gate 1/2 bays, while long-distance buses pick up along VIP Road & Belghoria Expressway.",
                "বিমানবন্দরের ১/২ নম্বর গেটের কাছ থেকে WBTC ভিএস ও এসি শাটল চলে এবং ভিআইপি রোড বরাবর দীর্ঘ দূরত্বের বাস দাঁড়ায়।",
                "airport", "airport-newtown-ac-shuttle-bus-guide"),
    "barasat": ("Barasat Chapadali / Colony More", "বারাসাত চাপাড়ালি / কলোনি মোড়",
                "North 24 Parganas' key junction linking Jessore Road, NH-12 (Krishnanagar/North Bengal) and Taki Road buses; accessible via Sealdah–Bangaon/Hasnabad local trains.",
                "যশোর রোড ও NH-12-এর গুরুত্বপূর্ণ মোড় বারাসাত চাপাড়ালি থেকে উত্তরবঙ্গ, কৃষ্ণনগর, বসিরহাট ও দীঘার বাস পাওয়া যায়।",
                "suburban", "barasat-champadali-north-24parganas-guide"),
    "habra": ("Habra Bus Depot / Jessore Road", "হাবড়া বাস ডিপো / যশোর রোড",
                "Major transit hub along Jessore Road serving North 24 Parganas commuters as well as long-distance SBSTC coaches toward Digha and Durgapur.",
                "যশোর রোডের হাবড়া ডিপো ও স্টেশন এলাকা থেকে জেলা রুটের পাশাপাশি দীঘা ও দুর্গাপুরগামী সরকারি ও বেসরকারি বাস ছাড়ে।",
                "suburban", "sbstc-nbstc-wbtc-bus-booking-guide"),
    "garia": ("Garia Bus Stand (6 No. / Kamalgazi)", "গড়িয়া বাস স্ট্যান্ড (৬ নম্বর / কামালগাজি)",
                "Southern Kolkata hub near Kavi Nazrul / Shahid Khudiram Metro stations connecting EM Bypass, Sonarpur, Baruipur and coastal Digha coaches.",
                "দক্ষিণ কলকাতার গড়িয়া স্ট্যান্ড মেট্রো স্টেশনের কাছে হওয়ায় দক্ষিণ ২৪ পরগনা ও দীঘাগামী বাসে ওঠা সহজ।",
                "metro-hub", "sbstc-nbstc-wbtc-bus-booking-guide"),
    "nabanna": ("Nabanna / Mandirtala (Howrah)", "নবান্ন / মন্দিরতলা (হাওড়া)",
                "Busy government secretariat transit node near Vidyasagar Setu (Second Hooghly Bridge), linking Kolkata metro corridors with Kona Expressway.",
                "দ্বিতীয় হুগলি সেতুর কাছে নবান্ন ও মন্দিরতলা থেকে কলকাতার বিভিন্ন প্রান্ত ও হাওড়ার সরকারি এসি বাস চলাচল করে।",
                "metro-hub", "howrah-santragachi-airport-bus-guide"),
    "new-town": ("New Town / Eco Space / Shapoorji", "নিউটাউন / ইকোস্পেস / শাপুরজি",
                "Modern IT-corridor bus hub along Biswa Bangla Sarani served mainly by WBTC AC & electric city buses connecting Airport, Howrah and South Kolkata.",
                "বিশ্ববাংলা সরণি বরাবর নিউটাউন ও শাপুরজি থেকে বিমানবন্দর, হাওড়া ও দক্ষিণ কলকাতার দিকে নিয়মিত সরকারি এসি বাস চলে।",
                "metro-hub", "airport-newtown-ac-shuttle-bus-guide"),
    "sealdah": ("Sealdah / Rajabazar Bus Hub", "শিয়ালদহ / রাজাবাজার বাস মোড়",
                "Direct feeder beside Sealdah Railway Terminus connecting suburban Eastern Railway passengers to APC Road, Esplanade and Airport routes.",
                "শিয়ালদহ রেল স্টেশনের বাইরে থেকেই এপিসি রোড, এসপ্ল্যানেড ও বিমানবন্দরগামী সিটি বাস সহজে মেলে।",
                "rail-hub", "howrah-santragachi-airport-bus-guide"),
    "digha": ("Digha Bus Stand (Old Digha & New Digha)", "দীঘা বাস স্ট্যান্ড (ওল্ড ও নিউ দীঘা)",
                "Buses terminate near Old Digha sea-beach bay and New Digha Border Stand; keep buffer time before departure on Sunday afternoons.",
                "ওল্ড দীঘা ও নিউ দীঘা বর্ডার বাস স্ট্যান্ড থেকেই ফেরার বাস ছাড়ে; রবিবারের বিকেলে ভিড় বেশি থাকায় আগে পৌঁছানো ভালো।",
                "coastal", "kolkata-to-digha-bus-travel-guide"),
    "contai": ("Contai Central Bus Stand (Kanthi)", "কাঁথি সেন্ট্রাল বাস স্ট্যান্ড",
                "Key Purba Medinipur coastal interchange linking NH-116B Digha traffic with Egra, Nandigram, Haldia and Kolkata services.",
                "পূর্ব মেদিনীপুরের কাঁথি সেন্ট্রাল স্ট্যান্ড থেকে দীঘা, এগরা, হলদিয়া ও কলকাতাগামী সমস্ত বাস ধরা যায়।",
                "coastal", "haldia-contai-purba-medinipur-bus-guide"),
    "haldia": ("Haldia Township / Durgachak Stand", "হলদিয়া টাউনশিপ / দুর্গাচক",
                "Port and industrial hub served by frequent WBTC/SBSTC AC expresses via NH-116 and Nandakumar crossing.",
                "বন্দর ও শিল্পনগরী হলদিয়া ও দুর্গাচক থেকে নন্দকুমার-কোলাঘাট হাইওয়ে ধরে কলকাতার দিকে নিয়মিত এসি ও সাধারণ বাস চলে।",
                "industrial", "haldia-contai-purba-medinipur-bus-guide"),
    "kolaghat": ("Kolaghat Highway Halt (NH-16)", "কোলাঘাট হাইওয়ে মোড় (NH-16)",
                "Famous Rupnarayan bridge crossing & highway refreshment halt where Kolkata-Digha, Haldia and Midnapore buses make brief pickups.",
                "রূপনারায়ণ সেতু সংলগ্ন কোলাঘাট মোড় হলো দীঘা, মেদিনীপুর ও হলদিয়াগামী বাসের প্রধান হাইওয়ে বিরতি ও বোর্ডিং পয়েন্ট।",
                "highway-junction", "kolkata-to-digha-bus-travel-guide"),
    "mecheda": ("Mecheda Bypass / Rail Crossing", "মেছেদা বাইপাস / স্টেশন মোড়",
                "Major railway-to-highway transfer point between NH-16 and NH-116 serving Tamluk, Haldia and Ghatal commuters.",
                "মেছেদা রেল স্টেশনের কাছে হাইওয়ে মোড় থেকে তমলুক, হলদিয়া, পাঁশকুড়া ও কলকাতার বাস ঘন ঘন পাওয়া যায়।",
                "highway-junction", "kolkata-to-digha-bus-travel-guide"),
    "panskura": ("Panskura Station & Bypass", "পাঁশকুড়া স্টেশন ও বাইপাস",
                "Busy South Eastern Railway junction connecting Ghatal, Chandrakona and Burdwan district buses with NH-16.",
                "পাঁশকুড়া জংশনের পাশ থেকে ঘাটাল, চন্দ্রকোনা, বর্ধমান ও মেদিনীপুরগামী বাস নিয়মিত চলাচল করে।",
                "rail-hub", "sbstc-nbstc-wbtc-bus-booking-guide"),
    "medinipur": ("Medinipur Central Bus Stand", "মেদিনীপুর সেন্ট্রাল বাস স্ট্যান্ড",
                "Paschim Medinipur district HQ hub linking Garhbeta, Keshpur, Jhargram, Kharagpur and coastal Digha routes.",
                "পশ্চিম মেদিনীপুরের সদর সেন্ট্রাল বাস স্ট্যান্ড থেকে খড়্গপুর, ঝাড়গ্রাম, গড়বেতা ও দীঘার সমস্ত প্রধান বাস ছাড়ে।",
                "district-hq", "midnapore-kharagpur-bus-stand-guide"),
    "kharagpur": ("Kharagpur Station / Chowrangi (NH-16)", "খড়্গপুর স্টেশন / চৌরঙ্গী মোড়",
                "Major rail-highway junction connecting Midnapore town, IIT belt, Belda, Digha and interstate Odisha/Jharkhand corridors.",
                "খড়্গপুর স্টেশন ও চৌরঙ্গী মোড় থেকে মেদিনীপুর, বেলদা, দীঘা ও ঝাড়গ্রামের বাস সহজে মেলে।",
                "rail-hub", "midnapore-kharagpur-bus-stand-guide"),
    "jhargram": ("Jhargram Bus Stand", "ঝাড়গ্রাম বাস স্ট্যান্ড",
                "Jangalmahal forest-belt hub linking Salboni, Lalgarh, Midnapore, Bankura and Kolkata express coaches via Lodhasuli/NH-16.",
                "জঙ্গলমহলের কেন্দ্র ঝাড়গ্রাম থেকে মেদিনীপুর, বাঁকুড়া, সিলদা ও কলকাতাগামী সরকারি ও বেসরকারি বাস চলাচল করে।",
                "jangalmahal", "bankura-purulia-jangalmahal-bus-guide"),
    "bankura": ("Bankura Gobindanagar Central Bus Stand", "বাঁকুড়া গোবিন্দনগর সেন্ট্রাল বাস স্ট্যান্ড",
                "Primary terminal near Gobindanagar & Satighat connecting Mukutmanipur, Khatra, Bishnupur, Durgapur, Purulia and Digha.",
                "বাঁকুড়ার গোবিন্দনগর সেন্ট্রাল বাস স্ট্যান্ড থেকেই দুর্গাপুর, কলকাতা, পুরুলিয়া, খাতড়া ও দীঘার প্রায় সব বাস ছাড়ে।",
                "jangalmahal", "bankura-gobindanagar-bus-stand-guide"),
    "bishnupur": ("Bishnupur Bus Stand (Bankura)", "বিষ্ণুপুর বাস স্ট্যান্ড (বাঁকুড়া)",
                "Terracotta heritage town sitting on SH-2 between Bankura, Arambagh and Midnapore highway corridors.",
                "পোড়ামাটির শহর বিষ্ণুপুর SH-2 হাইওয়েতে অবস্থিত, যেখান থেকে বাঁকুড়া, আরামবাগ, মেদিনীপুর ও কলকাতার বাস চলে।",
                "jangalmahal", "bishnupur-mukutmanipur-weekend-bus-guide"),
    "khatra": ("Khatra Bus Stand (near Mukutmanipur)", "খাতড়া বাস স্ট্যান্ড (মুকুটমণিপুর)",
                "Gateway to Mukutmanipur dam & Kangshabati reservoir, serving Ranibandh, Bankura, Purulia and Kolkata travelers.",
                "মুকুটমণিপুরের প্রবেশদ্বার খাতড়া স্ট্যান্ড থেকে বাঁকুড়া, পুরুলিয়া, রানিবাঁধ ও কলকাতার বাস পাওয়া যায়।",
                "jangalmahal", "bishnupur-mukutmanipur-weekend-bus-guide"),
    "purulia": ("Purulia Central Bus Terminus", "পুরুলিয়া সেন্ট্রাল বাস টার্মিনাস",
                "Western Jangalmahal HQ connecting Ajodhya Hills, Baghmundi, Manbazar, Bankura, Asansol and overnight Kolkata coaches.",
                "পুরুলিয়া টার্মিনাস থেকে অযোধ্যা পাহাড়, মানবাজার, বাঁকুড়া, আসানসোল ও কলকাতার দিবারাত্রির বাস ছাড়ে।",
                "jangalmahal", "bankura-purulia-jangalmahal-bus-guide"),
    "manbazar": ("Manbazar Bus Stand (Purulia)", "মানবাজার বাস স্ট্যান্ড (পুরুলিয়া)",
                "Key junction on Purulia–Bandwan–Jhargram hill-border corridor serving south Purulia and Bankura commuters.",
                "দক্ষিণ পুরুলিয়ার মানবাজার স্ট্যান্ড থেকে পুরুলিয়া, বান্দোয়ান, খাতড়া ও বাঁকুড়ার নিয়মিত বাস চলে।",
                "jangalmahal", "bankura-purulia-jangalmahal-bus-guide"),
    "burdwan": ("Burdwan Nawabhat & Alisha Terminus", "বর্ধমান নবাহাট ও আলিশা বাস স্ট্যান্ড",
                "Two distinct stands serve Burdwan: Nawabhat (northern routes: Suri, Berhampore, Bolpur, Bankura) and Alisha (southern GT Road: Kolkata, Durgapur, Arambagh).",
                "বর্ধমানে দুটি প্রধান স্ট্যান্ড: নবাহাট (সিউড়ি, বহরমপুর, বোলপুর, বাঁকুড়া) এবং আলিশা/উল্লাস মোড় (কলকাতা, দুর্গাপুর ও আরামবাগ রুট)।",
                "industrial", "durgapur-asansol-burdwan-gt-road-guide"),
    "nababhat": ("Barddhaman Nawabhat Bus Stand", "বর্ধমান নবাহাট বাস স্ট্যান্ড",
                "Main north-bound terminal on Suri/Katwa road serving Birbhum, Murshidabad, Bankura and Nabadwip connections.",
                "বর্ধমান নবাহাট স্ট্যান্ড মূলত বীরভূম, মুর্শিদাবাদ, নবদ্বীপ ও বাঁকুড়াগামী বাসের প্রধান কেন্দ্র।",
                "district-hq", "durgapur-asansol-burdwan-gt-road-guide"),
    "alisha": ("Barddhaman Alisha / Ullhas Terminus", "বর্ধমান আলিশা / উল্লাস বাস স্ট্যান্ড",
                "Located near NH-19 bypass, acting as the primary boarding bay for Kolkata, Karunamoyee, Panskura and Durgapur expresses.",
                "NH-19 বাইপাসের কাছে আলিশা বাস স্ট্যান্ড থেকে কলকাতা, করুণাময়ী, দুর্গাপুর ও পাঁশকুড়ার এক্সপ্রেস বাস ছাড়ে।",
                "highway-junction", "durgapur-asansol-burdwan-gt-road-guide"),
    "durgapur": ("Durgapur City Centre / Prantika / Station", "দুর্গাপুর সিটি সেন্টার / প্রান্তিকা / স্টেশন",
                "Check boarding bay carefully: SBSTC & AC Volvos originate around City Centre/Prantika, while Station stand handles Bankura, Midnapore & short GT Road shuttles.",
                "দুর্গাপুরে SBSTC ও এসি ভলভো বাস সিটি সেন্টার/প্রান্তিকা থেকে ছাড়ে এবং স্টেশন স্ট্যান্ড থেকে বাঁকুড়া ও স্থানীয় রুটের বাস মেলে।",
                "industrial", "durgapur-asansol-burdwan-gt-road-guide"),
    "durgapur-station": ("Durgapur Railway Station Bus Stand", "দুর্গাপুর রেল স্টেশন বাস স্ট্যান্ড",
                "Directly outside Durgapur Station on NH-19, linking rail passengers smoothly toward Bankura, Barjora, Benachity and Purulia.",
                "দুর্গাপুর স্টেশনের বাইরেই বাঁকুড়া, বড়জোড়া, বেনাচিটি ও পুরুলিয়াগামী বাসের কাউন্টার অবস্থিত।",
                "rail-hub", "durgapur-asansol-burdwan-gt-road-guide"),
    "benachity": ("Benachity (Prantika) Terminal, Durgapur", "বেনাচিটি (প্রান্তিকা) টার্মিনাল, দুর্গাপুর",
                "Busy Durgapur commercial market hub linking Krishnanagar, Nabadwip, Katwa and local steel-township routes.",
                "দুর্গাপুরের ব্যস্ত বেনাচিটি ও প্রান্তিকা স্ট্যান্ড থেকে কৃষ্ণনগর, নবদ্বীপ ও কাটোয়ার বাস নিয়মিত ছাড়ে।",
                "industrial", "durgapur-asansol-burdwan-gt-road-guide"),
    "asansol": ("Asansol City Bus Stand (GT Road)", "আসানসোল সিটি বাস স্ট্যান্ড (জিটি রোড)",
                "Coal-belt transit hub on NH-19 connecting Raniganj, Chittaranjan, Dhanbad, Purulia, Nabadwip, Krishnanagar and Kolkata.",
                "শিল্পাঞ্চল আসানসোলের জিটি রোড বাস স্ট্যান্ড থেকে কলকাতা, পুরুলিয়া, নবদ্বীপ, কৃষ্ণনগর ও চিত্তরঞ্জনের বাস ছাড়ে।",
                "industrial", "durgapur-asansol-burdwan-gt-road-guide"),
    "raniganj": ("Raniganj Punjabi More (NH-19)", "রানিগঞ্জ পঞ্জাবি মোড় (NH-19)",
                "Major highway junction where NH-19 merges with the Bankura–Mejia corridor across the Damodar river.",
                "NH-19 ও দামোদর সেতু (মেজিয়া-বাঁকুড়া রোড)-এর সংযোগস্থল রানিগঞ্জ মোড় থেকে দুই দিকেরই অসংখ্য বাস মেলে।",
                "industrial", "durgapur-asansol-burdwan-gt-road-guide"),
    "katwa": ("Katwa Bus Stand (Purba Bardhaman)", "কাটোয়া বাস স্ট্যান্ড (পূর্ব বর্ধমান)",
                "Bhagirathi river junction linking Burdwan, Nabadwip, Krishnanagar, Bolpur, Berhampore and Asansol buses.",
                "ভাগীরথী তীরবর্তী কাটোয়া স্ট্যান্ড থেকে বর্ধমান, বোলপুর, বহরমপুর ও আসানসোলগামী বাস চলে।",
                "district-town", "durgapur-asansol-burdwan-gt-road-guide"),
    "kalna": ("Kalna Bus Stand (Ambika Kalna)", "কালনা বাস স্ট্যান্ড (অম্বিকা কালনা)",
                "Heritage temple town along the Burdwan–Bandel belt served by frequent Nawabhat and Bandel/Howrah connectors.",
                "অম্বিকা কালনা স্ট্যান্ড থেকে বর্ধমান, নবাহাট, পান্ডুয়া ও ব্যান্ডেলের দিকে ঘন ঘন বাস চলাচল করে।",
                "district-town", "durgapur-asansol-burdwan-gt-road-guide"),
    "krishnanagar": ("Krishnanagar Bus Terminus (Nadia)", "কৃষ্ণনগর বাস টার্মিনাস (নদিয়া)",
                "Nadia district HQ along NH-12 linking Mayapur/Nabadwip ferries, Berhampore, Durgapur, Asansol and Barasat/Kolkata.",
                "নদিয়ার সদর কৃষ্ণনগর টার্মিনাস থেকে নবদ্বীপ, বহরমপুর, দুর্গাপুর, আসানসোল ও কলকাতার বাস নিয়মিত ছাড়ে।",
                "district-hq", "krishnanagar-mayapur-nadia-bus-guide"),
    "nabadwip": ("Nabadwip Bus Stand & Ghat Junction", "নবদ্বীপ বাস স্ট্যান্ড ও ঘাট",
                "Pilgrimage hub on the Bhagirathi west bank connecting Burdwan, Kalna, Katwa, Durgapur and Asansol expresses.",
                "তীর্থনগরী নবদ্বীপ থেকে বর্ধমান, কালনা, কাটোয়া, দুর্গাপুর ও আসানসোলগামী বাসের ভালো সংযোগ রয়েছে।",
                "pilgrimage", "krishnanagar-mayapur-nadia-bus-guide"),
    "baharampur": ("Berhampore Mohana Bus Terminus", "বহরমপুর মোহনা বাস টার্মিনাস",
                "Murshidabad's primary bus terminal on NH-12 serving Burdwan, Krishnanagar, Kolkata, Farakka, Malda and Suri routes.",
                "মুর্শিদাবাদের প্রধান টার্মিনাস বহরমপুর মোহনা থেকে বর্ধমান, কৃষ্ণনগর, কলকাতা, মালদা ও সিউড়ির বাস ছাড়ে।",
                "district-hq", "berhampore-mohana-murshidabad-bus-guide"),
    "suri": ("Suri Bus Stand (Birbhum HQ)", "সিউড়ি বাস স্ট্যান্ড (বীরভূম সদর)",
                "Birbhum's central terminal linking Tarapith, Rampurhat, Bolpur, Burdwan Nawabhat, Asansol and Dumka corridors.",
                "বীরভূমের সদর সিউড়ি স্ট্যান্ড থেকে তারাপীঠ, রামপুরহাট, বোলপুর, বর্ধমান নবাহাট ও আসানসোলের বাস ছাড়ে।",
                "district-hq", "bolpur-tarapith-suri-birbhum-bus-guide"),
    "bolpur": ("Bolpur Santiniketan Bus Stand", "বোলপুর শান্তিনিকেতন বাস স্ট্যান্ড",
                "Cultural & university town near Prantik/Bolpur railway stations, well linked with Burdwan, Suri, Ilambazar and Kolkata.",
                "শান্তিনিকেতনের বোলপুর স্ট্যান্ড থেকে ইলামবাজার ও পানাগড় হয়ে বর্ধমান, সিউড়ি ও কলকাতার বাস চলে।",
                "heritage", "bolpur-tarapith-suri-birbhum-bus-guide"),
    "rampurhat": ("Rampurhat Bus Stand", "রামপুরহাট বাস স্ট্যান্ড",
                "Major Birbhum rail-road hub closest to Tarapith temple, connecting Malda, Suri, Burdwan and Kolkata.",
                "তারাপীঠ সংলগ্ন রামপুরহাট স্ট্যান্ড থেকে সিউড়ি, বর্ধমান, মালদা ও কলকাতার বাস পাওয়া যায়।",
                "pilgrimage", "bolpur-tarapith-suri-birbhum-bus-guide"),
    "tarapith": ("Tarapith Bus Stand", "তারাপীঠ বাস স্ট্যান্ড",
                "Pilgrimage corridor served by direct overnight and daytime SBSTC/NBSTC/private coaches from Esplanade and Rampurhat.",
                "তীর্থক্ষেত্র তারাপীঠ থেকে কলকাতা এসপ্ল্যানেড, বর্ধমান ও রামপুরহাটের সরাসরি বাস চলে।",
                "pilgrimage", "bolpur-tarapith-suri-birbhum-bus-guide"),
    "malda": ("Malda Central Bus Terminus (Rathbari)", "মালদা সেন্ট্রাল বাস টার্মিনাস (রথবাড়ি)",
                "Central Gateway of North Bengal on NH-12 linking Farakka, Berhampore, Balurghat, Raiganj, Siliguri and overnight Kolkata Volvos.",
                "উত্তরবঙ্গের প্রবেশদ্বার মালদা রথবাড়ি টার্মিনাস থেকে রায়গঞ্জ, বালুরঘাট, শিলিগুড়ি ও কলকাতার দিবারাত্রির বাস ছাড়ে।",
                "north-bengal", "malda-rathbari-gourkanya-bus-guide"),
    "raiganj": ("Raiganj Siliguri More / Central Stand", "রায়গঞ্জ শিলিগুড়ি মোড় / স্ট্যান্ড",
                "Uttar Dinajpur hub on NH-12/SH-10A with frequent NBSTC & private buses linking Malda, Balurghat and Siliguri.",
                "উত্তর দিনাজপুরের রায়গঞ্জ থেকে মালদা, বালুরঘাট ও শিলিগুড়ির দিকে ঘন ঘন NBSTC ও বেসরকারি বাস চলে।",
                "north-bengal", "siliguri-tenzing-norgay-north-bengal-guide"),
    "balurghat": ("Balurghat Central Bus Stand", "বালুরঘাট সেন্ট্রাল বাস স্ট্যান্ড",
                "Dakshin Dinajpur district HQ linking Gangarampur, Buniadpur, Malda, Raiganj, Siliguri and overnight Kolkata expresses.",
                "দক্ষিণ দিনাজপুরের বালুরঘাট স্ট্যান্ড থেকে গঙ্গারামপুর, মালদা, রায়গঞ্জ, শিলিগুড়ি ও কলকাতার বাস ছাড়ে।",
                "north-bengal", "siliguri-tenzing-norgay-north-bengal-guide"),
    "siliguri": ("Siliguri Tenzing Norgay Terminus (TNCBT) / Junction", "শিলিগুড়ি তেনজিং নোরগে টার্মিনাস / জংশন",
                "North Bengal's mega transit hub on Hill Cart Road: long-distance NBSTC/Kolkata coaches depart TNCBT, while Darjeeling/Kalimpong shared hill cabs & buses run beside Siliguri Junction.",
                "উত্তরবঙ্গের প্রধান কেন্দ্র শিলিগুড়ি TNCBT থেকে কোচবিহার, আলিপুরদুয়ার, মালদা ও কলকাতার বাস ছাড়ে এবং জংশন থেকে দার্জিলিং-কালিম্পংয়ের বাস মেলে।",
                "north-bengal", "siliguri-tenzing-norgay-north-bengal-guide"),
    "jalpaiguri": ("Jalpaiguri Santipara / Kadamtala Stand", "জলপাইগুড়ি শান্তিপাড়া / কদমতলা",
                "Quick 1-hour connector to Siliguri via Fulbari/Bypass, also linking Mainaguri, Dhupguri and Haldibari.",
                "ফুলবাড়ি বাইপাস ধরে জলপাইগুড়ি ও শিলিগুড়ির মধ্যে সারা দিন ঘন ঘন সরকারি ও বেসরকারি বাস চলে।",
                "north-bengal", "siliguri-tenzing-norgay-north-bengal-guide"),
    "cooch-behar": ("Cooch Behar Central Terminus", "কোচবিহার সেন্ট্রাল বাস টার্মিনাস",
                "Major NBSTC division HQ operating high-frequency Dooars corridor expresses to Siliguri, Mathabhanga, Dinhata and Alipurduar.",
                "NBSTC-র অন্যতম প্রধান কেন্দ্র কোচবিহার টার্মিনাস থেকে শিলিগুড়ি, আলিপুরদুয়ার, মাথাভাঙ্গা ও দিনহাটার ঘন ঘন বাস ছাড়ে।",
                "north-bengal", "cooch-behar-alipurduar-dooars-bus-guide"),
    "mathabhanga": ("Mathabhanga Bus Stand", "মাথাভাঙ্গা বাস স্ট্যান্ড",
                "Important Cooch Behar subdivision hub connecting Falakata, Dhupguri and Siliguri via Dooars highway.",
                "মাথাভাঙ্গা স্ট্যান্ড থেকে ফালাকাটা ও ধূপগুড়ি হয়ে শিলিগুড়ি ও কোচবিহারের নিয়মিত বাস চলে।",
                "north-bengal", "cooch-behar-alipurduar-dooars-bus-guide"),
    "alipurduar": ("Alipurduar Central Terminus", "আলিপুরদুয়ার সেন্ট্রাল টার্মিনাস",
                "Eastern Dooars transit hub linking Falakata, Birpara, Hasimara, Cooch Behar and Siliguri.",
                "ডুয়ার্সের পূর্বাঞ্চলীয় কেন্দ্র আলিপুরদুয়ার থেকে ফালাকাটা, বীরপাড়া, কোচবিহার ও শিলিগুড়ির বাস পাওয়া যায়।",
                "north-bengal", "cooch-behar-alipurduar-dooars-bus-guide"),
    "darjeeling": ("Darjeeling Hill Stand / Siliguri More", "দার্জিলিং হিল স্ট্যান্ড",
                "Hill station terminus along NH-110 connecting Kurseong, Sonada, Ghum and Siliguri; allow extra buffer in fog/monsoon.",
                "NH-110 হিল কার্ট রোড ধরে কার্শিয়াং ও ঘুম হয়ে শিলিগুড়ির দিকে পাহাড়ি বাস ও শেয়ার্ড গাড়ি চলে।",
                "hill", "siliguri-tenzing-norgay-north-bengal-guide"),
    "kalimpong": ("Kalimpong Motor Stand", "কালিম্পং মোটর স্ট্যান্ড",
                "Teesta valley corridor along NH-10 connecting Sevoke, Melli and Siliguri Junction.",
                "তিস্তা উপত্যকা ও সেবক হয়ে শিলিগুড়ির সঙ্গে সংযুক্ত কালিম্পং মোটর স্ট্যান্ড থেকে নিয়মিত পাহাড়ি বাস চলে।",
                "hill", "siliguri-tenzing-norgay-north-bengal-guide"),
    "arambagh": ("Arambagh Bus Terminus (Hooghly)", "আরামবাগ বাস টার্মিনাস (হুগলি)",
                "Major agricultural junction bridging Hooghly (Tarkeshwar/Dankuni), Bankura (Bishnupur/Kotulpur) and Burdwan corridors.",
                "হুগলি, বাঁকুড়া ও বর্ধমান জেলার সংযোগস্থল আরামবাগ থেকে তারকেশ্বর, বিষ্ণুপুর, বর্ধমান ও কলকাতার অসংখ্য বাস চলে।",
                "district-town", "arambagh-tarakeswar-hooghly-bus-guide"),
    "tarkeshwar": ("Tarakeswar Bus Stand", "তারকেশ্বর বাস স্ট্যান্ড",
                "Pilgrimage & railway terminal town linking Arambagh, Bankura, Howrah, Barasat and Chinsurah routes.",
                "তারকেশ্বর মন্দির ও স্টেশন সংলগ্ন স্ট্যান্ড থেকে আরামবাগ, বাঁকুড়া, হাওড়া ও বারাসাতের বাস ছাড়ে।",
                "pilgrimage", "arambagh-tarakeswar-hooghly-bus-guide"),
    "chandrakona-road": ("Chandrakona Road (Satbankura) Crossing", "চন্দ্রকোনা রোড মোড়",
                "SH-7 / NH-14 junction connecting Bankura–Midnapore buses with Garhbeta, Ghatal and Keshpur.",
                "বাঁকুড়া–মেদিনীপুর ও গড়বেতা–ঘাটাল রুটের ব্যস্ত হাইওয়ে মোড় হলো চন্দ্রকোনা রোড।",
                "highway-junction", "bankura-purulia-jangalmahal-bus-guide"),
    "diamond-harbour": ("Diamond Harbour Bus Stand", "ডায়মন্ড হারবার বাস স্ট্যান্ড",
                "Hooghly estuary hub along NH-117 linking Esplanade, Amtala, Kakdwip and Namkhana ferry points.",
                "ডায়মন্ড হারবার রোড (NH-117) ধরে কাকদ্বীপ, নামখানা, আমতলা ও এসপ্ল্যানেডের ঘন ঘন বাস চলে।",
                "coastal", "sbstc-nbstc-wbtc-bus-booking-guide"),
    "tatanagar": ("Jamshedpur (Mango / Sakchi / Tatanagar)", "টাটানগর / জামশেদপুর",
                "Interstate industrial corridor linking Jharkhand with Purulia, Bankura, Jhargram and Kolkata across NH-18.",
                "আন্তঃরাজ্য রুটে জামশেদপুর থেকে পুরুলিয়া, ঝাড়গ্রাম, খড়্গপুর ও কলকাতার বাস চলাচল করে।",
                "interstate", "bankura-purulia-jangalmahal-bus-guide"),
}


# Expanded 80+ Bidirectional West Bengal Highway Corridors
_RAW_CORRIDORS = [
    ("kolkata", "digha", "NH-16, NH-116 & NH-116B (Kona Expressway, Kolaghat, Nandakumar & Contai)", "NH-16, NH-116 ও NH-116B (কোনা এক্সপ্রেসওয়ে, কোলাঘাট ও কাঁথি হয়ে)"),
    ("kolkata-esplanade", "digha", "NH-16, NH-116 & NH-116B via Vidyasagar Setu, Kolaghat & Contai", "বিদ্যাসাগর সেতু, কোলাঘাট ও কাঁথি হয়ে NH-16/116B করিডোর"),
    ("barasat", "digha", "Belghoria Expressway, NH-16 & NH-116B via Dunlop, Kolaghat & Contai", "বেলঘরিয়া এক্সপ্রেসওয়ে, কোলাঘাট ও কাঁথি হয়ে দীঘা করিডোর"),
    ("habra", "digha", "Jessore Road, Belghoria Expressway & NH-16/116B via Kolaghat", "যশোর রোড, বেলঘরিয়া এক্সপ্রেসওয়ে ও কোলাঘাট হয়ে হাইওয়ে রুট"),
    ("garia", "digha", "EM Bypass / Kona Expressway & NH-16/116B via Kolaghat & Contai", "ইএম বাইপাস ও কোনা এক্সপ্রেসওয়ে হয়ে কোলাঘাট-কাঁথি রুট"),
    ("karunamoyee", "digha", "EM Bypass / Vidyasagar Setu & NH-16/116B via Kolaghat", "সায়েন্স সিটি, দ্বিতীয় হুগলি সেতু ও কোলাঘাট হয়ে NH-16/116B"),
    ("kolkata", "haldia", "NH-16 & NH-116 via Kona Expressway, Kolaghat, Mecheda & Nandakumar", "NH-16 ও NH-116 (কোলাঘাট, মেছেদা ও নন্দকুমার হয়ে)"),
    ("kolkata", "medinipur", "NH-16 (Bombay Road) via Kolaghat, Debra & Kharagpur bypass", "NH-16 (বোম্বাই রোড: কোলাঘাট ও ডেবরা হয়ে)"),
    ("medinipur", "digha", "NH-16 & NH-116B via Kharagpur, Belda, Egra & Contai", "খড়্গপুর, বেলদা, এগরা ও কাঁথি হয়ে উপকূলীয় রুট"),
    ("kolkata", "jhargram", "NH-16 (Bombay Road) & NH-49 via Kolaghat, Kharagpur & Lodhasuli", "NH-16 ও NH-49 (কোলাঘাট, খড়্গপুর ও লোধাশুলি হয়ে)"),
    ("jhargram", "medinipur", "Lodhasuli – Dherua – Midnapore Jangalmahal State Highway", "লোধাশুলি ও ধেরুয়া হয়ে জঙ্গলমহল রাজ্য সড়ক"),
    ("kolkata", "burdwan", "NH-19 (Durgapur Expressway / GT Road via Dankuni, Singur & Shaktigarh)", "NH-19 (ডানকুনি, সিঙ্গুর ও শক্তিগড় হয়ে দুর্গাপুর এক্সপ্রেসওয়ে)"),
    ("karunamoyee", "burdwan", "Belghoria Expressway & NH-19 via Bally Bridge, Dankuni & Shaktigarh", "বেলঘরিয়া এক্সপ্রেসওয়ে ও NH-19 (ডানকুনি ও শক্তিগড় হয়ে)"),
    ("kolkata", "durgapur", "NH-19 (Durgapur Expressway / Grand Trunk Road via Burdwan & Panagarh)", "NH-19 (বর্ধমান ও পানাগড় হয়ে দুর্গাপুর এক্সপ্রেসওয়ে)"),
    ("kolkata-esplanade", "durgapur", "NH-19 Expressway via Dankuni, Shaktigarh & Panagarh", "ডানকুনি, শক্তিগড় ও পানাগড় হয়ে NH-19 এক্সপ্রেসওয়ে"),
    ("karunamoyee", "durgapur", "Belghoria Expressway & NH-19 via Bally, Dankuni, Burdwan & Panagarh", "বেলঘরিয়া এক্সপ্রেসওয়ে, বর্ধমান ও পানাগড় হয়ে NH-19"),
    ("kolkata", "asansol", "NH-19 (Grand Trunk Road) via Burdwan, Panagarh, Durgapur & Raniganj", "NH-19 (বর্ধমান, পানাগড়, দুর্গাপুর ও রানিগঞ্জ হয়ে জিটি রোড)"),
    ("karunamoyee", "asansol", "Belghoria Expressway & NH-19 via Burdwan, Durgapur & Raniganj", "বেলঘরিয়া এক্সপ্রেসওয়ে ও NH-19 হয়ে দুর্গাপুর-রানিগঞ্জ"),
    ("kolkata", "bankura", "NH-19 & SH-2 / SH-9 via Dankuni, Arambagh & Bishnupur (or Durgapur)", "NH-19 ও SH-2/SH-9 (আরামবাগ ও বিষ্ণুপুর হয়ে)"),
    ("bankura", "durgapur", "SH-9 & SH-2 via Beliatore, Barjora & Durgapur Barrage", "SH-9 ও SH-2 (বেলিয়াতোড়, বড়জোড়া ও ব্যারাজ হয়ে)"),
    ("bankura", "durgapur-station", "SH-9 via Beliatore, Barjora & Damodar Barrage directly to Station Stand", "বেলিয়াতোড়, বড়জোড়া ও দামোদর ব্যারাজ হয়ে দুর্গাপুর স্টেশন"),
    ("bankura", "digha", "SH-2 & NH-14 / NH-116B via Bishnupur, Garhbeta, Midnapore, Kharagpur & Contai", "বিষ্ণুপুর, গড়বেতা, মেদিনীপুর, খড়্গপুর ও কাঁথি হয়ে"),
    ("bankura", "jhargram", "SH-4 / SH-9 via Khatra, Sarenga or Lalgarh forest corridor", "খাতড়া, সারেঙ্গা বা লালগড় হয়ে জঙ্গলমহল রাজ্য সড়ক"),
    ("bankura", "tarkeshwar", "SH-2 via Bishnupur, Kotulpur, Joypur, Arambagh & Champadanga", "SH-2 (বিষ্ণুপুর, কোতুলপুর ও আরামবাগ হয়ে)"),
    ("kolkata", "purulia", "NH-19 & SH-5 / SH-9 via Durgapur/Raniganj or Bankura corridor", "NH-19 ও SH-5 (দুর্গাপুর/রানিগঞ্জ অথবা বাঁকুড়া হয়ে)"),
    ("manbazar", "purulia", "Purulia – Manbazar District Highway via Hura / Puncha", "হুড়া / পুঞ্চা হয়ে পুরুলিয়া–মানবাজার জেলা সড়ক"),
    ("krishnanagar", "benachity", "SH-14 / Nabadwip – Katwa – Durgapur Inter-District Highway", "নবদ্বীপ, কাটোয়া ও বোলপুর/পানাগড় হয়ে আন্তঃজেলা সড়ক"),
    ("nabadwip", "asansol", "Katwa – Panagarh / Guskara – Durgapur – Raniganj NH-19 corridor", "কাটোয়া, পানাগড়, দুর্গাপুর ও রানিগঞ্জ হয়ে"),
    ("nabadwip", "benachity", "Purbasthali – Katwa – Guskara / Budbud corridor into Durgapur", "পূর্বস্থলী, কাটোয়া ও বুদবুদ হয়ে দুর্গাপুর করিডোর"),
    ("asansol", "krishnanagar", "NH-19 & SH-14 via Raniganj, Durgapur, Katwa & Nabadwip", "রানিগঞ্জ, দুর্গাপুর, কাটোয়া ও নবদ্বীপ হয়ে"),
    ("nababhat", "berhampore", "NH-114 / SH-6 via Guskara, Katwa, Salar & Kandi (or Palashi)", "গুসকরা, কাটোয়া, সালার ও কান্দি হয়ে"),
    ("nababhat", "baharampur", "SH-6 / NH-114 via Katwa, Salar & Kandi", "কাটোয়া, সালার ও কান্দি হয়ে"),
    ("nababhat", "suri", "NH-114 / SH-7 via Guskara, Bhedia, Bolpur & Ilambazar / Sainthia", "গুসকরা, বোলপুর, ইলামবাজার হয়ে সিউড়ি সড়ক"),
    ("nababhat", "nabadwip", "Purbasthali – Samudragarh – Nabadwip Ganga-belt road", "পূর্বস্থলী ও সমুদ্রগড় হয়ে নবদ্বীপ রোড"),
    ("nababhat", "kalna", "Burdwan – Memari / Satgachia – Kalna State Highway", "মেমারি/সাতগাছিয়া হয়ে বর্ধমান–কালনা সড়ক"),
    ("alisha", "panskura", "Arambagh – Ghatal – Keshpur – Panskura State Highway", "আরামবাগ, ঘাটাল ও কেশপুর হয়ে পাঁশকুড়া সড়ক"),
    ("katwa", "asansol", "Katwa – Guskara – Panagarh – Durgapur – Raniganj corridor", "গুসকরা, পানাগড়, দুর্গাপুর ও রানিগঞ্জ হয়ে"),
    ("kolkata", "siliguri", "NH-12 & NH-27 Trunk Route via Krishnanagar, Berhampore, Farakka, Malda & Raiganj", "NH-12 ও NH-27 (কৃষ্ণনগর, বহরমপুর, ফারাক্কা, মালদা ও রায়গঞ্জ হয়ে)"),
    ("cooch-behar", "siliguri", "NH-17 & NH-27 Dooars Highway via Falakata, Dhupguri, Mainaguri & Jalpaiguri/Sevoke", "NH-17 ও NH-27 (ফালাকাটা, ধূপগুড়ি ও ডুয়ার্স হাইওয়ে হয়ে)"),
    ("mathabhanga", "siliguri", "Dooars corridor via Falakata, Dhupguri, Mainaguri & Jalpaiguri Bypass", "ফালাকাটা, ধূপগুড়ি ও ময়নাগুড়ি হয়ে ডুয়ার্স হাইওয়ে"),
    ("siliguri", "jalpaiguri", "NH-27 & SH-12A via Fulbari Bypass and Jalpaiguri Road", "ফুলবাড়ি বাইপাস ও NH-27 হয়ে সংক্ষিপ্ত এক্সপ্রেস রুট"),
    ("siliguri", "darjeeling", "NH-110 (Hill Cart Road via Sukna, Kurseong, Sonada & Ghum)", "NH-110 (সুকনা, কার্শিয়াং, সোনাদা ও ঘুম হয়ে হিল কার্ট রোড)"),
    ("siliguri", "kalimpong", "NH-10 (Teesta Valley Road via Sevoke Coronation Bridge, Rambhi & Teesta Bazar)", "NH-10 (সেবক করোনেশন ব্রিজ ও তিস্তা বাজার হয়ে)"),
    ("raiganj", "balurghat", "NH-12 & SH-10A via Itahar, Gazole, Buniadpur & Gangarampur", "ইটাহার, গাজোল, বুনিয়াদপুর ও গঙ্গারামপুর হয়ে"),
    ("balurghat", "malda", "NH-512 via Gangarampur, Buniadpur & Gazole", "NH-512 (গঙ্গারামপুর, বুনিয়াদপুর ও গাজোল হয়ে)"),
    ("kolkata", "malda", "NH-12 (via Krishnanagar, Berhampore & Farakka Barrage)", "NH-12 (কৃষ্ণনগর, বহরমপুর ও ফারাক্কা ব্যারাজ হয়ে)"),
    ("kolkata", "baharampur", "NH-12 (via Barasat, Ranaghat, Krishnanagar & Palashi)", "NH-12 (বারাসাত, রানাঘাট, কৃষ্ণনগর ও পলাশী হয়ে)"),
    ("kolkata", "krishnanagar", "NH-12 (via Barasat, Jagulia, Chakdaha, Ranaghat & Shantipur)", "NH-12 (বারাসাত, রানাঘাট ও শান্তিপুর হয়ে)"),
    ("kolkata", "tarapith", "NH-19 & SH-14 / NH-14 via Burdwan, Bolpur, Sainthia & Rampurhat", "NH-19 ও বীরভূম রাজ্য সড়ক (বর্ধমান, বোলপুর ও রামপুরহাট হয়ে)"),
    ("kolkata", "diamond-harbour", "NH-117 (Diamond Harbour Road via Joka, Amtala & Sarisha)", "NH-117 (জোকা, আমতলা ও সরিষা হয়ে ডায়মন্ড হারবার রোড)"),
]

CORRIDORS = {}
for _o, _d, _en, _bn in _RAW_CORRIDORS:
    CORRIDORS[(_o, _d)] = (_en, _bn)
    if (_d, _o) not in CORRIDORS:
        CORRIDORS[(_d, _o)] = (_en, _bn)


# Intermediate stop signals used when an exact pair is not in CORRIDORS
STOP_CORRIDOR_HINTS = [
    ({"kolaghat", "mecheda", "debra", "panskura"},
     "the NH-16 Bombay Road freight & express belt via Kolaghat Bridge",
     "NH-16 বোম্বাই রোড (কোলাঘাট ব্রিজ হয়ে)"),
    ({"shaktigarh", "panagarh", "budbud", "memari", "dankuni"},
     "the NH-19 Grand Trunk Road / Durgapur Expressway corridor",
     "NH-19 জি.টি. রোড ও দুর্গাপুর এক্সপ্রেসওয়ে করিডোর"),
    ({"farakka", "kaliachak", "palashi", "gazole", "dalkhola"},
     "the NH-12 North-South Bengal highway across Farakka & Malda",
     "উত্তর–দক্ষিণ বাংলার প্রধান NH-12 হাইওয়ে (ফারাক্কা-মালদা হয়ে)"),
    ({"sevoke", "malbazar", "dhupguri", "falakata", "birpara"},
     "the NH-17 / NH-27 Dooars highway along the Himalayan foothills",
     "ডুয়ার্সের NH-17 / NH-27 হাইওয়ে করিডোর"),
    ({"belda", "contai", "egra", "kanthi", "ramnagar", "nandakumar"},
     "the NH-116B Purba Medinipur coastal highway corridor",
     "পূর্ব মেদিনীপুরের NH-116B উপকূলীয় হাইওয়ে"),
    ({"bishnupur", "beliatore", "barjora", "sonamukhi", "kotulpur"},
     "the SH-2 / SH-9 Rarh-Bankura highway corridor",
     "রাঢ়-বাঁকুড়ার SH-2 / SH-9 রাজ্য সড়ক"),
    ({"ilambazar", "bolpur", "sainthia", "rampurhat", "dubrajpur"},
     "the Birbhum – Ajay River inter-district road corridor",
     "বীরভূম–অজয় নদ সংযোগকারী আন্তঃজেলা সড়ক"),
    ({"joka", "amtala", "kakdwip", "namkhana", "kulpi"},
     "the NH-117 Diamond Harbour Road South 24 Parganas corridor",
     "দক্ষিণ ২৪ পরগনার NH-117 ডায়মন্ড হারবার রোড"),
    ({"canning", "basanti", "jharkhali", "gadkhali", "sonakhali", "gosaba", "baruipur"},
     "the South 24 Parganas Sundarban approach corridor",
     "দক্ষিণ ২৪ পরগনার সুন্দরবন সংযোগকারী সড়ক"),
    ({"bagnan", "shyampur", "amta", "uluberia", "garchumuk", "domjur", "sankrail", "dhulagarh"},
     "the Howrah rural and NH-16 connector corridor",
     "হাওড়া গ্রামীণ ও NH-16 সংযোগকারী সড়ক"),
    ({"habra", "basirhat", "bongaon", "taki", "baduria", "hasnabad", "barasat"},
     "the North 24 Parganas Jessore / Taki Road corridor",
     "উত্তর ২৪ পরগনার যশোর রোড ও টাকি রোড করিডোর"),
    ({"arambagh", "ghatal", "tarakeswar", "kamarpukur", "chandrakona-road"},
     "the SH-2 Hooghly–Ghatal rural highway stretch",
     "হুগলি–ঘাটাল SH-2 গ্রামীণ সড়ক"),
]


def _load_override(origin, destination):
    """Look up human-curated JSON in content/about-route/.

    Exact filename match returns the full override (overview, boarding, tip);
    canonical alias match only borrows directional boarding & tip notes so
    spelling-variant route URLs keep unique lead paragraphs.
    """
    o_raw, d_raw = slug(origin), slug(destination)
    o_can, d_can = canon_place(origin), canon_place(destination)
    base_dir = ROOT / "content" / "about-route"
    exact = base_dir / f"{o_raw}-to-{d_raw}.json"
    if exact.exists():
        try:
            return json.loads(exact.read_text(encoding="utf-8"))
        except Exception:
            pass
    for fn in (f"{o_can}-to-{d_can}.json", f"{o_raw}-to-{d_can}.json", f"{o_can}-to-{d_raw}.json"):
        fp = base_dir / fn
        if fp.exists():
            try:
                d = json.loads(fp.read_text(encoding="utf-8"))
                return {k: v for k, v in d.items() if k not in ("overview_en", "overview_bn")}
            except Exception:
                pass
    return {}


def _infer_corridor(origin, destination, stoppages):
    oc, dc = canon_place(origin), canon_place(destination)
    if (oc, dc) in CORRIDORS:
        return CORRIDORS[(oc, dc)]
    if (slug(origin), slug(destination)) in CORRIDORS:
        return CORRIDORS[(slug(origin), slug(destination))]
    stop_slugs = {canon_place(s) for s in (stoppages or []) if s}
    stop_slugs |= {slug(s) for s in (stoppages or []) if s}
    for keys, en, bn in STOP_CORRIDOR_HINTS:
        if stop_slugs & keys:
            return (en, bn)
    o_prof = PLACE_PROFILES.get(oc)
    d_prof = PLACE_PROFILES.get(dc)
    if o_prof and d_prof and o_prof[4] == "north-bengal" and d_prof[4] == "north-bengal":
        return ("North Bengal regional highways", "উত্তরবঙ্গের আঞ্চলিক হাইওয়ে")
    if o_prof and d_prof and o_prof[4] == "jangalmahal" and d_prof[4] == "jangalmahal":
        return ("Jangalmahal district roads", "জঙ্গলমহল ও রাঢ় বাংলার জেলা সড়ক")
    pick = int(hashlib.md5(f"{oc}-{dc}".encode("utf-8")).hexdigest()[:2], 16) % 3
    fallbacks = [
        (f"district roads linking {origin} and {destination}", f"{bn_place(origin)} ও {bn_place(destination)} সংযোগকারী জেলা সড়ক"),
        (f"the {origin}–{destination} bus route corridor", f"{bn_place(origin)}–{bn_place(destination)} বাস রুট"),
        (f"regional highways between {origin} and {destination}", f"{bn_place(origin)} থেকে {bn_place(destination)} রাজ্য সড়ক"),
    ]
    return fallbacks[pick]


def _pick_guide_link(origin, destination):
    """Return a single contextual /guides/<slug> link tuple or None."""
    oc, dc = canon_place(origin), canon_place(destination)
    if "digha" in (oc, dc) and any(k in (oc, dc) for k in ("kolkata", "kolkata-esplanade", "barasat", "garia", "karunamoyee", "habra", "howrah-station")):
        return ("/guides/kolkata-to-digha-bus-travel-guide",
                "Kolkata to Digha & Beach Bus Travel Guide",
                "কলকাতা–দীঘা ও সৈকত ভ্রমণ গাইড")
    for k in (oc, dc):
        prof = PLACE_PROFILES.get(k)
        if prof and prof[5]:
            titles = {
                "esplanade-babughat-bus-stand-guide": ("Esplanade & Babughat Boarding Guide", "এসপ্ল্যানেড ও বাবুঘাট বোর্ডিং গাইড"),
                "karunamoyee-salt-lake-bus-stand-guide": ("Karunamoyee Bus Terminus & Metro Guide", "করুণাময়ী টার্মিনাস ও মেট্রো গাইড"),
                "kolkata-to-digha-bus-travel-guide": ("Digha & Purba Medinipur Bus Travel Guide", "দীঘা ও পূর্ব মেদিনীপুর বাস গাইড"),
                "howrah-santragachi-airport-bus-guide": ("Howrah, Santragachi & Airport Bus Guide", "হাওড়া, সাঁতরাগাছি ও এয়ারপোর্ট বাস গাইড"),
                "siliguri-tenzing-norgay-north-bengal-guide": ("Siliguri TNCBT & North Bengal Bus Guide", "শিলিগুড়ি TNCBT ও উত্তরবঙ্গ বাস গাইড"),
                "durgapur-asansol-burdwan-gt-road-guide": ("Burdwan, Durgapur & Asansol GT Road Guide", "বর্ধমান, দুর্গাপুর ও আসানসোল বাস গাইড"),
                "bankura-purulia-jangalmahal-bus-guide": ("Bankura, Purulia & Jangalmahal Bus Guide", "বাঁকুড়া, পুরুলিয়া ও জঙ্গলমহল বাস গাইড"),
                "sbstc-nbstc-wbtc-bus-booking-guide": ("SBSTC, NBSTC & WBTC Ticketing Guide", "SBSTC, NBSTC ও WBTC টিকিট গাইড"),
                "bankura-gobindanagar-bus-stand-guide": ("Bankura Gobindanagar Bus Stand Guide", "বাঁকুড়া গোবিন্দনগর বাস স্ট্যান্ড গাইড"),
                "midnapore-kharagpur-bus-stand-guide": ("Midnapore & Kharagpur Bus Stand Guide", "মেদিনীপুর ও খড়্গপুর বাস স্ট্যান্ড গাইড"),
                "haldia-contai-purba-medinipur-bus-guide": ("Haldia & Contai Bus Stand Guide", "হলদিয়া ও কাঁথি বাস স্ট্যান্ড গাইড"),
                "malda-rathbari-gourkanya-bus-guide": ("Malda Gourkanya & Rathbari Bus Guide", "মালদা গৌড়কন্যা ও রথবাড়ি বাস গাইড"),
                "cooch-behar-alipurduar-dooars-bus-guide": ("Cooch Behar & Alipurduar Dooars Bus Guide", "কোচবিহার ও আলিপুরদুয়ার বাস গাইড"),
                "krishnanagar-mayapur-nadia-bus-guide": ("Krishnanagar & Mayapur Bus Stand Guide", "কৃষ্ণনগর ও মায়াপুর বাস গাইড"),
                "berhampore-mohana-murshidabad-bus-guide": ("Berhampore Mohona Bus Stand Guide", "বহরমপুর মোহনা বাস স্ট্যান্ড গাইড"),
                "bolpur-tarapith-suri-birbhum-bus-guide": ("Bolpur, Suri & Tarapith Bus Stand Guide", "বোলপুর, সিউড়ি ও তারাপীঠ বাস গাইড"),
                "barasat-champadali-north-24parganas-guide": ("Barasat Champadali & Colony More Guide", "বারাসাত চম্পাদালি ও কলোনি মোড় গাইড"),
                "arambagh-tarakeswar-hooghly-bus-guide": ("Arambagh & Tarakeswar Bus Stand Guide", "আরামবাগ ও তারকেশ্বর বাস স্ট্যান্ড গাইড"),
                "bishnupur-mukutmanipur-weekend-bus-guide": ("Bishnupur & Mukutmanipur Bus Guide", "বিষ্ণুপুর ও মুকুটমণিপুর বাস গাইড"),
                "airport-newtown-ac-shuttle-bus-guide": ("Airport Gate 1 & New Town AC Bus Guide", "এয়ারপোর্ট ১ নং গেট ও নিউটাউন গাইড"),
            }
            en_t, bn_t = titles.get(prof[5], ("West Bengal Bus Stand Guide", "পশ্চিমবঙ্গ বাস স্ট্যান্ড গাইড"))
            return (f"/guides/{prof[5]}", en_t, bn_t)
    return None


def bn_place(name):
    slug_name = slug(name)
    if slug_name in BN_PLACES:
        return BN_PLACES[slug_name]
    clean = re.sub(r"-(station|stn|bus-stand|bustand|depot|more|chowmatha|terminal|bypass)$", "", slug_name)
    return BN_PLACES.get(clean, name)


def _join_bn_en(items):
    if not items:
        return ""
    if len(items) == 1:
        return items[0]
    return ", ".join(items[:-1]) + " & " + items[-1]


_STOP_RAIL_CACHE = None


def _get_stop_rail_map():
    global _STOP_RAIL_CACHE
    if _STOP_RAIL_CACHE is not None:
        return _STOP_RAIL_CACHE
    out = {}
    p = ROOT / "data" / "busjatri_data.json"
    if p.exists():
        try:
            raw = json.loads(p.read_text(encoding="utf-8"))
            for k, v in (raw.get("stops") or {}).items():
                if isinstance(v, dict) and v.get("nearest_station"):
                    out[k.strip().lower()] = v["nearest_station"]
        except Exception:
            pass
    _STOP_RAIL_CACHE = out
    return out


def _nearest_rail_for(place):
    m = _get_stop_rail_map()
    key = str(place or "").strip().lower()
    st = m.get(key) or m.get(re.sub(r"\s*\([^)]*\)", "", key).strip())
    if not st or not st.get("name"):
        return None
    km = st.get("km")
    if km is not None and km > 20:
        return None
    nm = str(st["name"]).title() if str(st["name"]).isupper() else str(st["name"])
    code = f" ({st['code']})" if st.get("code") else ""
    km_txt = f" (~{km} km)" if km is not None else ""
    km_bn = f" (~{bn_num(km)} কিমি)" if km is not None else ""
    return (f"{nm}{code}{km_txt}", f"{nm}{km_bn}")


def _analyze_route(buses):
    """Compute exact sorted departure bounds, waves, govt/private split, and through/direct split."""
    timed_pairs = []
    govt_ops, priv_ops = [], []
    ac_n, govt_n, priv_n, direct_n, thru_n = 0, 0, 0, 0, 0
    waves = {"early": 0, "morning": 0, "afternoon": 0, "evening": 0, "night": 0}

    for b in (buses or []):
        m = parse_minutes(b.get("departure_time"))
        if m is not None:
            timed_pairs.append((m, fmt_12h(m) or str(b.get("departure_time"))))
            if m < 420:
                waves["early"] += 1
            elif m < 720:
                waves["morning"] += 1
            elif m < 1020:
                waves["afternoon"] += 1
            elif m < 1260:
                waves["evening"] += 1
            else:
                waves["night"] += 1

        op = (b.get("operator") or b.get("bus_name") or "").strip()
        bt = (b.get("bus_type") or "").strip()
        up = (op + " " + bt).upper()
        is_govt = bool(b.get("is_government")) or any(
            k in up for k in ("GOV", "SBSTC", "NBSTC", "WBTC", "CSTC", "SOUTH BENGAL", "NORTH BENGAL", "CALCUTTA STATE")
        )
        if is_govt:
            govt_n += 1
            if op and op not in ("—", "-") and op not in govt_ops:
                govt_ops.append(op)
        else:
            priv_n += 1
            if op and op not in ("—", "-") and op not in priv_ops:
                priv_ops.append(op)

        bt_l = bt.lower()
        if "ac" in bt_l and "non" not in bt_l:
            ac_n += 1

        if b.get("_is_thru") or b.get("via_origin"):
            thru_n += 1
        else:
            direct_n += 1

    timed_pairs.sort(key=lambda x: x[0])
    first_m, first_t = timed_pairs[0] if timed_pairs else (None, None)
    last_m, last_t = timed_pairs[-1] if len(timed_pairs) > 1 else (None, None)

    avg_gap_min = None
    if len(timed_pairs) >= 3:
        span = timed_pairs[-1][0] - timed_pairs[0][0]
        if span >= 60:
            avg_gap_min = int(round(span / (len(timed_pairs) - 1)))

    return {
        "first_m": first_m, "first_t": first_t,
        "last_m": last_m, "last_t": last_t,
        "timed_n": len(timed_pairs),
        "govt_n": govt_n, "priv_n": priv_n, "ac_n": ac_n,
        "govt_ops": govt_ops, "priv_ops": priv_ops,
        "direct_n": direct_n, "thru_n": thru_n,
        "waves": waves, "avg_gap": avg_gap_min,
    }


def generate_about_route_html(origin, destination, buses, stoppages=None, fare_info=None, dist_km=None, dur_text=None):
    """Generate researched, anti-duplicate, SEO-friendly bilingual Route Guide section."""
    orig_slug = slug(origin)
    dest_slug = slug(destination)
    custom_data = _load_override(origin, destination)

    # 1. Calibrated distance, duration & fare
    if dist_km is None:
        _first_stops = next(([s.get("name") if isinstance(s, dict) else str(s) for s in (b.get("stoppages") or [])] for b in (buses or []) if len(b.get("stoppages") or []) >= 2), stoppages or [])
        co, cd = resolve_od_coords(origin, destination, _first_stops)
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
            dist_km = calculate_route_distance(seq or stoppages or [], origin, destination)
        if od_km:
            if od_km < 10 and dist_km and dist_km > 50 and len(seq or []) >= 5:
                pass
            elif not dist_km or dist_km > od_km * 1.32:
                dist_km = round(od_km * 1.1, 1)
            elif dist_km < od_km:
                dist_km = od_km

    if fare_info is None and dist_km:
        fare_info = calculate_fare(dist_km)

    if dur_text and dur_text != "—":
        dur_fmt = {"en": str(dur_text), "bn": bn_duration_str(dur_text)}
    else:
        dur_min = calculate_approx_time(dist_km)
        dur_fmt = format_duration(dur_min)

    bn_orig = bn_place(origin)
    bn_dest = bn_place(destination)
    count = len(buses) if buses else 0
    bn_count = bn_num(count)
    bus_word = "bus" if count == 1 else "buses"

    fare_en = fare_info["label_en"] if fare_info else "Confirm at stand"
    fare_bn = fare_info["label_bn"] if fare_info else "কাউন্টারে নিশ্চিত করুন"
    dist_txt_en = f"{dist_km} km" if dist_km else "Route distance varies"
    dist_txt_bn = f"{bn_num(dist_km)} কিমি" if dist_km else "রুট ভেদে পরিবর্তিত"

    a = _analyze_route(buses)
    first_bus, first_m = a["first_t"], a["first_m"]
    last_bus, last_m = a["last_t"], a["last_m"]

    key_stops = [s.get("name") if isinstance(s, dict) else str(s) for s in (stoppages or []) if s]
    _o_can, _d_can = canon_place(origin), canon_place(destination)
    _o_slug, _d_slug = slug(origin), slug(destination)
    def _same_endpoint(stp_name):
        sc = canon_place(stp_name)
        ss = slug(stp_name)
        return (
            sc in (_o_can, _d_can)
            or ss in (_o_slug, _d_slug)
            or ss.startswith(_o_slug + "-")
            or ss.startswith(_d_slug + "-")
        )
    clean_stops = [s for s in key_stops if s not in ("—", "-") and not _same_endpoint(s)][:6]
    corridor_en, corridor_bn = _infer_corridor(origin, destination, clean_stops)

    o_prof = PLACE_PROFILES.get(canon_place(origin))
    d_prof = PLACE_PROFILES.get(canon_place(destination))

    # Deterministic variation index so neighboring routes never look cookie-cutter
    variant = int(hashlib.md5(f"{orig_slug}->{dest_slug}".encode("utf-8")).hexdigest()[:4], 16) % 6

    # --- PARAGRAPH 1: Route Overview + SEO Keyword Integration + Corridor ---
    if custom_data.get("overview_en") and custom_data.get("overview_bn"):
        overview_en = custom_data["overview_en"]
        overview_bn = custom_data["overview_bn"]
    else:
        cadence_en = ""
        cadence_bn = ""
        if a["avg_gap"] and count >= 6:
            if a["avg_gap"] <= 35:
                cadence_en = f" With {count} departures spread across the day (roughly every {a['avg_gap']} mins on average), passengers rarely wait long for a seat."
                cadence_bn = f" সারাদিনে প্রায় {bn_num(a['avg_gap'])} মিনিট অন্তর {bn_count}টি বাস চলায় অপেক্ষা কম করতে হয়।"
            elif a["avg_gap"] <= 90:
                cadence_en = f" Services run at roughly {a['avg_gap']}-minute intervals across the timetable window."
                cadence_bn = f" সময়সূচি জুড়ে গড়ে প্রায় {bn_num(a['avg_gap'])} মিনিট পরপর বাস মেলে।"

        thru_note_en = ""
        thru_note_bn = ""
        if a["thru_n"] and a["direct_n"]:
            thru_note_en = f" Out of {count} listed buses, {a['direct_n']} originate directly from {esc(origin)} while {a['thru_n']} are long-route through-services picking up passengers along the way."
            thru_note_bn = f" তালিকাভুক্ত {bn_count}টি বাসের মধ্যে {bn_num(a['direct_n'])}টি সরাসরি {esc(bn_orig)} থেকে ছাড়ে এবং {bn_num(a['thru_n'])}টি ভায়া বাস।"
        elif a["thru_n"] and not a["direct_n"]:
            thru_note_en = f" Most departures here are through-route services originating upstream before halting at {esc(origin)}."
            thru_note_bn = f" এই রুটের বেশিরভাগ বাসই দূরবর্তী স্ট্যান্ড থেকে এসে {esc(bn_orig)} হয়ে যায়।"

        dur_part_en = f"taking about <strong>{esc(dur_fmt['en'])}</strong>" if dur_fmt["en"] != "—" else "varying by traffic and stoppage halts"
        dur_part_bn = f"সময় লাগে প্রায় <strong>{esc(dur_fmt['bn'])}</strong>" if dur_fmt["bn"] != "—" else "যানজট ও স্টপেজ অনুযায়ী সময় পরিবর্তিত হয়"

        if dist_km and dist_km >= 180:
            openers_en = [
                f"Buses between <strong>{esc(origin)} and {esc(destination)}</strong> travel roughly <strong>{dist_txt_en}</strong> via {esc(corridor_en)}, {dur_part_en}.",
                f"The <strong>{esc(origin)} to {esc(destination)}</strong> long-distance timetable covers ~<strong>{dist_txt_en}</strong> along {esc(corridor_en)} ({dur_part_en}).",
                f"Coaches running from <strong>{esc(origin)}</strong> to <strong>{esc(destination)}</strong> take {esc(corridor_en)} for ~<strong>{dist_txt_en}</strong>, {dur_part_en}.",
                f"Inter-district buses on the <strong>{esc(origin)}–{esc(destination)}</strong> route cover around <strong>{dist_txt_en}</strong> via {esc(corridor_en)} ({dur_part_en}).",
                f"Along {esc(corridor_en)}, <strong>{esc(origin)} to {esc(destination)}</strong> coaches run ~<strong>{dist_txt_en}</strong> end to end, {dur_part_en}.",
                f"Highway buses linking <strong>{esc(origin)}</strong> and <strong>{esc(destination)}</strong> cover ~<strong>{dist_txt_en}</strong> over {esc(corridor_en)} ({dur_part_en}).",
            ]
            openers_bn = [
                f"<strong>{esc(bn_orig)} থেকে {esc(bn_dest)}</strong> দূরপাল্লার বাস {esc(corridor_bn)} দিয়ে প্রায় <strong>{dist_txt_bn}</strong> পথ চলে; {dur_part_bn}।",
                f"<strong>{esc(bn_orig)}–{esc(bn_dest)}</strong> সময়সূচি অনুযায়ী প্রায় <strong>{dist_txt_bn}</strong> পৌঁছাতে {dur_part_bn} ({esc(corridor_bn)})।",
                f"<strong>{esc(bn_orig)}</strong> থেকে <strong>{esc(bn_dest)}</strong>-গামী বাস {esc(corridor_bn)} ধরে প্রায় <strong>{dist_txt_bn}</strong> যায় ({dur_part_bn})।",
                f"আন্তঃজেলা <strong>{esc(bn_orig)}–{esc(bn_dest)}</strong> রুটে মোট দূরত্ব প্রায় <strong>{dist_txt_bn}</strong>, {dur_part_bn}।",
                f"{esc(corridor_bn)} ধরে প্রায় <strong>{dist_txt_bn}</strong> দূরত্বের এই পথে {dur_part_bn}।",
                f"<strong>{esc(bn_orig)}</strong> ও <strong>{esc(bn_dest)}</strong>-এর মধ্যে নিয়মিত বাস প্রায় <strong>{dist_txt_bn}</strong> পথ চলে ({dur_part_bn})।",
            ]
        elif dist_km and dist_km <= 45:
            openers_en = [
                f"Local and short-haul buses from <strong>{esc(origin)} to {esc(destination)}</strong> run ~<strong>{dist_txt_en}</strong> along {esc(corridor_en)}, {dur_part_en}.",
                f"<strong>{count} {bus_word}</strong> operate on the <strong>{esc(origin)}–{esc(destination)}</strong> short stretch (~<strong>{dist_txt_en}</strong>, {dur_part_en}).",
                f"For daily work and market trips between <strong>{esc(origin)}</strong> and <strong>{esc(destination)}</strong>, buses cover ~<strong>{dist_txt_en}</strong> via {esc(corridor_en)}.",
                f"Buses along the <strong>{esc(origin)}–{esc(destination)}</strong> local corridor cover <strong>{dist_txt_en}</strong>, usually {dur_part_en}.",
                f"Daily transit between <strong>{esc(origin)}</strong> and <strong>{esc(destination)}</strong> covers ~<strong>{dist_txt_en}</strong> via {esc(corridor_en)} ({dur_part_en}).",
                f"<strong>{esc(origin)} to {esc(destination)}</strong> buses bridge a <strong>{dist_txt_en}</strong> suburban/district link along {esc(corridor_en)}, {dur_part_en}.",
            ]
            openers_bn = [
                f"স্বল্প দূরত্বের <strong>{esc(bn_orig)} থেকে {esc(bn_dest)}</strong> বাস রুটটি {esc(corridor_bn)} ধরে প্রায় <strong>{dist_txt_bn}</strong>; {dur_part_bn}।",
                f"প্রতিদিনের অফিস ও বাজার যাতায়াতের জন্য <strong>{esc(bn_orig)}–{esc(bn_dest)}</strong> রুটে <strong>{bn_count}টি বাস</strong> চলে (~<strong>{dist_txt_bn}</strong>, {dur_part_bn})।",
                f"<strong>{esc(bn_orig)}</strong> ও <strong>{esc(bn_dest)}</strong>-এর মধ্যে <strong>{dist_txt_bn}</strong> পথে নিয়মিত যাতায়াতের বাস মেলে ({dur_part_bn})।",
                f"আঞ্চলিক <strong>{esc(bn_orig)} থেকে {esc(bn_dest)}</strong> রুটের দূরত্ব ~<strong>{dist_txt_bn}</strong> ({esc(corridor_bn)})।",
                f"{esc(corridor_bn)} বরাবর প্রায় <strong>{dist_txt_bn}</strong> পথে <strong>{esc(bn_orig)}–{esc(bn_dest)}</strong> বাস চলাচল করে।",
                f"<strong>{esc(bn_orig)}</strong> থেকে <strong>{esc(bn_dest)}</strong> পৌঁছাতে {dur_part_bn} (দূরত্ব ~<strong>{dist_txt_bn}</strong>)।",
            ]
        elif not dist_km:
            openers_en = [
                f"<strong>{count} {bus_word}</strong> operate on the <strong>{esc(origin)} to {esc(destination)}</strong> route via {esc(corridor_en)}, with trip times {dur_part_en}.",
                f"This corridor between <strong>{esc(origin)}</strong> and <strong>{esc(destination)}</strong> carries <strong>{count} listed {bus_word}</strong> along {esc(corridor_en)} ({dur_part_en}).",
                f"Buses running from <strong>{esc(origin)}</strong> to <strong>{esc(destination)}</strong> follow {esc(corridor_en)}, with travel duration {dur_part_en}.",
                f"Daily transit along {esc(corridor_en)} includes <strong>{count} scheduled {bus_word}</strong> between <strong>{esc(origin)}</strong> and <strong>{esc(destination)}</strong> ({dur_part_en}).",
                f"The <strong>{esc(origin)} to {esc(destination)} timetable</strong> lists <strong>{count} {bus_word}</strong> via {esc(corridor_en)} ({dur_part_en}).",
                f"Direct and via buses link <strong>{esc(origin)}</strong> and <strong>{esc(destination)}</strong> along {esc(corridor_en)} ({dur_part_en}).",
            ]
            openers_bn = [
                f"<strong>{esc(bn_orig)} থেকে {esc(bn_dest)}</strong> রুটে <strong>{bn_count}টি বাস</strong> তালিকাভুক্ত আছে ({esc(corridor_bn)}), {dur_part_bn}।",
                f"<strong>{esc(bn_orig)}</strong> থেকে <strong>{esc(bn_dest)}</strong> করিডোরে <strong>{bn_count}টি বাস</strong> নিয়মিত চলে ({dur_part_bn})।",
                f"{esc(corridor_bn)} ধরে <strong>{esc(bn_orig)} ও {esc(bn_dest)}</strong>-এর মধ্যে নিয়মিত বাস চলাচল করে ({dur_part_bn})।",
                f"<strong>{esc(bn_orig)}–{esc(bn_dest)}</strong> রুটের বাস সময়সূচি, স্টপেজ ও অপারেটর তথ্য নিচে দেখুন; {dur_part_bn}।",
                f"<strong>{esc(bn_orig)} থেকে {esc(bn_dest)}</strong> পথে জেলা ও স্থানীয় যাত্রীবাহী বাস চলে ({esc(corridor_bn)})।",
                f"{esc(corridor_bn)} বরাবর <strong>{esc(bn_orig)}</strong> ও <strong>{esc(bn_dest)}</strong>-এর মধ্যে যাতায়াতে {dur_part_bn}।",
            ]
        else:
            openers_en = [
                f"<strong>{count} {bus_word}</strong> run between <strong>{esc(origin)} and {esc(destination)}</strong> (~<strong>{dist_txt_en}</strong> via {esc(corridor_en)}), {dur_part_en}.",
                f"Buses from <strong>{esc(origin)} to {esc(destination)}</strong> cover ~<strong>{dist_txt_en}</strong> along {esc(corridor_en)}, {dur_part_en}.",
                f"Covering <strong>{dist_txt_en}</strong> between <strong>{esc(origin)}</strong> and <strong>{esc(destination)}</strong>, coaches follow {esc(corridor_en)} ({dur_part_en}).",
                f"Along a <strong>{dist_txt_en}</strong> stretch via {esc(corridor_en)}, the <strong>{esc(origin)}–{esc(destination)}</strong> corridor carries both daily and inter-town services ({dur_part_en}).",
                f"This ~<strong>{dist_txt_en}</strong> bus route from <strong>{esc(origin)}</strong> to <strong>{esc(destination)}</strong> follows {esc(corridor_en)} ({dur_part_en}).",
                f"District and express buses link <strong>{esc(origin)}</strong> and <strong>{esc(destination)}</strong> over <strong>{dist_txt_en}</strong> via {esc(corridor_en)} ({dur_part_en}).",
            ]
            openers_bn = [
                f"<strong>{esc(bn_orig)} থেকে {esc(bn_dest)}</strong> রুটে <strong>{bn_count}টি বাস</strong> তালিকাভুক্ত আছে, যা {esc(corridor_bn)} দিয়ে ~<strong>{dist_txt_bn}</strong> পথ চলে ({dur_part_bn})।",
                f"<strong>{esc(bn_orig)}</strong> থেকে <strong>{esc(bn_dest)}</strong> রুটে প্রায় <strong>{dist_txt_bn}</strong> দূরত্ব অতিক্রম করতে {dur_part_bn}।",
                f"{esc(corridor_bn)} ধরে <strong>{esc(bn_orig)} ও {esc(bn_dest)}</strong>-এর মধ্যে ~<strong>{dist_txt_bn}</strong> পথে নিয়মিত বাস চলাচল করে।",
                f"<strong>{esc(bn_orig)}–{esc(bn_dest)}</strong> রুটের মোট পথ ~<strong>{dist_txt_bn}</strong> ({dur_part_bn})।",
                f"প্রায় <strong>{dist_txt_bn}</strong> দূরত্বের <strong>{esc(bn_orig)} থেকে {esc(bn_dest)}</strong> করিডোরে জেলা ও এক্সপ্রেস বাস চলে।",
                f"{esc(corridor_bn)} বরাবর <strong>{esc(bn_orig)}</strong> ও <strong>{esc(bn_dest)}</strong>-এর মধ্যে যাতায়াতে {dur_part_bn}।",
            ]
        overview_en = openers_en[variant] + cadence_en + thru_note_en
        overview_bn = openers_bn[variant] + cadence_bn + thru_note_bn

    # --- PARAGRAPH 2: Accurate Govt vs Private Operator Breakdown + Bus Types + Fare ---
    if custom_data.get("operators_en") and custom_data.get("operators_bn"):
        operators_en = custom_data["operators_en"]
        operators_bn = custom_data["operators_bn"]
    else:
        g_list = _join_bn_en([esc(x) for x in a["govt_ops"][:3]])
        p_list = _join_bn_en([esc(x) for x in a["priv_ops"][:3]])
        ac_note_en = f" {a['ac_n']} AC or Volvo coach{'es run' if a['ac_n'] > 1 else ' runs'} on this stretch." if a["ac_n"] else " Services on this route are Non-AC express and ordinary stage-carriage buses."
        ac_note_bn = f" এর মধ্যে {bn_num(a['ac_n'])}টি এসি/ভলভো বাস রয়েছে।" if a["ac_n"] else " মূলত নন-এসি এক্সপ্রেস ও সাধারণ লাইন বাস এই রুটে চলে।"
        fare_note_en = f" Ordinary fares start around <strong>{esc(fare_en)}</strong> (Express and AC cost more)." if fare_info else " Confirm the current ticket fare at the booking counter or with the conductor."
        fare_note_bn = f" সাধারণ বাসের আনুমানিক ভাড়া <strong>{esc(fare_bn)}</strong> (এসি/এক্সপ্রেসে ভাড়া বেশি)।" if fare_info else " সঠিক ভাড়া বাস কাউন্টার বা কন্ডাক্টরের কাছে জেনে নিন।"

        if a["govt_n"] and a["priv_n"]:
            g_lbl = g_list or "State Transport"
            p_lbl = p_list or "regional private line buses"
            operators_en = (
                f"Both <strong>government buses ({g_lbl}: {a['govt_n']} service{'s' if a['govt_n'] > 1 else ''})</strong> "
                f"and <strong>private operators ({p_lbl}: {a['priv_n']} service{'s' if a['priv_n'] > 1 else ''})</strong> run on this route."
                f"{ac_note_en}{fare_note_en}"
            )
            operators_bn = (
                f"এই রুটে <strong>সরকারি বাস ({g_lbl}: {bn_num(a['govt_n'])}টি)</strong> এবং "
                f"<strong>বেসরকারি অপারেটর ({p_lbl}: {bn_num(a['priv_n'])}টি)</strong> উভয়ই চলাচল করে।"
                f"{ac_note_bn}{fare_note_bn}"
            )
        elif a["govt_n"]:
            g_lbl = g_list or "WB State Transport"
            operators_en = (
                f"Government operator <strong>{g_lbl}</strong> runs {a['govt_n']} listed service{'s' if a['govt_n'] > 1 else ''} on this corridor."
                f"{ac_note_en}{fare_note_en}"
            )
            operators_bn = (
                f"এই রুটটি মূলত সরকারি পরিবহন সংস্থা <strong>{g_lbl}</strong> ({bn_num(a['govt_n'])}টি বাস) পরিচালনা করে।"
                f"{ac_note_bn}{fare_note_bn}"
            )
        else:
            p_lbl = p_list or "private stage-carriage operators"
            operators_en = (
                f"Private operators ({p_lbl}) handle the scheduled trips on this corridor."
                f"{ac_note_en}{fare_note_en}"
            )
            operators_bn = (
                f"এই রুটে বেসরকারি লাইন অপারেটর ({p_lbl}) পরিষেবা চালায়।"
                f"{ac_note_bn}{fare_note_bn}"
            )

    # --- PARAGRAPH 3: Intermediate Stoppages + Departure Time-of-Day Waves ---
    stoppages_html = ""
    parts_en, parts_bn = [], []
    if clean_stops:
        stops_en = ", ".join(clean_stops)
        stops_bn = ", ".join(bn_place(s) for s in clean_stops)
        parts_en.append(f"En route to {esc(destination)}, buses halt at {esc(stops_en)}.")
        parts_bn.append(f"যাত্রাপথে {esc(stops_bn)} হয়ে বাস {esc(bn_dest)} পৌঁছায়।")

    w = a["waves"]
    wave_bits_en, wave_bits_bn = [], []
    if w["early"]:
        wave_bits_en.append(f"{w['early']} early-morning (before 7 AM)")
        wave_bits_bn.append(f"ভোর ৭টার আগে {bn_num(w['early'])}টি")
    if w["morning"]:
        wave_bits_en.append(f"{w['morning']} morning")
        wave_bits_bn.append(f"সকালে {bn_num(w['morning'])}টি")
    if w["afternoon"]:
        wave_bits_en.append(f"{w['afternoon']} afternoon")
        wave_bits_bn.append(f"দুপুরে {bn_num(w['afternoon'])}টি")
    if w["evening"]:
        wave_bits_en.append(f"{w['evening']} evening")
        wave_bits_bn.append(f"বিকেল/সন্ধ্যায় {bn_num(w['evening'])}টি")
    if w["night"]:
        wave_bits_en.append(f"{w['night']} night")
        wave_bits_bn.append(f"রাতে {bn_num(w['night'])}টি")

    if wave_bits_en and a["timed_n"] >= 3:
        parts_en.append(f"Departures include {_join_bn_en(wave_bits_en)} trips.")
        parts_bn.append(f"সময়সূচিতে {', '.join(wave_bits_bn)} বাস রয়েছে।")

    if parts_en:
        stoppages_html = f"""<p style="margin:0 0 10px">
        <span class="label-en">{' '.join(parts_en)}</span>
        <span class="label-bn">{' '.join(parts_bn)}</span>
      </p>"""

    # --- PARAGRAPH 4: Stand & Boarding Local Intelligence (Origin + Destination) ---
    stand_html = ""
    if custom_data.get("boarding_en") and custom_data.get("boarding_bn"):
        stand_html = f"""<p style="margin:0 0 10px">
        <span class="label-en">{custom_data['boarding_en']}</span>
        <span class="label-bn">{custom_data['boarding_bn']}</span>
      </p>"""
    elif o_prof or d_prof:
        b_en, b_bn = [], []
        if o_prof:
            b_en.append(f"At <strong>{esc(origin)}</strong> ({esc(o_prof[0])}): {esc(o_prof[2])}")
            b_bn.append(f"<strong>{esc(bn_orig)}</strong> ({esc(o_prof[1])}): {esc(o_prof[3])}")
        if d_prof and (not o_prof or d_prof[0] != o_prof[0]):
            b_en.append(f"Arriving at <strong>{esc(destination)}</strong> ({esc(d_prof[0])}): {esc(d_prof[2])}")
            b_bn.append(f"<strong>{esc(bn_dest)}</strong> ({esc(d_prof[1])}): {esc(d_prof[3])}")
        if b_en:
            stand_html = f"""<p style="margin:0 0 10px">
        <span class="label-en">{' '.join(b_en)}</span>
        <span class="label-bn">{' '.join(b_bn)}</span>
      </p>"""

    # --- PARAGRAPH 5: Chronologically Accurate Passenger Travel Tip ---
    if custom_data.get("tip_en") and custom_data.get("tip_bn"):
        tip_en = custom_data["tip_en"]
        tip_bn = custom_data["tip_bn"]
    elif first_bus:
        bn_first = bn_time_phrase(first_m, first_bus)
        bn_last = bn_time_phrase(last_m, last_bus) if last_bus else ""
        night_msg_en = " Night coaches leave on selected departures, so check the bay number and book ahead on weekends." if w["night"] else " Reach the stand 15 to 20 minutes early during morning rush hours and holiday weekends."
        night_msg_bn = " রাতের দূরপাল্লার বাসের ক্ষেত্রে ছুটির দিনে আগে থেকে সিট নিশ্চিত করা ও স্ট্যান্ডে একটু আগে পৌঁছানো ভালো।" if w["night"] else " সকালের ব্যস্ত সময়ে এবং শুক্র-শনিবার ছুটির দিনে অন্তত ১৫–২০ মিনিট আগে বাস স্ট্যান্ডে পৌঁছানো সুবিধাজনক।"
        tip_en = (
            f"The earliest listed departure leaves around <strong>{first_bus}</strong>"
            + (f" and the final listed bus departs at <strong>{last_bus}</strong>." if last_bus else ".")
            + night_msg_en
        )
        tip_bn = (
            f"তালিকাভুক্ত প্রথম বাস ছাড়ে প্রায় <strong>{bn_first}</strong>-এ"
            + (f" এবং শেষ বাস প্রায় <strong>{bn_last}</strong>-এ।" if last_bus else "।")
            + night_msg_bn
        )
    else:
        tip_en = "Departure slots on local/frequency corridors can vary based on traffic and passenger demand. Confirm current counter or conductor timings at the stand before starting."
        tip_bn = "লোকাল বা ফ্রিকোয়েন্সি রুটে যাত্রীচাপ ও রাস্তার পরিস্থিতির ওপর নির্ভর করে বাস ছাড়ার সময় কিছুটা বদলাতে পারে; যাত্রার আগে স্ট্যান্ড কাউন্টারে নিশ্চিত হন।"

    # Nearest railway backup (computed from stops nearest_station data)
    o_rail = _nearest_rail_for(origin)
    d_rail = _nearest_rail_for(destination)
    rail_html = ""
    if o_rail or d_rail:
        r_en_parts, r_bn_parts = [], []
        if o_rail:
            r_en_parts.append(f"near {esc(origin)}: {esc(o_rail[0])}")
            r_bn_parts.append(f"{esc(bn_orig)}-এর কাছে {esc(o_rail[1])}")
        if d_rail and (not o_rail or d_rail[0] != o_rail[0]):
            r_en_parts.append(f"near {esc(destination)}: {esc(d_rail[0])}")
            r_bn_parts.append(f"{esc(bn_dest)}-এর কাছে {esc(d_rail[1])}")
        if r_en_parts:
            rail_html = f"""<p style="margin:0 0 10px">
        <span class="label-en"><strong>Railway backup:</strong> Nearest railway hubs are {'; '.join(r_en_parts)} if buses are full during peak hours.</span>
        <span class="label-bn"><strong>ট্রেনের বিকল্প:</strong> বাসে ভিড় থাকলে নিকটতম রেল স্টেশন হলো {'; '.join(r_bn_parts)}।</span>
      </p>"""

    # Visible schedule source attribution (E-E-A-T trust signal)
    srcs = []
    for b in (buses or []):
        s_txt = str(b.get("source") or "").strip()
        if s_txt and s_txt not in srcs:
            srcs.append(s_txt)
    src_str = ", ".join(srcs[:4]) if srcs else "state transport charts and field timetables"
    src_html = (
        f'<div style="margin-top:8px;font-size:12px;color:var(--ink-dim,#665)">'
        f'<span class="label-en">Timetable sources: {esc(src_str)}. Confirm final bay and departure at the counter before boarding.</span>'
        f'<span class="label-bn">সময়সূচির সূত্র: {esc(src_str)}। ওঠার আগে কাউন্টারে নিশ্চিত হয়ে নিন।</span>'
        f'</div>'
    )

    # Contextual link to one matching Travel & Stand Guide
    guide_link = _pick_guide_link(origin, destination)
    guide_html = ""
    if guide_link:
        g_href, g_en, g_bn = guide_link
        guide_html = f"""<div style="margin-top:10px;padding-top:10px;border-top:1px dashed var(--line,rgba(33,28,22,.15));font-size:13px;display:flex;align-items:center;gap:6px;flex-wrap:wrap">
          {svg_icon("compass", 14)} <span class="label-en">Read detailed boarding &amp; route guide: <a href="..{esc(g_href)}" style="color:var(--amber-ink,#6b4610);font-weight:700;text-decoration:underline">{esc(g_en)} &rarr;</a></span>
          <span class="label-bn">বিস্তারিত স্ট্যান্ড ও ভ্রমণ গাইড পড়ুন: <a href="..{esc(g_href)}" style="color:var(--amber-ink,#6b4610);font-weight:700;text-decoration:underline">{esc(g_bn)} &rarr;</a></span>
        </div>"""

    return f"""<section class="seo-section about-route" aria-label="About Route Guide">
  <style>
    .about-route-dropdown summary::-webkit-details-marker{{display:none}}
    .about-route-dropdown[open] summary .ar-arrow{{transform:rotate(180deg)}}
  </style>
  <details class="about-route-dropdown" open style="border:1px solid var(--line,rgba(33,28,22,.15));border-radius:14px;background:var(--surface,#fffdf7);overflow:hidden;margin:10px 0">
    <summary style="padding:14px 18px;cursor:pointer;font-weight:700;font-size:14.5px;color:var(--ink,#211c16);display:flex;justify-content:space-between;align-items:center;list-style:none;-webkit-tap-highlight-color:transparent;user-select:none">
      <span style="display:flex;align-items:center;gap:8px">
        {svg_icon("info", 16)}
        <span class="label-en">About {esc(origin)} to {esc(destination)} Bus Route Guide</span>
        <span class="label-bn">{esc(bn_orig)} থেকে {esc(bn_dest)} বাস রুট গাইড ও তথ্য</span>
      </span>
      <span class="ar-arrow" style="font-size:12px;color:var(--amber,#b8791f);font-weight:700;transition:transform .2s">▼</span>
    </summary>
    <div style="padding:14px 18px 18px;border-top:1px solid var(--line,rgba(33,28,22,.12))">
      <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:10px;margin-bottom:14px">
        <div style="background:var(--amber-soft,rgba(184,121,31,.08));border:1px solid var(--line,rgba(184,121,31,.18));padding:10px 12px;border-radius:10px">
          <div style="display:flex;align-items:center;gap:5px;font-size:11px;color:var(--ink-dim,#665);text-transform:uppercase;font-weight:600">{svg_icon("ruler", 13)} <span class="label-en">Distance</span><span class="label-bn">দূরত্ব</span></div>
          <div style="font-size:15px;font-weight:700;color:var(--ink,#222);margin-top:2px"><span class="label-en">{dist_txt_en}</span><span class="label-bn">{dist_txt_bn}</span></div>
        </div>
        <div style="background:var(--amber-soft,rgba(184,121,31,.08));border:1px solid var(--line,rgba(184,121,31,.18));padding:10px 12px;border-radius:10px">
          <div style="display:flex;align-items:center;gap:5px;font-size:11px;color:var(--ink-dim,#665);text-transform:uppercase;font-weight:600">{svg_icon("clock", 13)} <span class="label-en">Travel Time</span><span class="label-bn">যাত্রার সময়</span></div>
          <div style="font-size:15px;font-weight:700;color:var(--ink,#222);margin-top:2px"><span class="label-en">{esc(dur_fmt['en'])}</span><span class="label-bn">{esc(dur_fmt['bn'])}</span></div>
        </div>
        <div style="background:var(--amber-soft,rgba(184,121,31,.08));border:1px solid var(--line,rgba(184,121,31,.18));padding:10px 12px;border-radius:10px">
          <div style="display:flex;align-items:center;gap:5px;font-size:11px;color:var(--ink-dim,#665);text-transform:uppercase;font-weight:600">{svg_icon("wallet", 13)} <span class="label-en">Estimated Fare</span><span class="label-bn">আনুমানিক ভাড়া</span></div>
          <div style="font-size:15px;font-weight:700;color:var(--ink,#222);margin-top:2px"><span class="label-en">{esc(fare_en)}</span><span class="label-bn">{esc(fare_bn)}</span></div>
        </div>
        <div style="background:var(--amber-soft,rgba(184,121,31,.08));border:1px solid var(--line,rgba(184,121,31,.18));padding:10px 12px;border-radius:10px">
          <div style="display:flex;align-items:center;gap:5px;font-size:11px;color:var(--ink-dim,#665);text-transform:uppercase;font-weight:600">{svg_icon("bus", 13)} <span class="label-en">Daily Buses</span><span class="label-bn">দৈনিক বাস</span></div>
          <div style="font-size:15px;font-weight:700;color:var(--ink,#222);margin-top:2px"><span class="label-en">{count} {bus_word}</span><span class="label-bn">{bn_count}টি বাস</span></div>
        </div>
      </div>
      <div style="font-size:14px;line-height:1.65;color:var(--ink-dim,#554)">
        <p style="margin:0 0 10px">
          <span class="label-en">{overview_en}</span>
          <span class="label-bn">{overview_bn}</span>
        </p>
        <p style="margin:0 0 10px">
          <span class="label-en">{operators_en}</span>
          <span class="label-bn">{operators_bn}</span>
        </p>
        {stoppages_html}
        {stand_html}
        {rail_html}
        <div style="background:var(--surface-2,#f6f0e2);border-left:3px solid var(--amber,#b8791f);padding:10px 14px;border-radius:0 8px 8px 0;margin-top:12px;font-size:13px">
          <strong style="display:inline-flex;align-items:center;gap:5px;color:var(--ink,#211c16)">{svg_icon("lightbulb", 13)} <span class="label-en">Passenger Note:</span><span class="label-bn">যাত্রী পরামর্শ:</span></strong>
          <span class="label-en">{tip_en}</span>
          <span class="label-bn">{tip_bn}</span>
        </div>
        {src_html}
        {guide_html}
      </div>
    </div>
  </details>
</section>"""


def generate_via_guide_html(origin, destination, via_stop, rows, via_first=None, via_last=None, first=None, last=None):
    """Generate unique researched corridor guide for <origin>-to-<destination>-via-<via_stop> pages."""
    bn_orig = bn_place(origin)
    bn_dest = bn_place(destination)
    bn_via = bn_place(via_stop)
    n = len(rows)
    corridor_en, corridor_bn = _infer_corridor(origin, destination, [via_stop])
    via_prof = PLACE_PROFILES.get(canon_place(via_stop))

    ops = []
    for r in (rows or []):
        op = str(r.get("operator") or "").strip()
        if op and op not in ("—", "-") and op not in ops:
            ops.append(op)
    op_txt = ", ".join(ops[:3]) if ops else "scheduled state and private buses"

    via_win_en = f" Typically, buses pass through {esc(via_stop)} between <strong>{esc(via_first)}</strong> and <strong>{esc(via_last)}</strong>." if via_first and via_last else ""
    via_win_bn = f" সাধারণত <strong>{esc(bn_via)}</strong> স্টপেজে বাস পৌঁছায় <strong>{bn_num(via_first)}</strong> থেকে <strong>{bn_num(via_last)}</strong>-এর মধ্যে।" if via_first and via_last else ""

    prof_en = f" At {esc(via_stop)} ({esc(via_prof[0])}), {esc(via_prof[2])}" if via_prof else f" Boarding passengers waiting at {esc(via_stop)} do not need to change buses at intermediate junctions because these are direct through-services."
    prof_bn = f" {esc(bn_via)} ({esc(via_prof[1])}): {esc(via_prof[3])}" if via_prof else f" {esc(bn_via)} থেকে ওঠা যাত্রীদের মাঝপথে বাস বদল করতে হয় না; সরাসরি গন্তব্যে পৌঁছানো যায়।"

    return f"""<section class="seo-section about-route" aria-label="Via Route Guide" style="margin:26px 0 12px">
  <div style="border:1px solid var(--line,rgba(33,28,22,.15));border-radius:14px;background:var(--surface,#fffdf7);padding:16px 18px">
    <h2 style="font-size:1.1rem;margin:0 0 10px;color:var(--ink,#211c16);display:flex;align-items:center;gap:8px">
      {svg_icon("info", 16)}
      <span class="label-en">About {esc(origin)} to {esc(destination)} via {esc(via_stop)} Corridor</span>
      <span class="label-bn">{esc(bn_orig)} থেকে {esc(bn_dest)} ({esc(bn_via)} হয়ে) রুট গাইড</span>
    </h2>
    <p style="margin:0 0 10px;font-size:14px;line-height:1.65;color:var(--ink-dim,#554)">
      <span class="label-en"><strong>{n} bus{'es' if n != 1 else ''}</strong> travelling from <strong>{esc(origin)} to {esc(destination)}</strong> take the <strong>via {esc(via_stop)}</strong> alignment along {esc(corridor_en)}, operated by {esc(op_txt)}.{via_win_en}</span>
      <span class="label-bn"><strong>{esc(bn_orig)} থেকে {esc(bn_dest)}</strong> রুটের <strong>{bn_num(n)}টি বাস</strong> {esc(corridor_bn)} ধরে <strong>{esc(bn_via)}</strong> হয়ে চলাচল করে ({esc(op_txt)})।{via_win_bn}</span>
    </p>
    <p style="margin:0;font-size:13.5px;line-height:1.6;color:var(--ink-dim,#554)">
      <span class="label-en">{prof_en}</span>
      <span class="label-bn">{prof_bn}</span>
    </p>
  </div>
</section>"""


def generate_researched_faqs(origin, destination, buses, stoppages=None):
    """Generates research-backed FAQ list with chronologically accurate timings, fares, and road details."""
    dist_km = calculate_route_distance(stoppages or [], origin, destination)
    dur_min = calculate_approx_time(dist_km)
    dur_fmt = format_duration(dur_min)
    fare = calculate_fare(dist_km)

    bn_orig = bn_place(origin)
    bn_dest = bn_place(destination)

    a = _analyze_route(buses)
    first_bus = a["first_t"] or "around 4:30 AM"
    last_bus = a["last_t"] or "around 8:30 PM"
    bn_first = bn_time_phrase(a["first_m"], first_bus) if a["first_t"] else "ভোর প্রায় ৪:৩০"
    bn_last = bn_time_phrase(a["last_m"], last_bus) if a["last_t"] else "রাত প্রায় ৮:৩০"

    op_names = a["govt_ops"][:2] + a["priv_ops"][:2]
    op_str = ", ".join(op_names) if op_names else "SBSTC & Private Line Operators"

    fare_str_en = fare["label_en"] if fare else "approx. ₹45 – ₹65 (Non-AC)"
    fare_str_bn = fare["label_bn"] if fare else "প্রায় ₹৪৫ – ₹৬৫ (নন-এসি)"

    key_stops = [s.get("name") if isinstance(s, dict) else str(s) for s in (stoppages or [])[:5]]
    via_str = ", ".join(key_stops) if key_stops else "the state highway corridor"

    faqs = [
        {
            "q_en": f"What is the first bus from {origin} to {destination}?",
            "a_en": f"The first bus from {origin} to {destination} leaves at {first_bus}.",
            "q_bn": f"{bn_orig} থেকে {bn_dest} যাওয়ার প্রথম বাস কখন ছাড়ে?",
            "a_bn": f"{bn_orig} থেকে {bn_dest} যাওয়ার প্রথম বাস {bn_first}-এ ছাড়ে।",
        },
        {
            "q_en": f"What is the last bus from {origin} to {destination}?",
            "a_en": f"The last listed bus from {origin} to {destination} leaves at {last_bus}.",
            "q_bn": f"{bn_orig} থেকে {bn_dest} যাওয়ার শেষ বাস কখন ছাড়ে?",
            "a_bn": f"{bn_orig} থেকে {bn_dest} যাওয়ার শেষ বাস {bn_last}-এ ছাড়ে।",
        },
        {
            "q_en": f"What is the bus fare from {origin} to {destination}?",
            "a_en": f"The estimated ordinary bus fare is {fare_str_en}. Express and AC buses may charge higher according to West Bengal transport slabs.",
            "q_bn": f"{bn_orig} থেকে {bn_dest} বাসের ভাড়া কত?",
            "a_bn": f"সাধারণ বাসের আনুমানিক ভাড়া {fare_str_bn}। এক্সপ্রেস ও এসি বাসের ক্ষেত্রে ভাড়ার তারতম্য হতে পারে।",
        },
        {
            "q_en": f"How long does the bus journey take from {origin} to {destination}?",
            "a_en": f"The journey covers {dist_km or 'roughly 45-50'} km and typically takes around {dur_fmt['en']}, depending on traffic and stoppages.",
            "q_bn": f"{bn_orig} থেকে {bn_dest} যেতে বাসে কত সময় লাগে?",
            "a_bn": f"মোট দূরত্ব প্রায় {bn_num(dist_km) if dist_km else '৪৫-৫০'} কিমি এবং বাসে পৌঁছাতে প্রায় {dur_fmt['bn']} সময় লাগে।",
        },
        {
            "q_en": f"Which operators run buses on this route?",
            "a_en": f"This route is served by {op_str}.",
            "q_bn": f"এই রুটে কোন কোন অপারেটরের বাস চলে?",
            "a_bn": f"এই রুটে {op_str} সহ বিভিন্ন বাস চলাচল করে।",
        },
        {
            "q_en": f"Which major places does the {origin} to {destination} bus pass through?",
            "a_en": f"Major intermediate stoppages include {via_str}.",
            "q_bn": f"{bn_orig} থেকে {bn_dest} বাস কোন কোন প্রধান জায়গার ওপর দিয়ে যায়?",
            "a_bn": f"যাত্রাপথের প্রধান প্রধান স্টপেজগুলোর মধ্যে রয়েছে {via_str}।",
        },
    ]

    return faqs


def render_faqs_html(faqs, origin, destination):
    items = []
    for f in faqs:
        items.append(f"""<details class="faq-item" style="border:1px solid var(--line,rgba(33,28,22,.12));border-radius:10px;margin:8px 0;background:var(--surface,#fffdf7)">
  <summary style="padding:11px 15px;cursor:pointer;font-weight:600;font-size:13.5px;color:var(--ink,#211c16);user-select:none">
    <span class="label-en">{esc(f['q_en'])}</span>
    <span class="label-bn">{esc(f['q_bn'])}</span>
  </summary>
  <div class="bjfa" style="padding:0 15px 12px;color:var(--ink-dim,#665);font-size:13px;line-height:1.55">
    <span class="label-en">{esc(f['a_en'])}</span>
    <span class="label-bn">{esc(f['a_bn'])}</span>
  </div>
</details>""")

    return f"""<section class="bj-faq" aria-label="FAQ" style="margin:22px 0 10px">
  <h2 style="font-size:1.05rem;font-weight:700;margin:0 0 10px;color:var(--ink,#211c16)">
    <span class="label-en">Frequently Asked Questions: {esc(origin)} to {esc(destination)}</span>
    <span class="label-bn">প্রয়োজনীয় প্রশ্নোত্তর: {esc(bn_place(origin))} থেকে {esc(bn_place(destination))}</span>
  </h2>
  {''.join(items)}
</section>"""


def render_faq_json_ld(faqs):
    entities = []
    for f in faqs:
        entities.append({
            "@type": "Question",
            "name": f["q_en"],
            "acceptedAnswer": {
                "@type": "Answer",
                "text": f["a_en"]
            }
        })
    return json.dumps({
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": entities
    }, ensure_ascii=False)
