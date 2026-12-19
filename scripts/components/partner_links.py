"""
Branded Cuelinks Stay Partner module for BusJatri.

Renders an editorial banner + 2 official partner rows (Goibibo Hotels &
MakeMyTrip Hotels, Channel cid=343449) ONLY on:
  1. Long-distance routes (dist_km >= 100 or dur_mins >= 150, never short local
     commuter hops) to popular WB tourist/city hubs.
  2. Popular bus stands (stand / via pages with >= 20 buses or major hubs).
  3. Travel & bus stand guides.

Links always use verified campaign base URLs (deeplink_allowed=False) wrapped
with linksredirect.com + cid=343449 and optional subId attribution.
"""

from html import escape
import re
from urllib.parse import quote_plus

CUELINKS_CID = "343449"

# Approved Cuelinks campaigns (Channel 343449)
PARTNERS = (
    {
        "key": "goibibo",
        "name": "Goibibo Hotels",
        "sub_en": "Verified stays, resorts & lodges",
        "sub_bn": "যাচাই করা হোটেল ও রিসর্ট",
        "cta_en": "Check Deals →",
        "cta_bn": "দাম দেখুন →",
        "logo": "img/partners/goibibo.png",
        "alt": "Goibibo",
        "url": "https://www.goibibo.com/hotels/",
        "subid": True,
    },
    {
        "key": "mmt",
        "name": "MakeMyTrip Hotels",
        "sub_en": "Compare hotels & guest houses",
        "sub_bn": "হোটেল ও গেস্ট হাউস বুকিং",
        "cta_en": "Book Stay →",
        "cta_bn": "বুক করুন →",
        "logo": "img/partners/makemytrip.jpg",
        "alt": "MakeMyTrip",
        "url": "https://www.makemytrip.com/hotels/",
        "subid": True,
    },
)

# Overnight / weekend tourist hubs (qualify even at slightly shorter distances,
# e.g., Siliguri -> Darjeeling ~65 km hill climb taking 3h+)
OVERNIGHT_HUBS = {
    "digha", "mandarmani", "tajpur", "shankarpur", "bakkhali", "gangasagar",
    "darjeeling", "kalimpong", "kurseong", "mirik", "gangtok",
    "tarapith", "bolpur", "santiniketan", "mayapur", "nabadwip",
    "bishnupur", "mukutmanipur", "purulia", "jhargram", "shantiniketan",
    "dooars", "cooch behar", "malbazar", "alipurduar",
}

# Normalized place -> (EN Label, BN Label, subId tag, banner asset relative path)
STAY_HUBS = {
    "digha": ("Digha & New Digha", "দিঘা ও নিউ দিঘা", "digha", "img/places/digha.webp"),
    "new digha": ("New Digha", "নিউ দিঘা", "digha", "img/places/digha.webp"),
    "mandarmani": ("Mandarmani", "মন্দারমণি", "mandarmani", "img/places/mandarmani.webp"),
    "tajpur": ("Tajpur & Mandarmani", "তাজপুর ও মন্দারমণি", "tajpur", "img/places/mandarmani.webp"),
    "shankarpur": ("Shankarpur & Digha", "শঙ্করপুর ও দিঘা", "shankarpur", "img/places/digha.webp"),
    "contai": ("Contai (Kanthi)", "কাঁথি", "contai", "img/places/digha.webp"),
    "bakkhali": ("Bakkhali & Fraserganj", "বকখালি", "bakkhali", "img/partners/stay-banner.webp"),
    "darjeeling": ("Darjeeling Hills", "দার্জিলিং", "darjeeling", "img/places/darjeeling.webp"),
    "kalimpong": ("Kalimpong", "কালিম্পং", "kalimpong", "img/places/darjeeling.webp"),
    "kurseong": ("Kurseong", "কার্শিয়াং", "kurseong", "img/places/darjeeling.webp"),
    "mirik": ("Mirik", "মিরিক", "mirik", "img/places/darjeeling.webp"),
    "siliguri": ("Siliguri & NJP", "শিলিগুড়ি ও এনজেপি", "siliguri", "img/places/darjeeling.webp"),
    "gangtok": ("Gangtok (Sikkim)", "গ্যাংটক", "gangtok", "img/places/darjeeling.webp"),
    "cooch behar": ("Cooch Behar", "কোচবিহার", "cooch-behar", "img/places/cooch-behar.webp"),
    "alipurduar": ("Alipurduar & Dooars", "আলিপুরদুয়ার", "alipurduar", "img/places/cooch-behar.webp"),
    "jalpaiguri": ("Jalpaiguri", "জলপাইগুড়ি", "jalpaiguri", "img/places/cooch-behar.webp"),
    "malda": ("Malda", "মালদা", "malda", "img/places/malda.webp"),
    "raiganj": ("Raiganj", "রায়গঞ্জ", "raiganj", "img/places/malda.webp"),
    "balurghat": ("Balurghat", "বালুরঘাট", "balurghat", "img/partners/stay-banner.webp"),
    "tarapith": ("Tarapith & Rampurhat", "তারাপীঠ", "tarapith", "img/places/tarapith.webp"),
    "rampurhat": ("Rampurhat & Tarapith", "রামপুরহাট ও তারাপীঠ", "rampurhat", "img/places/tarapith.webp"),
    "suri": ("Suri (Birbhum)", "সিউড়ি", "suri", "img/places/tarapith.webp"),
    "bolpur": ("Bolpur Santiniketan", "বোলপুর শান্তিনিকেতন", "bolpur", "img/places/bolpur.webp"),
    "santiniketan": ("Santiniketan", "শান্তিনিকেতন", "santiniketan", "img/places/bolpur.webp"),
    "shantiniketan": ("Santiniketan", "শান্তিনিকেতন", "santiniketan", "img/places/bolpur.webp"),
    "mayapur": ("Mayapur & Nabadwip", "মায়াপুর ও নবদ্বীপ", "mayapur", "img/places/mayapur.webp"),
    "nabadwip": ("Nabadwip & Mayapur", "নবদ্বীপ ও মায়াপুর", "nabadwip", "img/places/mayapur.webp"),
    "krishnanagar": ("Krishnanagar", "কৃষ্ণনগর", "krishnanagar", "img/places/mayapur.webp"),
    "berhampore": ("Berhampore (Murshidabad)", "বহরমপুর", "berhampore", "img/places/berhampore.webp"),
    "bishnupur": ("Bishnupur", "বিষ্ণুপুর", "bishnupur", "img/places/bishnupur.webp"),
    "mukutmanipur": ("Mukutmanipur", "মুকুটমণিপুর", "mukutmanipur", "img/places/mukutmanipur.webp"),
    "bankura": ("Bankura", "বাঁকুড়া", "bankura", "img/places/bankura.webp"),
    "purulia": ("Purulia & Ajodhya", "পুরুলিয়া ও অযোধ্যা", "purulia", "img/places/purulia.webp"),
    "jhargram": ("Jhargram", "ঝাড়গ্রাম", "jhargram", "img/places/jhargram.webp"),
    "midnapore": ("Midnapore & Kharagpur", "মেদিনীপুর", "midnapore", "img/places/jhargram.webp"),
    "medinipur": ("Medinipur", "মেদিনীপুর", "medinipur", "img/places/jhargram.webp"),
    "kharagpur": ("Kharagpur", "খড়্গপুর", "kharagpur", "img/partners/stay-banner.webp"),
    "haldia": ("Haldia", "হলদিয়া", "haldia", "img/partners/stay-banner.webp"),
    "kolkata": ("Kolkata", "কলকাতা", "kolkata", "img/places/kolkata.webp"),
    "esplanade": ("Esplanade, Kolkata", "ধর্মতলা, কলকাতা", "kolkata", "img/places/kolkata.webp"),
    "howrah": ("Howrah & Kolkata", "হাওড়া ও কলকাতা", "howrah", "img/places/howrah.webp"),
    "karunamoyee": ("Salt Lake Karunamoyee", "করুণাময়ী, সল্টলেক", "karunamoyee", "img/places/karunamoyee.webp"),
    "barasat": ("Barasat", "বারাসাত", "barasat", "img/places/barasat.webp"),
    "new town": ("New Town & Airport", "নিউটাউন ও এয়ারপোর্ট", "newtown", "img/places/airport-newtown.webp"),
    "airport": ("Kolkata Airport & New Town", "এয়ারপোর্ট ও নিউটাউন", "airport", "img/places/airport-newtown.webp"),
    "arambagh": ("Arambagh & Tarakeswar", "আরামবাগ ও তারকেশ্বর", "arambagh", "img/places/arambagh.webp"),
    "durgapur": ("Durgapur", "দুর্গাপুর", "durgapur", "img/places/durgapur.webp"),
    "asansol": ("Asansol", "আসানসোল", "asansol", "img/places/durgapur.webp"),
    "bardhaman": ("Bardhaman", "বর্ধমান", "bardhaman", "img/partners/stay-banner.webp"),
}

ALIASES = {
    "dharamtala": "esplanade",
    "dharmatala": "esplanade",
    "babughat": "esplanade",
    "calcutta": "kolkata",
    "kolkata esplanade": "esplanade",
    "esplanade kolkata": "esplanade",
    "esplanade dharamtala": "esplanade",
    "esplanade dharmatala": "esplanade",
    "howrah station": "howrah",
    "santragachi": "howrah",
    "karunamoyee salt lake": "karunamoyee",
    "salt lake karunamoyee": "karunamoyee",
    "netaji subhas airport": "airport",
    "kolkata airport": "airport",
    "burdwan": "bardhaman",
    "baharampur": "berhampore",
    "krishnagar": "krishnanagar",
    "kanthi": "contai",
    "malda town": "malda",
    "rathbari": "malda",
    "gobindanagar": "bankura",
    "tenzing norgay": "siliguri",
    "njp": "siliguri",
}

GUIDE_HUB_MAP = {
    "esplanade-babughat-bus-stand-guide": "esplanade",
    "karunamoyee-salt-lake-bus-stand-guide": "karunamoyee",
    "kolkata-to-digha-bus-travel-guide": "digha",
    "howrah-santragachi-airport-bus-guide": "howrah",
    "siliguri-tenzing-norgay-north-bengal-guide": "siliguri",
    "durgapur-asansol-burdwan-gt-road-guide": "durgapur",
    "bankura-purulia-jangalmahal-bus-guide": "purulia",
    "sbstc-nbstc-wbtc-bus-booking-guide": "kolkata",
    "bankura-gobindanagar-bus-stand-guide": "bankura",
    "midnapore-kharagpur-bus-stand-guide": "midnapore",
    "haldia-contai-purba-medinipur-bus-guide": "haldia",
    "malda-rathbari-gourkanya-bus-guide": "malda",
    "cooch-behar-alipurduar-dooars-bus-guide": "cooch behar",
    "krishnanagar-mayapur-nadia-bus-guide": "mayapur",
    "berhampore-mohana-murshidabad-bus-guide": "berhampore",
    "bolpur-tarapith-suri-birbhum-bus-guide": "tarapith",
    "barasat-champadali-north-24parganas-guide": "barasat",
    "arambagh-tarakeswar-hooghly-bus-guide": "arambagh",
    "bishnupur-mukutmanipur-weekend-bus-guide": "bishnupur",
    "airport-newtown-ac-shuttle-bus-guide": "airport",
}

# Shared minified CSS for stand pages (where extras.css is not imported)
STAY_CSS = (
    "<style>"
    ".bj-stay-card{margin:24px 0;border-radius:18px;overflow:hidden;"
    "background:var(--surface,#fffcf4);border:1px solid var(--line-strong,rgba(33,28,22,.18));"
    "box-shadow:var(--shadow-sm,0 2px 12px rgba(33,28,22,.08))}"
    ".bj-stay-hero{position:relative;min-height:138px;display:flex;flex-direction:column;"
    "justify-content:space-between;padding:14px 16px 15px;background:#231b12;overflow:hidden}"
    ".bj-stay-hero-img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;"
    "object-position:center 45%;display:block;transition:transform .45s ease}"
    ".bj-stay-card:hover .bj-stay-hero-img{transform:scale(1.03)}"
    ".bj-stay-hero::after{content:'';position:absolute;inset:0;"
    "background:linear-gradient(180deg,rgba(20,15,9,.22) 0%,rgba(20,15,9,.52) 48%,rgba(16,12,7,.88) 100%)}"
    ".bj-stay-hero-top,.bj-stay-hero-copy{position:relative;z-index:1}"
    ".bj-stay-hero-top{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;margin-bottom:20px}"
    ".bj-stay-pill{display:inline-flex;align-items:center;font-family:var(--font-mono,monospace);"
    "font-size:10px;font-weight:700;letter-spacing:.07em;text-transform:uppercase;"
    "color:#6b4610;background:rgba(255,249,238,.93);padding:3px 10px;border-radius:999px;"
    "box-shadow:0 2px 8px rgba(0,0,0,.18)}"
    ".bj-stay-disc{font-size:11px;font-weight:600;color:rgba(255,249,238,.86);"
    "background:rgba(0,0,0,.38);padding:2px 8px;border-radius:999px;backdrop-filter:blur(4px)}"
    ".bj-stay-title{font-family:var(--font-display,Georgia,serif);font-size:1.18rem;font-weight:700;"
    "color:#fff9ee;margin:0 0 3px;line-height:1.25;text-shadow:0 1px 6px rgba(0,0,0,.45)}"
    ".bj-stay-sub{font-size:12.5px;color:rgba(255,244,224,.88);margin:0;line-height:1.4}"
    ".bj-stay-body{padding:12px 14px 14px}"
    ".bj-stay-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}"
    ".bj-stay-item{display:flex;align-items:center;gap:11px;padding:10px 12px;min-height:58px;"
    "border-radius:13px;background:var(--bg,#f5efe1);border:1px solid var(--line,rgba(33,28,22,.13));"
    "text-decoration:none!important;color:var(--ink,#211c16);transition:border-color .16s,transform .16s,box-shadow .16s}"
    ".bj-stay-item:hover{border-color:var(--amber,#b8791f);transform:translateY(-1px);box-shadow:0 4px 14px rgba(33,28,22,.1)}"
    ".bj-stay-logo-wrap{display:inline-flex;align-items:center;justify-content:center;width:82px;height:36px;"
    "padding:4px 8px;border-radius:9px;background:#fff;border:1px solid rgba(33,28,22,.1);flex-shrink:0}"
    ".bj-stay-logo{max-width:68px;max-height:24px;width:auto;height:auto;object-fit:contain;display:block}"
    ".bj-stay-copy{display:flex;flex-direction:column;min-width:0;flex:1}"
    ".bj-stay-copy strong{font-size:13.5px;font-weight:700;color:var(--ink,#211c16);line-height:1.25}"
    ".bj-stay-copy>span{font-size:11.5px;color:var(--ink-dim,#6f6653);line-height:1.3;margin-top:2px}"
    ".bj-stay-cta{font-size:11.5px;font-weight:700;padding:6px 11px;border-radius:999px;"
    "background:var(--amber,#b8791f);color:#fff9ee;white-space:nowrap;flex-shrink:0}"
    "[data-theme='dark'] .bj-stay-cta{color:#241706}"
    "@media(max-width:620px){.bj-stay-grid{grid-template-columns:1fr}.bj-stay-hero{min-height:126px}}"
    "</style>"
)


def _norm_key(raw: str) -> str:
    txt = re.sub(r"\([^)]*\)", " ", (raw or "").strip().lower())
    txt = re.sub(r"\b(bus stand|bus terminus|terminus|stand|more|sector[- ]?v)\b", " ", txt)
    txt = re.sub(r"\s+", " ", txt).strip(" ,.-")
    return ALIASES.get(txt, txt)


def _resolve_hub(place: str = "", page_kind: str = "route", guide_slug: str = ""):
    if page_kind == "guide" and guide_slug:
        key = GUIDE_HUB_MAP.get(guide_slug, "")
        if key and key in STAY_HUBS:
            return key, STAY_HUBS[key]
        for k in STAY_HUBS:
            if k.replace(" ", "-") in guide_slug:
                return k, STAY_HUBS[k]
    nk = _norm_key(place)
    if nk in STAY_HUBS:
        return nk, STAY_HUBS[nk]
    for k, val in STAY_HUBS.items():
        if re.search(rf"\b{re.escape(k)}\b", nk):
            return k, val
    return nk, None


def cuelink_url(dest_url: str, sub_id: str = "", allow_subid: bool = True) -> str:
    base = f"https://linksredirect.com/?cid={CUELINKS_CID}&source=linkkit&url={quote_plus(dest_url)}"
    if allow_subid and sub_id:
        base += f"&subId={quote_plus(sub_id[:48])}"
    return base


HILL_HUBS = {"darjeeling", "kalimpong", "kurseong", "mirik", "gangtok"}


def _qualifies(page_kind: str, hub_key: str, hub_info, dist_km: float, dur_mins: int, n_buses: int) -> bool:
    if page_kind == "guide":
        return True
    if page_kind == "route":
        if not hub_info:
            return False
        # Strict long-route filter: never show on short local commuter hops
        if 0 < dist_km < 90 and not (hub_key in HILL_HUBS and dur_mins >= 150):
            return False
        if dist_km >= 100:
            return True
        if dur_mins >= 150 and (dist_km == 0 or dist_km >= 90 or hub_key in HILL_HUBS):
            return True
        if hub_key in OVERNIGHT_HUBS and (dist_km == 0 or dist_km >= 85) and (dur_mins == 0 or dur_mins >= 120):
            return True
        return dist_km == 0 and dur_mins == 0 and hub_key in OVERNIGHT_HUBS
    if page_kind == "via":
        # Stop passing boards: ONLY recognized city/tourist hubs, never rural village stops
        if not hub_info:
            return False
        if hub_key in OVERNIGHT_HUBS and (n_buses == 0 or n_buses >= 6):
            return True
        return n_buses >= 20
    if page_kind == "stand":
        # Starting bus stands: popular bus stands (>= 25 buses) or major/tourist hubs
        if n_buses >= 25:
            return True
        if hub_key in OVERNIGHT_HUBS and (n_buses == 0 or n_buses >= 5):
            return True
        if hub_info and (n_buses == 0 or n_buses >= 15):
            return True
        return False
    return False


def stay_partner_section(
    place: str = "",
    page_kind: str = "route",
    guide_slug: str = "",
    dist_km: float = 0,
    dur_mins: int = 0,
    n_buses: int = 0,
    include_css: bool = False,
    asset_prefix: str = "../",
) -> str:
    hub_key, info = _resolve_hub(place, page_kind, guide_slug)
    if not _qualifies(page_kind, hub_key, info, dist_km, dur_mins, n_buses):
        return ""

    if info:
        en_label, bn_label, tag, banner_rel = info
    else:
        clean_place = re.sub(r"\([^)]*\)", "", place or "West Bengal").strip() or "West Bengal"
        en_label = clean_place
        bn_label = clean_place
        tag = re.sub(r"[^a-z0-9]+", "-", clean_place.lower()).strip("-") or "stand"
        banner_rel = "img/partners/stay-banner.webp"

    if page_kind == "route":
        title_en = f"Planning an overnight stay in {en_label}?"
        title_bn = f"{bn_label} রাতে থাকার প্ল্যান আছে?"
        sub_en = "Compare verified hotels & resorts on Goibibo and MakeMyTrip before you board."
        sub_bn = "বাসে ওঠার আগে গোইবিবো ও মেকমাইট্রিপে হোটেল ও রিসর্ট রেট দেখে নিন।"
    elif page_kind == "guide":
        title_en = f"Hotels & Stays near {en_label}"
        title_bn = f"{bn_label} হোটেল ও থাকার জায়গা"
        sub_en = "Trusted hotel deals close to major WB bus stands and tourist hubs."
        sub_bn = "প্রধান বাস স্ট্যান্ড ও ভ্রমণ স্থানের কাছাকাছি সেরা হোটেল ডিল দেখুন।"
    else:
        title_en = f"Stays near {en_label} Bus Stand"
        title_bn = f"{bn_label} বাস স্ট্যান্ডের কাছে হোটেল"
        sub_en = "Arriving late or catching an early bus? Compare verified nearby hotels."
        sub_bn = "ভোরের বাস বা রাতের যাত্রা? স্ট্যান্ডের কাছাকাছি হোটেলের দাম তুলনা করুন।"

    sub_id = f"bj-{page_kind}-{tag}"
    items = []
    for p in PARTNERS:
        href = cuelink_url(p["url"], sub_id=f"{sub_id}-{p['key']}", allow_subid=p["subid"])
        items.append(
            f'<a class="bj-stay-item" href="{escape(href)}" target="_blank" '
            f'rel="sponsored nofollow noopener noreferrer">'
            f'<span class="bj-stay-logo-wrap">'
            f'<img class="bj-stay-logo" src="{escape(asset_prefix + p["logo"])}" alt="{escape(p["alt"])}" loading="lazy" decoding="async" width="68" height="24">'
            f'</span>'
            f'<span class="bj-stay-copy">'
            f'<strong>{escape(p["name"])}</strong>'
            f'<span><span class="label-en">{escape(p["sub_en"])}</span>'
            f'<span class="label-bn">{escape(p["sub_bn"])}</span></span>'
            f'</span>'
            f'<span class="bj-stay-cta"><span class="label-en">{escape(p["cta_en"])}</span>'
            f'<span class="label-bn">{escape(p["cta_bn"])}</span></span>'
            f'</a>'
        )

    css_block = STAY_CSS if include_css else ""
    return (
        f'{css_block}'
        f'<section class="bj-stay-card" aria-label="Travel Stay Partners">'
        f'<div class="bj-stay-hero">'
        f'<img class="bj-stay-hero-img" src="{escape(asset_prefix + banner_rel)}" '
        f'alt="Hotels and stays in {escape(en_label)}" loading="lazy" decoding="async" width="720" height="405">'
        f'<div class="bj-stay-hero-top">'
        f'<span class="bj-stay-pill"><span class="label-en">Travel Stay Partners</span>'
        f'<span class="label-bn">ভ্রমণ ও হোটেল পার্টনার</span></span>'
        f'<span class="bj-stay-disc"><span class="label-en">Partner links</span>'
        f'<span class="label-bn">পার্টনার লিংক</span></span>'
        f'</div>'
        f'<div class="bj-stay-hero-copy">'
        f'<h3 class="bj-stay-title"><span class="label-en">{escape(title_en)}</span>'
        f'<span class="label-bn">{escape(title_bn)}</span></h3>'
        f'<p class="bj-stay-sub"><span class="label-en">{escape(sub_en)}</span>'
        f'<span class="label-bn">{escape(sub_bn)}</span></p>'
        f'</div>'
        f'</div>'
        f'<div class="bj-stay-body"><div class="bj-stay-grid">{"".join(items)}</div></div>'
        f'</section>'
    )
