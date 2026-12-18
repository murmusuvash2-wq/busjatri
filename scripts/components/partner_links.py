#!/usr/bin/env python3
"""Intent-matched stay & travel partner cards (Cuelinks cid=343449).

Rendered strictly on tourist/pilgrim destination routes, /via/ hubs, and
editorial travel guides so commuter/rural bus timetables stay uncluttered.
No API secret is ever stored here — links use Cuelinks' public tracking_url
format with per-page subId tracking where allowed by each campaign.
"""

import html
from urllib.parse import quote_plus

CUELINKS_CID = "343449"

# Normalized stop/destination key -> (EN label, BN label, subId tag, youth_hostel_fit)
_TOURIST_MAP = {
    "digha": ("Digha", "দীঘা", "digha", False),
    "new digha": ("Digha", "দীঘা", "digha", False),
    "old digha": ("Digha", "দীঘা", "digha", False),
    "digha border": ("Digha", "দীঘা", "digha", False),
    "mandarmani": ("Mandarmani", "মন্দারমণি", "mandarmani", False),
    "bakkhali": ("Bakkhali", "বকখালি", "bakkhali", False),
    "tajpur": ("Tajpur", "তাজপুর", "tajpur", False),
    "darjeeling": ("Darjeeling", "দার্জিলিং", "darjeeling", True),
    "kalimpong": ("Kalimpong", "কালিম্পং", "kalimpong", True),
    "kurseong": ("Kurseong", "কার্শিয়াং", "kurseong", True),
    "mirik": ("Mirik", "মিরিক", "mirik", True),
    "tarapith": ("Tarapith", "তারাপীঠ", "tarapith", False),
    "bolpur": ("Bolpur · Shantiniketan", "বোলপুর · শান্তিনিকেতন", "bolpur", False),
    "shantiniketan": ("Bolpur · Shantiniketan", "বোলপুর · শান্তিনিকেতন", "bolpur", False),
    "santiniketan": ("Bolpur · Shantiniketan", "বোলপুর · শান্তিনিকেতন", "bolpur", False),
    "bishnupur": ("Bishnupur", "বিষ্ণুপুর", "bishnupur", False),
    "mukutmanipur": ("Mukutmanipur", "মুকুটমণিপুর", "mukutmanipur", False),
    "mayapur": ("Mayapur", "মায়াপুর", "mayapur", False),
    "gangasagar": ("Gangasagar", "গঙ্গাসাগর", "gangasagar", False),
    "purulia": ("Purulia", "পুরুলিয়া", "purulia", True),
}

_GUIDE_MAP = {
    "kolkata-to-digha-bus-travel-guide": ("Digha", "দীঘা", "guide-digha", False),
    "haldia-contai-purba-medinipur-bus-guide": ("Digha & Mandarmani", "দীঘা ও মন্দারমণি", "guide-purba-medinipur", False),
    "bishnupur-mukutmanipur-weekend-bus-guide": ("Bishnupur & Mukutmanipur", "বিষ্ণুপুর ও মুকুটমণিপুর", "guide-mukutmanipur", False),
    "bolpur-tarapith-suri-birbhum-bus-guide": ("Tarapith & Shantiniketan", "তারাপীঠ ও শান্তিনিকেতন", "guide-birbhum", False),
    "siliguri-tenzing-norgay-north-bengal-guide": ("Darjeeling & Kalimpong", "দার্জিলিং ও কালিম্পং", "guide-north-bengal", True),
    "cooch-behar-alipurduar-dooars-bus-guide": ("Dooars & Alipurduar", "ডুয়ার্স ও আলিপুরদুয়ার", "guide-dooars", False),
    "krishnanagar-mayapur-nadia-bus-guide": ("Mayapur", "মায়াপুর", "guide-mayapur", False),
    "bankura-purulia-jangalmahal-bus-guide": ("Purulia & Ayodhya Hills", "পুরুলিয়া ও অযোধ্যা পাহাড়", "guide-purulia", True),
}


def _match_place(name: str):
    low = " ".join(str(name or "").lower().split())
    if not low:
        return None
    if low in _TOURIST_MAP:
        return _TOURIST_MAP[low]
    for key, val in _TOURIST_MAP.items():
        if low.startswith(key + " ") or low.endswith(" " + key):
            return val
    return None


def _cue_url(dest_url: str, sub_id: str = "", allow_sub: bool = True) -> str:
    base = f"https://linksredirect.com/?cid={CUELINKS_CID}&source=api&url={quote_plus(dest_url)}"
    if allow_sub and sub_id:
        base += f"&subId={quote_plus(sub_id)}"
    return base


def stay_partner_section(place: str = "", page_kind: str = "route", guide_slug: str = "") -> str:
    """Return editorial stay-partner HTML if place/guide matches a tourist destination, else ''."""
    info = _GUIDE_MAP.get(guide_slug) if page_kind == "guide" else _match_place(place)
    if not info:
        return ""
    en_name, bn_name, sub_tag, has_hostels = info
    sub_id = f"{page_kind}-{sub_tag}"

    partners = [
        (
            "G",
            "Goibibo Hotels",
            f"Hotels &amp; resorts in {html.escape(en_name)}",
            f"{html.escape(bn_name)}-এ হোটেল ও রিসর্ট দেখুন",
            _cue_url("https://www.goibibo.com/hotels", sub_id, True),
            "is-goibibo",
        ),
        (
            "MMT",
            "MakeMyTrip Hotels",
            "Compare verified stays &amp; free cancellation",
            "যাচাইকৃত হোটেল ভাড়া তুলনা করুন",
            _cue_url("https://www.makemytrip.com/hotels", sub_id, True),
            "is-mmt",
        ),
    ]
    if has_hostels:
        partners.append((
            "gS",
            "goSTOPS Hostels",
            "Budget hostels &amp; private hill rooms",
            "সাশ্রয়ী হোস্টেল ও প্রাইভেট রুম",
            _cue_url("https://www.gostops.com/", sub_id, True),
            "is-hostel",
        ))
    else:
        partners.append((
            "CT",
            "Cleartrip Hotels",
            "Clean hotel deals with transparent pricing",
            "হোটেল ডিল ও সরাসরি বুকিং",
            _cue_url("https://www.cleartrip.com/hotels", "", False),
            "is-ct",
        ))

    cards = []
    for mono, title, desc_en, desc_bn, href, cls in partners:
        cards.append(
            f'<a class="bj-stay-item" href="{html.escape(href, quote=True)}" target="_blank" rel="sponsored nofollow noopener noreferrer">'
            f'<span class="bj-stay-mono {cls}" aria-hidden="true">{html.escape(mono)}</span>'
            f'<span class="bj-stay-copy">'
            f'<strong>{title}</strong>'
            f'<span><span class="label-en">{desc_en}</span><span class="label-bn">{desc_bn}</span></span>'
            f'</span>'
            f'<span class="bj-stay-go" aria-hidden="true">&nearr;</span>'
            f'</a>'
        )

    return (
        '<section class="bj-stay-card" aria-label="Hotel booking partners">'
        '<div class="bj-stay-top">'
        '<span class="bj-stay-pill"><span class="label-en">Stay Partner</span><span class="label-bn">থাকার হোটেল</span></span>'
        '<span class="bj-stay-disc"><span class="label-en">Official partner rates · No extra fee</span><span class="label-bn">অফিশিয়াল পার্টনার রেট · বাড়তি চার্জ নেই</span></span>'
        '</div>'
        f'<h2 class="bj-stay-title"><span class="label-en">Staying overnight in {html.escape(en_name)}?</span>'
        f'<span class="label-bn">{html.escape(bn_name)}-এ রাত কাটাবেন?</span></h2>'
        '<p class="bj-stay-sub"><span class="label-en">Check hotel availability near the main bus stand and tourist spots before your trip.</span>'
        '<span class="label-bn">বাসে পৌঁছানোর আগেই স্ট্যান্ড ও দর্শনীয় স্থানের কাছে হোটেল দেখে নিন।</span></p>'
        f'<div class="bj-stay-grid">{"".join(cards)}</div>'
        '</section>'
    )
