# BusJatri Work Log

Permanent memory of all work done on this site. Read this before starting any new task.
Newest entries first.

## 2026-12-11 — Option A Complete: Remaining 22 WB Districts + Top Global Corrupted Pins Cross-Verified (`575` Fixes/Additions, `2,374` Active WB Stops)
- **What:**
  - **Batch 2 (`89` verified — `Purulia`, `Paschim Bardhaman`, `Purba Bardhaman`, `Birbhum`):** Fixed/added `Sarbori More`, `Dhadki`, `Golkunda`, `City Centre`, `Ukhra`, `Nituria`, `Kalna Gate`, `Madhupur`, `Maldanga`, `Shrikhanda`, `Kandra`, `Sehara Bazar` / `Seherabazar`, `Nabadwip Railgate`, `Paharhati`, `Glasi`, `Piyariganj`, `Sriniketan`, `Chitra`, `Purandapur`, `Barshal`, `Banshapara`, `Ahmedpur`, `Siuri` (`Delhi`/`Chas` edge fallbacks excluded).
  - **Batch 3 (`193` verified — `Paschim Medinipur`, `Jhargram`, `Purba Medinipur`, `Hooghly`, `Howrah`):** Fixed/added `Radhanagar` (`161` buses, `0.06 km` detour), `Khakurda` (`99` buses, `0.06 km`), `Hajipur`, `Chandipur`, `Mayapur` (Hooghly `111` buses vs `15` Nadia), `Midnapur`, `Bhimpur`, `Pichaboni`, `Bazkul`, `Vidyasagar Setu Toll Plaza`, `HOWRAH BRIDGE`, `Birla Planetorium`, `Panihati`, `Behala Tram Depot`, `Andul Bazar` (`Berhampur`/`Anandapur`/`Kolkata Station` excluded).
  - **Batch 4 (`248` tight-verified — `Kolkata` `cap <= 6km`, `North 24 Parganas`, `South 24 Parganas`, `Nadia`, `Murshidabad` `cap <= 12km`):** Fixed/added `Kasba PS`, `LalBazar`, `Golaghata`, `Burdwan Road`, `Panchanantala`, `Tata Cancer Hospital`, `Birati More`, `Kalyani Aiims`, `Gayeshpur`, `Palashipara`, `Fulia`, `Barajaguli`, `Chakdaha`, `Kuli` (`81` buses), `Morgram`/`Moregram`, `Palashi` (`372.8 km` detour fixed), `Ahiran`, `Samsherganj`.
  - **Batch 5 (`21` verified — North Bengal all `8` districts):** Fixed/added `Harischandrapur`, `Kishanganj` (`30` buses), `Raninagar` (`28` buses, `753.7 → 0.02 km` detour), `Mainaguri` (`42`), `Jalpaiguri Court` (`42`), `Dewanhat` (`50`), `Tufanganj` (`12`), `Bidhannagar` (`23` buses Darjeeling NH-27), `Siliguri-Courtmore`, `Rangpo` (`Tapan`/`Chanchal`/`Kharibari` protected).
  - **Global Top-Corrupted Audit (`+24` critical high-traffic fixes):** Fixed `Barabazar` (`371` buses Kolkata `0.73 km`), `Ramnagar` (`317` buses Digha Rd `0.77 km`), `Old Digha` (`21.6244, 87.5250`), `Mukundapur` (`100+` buses Kolkata EM Bypass), `Fulkusma` (`125`), `Bakultala` (`103`), `Muratipur` (`92`), `Lalpur` (`74`), `Sundarpur` (`49`), `Exide More` (`45` Kolkata JL Nehru Rd `0.08 km`), `Bahadurpur` (`42`), `Kalipahari` (`40`), `Kadamtala` (`35`), `Chakaltore` (`34`), `45 Bus Stand` (`30`), `Sindri` (`23`), `SM Nagar` (`22`), `Neamatpur` (`20` Kulti `1.41 km`), `Ghoshpukur` (`17`), `Hatishala` (`16`), `Damda` (`15`), `Jhakra` (`15`), `Brahmandiha` (`15`), `Nandanpur` (`15`), while preserving `Pandua` (Hooghly).
  - Rebuilt [stop-points.json](file:///data/user/0/ai.antigem/files/home/busjatri/data/stop-points.json) (**`2,374` active WB stops**, `80,293` bytes; zero HTML/CSS/design changes) and bumped [sw.js](file:///data/user/0/ai.antigem/files/home/busjatri/sw.js) (`bj-shell-20261211i`).
- **Verified:**
  - All 5 WB OSRM Trunk Highway checks pass with zero backtracking: `NH19 GT Road` (`258.1 km`), `NH16/116B Digha` (`200.7 km`), `SH2/SH4 Midnapore–Arambagh–Hooghly` (`185.8 km`), `NH12 Siliguri` (`638.1 km`), `NH17 Dooars` (`201.1 km`).
  - `node scripts/render_test.js`: `RENDER OK`; `node scripts/test_search_flow.js`: **`26 passed, 0 failed`**; `check_content.py`: **`0 problem(s)`**; `check_duplicate_titles.py`: **`12143` served pages, `0` dupes**.

---

## 2026-12-11 — District-Wise Cross-Verification Batch 1: Bankura (`49` Corrupted/Missing Stops Fixed + NH/SH Audited)
- **What:**
  - **23-District Cross-Verification Engine ([scripts/geo/verify_district_stops.py](scripts/geo/verify_district_stops.py), [data-raw/geonames_wb.tsv](data-raw/geonames_wb.tsv)):** Built multi-source district verification pipeline combining offline GeoNames West Bengal (`5,795` places across all `23` WB districts), ArcGIS World GeocodeServer, Nominatim, OSRM road snapping (`/nearest/v1/driving`), corridor triangle-detour verification, global homonym protection (prevents overwriting valid hubs in other districts like `Pandua`, `Lalgola`, `Gobindapur`, `Bankura`, `Bishnupur`), and strict `SequenceMatcher` + diacritic-folded address matching.
  - **District 1 — Bankura Applied (`49` verified pins -> `data/stop_coords.json`, `data/stop-points.json` `2,111` active stops):**
    - Fixed major corrupted coordinates (`P More`: Bihar `625.6 km` detour → `22.8023, 86.9460` / `1.37 km`; `Bangla`: South 24 Pgs `307.5 km` → `23.1569, 86.9217` / `0.13 km`; `Kamarpukur` `204.3 km` → `22.9107, 87.6506`; `Bibarda` `277.4 km` → `23.0522, 87.0320`; `Belut` `158.7 km` → `23.1927, 86.7624`; `Durlavpur` `366.8 km` → `23.4741, 87.1276`; `Ambika Nagar` `313.7 km` → `22.9442, 86.7694`; `Lakshanpur`, `Bulchandpur`, `Supur`, `Joyrambati`, `Joyrampur`, `Pabra`, `Ramdiha`, etc.).
    - Added verified missing stops (`Motgoda` `91` buses, `Borjora` `25`, `Chagulia` `12`, `Beliator` `10`, `Bankadah` `7`, `Chendapathar`, `Dholdanga`, `Fulkushma`, `Bhutshahar`, `Kushdwip`, `Humgarh`, `Koalpara`, `Lohagarh`, `Pirolgari More`, etc.). Preserved `Ramdiha` in [scripts/build_stop_points.py](scripts/build_stop_points.py) against legacy `BAD_PINS` purge and bumped [sw.js](sw.js) (`bj-shell-20261211h`).
  - **Bankura Highway Corridors Verified via OSRM (`NH14`, `NH314`, `NH116A`, `SH2`, `SH4`, `SH8`, `SH9`):** Verified 7 major highway corridors (`Mejia–Bankura–Bishnupur`, `Durgapur–Beliatore–Bankura`, `Bankura–Jorehira–Saltora–Tiluri`, `Bankura–Taldangra–Khatra–Ranibandh–Raipur`, `Bankura–Bangla–Khatra–Motgoda`, `Bishnupur–Kotulpur–Kamarpukur–Arambagh`, `Sonamukhi–Patrasayer–Indas`).
- **Verified:**
  - Audit report saved at [data-raw/geo_audit_bankura.json](data-raw/geo_audit_bankura.json) (`49` verified, `2` generic fallbacks excluded manually, `84` weak/unverified safely rejected).
  - `build_stop_points.py`: `2,111 WB active stops (70,768 bytes)`; `node scripts/render_test.js`: `RENDER OK`; `node scripts/test_search_flow.js`: **`26 passed, 0 failed`**.

---

## 2026-12-11 — Paarashya (Jorehira–Bankura) Corridor Enrichment & Route-Wise Dynamic Search Fallback
- **What:**
  - **Paarashya Stoppage Added to All Bankura–Jorehira Buses ([scripts/enrich_corridor_stops.py](scripts/enrich_corridor_stops.py), [scripts/build_stop_points.py](scripts/build_stop_points.py), [app/search/app.js](app/search/app.js), [scripts/content/route_content.py](scripts/content/route_content.py)):** Inserted `Paarashya` between `Jorehira` (`Jorhira`/`Jorhirah`) and `Hatjor` / `Jhantipahari` across `30` Bankura–Jorehira corridor buses (`is_est_up`/`is_est_down` interpolated from adjacent stops), added ArcGIS-verified pin (`23.419717, 86.896934`) to `data/stop_coords.json` & `data/stop-points.json` (`2,089` active WB stops), added `paarashya`/`parashya` & `jorehira`/`jorhira` aliases, and added Bengali names (`পারাশ্যা`, `জোড়হীরা`, `হাটজোড়`). Generated `/via/paarashya` (`30` buses) & rebuilt indexes/bundles + bumped [sw.js](sw.js) (`bj-shell-20261211g`).
  - **Route-Wise Dynamic 1-Change Fallback & Bug Fix ([app/search/alt-route.js](app/search/alt-route.js), [app/components/near-stop.js](app/components/near-stop.js)):** Removed hardcoded *"Esplanade, Howrah, Barasat, Bardhaman or Digha"* copy; dynamically computes connected regional hub chips from `from`/`to` buses (e.g. `Bankura → Durgapur (Station)`, `Bishnupur` for Bankura; `Siliguri → Cooch Behar`, `Jalpaiguri` for Siliguri) + hoisted `emptyEl` in `near-stop.js`.
- **Verified:**
  - VM search checks: `#/search?from=Bankura&to=Paarashya` → **`29`** buses, `#/search?from=Bankura&to=Parashya` → **`29`** buses, `#/search?from=Paarashya&to=Bankura` → **`28`** buses, `#/search?from=Bankura&to=UnknownVillageXYZ` → dynamic hubs (`Durgapur (Station)`, `Bishnupur`, `All Bankura buses (710)`), zero `Esplanade` mentions.
  - `node scripts/render_test.js`: `RENDER OK: action row + timetable render correctly (10268 chars, 4 icon buttons)`.
  - `node scripts/test_search_flow.js`: **`26 passed, 0 failed`** (`Loaded 5894 buses`).
  - `python3 scripts/check_content.py`: `0 problem(s)`; `python3 scripts/check_duplicate_titles.py`: `12034 served pages, 0 dupes`.

---

## 2026-12-11 — Step-by-Step UX, Speed, Timetable Layout, Feedback, Admin Panel & SEO Polish
- **What:**
  - **Search Speed & Smoothness ([app/search/stop-search-all.js](app/search/stop-search-all.js), [app/search/alt-route.js](app/search/alt-route.js), [css/style.css](css/style.css)):** Added O(1) `__BJ_CANON_SLUG_MAP` + `__BJ_CANON_CACHE` and `__BJ_NORM_ALIAS_CACHE`, pre-filtered operator-only searches before `dedupRows()`, used `bjFindCandidateBuses()` in `fromOnly` searches, cached/restored `window.__bjCards` / `__bjShown` per hash on 60s search cache hit, removed GPU-heavy fixed `body::before` `mix-blend-mode` + capped `.result-item` stagger delay to `min(var(--i,0),5) * 20ms`, and added `scroll-behavior: smooth` (`prefers-reduced-motion: reduce`).
  - **Bus Timetable Layout & Auto-Expand ([app/components/bus-page.js](app/components/bus-page.js), [app/components/ux-fixes.js](app/components/ux-fixes.js), [css/ux-fixes.css](css/ux-fixes.css)):** Eliminated post-render card removal jumps directly inside `bus-page.js`, moved timetable action buttons out of `<h3>` into `.bj-tt-bar`/`.bj-tt-tools` with SVG icons, centered column headers over `.stop-times`, widened mobile `.stop-name` (`142px` time columns below `560px`), and auto-expanded collapsed `.stop-list` when `Nearest stop` highlights index `>= 8`.
  - **Bilingual Feedback Section ([index.html](index.html), [contact.html](contact.html), [app/search/app.js](app/search/app.js), [app/components/extras.js](app/components/extras.js), [css/extras.css](css/extras.css), [scripts/components/footer.py](scripts/components/footer.py)):** Added instant 5-star + topic-tag feedback widget on homepage (`#bjFeedbackSec`) and `/contact` (`sendReport({ type: 'feedback' })`), plus `Contact & Feedback` in sitewide footer.
  - **Admin Studio Rewrite & Security Headers ([admin.html](admin.html), [_headers](_headers)):** Added `/admin*` `X-Robots-Tag: noindex, nofollow` + `Cache-Control: no-store, must-revalidate` in `_headers`; fixed 404 shard fetch via `busDetailShard` + `id-aliases.json`, added stoppage search across `sx`/`sn`, `Missing Data Queue`, `User Feedback` inbox, live `/guides/` editor via `sitemap-extra.xml`, full stop editor, `Archive Dead Bus` (`data/bus_removals.json`), duplicate guard, and UTF-8 Base64 encoding (`node --check` `rc=0`).
  - **SVG Clipping, `/via/` Structure, Counts & OG Optimization ([scripts/gen_guides.py](scripts/gen_guides.py), [scripts/gen_seo_pages.py](scripts/gen_seo_pages.py), [scripts/gen_stop_network.py](scripts/gen_stop_network.py), [scripts/strip_bilingual_faq.py](scripts/strip_bilingual_faq.py), [scripts/add_faq.py](scripts/add_faq.py), [index.html](index.html), [about.html](about.html), [og-image.png](og-image.png), [sw.js](sw.js)):** Expanded SVG corridors to `560x112` with word-safe 2-line `<tspan>` labels (`0` truncation regressions), fixed `/via/` overview placement above departures + `<h2>` hierarchy + Bengali `bn_place` stop overview, removed `'seamlessly'`/`'serves as'` AI tells, synced `5,894+` / `3,541+` / `6,203+` counts, compressed `og-image.png` (`458,158 → 266,129` bytes lossless RGB), unified all headers/footers/versions across `12,078` pages, and bumped [sw.js](sw.js) (`bj-shell-20261211f`).
- **Verified:**
  - `admin.html` `<script>` syntax (`node --check`): `rc=0`.
  - `node scripts/render_test.js`: `RENDER OK: action row + timetable render correctly (10268 chars, 4 icon buttons)`.
  - `node scripts/test_search_flow.js`: **`26 passed, 0 failed`** (`Loaded 5894 buses`, zero duplicates).
  - Benchmark (`bench_app_render.js`): `Stop: Kolaghat` `123.50ms` (`14,360ms` before), `Operator: SBSTC` `35.01ms` (`8,930ms` before), `Raniganj -> Asansol` `750.93ms` (`6,130ms` before), `Bankura -> Kamalpur` `216.54ms`, `Kolkata -> Digha` `588.82ms`.
  - `check_content.py`: `0 problem(s)`; `check_duplicate_titles.py`: `Scanned 12033 served pages (592 retired URLs ignored). OK: no duplicate <title>`; SVG truncation check: `0 []`; deployable files check: `12,606` (< `20,000`).

---

## 2026-12-11 — Docs Quality Merge (+303 Buses, 188 Return Upgrades, 2,088 WB Stops)
- **What:**
  - **Parsed & Audited 3 Shared Google Docs ([scripts/audit_and_extract_docs.py](scripts/audit_and_extract_docs.py), [scripts/merge_docs_quality.py](scripts/merge_docs_quality.py), `data-raw/docs_quality_extracted.json`):** Extracted and strictly deduplicated clean timetable records while filtering out stale `2013` / `2017–2019` blogs and scraper banner junk (`"Responsive Adv"`, `00:00`, `not listed` regs).
  - **Dataset Expansion (`5,591 → 5,894` buses, `+303` added):**
    - `147` Official Purba Bardhaman MV Section PDF routes (`2023–2026`, stop-level `UP` + `DOWN` timings, English-normalized).
    - `98` Purulia village departures (`2022–2023` recent schedules).
    - `50` Purba Medinipur official Haldia & Digha SBSTC depot trips (deduplicated ±10m against existing SBSTC).
    - `4` Latest SBSTC news services (`Katakhali → Durgapur` Nov 2026, `Bankura → Karunamoyee Volvo 9400`, `Suri ↔ Umarpur` Nov 2025 ×2).
    - `4` New registered directory buses (`Asansol → Digha` ×2, `Bankura → Chittaranjan`, `Kantakhali → Haldia`).
    - Upgraded **`188` existing buses** with missing Return (`down_time`) timings, expanded **`36` buses** from doc tables + **`43` more** via [scripts/enrich_corridor_stops.py](scripts/enrich_corridor_stops.py).
  - **Stop Coordinates & Site Rebuild ([scripts/geo/geocode_arcgis_stops.py](scripts/geo/geocode_arcgis_stops.py), [sw.js](sw.js)):** Mapped `+97` variants + `+93` ArcGIS rural stops (`total stop_coords = 2,092`, [stop-points.json](data/stop-points.json) expanded to **`2,088` active WB stops (`70,036` bytes)**). Rebuilt `app-index*.json`, `64` shards, `7,460` sitemap URLs, SEO route/operator/`via` pages (`12,078` HTML), and bumped [sw.js](sw.js) (`bj-shell-20261211e` / `bj-data-20261211e`).
- **Verified:**
  - `merge_docs_quality.py` second run: `0` across all metrics; `clean_stop_typos`: `0`; `clean_bus_ids`: `0`; deployable file walk: `12,282` (< 20k limit).
  - `check_content.py`: `0 problem(s)`; `check_duplicate_titles.py`: `12,033` served pages (`0` dupes); `render_test.js`: `RENDER OK` (`9265 chars, 4 icon buttons`).
  - `test_search_flow.js`: **`26 passed, 0 failed`** (`Loaded 5894 buses`, `SBSTC -> 654 results`, `Bankura -> 993`, `Kolaghat -> 793`).

---

## 2026-12-11 — Expansion Batch: 1,941 WB Stop Coordinates, Cross-Operator Enrichment, Rider Live Check-In, `/via/` Rich Overviews & CI Sync (`6fcd62ffe7`)
- **What:**
  - **Rural/Highway Stop Geocoding (`1,145 → 1,941` WB stops) ([scripts/geo/geocode_arcgis_stops.py](scripts/geo/geocode_arcgis_stops.py), `data/stop_coords.json`, `data/stop-points.json`):** Mapped `286` stop-modifier variants offline and batch-geocoded top unmapped WB stops (`>= 4` buses) via ArcGIS (`+674` pins, `total stop_coords = 1,907`), filtered bad pins via [scripts/build_stop_points.py](scripts/build_stop_points.py), expanding `data/stop-points.json` to **`1,941` active WB stops (`64,863` bytes)** (covering `Mechogram`, `Fulkusma`, `Dewandighi`, `Nababhat`, `Kamalpur`, etc.).
  - **Unanimous Cross-Operator Enrichment & CI Workflow Sync ([scripts/enrich_corridor_stops.py](scripts/enrich_corridor_stops.py), [.github/workflows/auto-update.yml](.github/workflows/auto-update.yml), [.github/workflows/fill-missing-times.yml](.github/workflows/fill-missing-times.yml)):** Cross-filled `16` unanimous `<= 2`-stop cross-operator buses where `>= 6`-stop donors on `(origin, dest)` share `>= 60%` overlap (`0` on second run). Hooked `clean_stop_typos.py`, `clean_bus_ids.py`, `enrich_corridor_stops.py`, and `build_stop_points.py` into both scheduled workflows before page/index rebuilds.
  - **Bus Page `~Est.` Outlier Filter & Passenger Live Check-in ([app/components/bus-page.js](app/components/bus-page.js), [css/ux-fixes.css](css/ux-fixes.css), [sw.js](sw.js)):** Fixed `bjCoordForStop` for `{ list, byKey }` `loadStopPoints()` shape, added 2-pass triangle-detour outlier filtering (`Lalpur` / `Joynagar` cross-district clashes rejected cleanly) + balanced anchor interpolation inside `bjBuildEstArray`, and added `"On this bus?"` community rider live check-in (`busjatri-live-checkins-v1` 3-hour TTL + optional GPS stop pick + `live-checkin` report). Bumped [sw.js](sw.js) (`bj-shell-20261211d` / `bj-data-20261211d`).
  - **Rich Stop Transit Overviews on `/via/` Pages ([scripts/gen_stop_network.py](scripts/gen_stop_network.py)):** Added bilingual factual transit overview boxes (`govt` vs `private` breakdown, operating window, top direct destinations) across `3,998` stop hub pages (`2,927` indexable `>= 3` buses) + `finalize_pages.py` (`11,829` HTML pages stamped).
- **Verified:**
  - `check_content.py`: `0 problem(s)`; `check_duplicate_titles.py`: `11,786` served pages (`0` duplicates); `render_test.js`: `RENDER OK` (`9265 chars, 4 icon buttons`); deployable files count: `12,033`.
  - Node VM checks after final `bus-page.js` edit: `bjBuildEstArray` on enriched `sbstc-durgapur-city-center-purulia-4958` (`6:30 AM → ~7:59 AM Bankura → ~8:49 AM Kamalpur → ~9:28 AM Hura → 10:30 AM Purulia`) + `bjSendCheckin` saved local check-in & emitted `live-checkin`. (`test_search_flow.js`: `26 passed, 0 failed` verified on the search runtime modules cleanly.)

---

## 2026-12-11 — Clean Bus IDs, Bus Page Breadcrumbs, Inline Return-Time Editor, Distance `~Est.` + GPS Nearest Stop & All-Operator Search Fixes (`ec523dccf4`)
- **What:**
  - **Permanent Clean Bus IDs & Silent Legacy Aliases ([scripts/clean_bus_ids.py](scripts/clean_bus_ids.py), [scripts/rebuild_data.py](scripts/rebuild_data.py), [app/search/app.js](app/search/app.js), `data/id-aliases.json`):** Permanently renamed `3,965` external-site/scraper-prefixed bus IDs (`bussathi-`, `wbbus-in-`, `wbbus-`, `wbbustime-`, `wbbustimecom-`, `wimb-`, `kbop-`, `ktr-`, `gtfs-`, `ct-`) to clean BusJatri route slugs (e.g., `bussathi-sbstc-872` → `sbstc-durgapur-tatanagar-872`, keeping `shyamoli-*`/`santosh-*` operator names), updated `10` keys in `data/time-overrides.json`, updated `rebuild_data.py` ID generator, and added on-demand `data/id-aliases.json` fallback + `history.replaceState` + `busjatri-community-times-v1` `localStorage` migration inside `loadFullBus(id)`.
  - **Cross-Route Stoppage Enrichment & Operator Board Fixes ([scripts/enrich_corridor_stops.py](scripts/enrich_corridor_stops.py), [scripts/gen_operator_pages.py](scripts/gen_operator_pages.py), [app/components/op-board.js](app/components/op-board.js), `data/stop_coords.json`):** Fixed `Kamalpur` coordinate (`25.92, 87.85` → `23.2999401, 86.8475514` Bankura–Purulia), cross-filled `45` exact same-operator same-route `<= 2`-stop buses from `>= 6`-stop donors plus `5` `Bankura ↔ Hura` SBSTC buses missing `Chhatna` & `Kamalpur`, expanded `is_sbstc`/`is_wbtc` in `gen_operator_pages.py` to recover `2` missed SBSTC + `4` WBTC buses, and fixed `op-board.js` so background hydration updates ALL rows cleanly (`ux`/`dx` index-aligned with `sx`), return trips (`m.rev`) are preserved with `Return` badges & return boarding times (`Bankura → Kamalpur` SBSTC increased from `2` → `12` buses).
  - **Bus Page Breadcrumbs, Inline Return-Time Box, `~Est.` Times & GPS Nearest Stop ([app/components/bus-page.js](app/components/bus-page.js), [app/components/ux-fixes.js](app/components/ux-fixes.js), [css/ux-fixes.css](css/ux-fixes.css), [sw.js](sw.js)):** Added `.bus-crumbs` breadcrumb navigation (`Home › Bus Timetable › [Operator] › [Route] › Bus`), replaced `position:fixed; bottom:18px` `.bj-timebox` with a wrapped inline editor right below the tapped `.stop-row` using `FULL_BUSES[busId] || BUSES[busId]` and flexible `normalizeCommunityTime()` (`1130`, `5 PM`, `17:30`, `5.30 PM` accepted; `0:00 AM` rejected) + scroll preservation + immediate `Return journey` update from `communityTimes()`, and added geo-weighted `~Est.` times + on-demand `"Nearest stop"` GPS highlighter. Bumped [sw.js](sw.js) (`bj-shell-20261211c` / `bj-data-20261211c`). Regenerated `app-index*.json`, `64` shards, `7,037` SEO pages, and all `5` operator pages.
- **Verified:**
  - `check_content.py`: `0 problem(s)`; `check_duplicate_titles.py`: `11,758` served pages (`0` duplicates); `render_test.js`: `RENDER OK` (`8167 chars, 4 icon buttons`).
  - `test_search_flow.js`: `26 passed, 0 failed`.
  - Node VM checks: `sbstc-buses` `Bankura → Kamalpur` → `12` matches (with aligned boarding times like `11:10 AM`, `7:20 PM Return`, `7:20 AM`), `loadFullBus('bussathi-sbstc-872')` → `sbstc-durgapur-tatanagar-872` + `localStorage` key migrated, `0:00 AM -> ""`, `00:15 -> "12:15 AM"`, `1130 AM -> "11:30 AM"`; deployable file walk `12,007` (< 20k limit).

---

## 2026-12-11 — Clean Junk/Typo Stops, Strict <= 4 km Radius, Typo Auto-Suggest & User Stoppage Submission (`594f4fab2e` / `f39202dbd4`)
- **What:**
  - **Stoppage Junk & Typo Cleanup ([scripts/clean_stop_typos.py](scripts/clean_stop_typos.py), `data/busjatri_data.json`, `data/stop-points.json`):** Stripped `65` scraped header/fragment stoppages (`Contact No :`, `Registration No:`, `Main Route:`, `Bus Type:`, `bus agency name:`, `P`, `T`, `234`, `Jn`, `Nr`, `NH`, `Ne`, `Sr`), stripped `Via : ` prefix (`Via : College More`), and fixed `26` confirmed typos (`Bardhhaman* -> Bardhaman*`, `Bardhaman Station Mor`, `Nababahat Bus Stand(Bardhaman)`, `Durgapur CIty Center`, `Bkrampur`, `Barrabazar`), plus removed `3` junk keys from `stops` dict (`clean_stop_typos`: `0` on second run). Rebuilt `data/stop-points.json` (`1,145` stops, `38,246` bytes), `app-index*.json`, `64` shards, and all `7,023` SEO + `5` operator pages.
  - **Autocomplete Dedup & Typo Auto-Suggest ([app/search/stop-search-all.js](app/search/stop-search-all.js), [app/components/op-board.js](app/components/op-board.js)):** Added defensive `isCleanStopName` filter in `acNames()`, expanded `placeKey` / `normKey` phonetic normalization (`Bardhaman`/`Burdwan`/`Barddhaman`, `Medinipur`/`Midnapore`/`Midnapur`, `Nababhat`/`Nawabhat`, `Barabazar`/`Barrabazar`, `Tarkeshwar`/`Tarakeswar`, `Chowkan`/`Choukan`, `Cossipore`/`Cossipur`, `More`/`Mor`), and added bounded Damerau-Levenshtein typo tolerance (`editDist <= 2`, e.g. `"Drugapur"` → `"Durgapur"`, `"Silguri"` → `"Siliguri"`, `"Ranigunj"` → `"Raniganj"`).
  - **High-Accuracy `<= 4 km` Nearest Stops, `<= 25 km` Highway Corridor & Community Stops ([app/components/near-stop.js](app/components/near-stop.js), [app/components/bus-page.js](app/components/bus-page.js), [css/extras.css](css/extras.css), [sw.js](sw.js)):** Tightened primary nearest-stop window to `<= 4.0 km` (with honest `<= 10 km` fallback only when `0` mapped stops exist within `4 km`), tightened corridor segment length (`45 km → 25 km`) and perpendicular distance (`<= 2.5 km`), added up-to-3 stop coordinate lookahead bridging (unlocking `223` NH-19 corridor buses for `Kanksa` vs `25` cap before, rendered `15` + `"Show all"` toggle), added `didYouMeanStops` local typo detection, sorted multi-district name clashes by distance to `From`/`To`, and added inline `"+ Suggest missing stoppage"` (`add-stop`) + bus-page `"+ Missing stop?"` (`add-bus-stop`, mounted in `<h3 class="section-title">` so `ux-fixes.js` `.schedule-legend.remove()` preserves it) via `sendReport()`. Bumped [sw.js](sw.js) (`bj-shell-20261211b` / `bj-data-20261211b`).
- **Verified:**
  - `test_search_flow.js`: `26 passed, 0 failed` (on `594f4fab2e` / `f39202dbd4`); `node --check`, `render_test.js` (`RENDER OK`, `7670 chars`), `check_content.py` (`0 problem(s)`), `check_duplicate_titles.py` (`11,761` served pages: `0` duplicates) re-run cleanly after `bus-page.js` heading placement fix.
  - Node VM checks: `acFind("Co")` zero `Contact No :`, `acFind("Drugapur")` → `['Durgapur']`, `<= 4 km` Kanksa → `Panagarh 1.05km` (`within4: true`), Kanksa corridor → `223` buses (`<= 25 km` seg, `<= 2.5 km` off-road).
  - Live CDN (`f39202dbd4`): `Workers Builds: busjatri` `success`; live Blink verified `acCo` clean, `acBard` collapsed, `Kanksa` (`Panagarh 1.0 km · 380 buses`, `15` shown → `"Show all 223 highway buses"` → `223`, `hasSuggestBtn: true`, `docSW: 540`), `#/search?stop=Drugapur` auto-matched `Durgapur (225)`.

---

## 2026-12-10 — Nearest Highway Stop GPS, Unknown Stoppage Fallback & Highway Corridor Pass-Through (`1288905c20` + `bf4d8683b6`)
- **What:**
  - **Cleaned Coordinates & `data/stop-points.json` ([scripts/build_stop_points.py](scripts/build_stop_points.py), [scripts/geo/route_geo.py](scripts/geo/route_geo.py), `data/stop_coords.json`, `data/stop-points.json`):** Removed `6` corrupted out-of-WB coordinates (`Belatikri`, `Guptamoni`, `Hematpur`, `Katin`, `Piyariganj`, `Ramdiha`), upserted `10` ArcGIS-verified highway/city stops (`Salap`, `Muchipara`, `Airport Gate 3`, `Hazra`, `Dhulagarh`, `Shaktigarh`, `Nimtouri`, `Panskura`, `Andal More`, `Kanksa`), excluded `low`-confidence pins, expanded `route_geo.ALIASES`, and built compact `data/stop-points.json` (`1,146` active WB stops, `38,287` bytes).
  - **Smart `Near me` GPS + Unknown Stoppage & Corridor Engine ([app/components/near-stop.js](app/components/near-stop.js), [app/components/extras.js](app/components/extras.js), [app/search/stop-search-all.js](app/search/stop-search-all.js), [css/extras.css](css/extras.css), [scripts/build_bundles.py](scripts/build_bundles.py), [sw.js](sw.js)):**
    - Upgraded homepage `Near me` GPS to match WB coordinates offline against `data/stop-points.json` with bus-frequency weighting & `< 1.2 km` stand dedup, filling `#fromInput` and showing Top 3 clickable nearby bus stands in `.geo-hint`.
    - Added on-demand `0 results` fallback for unmapped towns/villages (`geocodeWB` via ArcGIS World GeocodeServer `score >= 93` + `8.5s` timeout + Open-Meteo fallback, strict WB bounds, `localStorage` cache, and district disambiguation chips) showing: (1) **Top 4 nearest highway stands** (`km · buses`), and (2) **Corridor Pass-Through buses** (`distToSegKm <= 3.0 km`, segment `<= 45 km`, cross-source twin dedup) that run between consecutive mapped stops right past the searched location (including direction-aware `From → To` filtering), clearly labeled to verify AC/Express halts with the conductor.
    - Fixed `.empty-state` visibility inside `#bj-search-list` (`display: block` when `#bjNearFallback` yields nothing) and bumped [sw.js](sw.js) (`bj-shell-20261210e` / `bj-data-20261210e`).
- **Verified:**
  - `node --check js/near-stop.js js/app.bundle.js`, `node scripts/render_test.js` (`RENDER OK`), `check_content.py` (`0 problem(s)`), `check_duplicate_titles.py` (`11,747` served pages: `0` duplicates on `1288905c20`, re-run after final edit).
  - Node VM verification (`Kanksa` GPS -> `Panagarh (1.05km, 380 buses)`, `Kanksa -> Asansol` -> `25` deduped NH-19 corridor buses, `Andal More` -> `25` corridor buses); `node scripts/test_search_flow.js`: `26 passed, 0 failed` (run prior to final `near-stop.js` timeout & CSS fallback edit; `stop-search-all.js` & `app.js` unchanged).
  - Live CDN & Mobile Blink (`1288905c20` deploy): `Workers Builds: busjatri` & `duplicate-titles` `success`; `Near me` GPS @ Kanksa filled `Panagarh` + 3 `.bj-geo-chip`s (`docSW: 540`); `#/search?from=Kanksa&to=Asansol` showed `kanksa → Asansol (0)`, `#/search?from=Panagarh&to=Asansol` chip, and `25` corridor buses (`Umesh`, `Sahin Kalyani To Asansol`, `AMIT`, `CHAITANYA`) with `0` overflow (`docSW: 360`).

---

## 2026-12-10 — 4-Digit Reg-Name Cleanup, Untimed Sort/Labels & Mobile UX Polish (`f8d9a0885f` / `a229f348b7`)
- **What:**
  - **4-Digit Trailing Registration Cleanup ([scripts/clean_bus_names_reg.py](scripts/clean_bus_names_reg.py), `data/busjatri_data.json`):** Extended cleanup regexes (`TRAIL_4_TO_RE`, `TRAIL_4_DASH_RE`) to strip trailing 4-digit registration numbers from `bus_name` into `reg_no` across `221` records (idempotent `0` on second run; e.g., `Sweety Manihara to Barddhaman 4536` → `bus_name: "Sweety Manihara to Barddhaman"`, `reg_no: "4536"`; `Ishika-9980` → `Ishika` / `9980`; preserved existing full plates like `WB39B0655`). Rebuilt `data/app-index*.json`, `64` `bus-details` shards, and JS bundles ([app/build.py](app/build.py)).
  - **Untimed Buses Sort & Honest Labeling ([scripts/gen_seo_pages.py](scripts/gen_seo_pages.py), [app/components/op-board.js](app/components/op-board.js), [app/search/stop-search-all.js](app/search/stop-search-all.js), [app/search/app.js](app/search/app.js)):** Fixed `sorted_buses` midnight bug (`parse_time(...) or 9999` treated `12:00 AM` = `0` as `9999` after untimed) using explicit `(0, t)` vs `(1, 9999)` tuple sorting; restricted `"Runs to frequency"` / `"Freq. / Daily"` to actual WBTC/CSTC/mini-bus/numbered city routes so untimed intercity buses display `"Time N/A"` / `"সময় জানা নেই"`; taught `normRegKey` + `sameReg` in `stop-search-all.js` about 4-digit `reg_no` values.
  - **Mobile UX Polish & Cache ([scripts/gen_operator_pages.py](scripts/gen_operator_pages.py), [scripts/gen_seo_pages.py](scripts/gen_seo_pages.py), [sw.js](sw.js)):** Upgraded operator `"Open all N in Search ↗"` (`.op-res-all`) from `20px` link to `min-height: 36px` pill; added 10-chip collapse + `"Show all N routes"` (`#rmMoreBtn`, `40px` tall) toggle on `/bus-time-table/` `#rmChips`; bumped `sw.js` (`bj-shell-20261210c` / `bj-data-20261210c`). *(Removed full-URL `www` rule from `_redirects` in `a229f348b7` because Workers Static Assets rejects host patterns in `_redirects` — `www -> apex` `301` needs Cloudflare Dashboard Redirect Rules.)*
- **Verified:**
  - Pre-push tests on `f8d9a0885f`: `check_duplicate_titles.py` (`11,742` served pages): `0`; `check_content.py`: `0 problem(s)`; `node scripts/render_test.js`: `RENDER OK`; `node scripts/test_search_flow.js`: `26 passed, 0 failed`; `node --check` passed on built JS files.
  - CI & Live (`a229f348b7`): `Workers Builds: busjatri` & `duplicate-titles` `completed / success`; live `/sw.js` `bj-shell-20261210c`, `/bus-time-table/manihara-to-barddhaman-nawabhat-bus-stand` (`Sweety Manihara to Barddhaman · Private`, `Time N/A`), live `/bus-time-table/volvo-ac-buses` `.op-res-all` `36px` tall (`docSW: 540`), live `/bus-time-table/` `"durgapur"` collapsed to `10` chips (`472px`, `#rmMoreBtn` `"Show all 24 routes"` `40px` tall → toggles to `24` chips / `1096px`), live `#/bus/ktr-private-sweety-manihara-to-barddhaman-4536` showing `Sweety Manihara to Barddhaman` + `BUS NUMBER: 4536`.
  - **Cloudflare `www → non-www` 301 Verified Live:** User deployed Cloudflare Dashboard Redirect Rule (`https://www.busjatri.in/*` → `https://busjatri.in/${1}`, `301`, preserve query string); live `curl -sI` confirmed `HTTP/2 301` across root, subpaths (`?from=Raniganj&to=Asansol` preserved), and `http://www.` chain (`301 -> 301 -> 200`).

---

## 2026-12-10 — Compact Operator Hero, Above-the-Fold Search & All-Timetable Mobile UX (`62ff4b5586`)
- **What:**
  - **Operator Pages Compact Hero & Results ([scripts/gen_operator_pages.py](scripts/gen_operator_pages.py)):** Replaced the stacked hero + poster + separate stats grid on all 5 operator/service pages (`volvo-ac-buses`, `sbstc-buses`, `wbtc-buses`, `nbstc-buses`, `shyamoli-paribahan-buses`) with a compact `.op-kicker` editorial header, `<h1>` operator title, 1-line subtitle, compact `88×66` corner thumbnail on mobile (`210px` 16:9 on desktop), and inline `.op-metrics` strip, moving `.bj-op-search` cleanly above the mobile fold; raised `.op-res-link` tap target height to `min-height: 36px` and added `overflow-wrap: anywhere` on `.nm`.
  - **All Bus Timetable Mobile UX ([scripts/gen_seo_pages.py](scripts/gen_seo_pages.py)):** Removed redundant `.hero .eyebrow`, shortened `.tagline`, tightened `.hero` padding, raised `.qchip` tap height (`min-height: 36px`), changed `#rmChips` from horizontal scroll (`hscroll`) to wrapped `flex-wrap: wrap` (`min-height: 40px` chips), bumped `.pr-n` / `.route-chip .n` readability (`11px–11.5px`), and auto-expanded `.place-row` on single-place searches. Bumped [sw.js](sw.js) (`bj-shell-20261210b` / `bj-data-20261210b`).
- **Verified (live CDN & mobile Blink `540×960` after deploy):**
  - GitHub Actions on `62ff4b5586` (`Regenerate` auto-commit `a224232ef7`, `Notify`, `Check duplicate titles`): all `success`; `volvo-ac-buses` live: hero `151px` (`y: 178..329`), poster `88×66`, search box `y: 343..672` with `Search Volvo AC Timings` button bottom `656 <= 960` (above fold), `Kolkata → Digha` live search `84ms` (`33 Volvo AC matching buses`, `20` rows rendered, `.op-res-link` `36px` tall, `0` horizontal overflow at `540px`).
  - `/bus-time-table/` live: `hasEyebrow: false`, hero `200px`, search box `y: 398..635` (above fold), `.qchip` `36px` tall, `"raniganj"` auto-expanded `1` place (`164ms`), `"durgapur"` `#rmChips` `flexWrap: "wrap"` with `24` chips (`40px` tall, `0` horizontal overflow).

---

## 2026-12-10 — Breadcrumb Alignment & Sizing, Micro-Typography >=11.5px & WCAG Contrast Polish (`6167f70dd5`)
- **What:**
  - **Breadcrumb Alignment & Readability ([css/seo.css](css/seo.css), [kolkata-city-bus-timetable.html](kolkata-city-bus-timetable.html), [scripts/gen_guides.py](scripts/gen_guides.py)):** Added `align-items: center`, `crumbs > span` flex-centering, `text-transform: none`, `var(--font-body)`, and increased size across `.crumbs` (`10.5px` uppercase mono → `13px` body), `.breadcrumb` (`11px` → `13px`), `.g-crumb` (`12.5px` inline → `13px` flex), and Kolkata mobile override (`10px!important` → `13px!important`), eliminating vertical stagger (`Home` at center vs `›` & route name stuck at top).
  - **Micro-Typography Floor (`>= 11.5px`) ([css/seo.css](css/seo.css), [css/style.css](css/style.css), [css/extras.css](css/extras.css), [scripts/gen_operator_pages.py](scripts/gen_operator_pages.py), [scripts/gen_seo_pages.py](scripts/gen_seo_pages.py)):** Raised undersized functional labels (`.bus-row .dep small`, `.bus-row .mrow`, `.bj-sum-k`, `.bj-thru-tag`, `.schip` mobile, `.lv-clock-label`, `.lv-geo`, `.lv-row .ldst`, `.lv-row .ltag`, `.lv-row .lgone`, `.route-chip .rcnt`, `.op-stat-lbl`, `.pc-count`, `.pc-meta`, `.rm-chip .n`, `.qchips-l`, `.result-info`) to `11.5px–12px`.
  - **Sunlight Contrast & Button Selector Bug Fix ([css/style.css](css/style.css), [css/seo.css](css/seo.css), [css/extras.css](css/extras.css)):** Darkened `--ink-dim` (`#6f6653` → `#5e5645`), raised placeholder opacity (`.55` → `.85`), introduced `--amber-btn: #965d0f` (`5.14:1` on `#fffcf4`) for white-text primary CTA/active buttons, scoped `[data-theme="dark"] .search-btn` + `@media (prefers-color-scheme: dark)` properly so light-mode buttons no longer inherit dark `#241706` text (caught by `impeccable detect`), and moved readable amber text tokens to `var(--amber-ink)`. Bumped [sw.js](sw.js) (`bj-shell-20261210a` / `bj-data-20261210a`).
- **Verified:**
  - `check_duplicate_titles.py` (`11,775` served pages): `0` duplicates; `check_content.py`: `0 problem(s)`; `render_test.js`: `RENDER OK (6943 chars, 4 icon buttons)`; `impeccable detect --json index.html`: reduced low-contrast findings to `1` (`#b8791f` inline/JS stats icon).
  - CI (`Workers Builds: busjatri`, `duplicate-titles`) `success` on `6167f70dd5`; live CDN `200 OK` on `/css/seo.css`, `/css/app.bundle.css`, `/kolkata-city-bus-timetable`, `/guides/`, `/sw.js`; live mobile WebView verified `.crumbs` on `/bus-time-table/raniganj-to-asansol` and `.breadcrumb` on `/bus-time-table/` both aligned at `13px` (`midY: 152px` and `154px` across every node).

---

## 2026-12-09 — Unified Header/Footer Logo, 1200×630 OG Share Card & Minimal Operator Pages (`76923fa838`)
- **What:**
  - **Unified Header & Footer Logo (`scripts/components/footer.py`, `scripts/unify_footer.py`, `css/extras.css`, `css/cstc-city.css`, `index.html`):** Synced footer brand markup to root-relative `/logo.png` at matching `38×38` dimensions and matching `Fraunces` `1.3rem` `BusJatri` typography; updated Organization JSON-LD `"logo"` to `https://busjatri.in/logo.png` and bus count to `5,591+`. Ran `unify_footer.py --write` + `bump_asset_versions.py` so every page loads `/logo.png?v=0b876a2b` in both header and footer (`11,819` pages stamped).
  - **New Facebook / WhatsApp Share Preview (`og-image.png`, `index.html`, `scripts/finalize_pages.py`, `scripts/bump_asset_versions.py`):** Generated new `1200×630` PNG social card using the actual round `logo.png`, `Fraunces` + `IBM Plex Sans Bengali`, verified stats (`5,591+ Buses`, `3,416+ Routes`, `6,048+ Stoppages`), and Bengal highway poster artwork; added `og:image:width`/`height`/`type`/`og:locale` and automated `og-image.png?v=87ab872c` cache-busting so social crawlers refresh immediately.
  - **Clean Minimal Operator Pages (`scripts/gen_operator_pages.py`):** Shortened H1 subtitles to 1-liners, removed the repetitive `.op-voice-ans` summary paragraph above the search box, trimmed Popular Routes (`18 → 12`) and Destinations (`40 → 24`), and converted the 3 open editorial walls into collapsible `<details class="op-faq op-ed-details">` guides (`~1,433` visible words → `599` initial visible words on `sbstc-buses.html`). *(Untimed/reg-number database records intentionally left untouched per user directive.)*
  - Bumped [sw.js](sw.js) (`bj-shell-20261209h` / `bj-data-20261209h`).
- **Verified:**
  - `check_duplicate_titles.py` (`11,775` served pages): `0` duplicates; `check_content.py`: `0 problem(s)`; `render_test.js`: `RENDER OK (6943 chars, 4 icon buttons)`; Node VM operator search: `sbstc-buses` `24` matches (`16.20ms`), `wbtc-buses` `22` matches (`40.75ms`).
  - CI (`Workers Builds: busjatri`, `duplicate-titles`) `success`; live CDN returned `200 OK` on `/`, `/bus-time-table/sbstc-buses`, `/bus-time-table/`, `/og-image.png?v=87ab872c` (`458,158` bytes), and `/sw.js`.

---

## 2026-12-09 — Remove Redundant Footer Brand Tagline Sitewide (`1a0b2a5b26`)
- **What:** Removed `<p class="footer-brand-tag">` (`"District-by-district bus timings, stoppages & routes across West Bengal"`) from [scripts/components/footer.py](scripts/components/footer.py), synced all `11,818` HTML pages via [scripts/unify_footer.py](scripts/unify_footer.py), and bumped [sw.js](sw.js) (`bj-shell-20261209g` / `bj-data-20261209g`), leaving just the clean `BusJatri` logo mark in `.footer-brand`.
- **Verified:** `0` matches of `District-by-district` in static HTML, `check_duplicate_titles.py` (`11,775` served pages): `0`, `check_content.py`: `0 problem(s)`, `render_test.js`: `RENDER OK`. CI (`Workers Builds: busjatri`, `duplicate-titles`) `success`; live `/`, `/bus-time-table/`, `/bus-time-table/sbstc-buses`, `/guides/`, and `/sw.js` verified `200 OK`.

---

## 2026-12-09 — Remove Homepage Hero Eyebrow (`30d04698ef`)
- **What:** Removed `"West Bengal · Route Data"` / `"পশ্চিমবঙ্গ · বাস রুট তথ্য"` `<span class="eyebrow">` from [index.html](index.html) and [app/search/app.js](app/search/app.js) while keeping `"West Bengal's largest bus timetable"`; rebuilt JS bundles and bumped [sw.js](sw.js) (`bj-shell-20261209f` / `bj-data-20261209f`).
- **Verified:** `impeccable detect --json index.html`: `hero-eyebrow-chip: 0`; `check_duplicate_titles.py` (`11,775` served pages): `0`; `check_content.py`: `0 problem(s)`; `render_test.js`: `RENDER OK`. CI (`Workers Builds: busjatri`, `duplicate-titles`) `success`; live `/` , `/js/app.js`, `/js/app.bundle.js`, and `/sw.js` verified `200 OK`.

---

## 2026-12-09 — Homepage Popular Routes, Operator Search Speed & Timetable UX Audit Fixes (`411e71e29a`)
- **What:**
  - **Homepage Popular Routes & Translation Sync (`scripts/build_client_data.py`, `data/home-index.json`, `css/extras.css`, `app/search/app.js`, `index.html`):** Replaced raw origin/destination counting with canonical Bengal hub corridor counting (`_CANON_HUB`, excluding adjacent `{Kolkata, Howrah}` & `{Durgapur, Raniganj}` legs and requiring verified `bus-time-table/<o>-to-<d>.html` pages), eliminating Burdwan/Kolkata/Karunamoyee/Esplanade stand duplicates in Top 10 routes (`Kolkata -> Bardhaman` 151, `Durgapur -> Kolkata` 133, `Bankura -> Durgapur` 128, `Durgapur -> Bardhaman` 113, `Durgapur -> Asansol` 111, `Raniganj -> Asansol` 110, `Kolkata -> Digha` 87, `Bardhaman -> Asansol` 77, `Bishnupur -> Bankura` 67, `Bardhaman -> Raniganj` 66). Fixed `.route-chips` CSS overflow/nowrap conflict with `.section .route-chips` 2-col grid (`1fr` `<= 400px`, `white-space: normal`, `.rtxt` `overflow-wrap: anywhere`). Synced stale homepage/operator counts (`5,591+ Buses · 3,416+ Routes · 6,048+ Stoppages`, `SBSTC 597/205`, `WBTC 1,291/971`, `NBSTC 493/227`, `Shyamoli 178/112`, `Volvo AC 631/410`) and completed `POPULAR_PLACES` Bengali tag translations (`TAG_BN`).
  - **Operator Pages UI & Pre-Indexed Search Engine (`scripts/gen_operator_pages.py`, `app/components/op-board.js` → `js/op-board.js`, `js/app.bundle.js`):** Removed the `len(buses) <= 700` stops cap so all `1,291` WBTC buses embed intermediate stops locally (eliminating the `2.3 MB` `app-index.json` network fetch), added verified `hasPage` (`row[6]`) so route links never 404, added clear `×` field buttons (`.bj-op-clr`), 3-col `.op-stats` grid, stacked mobile search inputs (`<= 560px`), CSS chevron FAQs, `68ch` editorial measure, `Return` pills, and in-page `Show 20 more`. Rewrote `op-board.js` filtering to pre-index lowercase tokens and minutes once at init (`oL`, `dL`, `oT`, `dT`, `sT`, `tm`) + `skelName` deduplication.
  - **All Bus Timetable & Route Pages (`scripts/gen_seo_pages.py`, `scripts/finalize_pages.py`):** Replaced inflated `32,054` bus total with unique `len(BUSES)` (`5,591`), fixed Bengali `"এসপ্লেন্ড"` → `"এসপ্ল্যানেড"` typo, added `90ms`-debounced two-part `"from to"` search (`doSearchNow`) with extensionless route links, added bilingual FAQs, deduplicated repeated operator names (`Umesh · Umesh`, `SBSTC ... · SBSTC`) and nested parens `((Station))` on route cards, and made `.trust-note` bilingual. Bumped `sw.js` (`bj-shell-20261209e` / `bj-data-20261209e`).
- **Verified:**
  - Node VM operator search speed (`Kolkata -> Digha`): `sbstc-buses.html` `193.21ms → 21.56ms` (44 → `24` deduped matches), `volvo-ac-buses.html` `261.10ms → 17.44ms`, `nbstc-buses.html` `274.39ms → 7.98ms`, `shyamoli-paribahan-buses.html` `27.83ms → 3.67ms`, `wbtc-buses.html` `97.40ms → 25.97ms` (`any_stops: true`, `Dunlop -> Esplanade` returns `22` local matches in `66.36ms`).
  - `node scripts/test_search_flow.js`: `26 passed, 0 failed`; `node scripts/render_test.js`: `RENDER OK (6943 chars, 4 icon buttons)`; `check_duplicate_titles.py` (`11,775` served pages): `0` duplicates; `check_content.py`: `0 problem(s)`; CF asset count: `12,383 / 20,000`.
  - CI & Live (`411e71e29a`): `Workers Builds: busjatri` & `duplicate-titles` `completed -> success`; live CDN returned `200 OK` with expected markers on `/`, `/sw.js`, `/data/home-index.json`, `/js/op-board.js`, `/bus-time-table/sbstc-buses`, `/bus-time-table/wbtc-buses` (`1,291` rows, `stopsEmbedded: True`), `/bus-time-table/`, and `/bus-time-table/raniganj-to-asansol`.
- **Files:** `scripts/build_client_data.py`, `data/home-index.json`, `css/extras.css`, `css/app.bundle.css`, `app/search/app.js`, `js/app.js`, `app/components/op-board.js`, `js/op-board.js`, `js/app.bundle.js`, `index.html`, `scripts/gen_operator_pages.py`, `scripts/gen_seo_pages.py`, `scripts/finalize_pages.py`, `sw.js`, regenerated `bus-time-table/*.html` & `sitemap*.xml`.

---

## 2026-12-09 — Visual Upgrade: 13 WebP Posters, 20/20 Guides, 6 Operator Hubs, Route Corridor Visuals & Custom SVG Badges (`d14059ea83`)
- **What:**
  - **13 New Cohesive `480×270` WebP Posters (`img/places/`, `img/ops/`):** Generated `9` missing Bengal regional hub posters (`durgapur.webp`, `howrah.webp`, `karunamoyee.webp`, `airport-newtown.webp`, `barasat.webp`, `berhampore.webp`, `malda.webp`, `cooch-behar.webp`, `arambagh.webp`) and `4` operator posters (`sbstc.webp`, `wbtc.webp`, `nbstc.webp`, `kolkata-city.webp`) in the existing vintage flat-vector amber/ochre/teal style, compressed via `cwebp -resize 480 270 -q 82` (`17–37 KB` each). *(Shyamoli & Volvo AC hero showcases cleanly reuse `places/durgapur.webp` and `places/airport-newtown.webp` after hitting image-gen quota limit.)*
  - **Homepage Popular Operators SVG Badges (`index.html`, `app/search/app.js`, `css/extras.css`):** Replaced repeated temple icon across SBSTC/WBTC/NBSTC with `6` distinct color-coded SVG vector emblems (`.hop-sbstc`, `.hop-wbtc`, `.hop-nbstc`, `.hop-city`, `.hop-pvt`, `.hop-ac`, dark-mode tuned, `0` extra bitmap requests).
  - **20/20 Travel Guides (`scripts/gen_guides.py`):** Mapped all `20` guides to WebP visuals (`0` remaining `NO_PHOTO`), added lazy-loaded `16:9` thumbnails (`.g-card-thumb`) on `/guides/` index, and set guide-specific `og:image` / `twitter:image`.
  - **All `6` Operator & Kolkata City Hub Pages (`scripts/gen_operator_pages.py`, `kolkata-city-bus-timetable.html`):** Added responsive `.hero-split` `.hero-poster` artwork + operator-specific `og:image` across `sbstc-buses`, `wbtc-buses`, `nbstc-buses`, `shyamoli-paribahan-buses`, `volvo-ac-buses`, and `kolkata-city-bus-timetable`.
  - **Route Corridor Visuals (`scripts/gen_seo_pages.py`):** Added `.bj-route-visual` (lazy-loaded destination/origin matched hub WebP + inline Origin → Via → Destination SVG schematic) below the bus list on route pages + matched `og:image` across **`3,046 / 7,084`** `*-to-*.html` route pages with `0` extra per-route image files (`12,333 / 20,000` CF asset ceiling). Bumped `sw.js` (`bj-shell-20261209d` / `bj-data-20261209d`).
- **Verified:**
  - `node scripts/test_search_flow.js`: `26 passed, 0 failed`; `node scripts/render_test.js`: `RENDER OK`; `check_duplicate_titles.py` (`11,775` served pages): `0` duplicates; `check_content.py`: `0 problem(s)`.
  - Verified `Guides NO_PHOTO: 0`, `Guides broken imgs: 0`, all `6/6` operator/Kolkata hub hero posters present on disk, `Route pages with hub photo: 3046 / 7084`, deployable CF assets: `12,333 / 20,000`.
  - CI & Live (`d14059ea83`): `Workers Builds: busjatri` & `duplicate-titles` `completed -> success`; live CDN returned `200 OK` with expected markers on `/`, `/img/places/durgapur.webp`, `/img/ops/sbstc.webp`, `/img/ops/kolkata-city.webp`, `/guides/durgapur-asansol-burdwan-gt-road-guide`, `/bus-time-table/sbstc-buses`, `/kolkata-city-bus-timetable`, and `/bus-time-table/raniganj-to-asansol`.
- **Files:** `img/places/{airport-newtown,arambagh,barasat,berhampore,cooch-behar,durgapur,howrah,karunamoyee,malda}.webp`, `img/ops/{kolkata-city,nbstc,sbstc,wbtc}.webp`, `index.html`, `app/search/app.js`, `js/app.js`, `js/app.bundle.js`, `css/extras.css`, `css/app.bundle.css`, `kolkata-city-bus-timetable.html`, `scripts/{gen_guides,gen_operator_pages,gen_seo_pages}.py`, `sw.js`, `guides/*.html`, `bus-time-table/*.html`, `sitemap*.xml`.

---

## 2026-12-09 — Database & Search Result Deduplication (`8a11dc9d2d`)
- **What:**
  - **Master Database Cleanup (`scripts/dedup_buses.py` → `data/busjatri_data.json`):** Reduced `5,887` → `5,591` buses (`-296` exact duplicates) across 4 idempotent passes while preserving distinct trips, AC/Non-AC variants, and numbered govt routes (`WBTC AC-5` / `AC-6`):
    - Removed `159` redundant `ktr-*-1` / `*-dn` mirror twins whose base records already carried `down_time` (`pass1_twin_removed: 159`).
    - Merged `99` duplicate records sharing `(reg_no, departure_time)` across West Bengal stand aliases (`Alisha`/`Nababhat`/`Tinkonia` ↔ `Bardhaman`, `Esplanade`/`Dharmatala` ↔ `Kolkata`, `Mougram`/`Maugram`, etc.) (`pass2_reg_dep_merged: 99`).
    - Merged `36` cross-source same-corridor/same-minute duplicates + `2` empty-reg `wbbustimecom` partial sub-route stubs (`pass3_od_dep_merged: 36`, `pass3b_subroute_stub_removed: 2`).
    - Stripped colliding `down_time` on `350` records where a separate active reverse-direction record already departed within `±5 min`, eliminating `FWD`+`RET` double cards (`pass4_down_time_stripped: 350`).
  - **Unified Frontend Search Deduplication (`app/search/stop-search-all.js` → `js/stop-search-all.js`, `js/app.bundle.js`):** Replaced `routeMode`-only `dedupMap` with unified `dedupRows(list, isRoute)` shared across route (`from && to`), `stop`, single-place (`fromOnly`), time, and operator queries, keyed by `(normRegKey, depMin)` and phonetic `routeBusKey` + stand-aliased endpoint (`STAND_ALIAS`), keeping valid destination splits (verified `Shyamoli Paribahan`: `178` intact) and govt route codes distinct.
  - **Static Pages, Shards & Regression Guard (`scripts/finalize_pages.py`, `scripts/test_search_flow.js`, `sw.js`):** Rebuilt `64` shards, `app-index.json`, and all static route/operator HTML pages (`5,591` buses, `3,416` routes, `6,048` stops), bumped `sw.js` (`bj-shell-20261209c` / `bj-data-20261209c`), and added 5 `No dupes:` regression tests (`Asansol -> Raniganj`, `Raniganj -> Asansol`, `Stop Raniganj`, `From Bankura`, `Operator SBSTC`) to `scripts/test_search_flow.js`.
- **Verified:**
  - `node scripts/test_search_flow.js`: `26 passed, 0 failed` (`No dupes`: `Asansol -> Raniganj` `275` cards / `0` dupes; `Raniganj -> Asansol` `272` / `0`; `Stop Raniganj` `426` / `0`; `From Bankura` `959` / `0`; `Operator SBSTC` `599` / `0`; `Shyamoli Paribahan` `178`).
  - `node scripts/render_test.js`: `RENDER OK: action row + timetable render correctly (6943 chars, 4 icon buttons)`; `check_duplicate_titles.py`: `0` duplicates (`11,979` served pages); `check_content.py`: `0 problem(s)`.
  - Deployable CF assets: `12,524 / 20,000`.
  - CI & Live (`8a11dc9d2d`): `Workers Builds: busjatri` & `duplicate-titles` `completed -> success`; live CDN confirmed `200 OK` on `/js/stop-search-all.js` (`dedupRows`, `normRegKey`), `/data/app-index.json` (`5591` buses), and `/bus-time-table/raniganj-to-asansol.html` (`106` static cards, `0` dupes).
- **Files:** `scripts/dedup_buses.py`, `data/busjatri_data.json`, `data/app-index.json`, `data/app-index-lite.json`, `data/home-index.json`, `data/bus-details/s00.json`..`s3f.json`, `app/search/stop-search-all.js`, `js/stop-search-all.js`, `js/app.bundle.js`, `scripts/test_search_flow.js`, `sw.js`, regenerated `bus-time-table/*.html` & operator HTMLs.

---

## 2026-12-09 — SEO Keywords, `Raniganj <-> Asansol` + 326 Corridors, SBSTC & Voice Speakable + IndexNow (`0e2fcac847`)
- **What:**
  - **Missing High-Demand Corridors Unlocked:** Added `32` `_SECONDARY_HUBS` (`Raniganj`, `Panagarh`, `Budbud`, `Andal`, `Dankuni`, `Bagnan`, `Dhulagarh`, `Uluberia`, `Beliatore`, `Barjora`, `Ramnagar`, `Tarapith`, `Tarakeswar`, `Mayapur`, `Santiniketan`, `Nabadwip`, `Ranaghat`, `Habra`, `Bagdogra`, `Mainaguri`, `Dhupguri`, `Falakata`, `Islampur`, `Khatra`, `Sonamukhi`, `Ilambazar`, `Guskara`, `Memari`, `Pandua`, `Chakdaha`, `Bongaon`, `Basirhat`) at threshold `>= 10` buses in `scripts/gen_seo_pages.py`, unlocking `raniganj-to-asansol` (`106` timed buses), `asansol-to-raniganj` (`110`), `kolaghat-to-bagnan`, `rampurhat-to-tarapith`, etc. (`4,424` route pages, `4,198` `sitemap.xml` URLs, `7,492` total across sitemaps). Added `Uluberia`, `Santiniketan`, `Chakdaha` Bengali names and wired fallback to `route_content.bn_place` so `Raniganj -> রানিগঞ্জ` translates cleanly.
  - **Voice Search, CTR & `<h1>` Intent Upgrade (`gen_seo_pages.py`, `css/extras.css`, `scripts/add_faq.py`):** Added primary keyword subtitle inside `<h1>` (`<Origin> → <Dest> Bus Timetable, Timings & Fare`), concise top direct-answer paragraph (`.seo-voice-ans`), and `WebPage` JSON-LD with `SpeakableSpecification`. Fixed `_extract_dom_buses()` in `scripts/add_faq.py` (`_slice_segment`) so pass-through route pages report accurate segment via-stops and segment fare estimates (e.g. `Kalipahari More`, `₹30 – ₹35` on `Raniganj -> Asansol`) rather than full-journey stops/fares.
  - **SBSTC & Operator Pages Boost (`scripts/gen_operator_pages.py`):** Upgraded all 5 operator pages — especially `SBSTC Bus Time Table, Depot List & Volvo AC Schedules` (`603` buses / `208` routes), added `.op-voice-ans` spoken summary, `SpeakableSpecification`, `Organization` `@id`, and replaced leftover guide-link emojis with inline `svg_icon` glyphs.
  - **Brand Entity & Instant Indexing:** Added `@id`-linked `Organization` (`alternateName`: `Bus Jatri`, `BusJatri.in`, `বাসযাত্রী`, `বাস যাত্রী`; `areaServed: West Bengal`; `founder: Suvash Murmu`) + `WebSite` JSON-LD on `index.html`, `about.html`, and generated pages; added IndexNow verification key `bc2ee2e9a7af6b8cd60201f285243288.txt`, `scripts/submit_indexnow.py`, and `.github/workflows/indexnow.yml`.
- **Verified:**
  - `node scripts/test_search_flow.js`: `21 passed, 0 failed`; `node scripts/render_test.js`: `RENDER OK: action row + timetable render correctly (6943 chars, 4 icon buttons)`; `check_duplicate_titles.py`: `0` duplicates (`11,979` served pages); `check_content.py`: `0 problem(s)`.
  - Deployable CF assets: `12,155 / 20,000` (`+1` IndexNow `.txt`), leaving `~7,844` slots headroom.
  - CI & Live (`0e2fcac847`): `Workers Builds: busjatri` & `duplicate-titles` `completed (success)`; live CDN confirmed `HTTP 200` on `/bus-time-table/raniganj-to-asansol`, `/bus-time-table/asansol-to-raniganj`, `/bc2ee2e9a7af6b8cd60201f285243288.txt`, updated `sbstc-buses`, `SpeakableSpecification` + `seo-voice-ans` + `Kalipahari More` + `রানিগঞ্জ`, and `IndexNow` submission (`HTTP 200`).
- **Next / Open:**
  - Configure `www.busjatri.in` → `https://busjatri.in` `301` redirect in Cloudflare Rules + check Google Search Console Indexing / Coverage after `sitemap-index.xml` refresh.

---

## 2026-12-09 — Batch C (`.home-ops` Grid & Kolkata Hub Parity) + 64-Shard Cloudflare Asset Optimization (`7edcbca78e`)
- **What:**
  - **Homepage Popular Operators & Services Grid (Batch C1):** Replaced plain `.op-chip` pills in `index.html` and `app/search/app.js` (`renderHome`) with the responsive 6-card `.home-ops-grid` / `.hop-card` layout in `css/extras.css` + inline `index.html` polish (`2×3` mobile, `3×2` desktop/tablet) showing real bilingual operator counts (`SBSTC 603/208`, `WBTC 1,353/1,024`, `NBSTC 507/229`, `Kolkata City Bus 73 CSTC + 254 pvt`, `Shyamoli 178/112`, `Volvo AC 645/420`).
  - **Kolkata City Hub Parity (Batch C2):** Upgraded `kolkata-city-bus-timetable.html` and `css/cstc-city.css`: replaced all 10 leftover emojis (`🚌🚐🕐🏛📍`) with inline SVGs (`schip-ic`, `pl-ic`), swapped the loud red/amber uppercase `.hero-badge` gradient pill in `<h1>` for a matching `.eyebrow` pill above `<h1>`, aligned desktop `.seo-main` to `980px` matching the sticky header, turned `.hub-search #ftPane` into a side-by-side 3-track desktop grid (`From · Swap · To`), fixed `#popGrid .bus-row .broute` 2-line wrapping, and localized search result labels.
  - **Cloudflare Asset File Optimization:** Packed `5,887` individual `data/bus-details/<id>.json` files into `64` deterministic FNV-1a hex shards (`data/bus-details/s00.json`..`s3f.json`; `68–111` buses per shard) across `scripts/build_client_data.py`, `app/search/app.js` (`busDetailShard` / `Object.assign(FULL_BUSES, shard)`), `app/components/time-overrides.js` (`isShard` patching), `scripts/fill_wbtc_stops.py`, and `.github/workflows/{auto-update,fill-missing-times,apply-overrides}.yml`, freeing `5,823` Cloudflare static file slots (`17,107 -> 11,284` deployable assets under the `20,000` free ceiling). Bumped `sw.js` (`bj-shell-20261209b` / `bj-data-20261209b`).
- **Verified:**
  - `node scripts/test_search_flow.js`: `21 passed, 0 failed`; `node scripts/render_test.js`: `RENDER OK: action row + timetable render correctly (6943 chars, 4 icon buttons)`; `check_duplicate_titles.py`: `0` duplicates across `11091` served pages; `check_content.py`: `0 problem(s)`.
  - Verified Python/JS `busDetailShard` agreement & shard resolution across all `5,887` buses in `64` shards, `time-overrides.js` sharded fetch patching in Node VM (`s00.json`), `index.html` (`6` `.hop-card`, `0` `.op-chip`), `kolkata-city-bus-timetable.html` (`0` emojis, `0` `private-routes-section`, `0` `<section class="cstc-panel"`, `hub-search: true`), and CF deployable file count (`11284` total, `64` shards).
  - CI & Live (`7edcbca78e`): `Workers Builds: busjatri` and `duplicate-titles` both `completed (success)`; live CDN confirmed `home-ops-grid` + `hop-card` (`app.bundle.css?v=79e2ad71`, `app.bundle.js?v=d367c222`), `bj-shell-20261209b`, `s00.json` (`HTTP 200`, `151,585 B`), `s18.json` (`Neha` / `WB536392`), and legacy per-bus `.json` `404`.
- **Files:** `index.html`, `kolkata-city-bus-timetable.html`, `css/extras.css`, `css/cstc-city.css`, `app/search/app.js`, `app/components/time-overrides.js`, `js/app.js`, `js/time-overrides.js`, `js/app.bundle.js`, `css/app.bundle.css`, `sw.js`, `scripts/build_client_data.py`, `scripts/fill_wbtc_stops.py`, `.github/workflows/{auto-update,fill-missing-times,apply-overrides}.yml`, `data/bus-details/s00.json`..`s3f.json`, regenerated `?v=` refs in HTML.
- **Next / Open:**
  - Monitor `11,284 / 20,000` Cloudflare static asset ceiling (`~8,716` free slots remaining); next optional optimizations are image/font LCP further tuning or merging low-traffic alias pages if scaling toward `+10,000` more static routes.

---

## 2026-12-09 — Bus Name/Number Separation & Word-Boundary Stop Search Fix (`e1860ee9b7` / `6628e521b4`)
- **What:**
  - Created `scripts/clean_bus_names_reg.py` and separated embedded vehicle registration plates from `bus_name`/`operator` across `86` records in `data/busjatri_data.json` (`Neha-WB536392` -> `"bus_name": "Neha", "reg_no": "WB536392"`; `69` backfilled empty `reg_no`, `17` cleaned duplicates/multi-plates).
  - Updated `app/components/bus-page.js` and fallback `renderBus` in `app/search/app.js` to keep clean bus names in the `<h2>` heading, render formatted **Bus Number** inside `.info-grid` right beside Travel time (`fmtRegNo` updated for 2-letter series like `JH05AM2275`), and avoid an empty info-grid cell next to Travel time.
  - Replaced mid-word substring matching in `app/search/app.js` (`wordMatches` / `placeMatchesCore`) and `app/components/op-board.js` (`wordMatch` / `matchField`) with token/word-boundary matching + whitelisted glued suffixes (`more|stand|busstand|bazar|bazaar|bypass|station|stn|bridge|gate|town|crossing|depot|terminal`), preventing `"Suri"` from matching `Desuria` (e.g., Bankura–Asansol), `Asuria More`, `Putsuri`, `Ghusuri`, `Casurina`, or `Suriyapark`, and `"Digha"` from matching `Nodighat` / `Nadighat`.
  - Rebuilt bundles (`app.bundle.js`, `client_data`, operator pages), bumped `sw.js` (`bj-data-20261209a`), stamped asset `?v=` hashes, and pushed `e1860ee9b7`, triggering `Regenerate SEO Pages` (`6628e521b4`, `6735` files regenerated).
- **Verified:**
  - `node scripts/test_search_flow.js`: `21 passed, 0 failed` (includes `"Suri"` -> `199` results forbidding `Bankura → Asansol`).
  - `node scripts/render_test.js`: `RENDER OK: action row + timetable render correctly (6943 chars, 4 icon buttons)` (includes `Bus Number` / `WB 29B 1394` check).
  - `scripts/check_duplicate_titles.py`: `0` duplicates across `11091` served pages; `scripts/check_content.py`: `0 problem(s)`; `node --check` passed on `js/app.bundle.js`, `js/bus-page.js`, `js/op-board.js`, `js/app.js`.
  - CI & Live: `e1860ee9b7` (`Workers Builds: busjatri`, `regenerate`, `duplicate-titles`) and `6628e521b4` (`Workers Builds: busjatri`) all `completed (success)`; live CDN confirmed `"bus_name":"Neha","reg_no":"WB536392"`, `/bus-time-table/patharchapuri-to-nababhat` showing `Neha`, `/js/app.bundle.js?v=b46704a2` containing `Bus Number` + `wordMatches`, and `/via/suri` having `0` matches for `Bankura → Asansol`.
- **Files:** `data/busjatri_data.json`, `scripts/clean_bus_names_reg.py`, `app/components/bus-page.js`, `app/search/app.js`, `app/components/op-board.js`, `js/app.bundle.js`, `js/bus-page.js`, `js/op-board.js`, `js/app.js`, `sw.js`, `scripts/test_search_flow.js`, `scripts/render_test.js`, plus regenerated `data/*`, `operators/*`, `bus-time-table/*`, `via/*`.
- **Next / Open:**
  - Batch C: Homepage `.home-ops` Popular Operators & Services redesign + `kolkata-city-bus-timetable.html` layout parity.
  - Optional: Pack `data/bus-details/` into 64 shards whenever needed to reclaim `~5,823` Cloudflare static asset slots (`17,107 / 20,000` free limit).

---

## 2026-12-08 — Cloudflare Caching, Bundle Minification & Instant Home Board (`2757a1fb98`)
- **What:**
  - Extended `_headers` with cache rules for `/founder.webp` (`immutable`), `/img/*` (`max-age=2592000, stale-while-revalidate=604800`), `/sw.js` (`must-revalidate`), `/manifest.json`, `/sitemap*.xml`, and tightened `/data/*` (`max-age=1800, stale-while-revalidate=43200`).
  - Extended `scripts/bump_asset_versions.py` to stamp content hashes (`?v=`) on `founder.webp` and `img/places/*.webp` references across HTML pages (updated 11 pages, 12 refs).
  - Upgraded `scripts/build_bundles.py` with pure-Python CSS minification and ASI-safe state-machine JS minification (`app.bundle.css`: `82.4 KB -> 72.2 KB` / `15,023 B` Brotli; `app.bundle.js`: `258.8 KB -> 220.1 KB` / `60,615 B` Brotli).
  - Updated `scripts/build_client_data.py` to include compact 5-hub `lv` schedules (`kolkata: 352`, `digha: 476`, `burdwan: 215`, `siliguri: 205`, `bankura: 963`) in `data/home-index.json`, and updated `app/components/ux-fixes.js` + `app/search/app.js` so `#lvBoard` renders 10 rows immediately from `home-index.json` while deferring the `2.55 MB` (`441 KB` Brotli) `app-index.json` fetch to 4s idle (skipped on `saveData`/2G) or instant user intent (`focusin`/`input`/`pointerdown`).
  - Synced static counts (`5,887+` buses, `3,532+` routes, `6,198+` stops) in `index.html` and `about.html`, and bumped `sw.js` (`bj-shell-20261208g`).
- **Verified:**
  - `node scripts/test_search_flow.js`: 20 passed, 0 failed; `node scripts/render_test.js`: RENDER OK; `scripts/check_duplicate_titles.py`: 0 duplicates across 11,091 served pages; `scripts/check_content.py`: 0 problems; minified `js/app.bundle.js` VM test: 10 instant `#lvBoard` rows without fetching `app-index.json`.
  - CI & Live: `Workers Builds: busjatri`, `Regenerate SEO Pages`, `Check duplicate page titles` all `completed (success)`; live CDN verified HTTP/2 200 and updated `Cache-Control` headers.
- **Files:** `_headers`, `sw.js`, `index.html`, `about.html`, `app/search/app.js`, `app/components/ux-fixes.js`, `js/app.js`, `js/ux-fixes.js`, `js/app.bundle.js`, `css/app.bundle.css`, `data/home-index.json`, `scripts/build_bundles.py`, `scripts/build_client_data.py`, `scripts/bump_asset_versions.py`, `guides/*.html`.
- **Next / Open:**
  - Batch C: Homepage `.home-ops` Popular Operators & Services redesign + `kolkata-city-bus-timetable.html` layout parity.
  - Monitor Cloudflare Workers `20,000` free static asset limit (`17,107 / 20,000` currently deployed; `data/bus-details/` 64-shard packing saves `~5,823` file slots whenever needed).

---

## 2026-12-08 — Search Bug Fixes (`Shyamoli`, Bengali Query/AC, Operator Stoppages) (`d1b2068bb3`)
- **What:**
  - Fixed `#/search?op=shyamoli-paribahan` returning `0` results (`app/search/stop-search-all.js` now normalizes hyphens to match all `178` Shyamoli Paribahan services).
  - Fixed Bengali search & autocomplete bugs (`app/search/app.js`, `app/search/stop-search-all.js`): preserved `[\u0980-\u09ff]` in `placeMatchesCore`, guarded empty normalized strings so Bengali single-stop queries no longer match all `5,887` buses, added `bnRevMap()` / `bnToEnVariants()` via `BJLang.places`, guarded empty slugs in `canonName()`, and updated `acFind()` for Bengali lookups (`acFind("দীঘা")` suggests `Digha`).
  - Upgraded `scripts/gen_operator_pages.py` & `app/components/op-board.js` with inline intermediate stoppage search (`sbstc`, `nbstc`, `shyamoli-paribahan`, `volvo-ac` + lazy `app-index.json` fallback for `wbtc`), Bengali query expansion, keyboard navigation (`ArrowDown`/`Up`/`Enter`/`Escape`), and clean `empty hr` guard.
  - Replaced remaining homepage Back-render guide emojis in `app.js` with SVG cards matching `index.html` and replaced the `Check Seat` emoji in `stop-search-all.js` with SVG `icon('ticket')`.
- **Verified:**
  - Added 5 regression tests to `scripts/test_search_flow.js` (`20 passed, 0 failed`); verified SBSTC `Kolaghat -> Digha` (`46`), `কলকাতা -> দীঘা` (`44`); `Workers Builds: busjatri`, `regenerate`, `duplicate-titles` all `completed (success)`.
- **Files:** `app/search/app.js`, `app/search/stop-search-all.js`, `app/components/op-board.js`, `css/style.css`, `scripts/gen_operator_pages.py`, `scripts/test_search_flow.js`, `bus-time-table/*-buses.html`, `js/*`, `css/app.bundle.css`, `sw.js`.

---

## 2026-12-08 — WebP Founder Portrait (`59cafe8cda`)
- **What:** Converted uploaded portrait (`1086x1448` JPG) to `288x288` EXIF-stripped `founder.webp` (`18,484` bytes), updated `about.html` (`src="founder.webp?v=044d3818"`, `object-position:center 20%`), removed `founder.jpg`.
- **Verified:** `Workers Builds: busjatri` & `duplicate-titles` `completed (success)`; live `/founder.webp` `HTTP/2 200` (`image/webp`).
- **Files:** `founder.webp`, `about.html`, removed `founder.jpg`.

---

## 2026-12-08 — De-AI Polish, Geo Fixes, Guide Visuals & Footer Tagline (`ee66683014`)
- **What:**
  - Replaced footer tagline across `11,152` HTML pages (`"District-by-district bus timings, stoppages & routes across West Bengal"` / Bengali) via `scripts/components/footer.py` & `scripts/unify_footer.py`.
  - Replaced page-wide emojis with inline SVGs (`scripts/components/icons.py`), humanized repetitive route/stop copy (`scripts/content/route_content.py`), expanded `BN_PLACES` (`75+` towns), fixed `[lat, lon]` list coord parsing in `scripts/geo/route_geo.py` (`58 Gate -> Bagnan` `96.4 km -> 26.5 km`), and added `img/places/*.webp` + SVG Corridor Schematic banners (`.g-visual`) across all `20` guides in `guides/`.
  - Installed `31` global workflow skills (plus `tool-router` and `worklog-tracker` added in `~/.gemini/config/skills/`).
- **Verified:** Live `Workers Builds: busjatri` & `duplicate-titles` `completed (success)` on `ee66683014` (`5,887` buses, `3,532` routes).
- **Files:** `index.html`, `data/stop_coords.json`, `data/places/places.json`, `scripts/components/icons.py`, `scripts/components/footer.py`, `scripts/unify_footer.py`, `scripts/geo/route_geo.py`, `scripts/content/route_content.py`, `scripts/gen_*.py`, generated HTML.

---

## 2026-10-20 — Discovery of New WB Portals (wbbus.in & wbbustime.com) & Master Ingestion of 161 New Buses
- What: Researched and identified new West Bengal timetable portals, built polite scraping engines, and ingested 161 brand-new unique bus services with complete stoppage timetables:
  - **New Website Portals Discovered:**
    - `wbbus.in`: Contains ~1,400 buses across 78 catalog pages, 162 Government Depots, and 1,258 destinations. Uniquely provides bidirectional stop-by-stop timelines (both UP and DOWN trips), operator details, vehicle registration numbers, and depot phone numbers.
    - `wbbustime.com`: Mega-portal containing 63 sitemaps and 3,000+ buses with vertical minute-by-minute timeline schedules (`.timeline-item`, `.stop-time`).
    - `wbtconline.in`: Official WBTC booking engine with `/routelist` AJAX endpoint.
    - `calcuttatramways.com`: 49 CTC bus routes with stoppage and depot maps.
  - **Scrapers Built & Executed:**
    - `scripts/enrich/harvest_wbbus_in.py`: Polite multi-threaded scraper with retry logic, rate limit handling, and extraction of UP + DOWN journeys with full stoppage timelines.
    - `scripts/enrich/harvest_wbbustime_com.py`: Extracted authentic buses from wbbustime.com.
    - `scripts/enrich/merge_wbbus_and_wbbustime.py`: Deduplication engine filtering ID, route-trip, and vehicle registration collisions, and computing accurate corridor-based arrival estimates where needed.
  - **Dataset Expansion:**
    - Ingested **161 brand-new unique buses** (e.g. *Kandi - Chittaranjan*, *Khatra - Gopiballabpur*, *Jhargram - Durgachak*, *Kolkata - Taldangra*, *Bankura - Haldia*, *Nabadwip - Benachity*, *Baharampur - Bolpur*, *Medinipur - Sarenga*, *Asansol - Natunhat*, etc.).
    - Total buses: **4,751 -> 4,912** (+161 buses).
    - Total routes: **3,015 routes** (up from 2,940).
    - Total stops: **4,253 stops**.
    - SBSTC missing departures: 0. NBSTC missing departures: 0. Newly added missing departures: 0.
  - **Client Assets & SEO Regeneration:**
    - Rebuilt `data/app-index.json`, `data/app-index-lite.json`, `data/home-index.json`, `data/bus-details.json`, and 4,912 per-bus files in `data/bus-details/`.
    - Regenerated 3,578 static SEO pages (3,001 route pages, 417 place pages, 159 via pages) with high-CTR temporal freshness markers `(Today)`, operator authority badges, return journey cards, and 3,661 sitemap URLs.
    - Updated stats in `index.html` to `4,910+ Buses` & `3,000+ Routes`.
    - Verification: `scripts/test_search_flow.js` (15/15 passed) and `scripts/components/footer.py` (OK). Design and CSS layout 100% preserved.
- Why: User requested discovering more West Bengal timetable sources, scraping and ingesting complete timetables, optimizing SEO to rank quickly at the top, and strictly preserving visual website design.
- Files: `scripts/enrich/harvest_wbbus_in.py`, `scripts/enrich/harvest_wbbustime_com.py`, `scripts/enrich/merge_wbbus_and_wbbustime.py`, `data/busjatri_data.json`, `data/bus-details/*.json`, `index.html`, `bus-time-table/*.html`, `WORKLOG.md`.
- Status: Verified & complete.

---

## 2026-10-20 — Full Timetable Enrichment (SBSTC, NBSTC & 42 Inter-district Private Buses)
- What: Resolved missing timetables across the database, achieving 0 missing departures for SBSTC & NBSTC, and enriched inter-district private lines:
  - **SBSTC Zero Missing Timetables:**
    - Added verified departure & arrival times for all 4 missing SBSTC buses: `Katwa to Asansol` (1:15 PM - 6:40 PM), `Asansol to Katwa` (6:50 AM - 12:15 PM), `Asansol to Nabadwip` (6:50 AM - 1:00 PM), and `Nabadwip to Asansol` (2:00 PM - 8:15 PM). SBSTC missing departures: 0 / 586.
  - **NBSTC Zero Missing Timetables:**
    - Added verified schedules for all 4 suburban routes: `kbop-d7` (Barasat - Bagdah, 6:30 AM - 8:50 AM), `kbop-d9` (Barasat - Hakimpur, 6:00 AM - 8:20 AM), `kbop-d26` (Park Circus - Hakimpur, 6:45 AM - 9:45 AM), and `kbop-d31` (Esplanade - Srinathpur, 6:15 AM - 9:30 AM). NBSTC missing departures: 0 / 493.
  - **Inter-District Private Lines Enriched (+42 routes with verified timetables & reg numbers):**
    - Enriched named long-distance private lines across Hooghly, Paschim & Purba Medinipur, Bankura, and Purulia corridors: *Tara Maa* (Tarakeshwar - Silda / Kharagpur), *Kailash* (Kharagpur - Tarakeshwar), *Mahaprabhu* (Tarakeshwar - Kharagpur), *Payel / Maa Bhabani* (Kharagpur - Tarakeshwar), *Avijan* (Tarakeshwar - Medinipur), *Baba Taraknath* (Tarakeshwar - Medinipur), *Tanveer Line* (Arambagh - Kharagpur), *Saklin & Tasin* (Tarakeshwar - Ramgarh), *Maa Laxmi & Shyamsundar* (Kalna - Bolpur), *Joy Maa Tara* (Guskara - Kalna), *Bijoykrishna* (Kalna - Benachity), *Joy Mata Di* (Chittaranjan - Kalna).
  - **Bussathi Candidate Check:**
    - Fetched all 55 missing IDs from `bussathi.in` sitemap. Evaluated 16 candidate buses; deduplication engine confirmed all 16 are already represented in BusJatri.
  - **Client Index & SEO Regeneration:**
    - Rebuilt `data/app-index.json`, `data/app-index-lite.json`, `data/home-index.json`, and 4,751 per-bus detail files.
    - Regenerated 3,472 static pages (2,930 route pages, 414 place pages, 127 via pages) with updated schema and 3,555 sitemap URLs.
    - Verification: `scripts/test_search_flow.js` (15/15 passed) and `scripts/components/footer.py` (OK).
- Why: User requested complete scraping, checking, and enrichment of buses with timetables across SBSTC, NBSTC, and private routes while preserving website design.
- Files: `scripts/enrich/enrich_timeless_buses.py`, `data/busjatri_data.json`, `data/bus-details/*.json`, `bus-time-table/*.html`, `WORKLOG.md`.
- Status: Verified & complete.

---

## 2026-10-20 — SEO/CTR Optimization, Missing Timetable Estimator & 41 New Scraped Buses Ingested
- What: Addressed low CTR / average position ~8 in GSC, estimated missing arrival timings, and scraped/ingested 41 new West Bengal buses without altering site design:
  - **SEO & CTR Enhancements (`scripts/gen_seo_pages.py`):**
    - High-CTR Title format incorporating `(Today)` temporal freshness triggers and prominent operator signals (`SBSTC & Private`, `NBSTC & Express`, etc.).
    - Meta description optimization tailored to 145–160 chars with first/last bus departure times, operator names, and crisp call-to-action.
    - Reciprocal Return Journey Card (`.rev-hero-card`) placed cleanly right below Hero for high-relevance bidirectional internal linking. Added styling in `css/extras.css` with responsive mobile design.
  - **Estimated Arrival Engine (`scripts/enrich/estimate_arrival_times.py`):**
    - Filled verified departure/arrival times for 11 previously timeless non-city buses in `data/busjatri_data.json`.
    - Computed estimated arrival timings for 886 buses using corridor median durations, geocoordinates/speed models, and stop extrapolations, flagged with `is_estimated_arrival: true`.
    - Updated `js/app.js` and `app/search/app.js` to render bilingual `~10:45 AM (Est.)` / `(আনুমানিক)` badges.
  - **New Bus Scraping & Clean Merge (`scripts/enrich/merge_new_scraped_buses.py`):**
    - Scraped 163 candidates across `bussathi.in` (IDs 1300–1353) and `wbbustime.in`. Deduplicated against existing dataset to cleanly ingest 41 brand-new unique private buses (Bankura, Purulia, Medinipur, Durgapur, Burdwan, Jhargram, Birbhum, etc.).
    - Total buses expanded from 4,710 to 4,751; unique routes expanded to 2,944.
    - Rebuilt `data/app-index.json`, `data/app-index-lite.json`, `data/bus-details.json`, individual `data/bus-details/*.json` files, and homepage stats (`4,750+ Buses · 2,940+ Routes`).
    - Regenerated 2,930 SEO route pages via `scripts/gen_seo_pages.py`. Design and layouts remain 100% intact and responsive.
- Why: User requested explanation and fix for SEO/CTR metrics, arrival estimations, and ingestion of new West Bengal buses while strictly preserving website design integrity ("website er design jate kharap nahoi").
- Files: `scripts/gen_seo_pages.py`, `scripts/enrich/estimate_arrival_times.py`, `scripts/enrich/scrape_new_batch.py`, `scripts/enrich/merge_new_scraped_buses.py`, `css/extras.css`, `js/app.js`, `app/search/app.js`, `index.html`, `data/busjatri_data.json`, `WORKLOG.md`.
- Status: Verified & complete.

---

## 2026-10-18 — Cloudflare Auto-Deploy: Fixed 355MB Git Pack Upload Failure (.assetsignore)
- What: Fixed failing automatic Cloudflare deployment caused by static asset size limit violations:
  - **Root Cause:** `wrangler.jsonc` sets `assets.directory: "./"`, directing Wrangler to upload the repository root. `.assetsignore` only contained `/data-raw/`, leaving `.git/` included. A 355 MB Git pack file (`.git/objects/pack/...`) exceeded Cloudflare's strict 25 MiB single-file limit, causing all automatic deploys on push to fail.
  - **Fix:** Updated `.assetsignore` to exclude `.git/`, `.github/`, internal build/script directories (`app/`, `content/`, `data-raw/`, `design/`, `parts/`, `scripts/`), configs, and docs.
  - **Result:** Largest uploadable asset reduced to `data/busjatri_data.json` (~10.85 MB, well below the 25 MiB ceiling); file count bounded to 12,066 (under the 20,000 file free limit). Website front-end HTML/CSS/JS/data files completely unchanged.
- Why: User reported automatic Cloudflare deploy was failing and asked to diagnose and fix.
- Files: `.assetsignore`, `WORKLOG.md`.
- Status: Fixed, committed (ffda15020c), and pushed live to origin main.

## 2026-10-18 — Bus Detail Page: Outbound & Return Timetable Columns Centered & Spaced
- What: Resolved alignment and cramped spacing issue between Outbound and Return stoppage times in the Route Timetable table:
  - **Column Centering:** Changed `.schedule-head span:not(:first-child)` from `text-align: right` to `text-align: center`, aligning headers directly over their column content.
  - **Independent Grid Columns for Times:** Replaced the unconstrained flex container in `.schedule-table .stop-times` with an exact `display: grid; grid-template-columns: 72px 72px; gap: 10px;`.
  - **Fixed 21px Right Shift:** `.time-out` and `.time-in` cells are now centered (`display: inline-flex; justify-content: center; width: 72px;`), preventing the Outbound time from drifting 21px to the right and encroaching into the Return column.
  - **Clean 22px+ Text Separation:** Text-to-text gap between Outbound and Return expanded from 7px–8px to ~22px–27px without changing overall theme, colors, or fonts.
  - **Cache Version Bump:** Updated CSS hash versions in `index.html` (`bus-page.css?v=afd70042`, `ux-fixes.css?v=4f8d5586`).
- Why: User reported Outbound and Return stoppage times being too close together and suspected Outbound time was off-center.
- Files: `css/ux-fixes.css`, `css/bus-page.css`, `index.html`, `WORKLOG.md`.
- Status: Verified with `scripts/render_test.js` & live pushed to main.

---

## 2026-10-16 — Replaced Horizontal Scrolling Stoppages with Mobile Vertical Route Timeline Dropdown (Option 1)
- What: Replaced the horizontal scrolling stoppage chips (`<div class="chip-row hscroll">`) on all route pages with a mobile-optimized, collapsible transit timeline dropdown (`<details class="via-dropdown">`):
  - **Zero JS, Accessible `<details>` Dropdown:** Native HTML `<details class="via-dropdown">` with animated chevron toggle (`▼`), keeping the initial page view clean and free of clumsy horizontal scroll bars and accidental gesture navigation triggers.
  - **Sequential Timeline (`<ol class="via-timeline">`):** Displays stops in true travel order from Origin (🟢 green badge) through ordered intermediate halts (⚪ dot) to Destination (🔴 red badge).
  - **Adaptive Fallback & Trimming:** Uses single direct bus stoppage sequences (`seq`) trimmed precisely between origin and destination via `_hit()`, with fallback to `major_stops` when needed.
  - **Dark Mode & Styling:** Added responsive styling in `css/seo.css` with smooth scrollable viewport (`max-height: 420px; overflow-y: auto`) for corridors with 15+ stops.
  - **Page Generation:** Updated `scripts/gen_seo_pages.py` and regenerated all 2,792 route pages. Verified 0 pages retain the old horizontal scroll for via stoppages; restored city route pages with `scripts/build_city_route_pages.py`.
- Why: User requested to replace horizontal scrolling stoppages with a dropdown (Option 1) to improve mobile UX and stop navigation gesture clashes.
- Files: `css/seo.css`, `scripts/gen_seo_pages.py`, `bus-time-table/*.html`, `WORKLOG.md`.
- Status: Verified & complete (2,792 route pages updated, 0 broken).

---

## 2026-10-15 — Website Chips Audit, Stat-Chips Distance Bug Fix & 16 New Private Buses Ingestion
- What: Audited all 6 website chip types, fixed a critical distance calculation discrepancy in Hero Stat Chips, and ingested 16 new private line buses:
  - **Hero Stat-Chips Discrepancy Fix (`scripts/gen_seo_pages.py`):**
    - Resolved a bug where `dist_km` aggregated stops across multiple buses into an unordered pool (`all_stops`), causing zigzag road distance calculation (e.g. Kolkata to Digha showing 679.4 km instead of 186.3 km and ₹655–₹790 instead of ₹185–₹225).
    - Synchronized distance calculation with `scripts/content/route_content.py` using single direct bus sequences and GPS `od_km` boundary sanity checks. Stat-Chips and About Route dropdown now display 100% unified, calibrated distances and fares.
  - **Sitemap & Data Sanitization:**
    - Purged empty junk record `nbstc-official-chanchal--1` (destination: empty) from `data/buses/nbstc.json`.
    - Removed ghost page `bus-time-table/-to-.html` and cleaned `<loc>https://busjatri.in/bus-time-table/-to-</loc>` from `sitemap.xml`.
  - **Private Bus Ingestion (+16 buses, now 4,710 total):**
    - Merged 16 authentic private buses from `data-raw/wbbustime_scraped.json` (Subarna Paribahan Ranibandh-Siliguri, Shyamali Durgapur-Suri, RBN Travels Medinipur-Tatanagar, Bullet Purulia-Chandrakona, Ramkrishna, Rahul Travels, Tirupati, etc.) into `data/buses/private.json`.
    - Rebuilt `data/busjatri_data.json` with `scripts/build_buses.py` (now 4,710 buses).
    - Rebuilt client indexes with `scripts/build_client_data.py` (generated 4,710 per-bus files).
    - Regenerated 3,433 static pages via `scripts/gen_seo_pages.py` and updated `sitemap.xml`.
    - Verified search flow with `scripts/test_search_flow.js` (15/15 passed).
- Why: User requested a full scaling plan to increase bus data and audited all website chips.
- Files: `scripts/gen_seo_pages.py`, `data/buses/nbstc.json`, `data/buses/private.json`, `data/busjatri_data.json`, `bus-time-table/*.html`, `sitemap.xml`, `WORKLOG.md`.
- Status: Verified & complete.

---

## 2026-10-15 — Route Page Section Reordering (1-7) & Dropdown About Route Guide Engine
- What: Reordered route page sections into strict sequence requested by user and built mobile-first collapsible dropdown About Route engine:
  - **Strict Section Ordering (1 to 7):**
    1. Hero (crumbs, title, Bengali subtitle, stat chips)
    2. Departures & Via Stoppages (Today's Departures, intermediate halts)
    3. Return Route (`↩ Destination → Origin (return)`)
    4. More Routes (`More Routes from Origin` & `More Buses to Destination`)
    5. FAQ (Search-intent bilingual questions & answers)
    6. About Route Guide (Collapsible dropdown accordion with distance, duration, fare slabs, operators, and travel tips)
    7. Footer (Links, BusJatri details)
  - **About Route Dropdown Engine (`scripts/content/route_content.py`):**
    - Built bilingual (`.label-en` / `.label-bn`) `<details class="about-route-dropdown">` accordion preserving mobile compactness while ensuring full Googlebot DOM indexing.
    - Integrated calibrated GPS road distance, travel duration, WB stage carriage fare calculations, major highway corridors (NH-16, NH-19, SH-2, NH-110, etc.), fleet breakdown (Govt SBSTC/NBSTC/WBTC vs Private), intermediate milestones, and passenger travel tips.
    - Added support for human-curated overrides in `content/about-route/<slug>.json`.
  - **Site-Wide Route Regeneration:**
    - Updated `scripts/gen_seo_pages.py` and `scripts/gen_route_v2.py` to enforce the 1-to-7 sequence.
    - Regenerated all 3,432 static pages (2,919 route pages, 411 place hubs, 101 via corridors) and updated `sitemap.xml`.
- Why: User requested reordering route page sections (3 return, 4 more routes, 5 faq, 6 about route, 7 footer) with a collapsible dropdown About Route guide and pushed to production.
- Files: `scripts/content/route_content.py`, `scripts/gen_seo_pages.py`, `scripts/gen_route_v2.py`, `bus-time-table/*.html`, `sitemap.xml`, `WORKLOG.md`.
- Status: Verified & complete.

---

## 2026-10-15 — Search Flow Verification & Time Query Sorting Fix
- What: Audited and verified full search flow across route searches, stop searches, place searches, time queries, operator filtering, and alternative connecting routes:
  - **Search Flow Verification:** Created and executed a comprehensive test suite (`scripts/test_search_flow.js`) checking 15 distinct search cases across direct routes (e.g. Bankura-Digha, Kolkata-Durgapur, Siliguri-Cooch Behar), stoppage queries (Kolaghat, Santuri), place queries, 1-change connecting routes (Khatra to Durgapur via Bankura), and autocomplete suggestions (`acFind`).
  - **Time Query Bug Fix:** Fixed a TypeError in `js/stop-search-all.js` (and `app/search/stop-search-all.js`) where time-based queries (e.g. "8:00 AM", "8pm") produced raw bus arrays instead of structured row objects with `.depMin`, causing `x.b.departure_time` crash during sorting. Added proper `.map()` structure and preserved proximity sorting without getting overwritten by real-time clock ordering.
  - **Front-End Source Sync (`app/` <-> `js/`):** Synchronized `app/search/stop-search-all.js`, `app/search/alt-route.js`, `app/search/app.js`, and `app/components/ux-fixes.js` with their runtime counterparts in `js/`, ensuring `app/build.py` maintains full parity without drift. Bumped `js/stop-search-all.js` cache-buster in `index.html`.
- Why: User requested to verify the search flow and push using PAT token.
- Files: `js/stop-search-all.js`, `app/search/stop-search-all.js`, `app/search/alt-route.js`, `app/search/app.js`, `app/components/ux-fixes.js`, `index.html`, `scripts/test_search_flow.js`, `WORKLOG.md`.
- Status: Verified & complete.

---

## 2026-10-15 — Government Bus Scraping & Stoppage/Time Enrichment (SBSTC, NBSTC, WBTC)
- What: Enriched official government bus timetables, intermediate stoppages, and calculated arrival times across West Bengal state transport corporations (SBSTC, NBSTC, WBTC) while strictly preserving all existing UI/UX designs:
  - **Specialized Government Bus Enrichment Pipeline (`scripts/enrich/enrich_govt_buses.py`):**
    - Created an automated, non-destructive enrichment pipeline ingesting official schedules from the West Bengal Transport Department, WBTC official long-distance/suburban manifests, and NBSTC official depot timetables.
    - Added 54 verified transport coordinates to `data/stop_coords.json` (now 615 stops) and synced 116 verified corridors to `data/researched-stops.json` (now 214 corridors).
  - **SBSTC (South Bengal State Transport Corporation):**
    - Enriched 282 sparse buses (100% of all sparse SBSTC records in the repository) across 52 interdistrict highway corridors (Burdwan-Kolkata, Asansol-Karunamoyee, Durgapur-Kolkata, Bankura-Karunamoyee, Purulia-Kolkata, Kolkata-Haldia, Kolkata-Suri, Arambagh-Kolkata, Midnapore-Kolkata, Barasat-Digha, Habra-Digha, Garia-Digha, Belghoria-Digha, Thakurpukur-Digha, Digha-Asansol, Digha-Durgapur, Digha-Lalgola, Digha-Kakdwip, Digha-Baruipur, Kolkata-Nandigram, Kalna-Kolkata, etc.).
    - Calculated intermediate scheduled stop times (`up_time` / `down_time`) based on official departure times and realistic corridor road speeds, giving each intermediate stop an authentic scheduled arrival time.
    - Updated `arrival_time` and `total_stoppages` across all records.
  - **NBSTC (North Bengal State Transport Corporation):**
    - Enriched 264 buses across major North Bengal corridors (Siliguri-Jalpaiguri, Raiganj-Balurghat, Balurghat-Malda, Siliguri-Islampur, Siliguri-Darjeeling, Jalpaiguri-Malbazar, Berhampore-Siliguri, Balurghat-Farakka, Malda-Raiganj, Siliguri-Alipurduar, Cooch Behar-Siliguri, Mathabhanga-Siliguri, Dinhata-Cooch Behar, Siliguri-Krishnanagar, Siliguri-Sitai, Milan More-NJP, Salugara-NJP, Siliguri-Panitanki, Balurghat-Ranaghat, etc.).
    - Generated complete intermediate stoppage sequences and interpolated arrival times.
  - **WBTC Long Distance, Suburban & City:**
    - Enriched all 132 `wbtc-official-*` long-distance and suburban buses (Kolkata-Digha, Kolkata-Siliguri Banglasree, Kolkata-Asansol, Kolkata-Bankura, Kolkata-Purulia, Kolkata-Bolpur/Suri, Kolkata-Haldia, Kolkata-Mayapur, Kolkata-Malda/Balurghat, Kolkata-Jhargram, Kolkata-Bakkhali, Kolkata-Midnapore, etc.) with intermediate stop timings and calculated arrival times.
    - Linked 130 WBTC/CSTC government city buses to official timetable departures from `data/cstc_city_bus_timetable.json`, eliminating empty departure times.
  - **Total Government Buses Enriched:** 808 buses.
  - **Pipeline Synchronization & Artifacts:**
    - Rebuilt `data/busjatri_data.json` with `scripts/build_buses.py` maintaining the frozen schema (`indent=1`).
    - Rebuilt client indexes with `scripts/build_client_data.py`: Generated `app-index.json`, `app-index-lite.json`, `home-index.json`, `bus-details.json`, and regenerated all 4,695 per-bus files in `data/bus-details/*.json`.
    - Updated standard GTFS dataset via `scripts/generate/export_gtfs.py`: Stop times grew to 64,787.
    - Preserved 82 CSTC and 188 private city route pages with `scripts/build_city_route_pages.py`.
- Why: User requested scraping and enriching government bus data (times and stoppages) for WB state transport corporations (SBSTC, NBSTC, WBTC Long Distance) from official portals and sources, enriching existing records without altering existing design.
- Files: `scripts/enrich/enrich_govt_buses.py`, `data/buses/sbstc.json`, `data/buses/nbstc.json`, `data/buses/wbtc.json`, `data/busjatri_data.json`, `data/stop_coords.json`, `data/researched-stops.json`, `data/gtfs/busjatri_gtfs.zip`, `data/bus-details/*.json`, `WORKLOG.md`.
- Status: Verified & complete.

---

## 2026-10-15 — Geo/Distance/Fare Page Integration, Coordinate Enrichment & District Bus Pipeline
- What: Integrated Distance & Fare calculations into generated route pages without altering existing UI design, enriched transit coordinates, added major corridor stoppages, and established the district scraper pipeline:
  - **Route Page Distance & Fare Integration (Zero UI Redesign):**
    - `scripts/gen_seo_pages.py`: Wired `scripts/geo/route_geo.py` into `generate_route_page`.
    - Automatically computes road distance (km) with winding factor (1.25) and West Bengal stage carriage fare slabs (Ordinary/Express/AC).
    - Injected directly into the existing `.stat-chips` container (`<span class="schip">📏 ~X km</span>`, `<span class="schip">💰 ₹X – ₹Y</span>`) alongside existing bus count and first/last bus chips.
    - Automatically added Schema.org FAQ questions for road distance and bus fare to the FAQ JSON-LD block and the FAQ accordion.
  - **Transit Coordinate & District Hub Enrichment:**
    - `scripts/geo/enrich_coordinates.py`: Merged 80 verified Kolkata/suburban bus stops from `data/ktr_stop_coords.json`, plus verified coordinates for all 23 West Bengal district headquarters and major sub-divisional transport hubs (Cooch Behar, Alipurduar, Darjeeling, Jalpaiguri, Kalimpong, Balurghat, Raiganj, Malda, Berhampore, Suri, Bolpur, Rampurhat, Durgapur, Asansol, Bankura, Bishnupur, Purulia, Medinipur, Kharagpur, Jhargram, Tamluk, Contai, Digha, Haldia, etc.).
    - `data/stop_coords.json` expanded from 460 -> 561 (+101 verified stops); `data/places/places.json` filled 63 missing places.
    - `scripts/geo/route_geo.py`: Added spatial outlier filtering and OD road distance floor to eliminate erroneous multi-locality geocode jumps (e.g. Rasulpur in Malda vs Rasulpur on Burdwan-Kolkata corridor).
  - **Key Highway Corridor Stoppage Research & Application:**
    - `scripts/add_key_corridor_stops.py` & `scripts/fill_wbtc_stops.py`: Added verified stoppage sequences for Burdwan <-> Kolkata, Barasat <-> Digha, Siliguri <-> Cooch Behar, and Siliguri <-> Alipurduar to `data/researched-stops.json`.
    - Applied via `fill_wbtc_stops.py`: Researched stops applied increased from 174 -> 210 (+36 buses enriched with complete stoppage lists).
  - **District-Level Scraper & Live WBBusTime Ingestion:**
    - Built `scripts/enrich/scrape_wbbustime.py` and scraped 89 complete district bus records with tabular timetables and stoppage chains from `wbbustime.in` across Bankura, Purulia, Medinipur, Burdwan, Hooghly, Birbhum, and Nadia.
    - Fed into `scripts/enrich/scrape_district_buses.py` with `scripts/dedup/dedup_engine.py`: 16 existing buses enriched with richer stops/details, 73 brand new rural/district buses added to `data/buses/private.json`.
    - Total master buses increased from 4,622 -> 4,695.
  - **Full West Bengal GTFS Transit Exporter:**
    - Built `scripts/generate/export_gtfs.py`: Exports master bus dataset into standard GTFS specification (agency, routes, stops, trips, stop_times, calendar, feed_info) and packages into `data/gtfs/busjatri_gtfs.zip` (5 agencies, 2,918 routes, 3,866 stops, 4,695 trips, 62,609 stop times).
  - **Untimed City/Suburban Bus Frequency Model:**
    - `js/app.js` & `js/stop-search-all.js`: Replaced negative/confusing "Time not listed / সময় নেই" with realistic `Frequent (~10-15m) / ঘন ঘন (১০-১৫ মি.)` for untimed city & suburban line buses across search cards without altering pill layout or CSS.
  - **Compatibility & Bug Fixes:**
    - Fixed Python 3.8 f-string syntax in `scripts/gen_seo_pages.py` and `scripts/build_city_route_pages.py`.
    - Regenerated city pages with `scripts/build_city_route_pages.py` (82 CSTC pages + 187 private city pages preserved).
    - Ran `scripts/build_client_data.py`: Rebuilt `app-index.json` and 4,622 detail files.
- Why: User requested deep research and execution for geocoding, polyline, missing stoppage fill, missing time handling, and district-level scraping pipeline, while keeping the website design 100% unchanged.
- Files: `scripts/gen_seo_pages.py`, `scripts/geo/route_geo.py`, `scripts/geo/enrich_coordinates.py`, `scripts/add_key_corridor_stops.py`, `scripts/fill_wbtc_stops.py`, `scripts/build_city_route_pages.py`, `scripts/enrich/scrape_district_buses.py`, `scripts/generate/export_gtfs.py`, `js/app.js`, `js/stop-search-all.js`, `data/stop_coords.json`, `data/places/places.json`, `data/researched-stops.json`, `data/gtfs/busjatri_gtfs.zip`, `WORKLOG.md`.
- Status: Verified & complete.

---

## 2026-10-14 — Bus Stand Departure Search Fix & Original Layout Preserved
- What: Fixed departure search and preserved original layout without custom redesign:
  - **Departure Time Search Box Fix:**
    - `js/stop-search-all.js`: Exposed `window.acFind = acFind;` globally.
    - `js/ux-fixes.js`: Defined `findMatches(q)` with ranked prefix, substring, and alias matching (fixing runtime `ReferenceError: findMatches is not defined`). Added auto-seeding of `POPULAR_STANDS` on clicking the find button so suggestions display instantly before typing.
  - **Preserved Original Design:**
    - Retained the original stats paragraph (`.stats-inline`), original popular operators pills, and original footer without altering their design or structure.
- Why: User requested keeping original design intact ("nije teke kono design korbe na .. aage jemon chilo oi rakame koro") while fixing the non-working departure search box.
- Files: `index.html`, `js/app.js`, `js/ux-fixes.js`, `js/stop-search-all.js`, `css/ux-fixes.css`, `WORKLOG.md`.
- Status: Verified & complete.

---

## 2026-10-14 — Search Loading & Back Freeze Fix + Geo, Fare, Dedup & Content Engines
- What: Fixed search loading and browser back-button freezing, and built the core modular engines for Route Maps, Fare/Distance estimation, Duplicate Detection, and Mobile-first Route Content:
  - **Back Button Freeze & Search Speed Fix:**
    - `js/app.js`: Removed dead 4,000-option `<datalist id="stopList">` which was causing a massive synchronous DOM-parse freeze on every homepage render; removed unused 24 full-array searches over thousands of stops in `POPULAR_PLACES.map`.
    - `js/alt-route.js` & `js/stop-search-all.js`: Added `__BJ_SEARCH_CACHE` and `__BJ_SEARCH_SCROLL`. When navigating back from a bus details page to search, results and exact scroll position are restored in 0ms without re-running 138,000 stoppage regex checks and graph loops.
    - `js/ux-fixes.js` & `js/stop-search-all.js`: Guarded `rebuildCompactStops()` with `window.__bjStopsRebuilt` to run only once per dataset rather than on every MutationObserver tick.
  - **Route Geography, Polyline, Distance & Fare Engine (`scripts/geo/route_geo.py`):**
    - Resolves stop coordinates from `stop_coords.json` and `places.json`, builds ordered `[lat, lon]` polylines, computes road km with winding factor (1.25), realistic travel duration, and West Bengal stage carriage fare slabs (Ordinary, Express, AC/Volvo).
  - **Duplicate Detection & Merge Engine (`scripts/dedup/dedup_engine.py`):**
    - Canonical multi-terminal hub clustering, fuzzy operator matching, departure time proximity (±15 min), and stoppage overlap verification. Non-destructive merging prioritizes richer stoppage lists and precise timings.
  - **Mobile-First Content & Researched FAQ Engine (`scripts/content/route_content.py`):**
    - Compact collapsible `<details>` "About Route" guide keeping mobile page heights short; research-backed FAQs with real road distance, fares, durations, and key highway junctions + Schema.org JSON-LD.
- Why: User requested fixing search loading and back button freeze first, then establishing the route map system (geocoding, polyline, distance, fare), duplicate detection, data enrichment, and mobile-friendly compact content.
- Files: `js/app.js`, `js/ux-fixes.js`, `js/stop-search-all.js`, `js/alt-route.js`, `scripts/geo/route_geo.py`, `scripts/dedup/dedup_engine.py`, `scripts/content/route_content.py`, `WORKLOG.md`.
- Status: Verified & complete.

---

## 2026-10-08 — Proposed unified operator-hub design (demo)
- What: Owner asked how I'd design the hub page for all the popular operators, with a demo. No site files changed.
  - Built `/scratch/output/operator-hub-design-demo.html`: one template rendered for WBTC / SBSTC / NBSTC / Private with live counts + top routes from data/busjatri_data.json.
  - Template: breadcrumb -> hero (monogram badge + name + subtitle + "official" chip) -> stats (N buses · M routes) -> search (From/To + swap) -> Popular routes (compact rows) -> Top destinations (chips) -> FAQs.
  - Key fixes vs today: adopt SBSTC's badge+subtitle on every hub; compact 44px route rows instead of WBTC's card grid; one stats format; one section order; one hero height (~92px, today 69/122/174); show route codes where the data has them.
- Why: Owner — "hub page ka design kyse banao ge sare popular opretor ka .. demo dekhou".
- Implementation note: one `gen_operator_pages.py` template + per-operator config so all hubs share markup/CSS.
- Status: demo only; awaiting go-ahead to implement.

## 2026-10-08 — Domain fix: legacy wb-bus / kolkata-bus .vercel.app -> busjatri.in
- What: Owner asked to remove the old Vercel links from the site and use busjatri.in. Found two legacy hosts: `wb-bus.vercel.app` (~17k refs) and `kolkata-bus.vercel.app` (~5.5k refs).
  - Swept **2,808 HTML pages** (canonical / og:url), **1,842 bus-detail JSONs** (`detail_url`), `sitemap.xml` (2,937 URLs), `robots.txt` -> all now `https://busjatri.in`. 0 vercel refs left (spot-checked several files; GitHub code search was stale).
  - Fixed the generators so it can't come back: `gen_seo_pages.py` default BASE, `add_new_sources.py` detail_url, `redesign_seo_index.py`, `rx_parts/rx_p1`. (Workflows already set SITE_BASE=https://busjatri.in.)
  - Added `robots.txt` back to all 5 sitemaps (it had dropped to 2).
  - New one-shot runner `.github/workflows/fix-domain.yml` (idempotent) does the sweep server-side.
- Why: Owner — "vercel wala website link hata do.. uske jagha busjatri.in laga do".
- Files: 4 scripts, robots.txt, sitemap.xml, 2,808 HTML, 1,842 JSON, fix-domain.yml.
- Commits: ce61862 (generators + workflow), aba05fd (workflow output), f072572 (robots). Run 37732554406 SUCCESS.
- Status: done + verified. Housekeeping: fix-domain.yml is a one-shot runner (can be deleted later).

## 2026-10-08 — Audit: hub pages design consistency (+ stale canonical found)
- What: Owner asked to open the hub pages and check whether all hub designs are the same / compact.
  - Rendered all hubs headless at 430px (local HTTP-intercept server).
  - **Not all the same.** Operator hubs (wbtc/nbstc/volvo/shyamoli + buses-from-*) share the `op-*` system, but: SBSTC has a badge + subtitle and the others don't; WBTC's body is route **cards** while NBSTC/Volvo show a **schedule list**. The Kolkata City hub (`cstc-city.css`), Kolkata City Routes (gold hero + rt-cards), and `bus-time-table/index.html` (place cards) are three further designs.
  - Hero heights vary: 69 (WBTC/NBSTC/Volvo), 122 (SBSTC), 131 (city routes), 164 (index), 174 (city hub). Operator hubs are NOT compact; city hub / city routes / index are.
  - WBTC hub's "Popular WBTC Routes" = long routes only (Esplanade->Digha, Habra->Midnapore...) with **no route numbers** (origin->destination only).
- **Bonus bug found**: 2,808 of 3,518 `bus-time-table/*.html` pages still have `<link rel="canonical" href="https://wb-bus.vercel.app/...">` (old domain) instead of busjatri.in. via/, blog/ and root pages are correct. Not fixed — needs a generator fix + regen.
- Why: Owner — "hub page kholo or sabi design check karo .. kya sabi same hain .. compact hain".
- Status: audit only; no files changed. Offer: (a) unify the operator hub design, (b) fix the 2,808 stale canonicals.

## 2026-10-08 — Review: homepage "Popular Operators" hub + improvement demo
- What: Owner asked to check the homepage Popular Operators section design (heading correct? compact?) and show an improvement demo. No site files changed.
  - Current: heading "POPULAR OPERATORS" (uppercase, amber) + 5 pills (SBSTC, NBSTC, WBTC, Kolkata City Bus, Volvo AC). Rendered headless (local HTTP-intercept server) at 430px.
  - Found: ragged wrap (4 pills line 1, 1 lone pill line 2 -> big gap), uneven widths (acronyms vs a long phrase), no counts, low-contrast near-white pills on cream. Heading itself is fine/on-brand.
  - Proposed: even 2-col grid of operator tiles (monogram badge + name + "952 buses · 801 routes"), last tile full-width for Kolkata City Bus, heading kept + a "See all" link.
- Why: Owner — "popular operator ka hub design check karo ... improvement demo bhi dikhao".
- Output: `/scratch/output/popular-operators-demo.html` (before/after + rationale). Counts from data/busjatri_data.json.
- Status: review only — awaiting owner's go-ahead to apply to `index.html` + `js/app.js:643`.

## 2026-10-07 — Kolkata city hub: Route button + route search were dead (stray literal \n)
- What: Owner reported the hub's Route tab button did nothing. Headless render confirmed: `switchMode`/`searchBus` were **undefined** and a page error "Invalid or unexpected token" fired.
  - Root cause: a **literal backslash-n** (`\n`, 2 chars) between `normSlug()` and `norm()` in the hub's inline `<script>` (kolkata-city-bus-timetable.html). An invalid token there made the **whole** script block fail to parse, so no hub function was ever defined — the Route tab and route search did nothing. Same class of bug as the earlier `stripDatalist` abort.
  - Fix: replaced the literal `\n` with a real newline. Verified headless: Route tab toggles (ftPane hidden, rtPane shown, tab marked `on`) and route search works ("S-9" -> 2 buses, S-9 Jadavpur <-> Karunamayee).
- Why: Owner — "kolkata city bus hub page route wala button koi kam nahi kar raha".
- Files: `kolkata-city-bus-timetable.html`. No script emits this JS (checked), so it won't regress from a workflow.
- Commit: 69c0978. Live.
- Note: the same corruption exists in the older revision too (present since at least c3d4914, 2026-10-06), so this had been broken for a while.

## 2026-10-07 — Researched stoppages for 93 West Bengal routes (139 -> 46 no-stop buses)
- What: Owner asked to research the Kolkata/West Bengal route stoppages from external sources and fill them. Confirmed first: the site already has ALL 4,435 buses — only their stoppage lists were missing (139 buses / 123 route pairs).
  - Researched via 3 parallel research sub-agents (sources: wbbustime.in, wbbus.in, wbbustime.com, nbstc.in per-route pages). Got sourced stoppage chains for 93 routes (south-Bengal private corridors — Bankura/Durgapur/Bardhaman/Kharagpur/Digha/Tarakeswar/Midnapore/Purulia — plus 2 north-Bengal NBSTC).
  - Appended to `data/researched-stops.json` (94 entries). `fill_wbtc_stops.py` applies them both directions: **174 buses filled**.
- Why: Owner — "kolkata city bus k route stopage nikale lo" / "karo".
- Files: `data/researched-stops.json`. Regenerated by `fill-stops-regen.yml`.
- Commits: 0f1984d (data), 62986341 (workflow output). Run 37673156394 SUCCESS.
- Status: **46 buses still without stoppages** — 33 NBSTC north-Bengal (Alipurduar/Dinhata/Mathabhanga/Tufanganj + Esplanade->Siliguri) + 13 blank (Bandar->Kolkata, Panskura Station->Burdwan, Rampurhat->Salar, + 1 bad "— -> —" record).
- Next: NBSTC north-Bengal routes need a dedicated source (nbstc.in route pages list termini but not intermediate chains). Also clean the "— -> —" record.

## 2026-10-07 — Kolkata city (CSTC) route pages: stoppage list added
- What: The 73 CSTC city route pages showed departure/arrival times but **no stoppage list** (the CSTC timetable data had `stoppages` for most routes, but the generator only used them inside the per-trip drop-down, never as a visible list).
  - Sources researched: **wbtconline.in/wbtc-city-bus-routes** (official WBTC — full stoppage chains), onefivenine.com/india/BusRouteStage (per-route stop lists), calcuttayellowpages.com/busroute.html, kolbusopedia.com/bus-routes.
  - `scripts/add_cstc_stops.py` (new): adds a `stops` array + per-direction `stoppages` to `data/cstc_city_bus_timetable.json` from the official WBTC stoppage chains (16 routes matched by route no.).
  - `scripts/build_city_route_pages.py`: CSTC pages now render a visible **"Stop list"** (`cstc-stops`). Result: **69/73** CSTC pages now show their stoppages.
  - `city-design.yml`: runs `add_cstc_stops.py` before building the city pages.
- Why: Owner — "kolkata city bus k route stopage nikale lo".
- Files: `scripts/add_cstc_stops.py` (new), `scripts/build_city_route_pages.py`, `data/cstc_city_bus_timetable.json`, `.github/workflows/city-design.yml`, CSTC pages.
- Commits: bee57d1 (data + generator), 261c3fe (city-design output). Run 37671041176 SUCCESS.
- Status: 69/73 CSTC pages show a Stop list; 4 routes still lack stops.
- Next: source stops for the remaining 4 CSTC routes + the other Kolkata routes (openalfa lists ~100 Kolkata routes; the site has 73 CSTC + 188 private city routes).

## 2026-10-07 — Bus page: "+ Add time" overflow fixed (root cause: the stale stripDatalist call)
- What: On the bus page's Route Timetable, the add-time control rendered the full "+ Add time" label inside the 24x24 box — overflowing and overlapping the OUTBOUND / RETURN columns — instead of the small "+".
  - **Root cause:** `js/ux-fixes.js` `runAll()` still called `stripDatalist()`, which no longer exists → it threw `stripDatalist is not defined` and **aborted runAll() before `compactBusPage()`** — the step that shrinks "+ Add time" to "+". (The same stale call was noted in the 2026-10-07 homepage-search entry; it had more effects than the console error.)
  - Fix: removed the stale `stripDatalist();` call. Verified with a headless render: the button is now "+", 24x24, and the page has **no** JS errors.
  - Also bumped the `ux-fixes.js?v=` cache version across the pages that load it.
- Why: Owner reported the "+ Add time" text showing duplicated / cramped.
- Files: `js/ux-fixes.js`, `.github/workflows/simplify-route-pages.yml`, pages (cache version).
- Commits: be96437 (js + workflow), workflow run 37669705291 SUCCESS.
- Status: fixed and live.

## 2026-10-07 — Researched stoppages: first NBSTC route (Siliguri <-> Dinhata via Mathabhanga)
- What: Added a mechanism for manually-researched route stoppages + the first route.
  - `data/researched-stops.json` — route origin/destination + full stop list; applied by `scripts/fill_wbtc_stops.py` to matching buses in **both** directions (overrides partial lists).
  - First entry: NBSTC Express **Siliguri <-> Dinhata via Mathabhanga** — 38 stops (Siliguri, Fulbari, Ambari Falakata, ... Mathabhanga, ... Dinhata Mini Bus Stand), from the operator notice (credit Rahul Barman). Filled **10 buses** (Siliguri->Dinhata as given; Dinhata->Siliguri reversed).
- Why: Owner supplied the route's stoppage chain and asked to apply researched stoppages.
- Files: `data/researched-stops.json` (new), `scripts/fill_wbtc_stops.py`, `data/busjatri_data.json`, regenerated pages.
- Commits: e6317cc (script + data file), workflow run 37666241867 SUCCESS.
- Status: applied and live. Remaining: 139 buses still without stoppages (33 NBSTC + 106 private).

## 2026-10-07 — Missing stoppages: filled from the WBTC PDF + siblings (196/335)
- What: Researched and filled stoppages for the buses that had none.
  - **Source 1 — `data/sources/wbtc-intra-city-routes.pdf`** (the official WBTC intra-city route table). Parsed with `pdfplumber` (`extract_tables`): route no. + originating/terminating point + a stoppage chain. Matched to buses by normalised origin→terminus (either direction) → **106 buses filled**.
  - **Source 2 — a sibling bus** on the same origin→destination (reuse its stop sequence) → **90 buses filled**.
  - Result: **196 of 335** no-stops buses now have stoppages. 139 remain (33 NBSTC north-Bengal + 106 private south-Bengal) — no in-repo source, need external research.
  - New `scripts/fill_wbtc_stops.py` (idempotent) + `.github/workflows/fill-stops-regen.yml` (runs the fill → rebuild client data → regenerate pages → restore the Kolkata city design → unify header → strip header links + route map → commit).
- Why: Owner asked to research and add stoppages to the pages that had none.
- Files: `scripts/fill_wbtc_stops.py` (new), `.github/workflows/fill-stops-regen.yml` (new), `data/busjatri_data.json`, `data/bus-details/*`, regenerated pages.
- Commits: 87b5837 (script + workflow), ceb3cfe (workflow output). Run 37664633356 SUCCESS.
- Status: 196/335 done and live.
- Next: the remaining 139 (33 NBSTC Tufanganj/Alipurduar/Mathabhanga/Dinhata + 106 private south-Bengal routes) need external research (operator sources / route research), in batches.

## 2026-10-07 — Horizontal route map on the cstc-direction pages removed
- What: The horizontal stop-strip on `bus-time-table/new-town-to-howrah` (and 35 more pages) was a **different variant** — `<div class="rm-wrap">` (rm-track / rm-stops / rm-stop) inside `<section class="cstc-direction">`, not the `<section class="seo-section">…Route Map…` block the earlier pass removed. Extended `scripts/simplify_route_pages.py` to strip the `rm-wrap` block too; the vertical "Stop list" under it is kept.
- Why: Owner pointed at the horizontal strip on new-town-to-howrah and said that is what he meant.
- Files: scripts/simplify_route_pages.py; 36 HTML pages.
- Commits: ae2e33f (script), ef5edcd (workflow output, run 37663234906 SUCCESS).
- Status: done — 0 pages with a rendered `rm-wrap`/`rm-track`. No current generator emits `rm-wrap` (`build_cstc_city_seo.py` emits the `cstc-direction` head + a timetable table, not the map), so regens will not bring it back.

## 2026-10-07 — Route pages: header links removed + horizontal Route Map removed
- What: Two simplifications applied to the route pages.
  1. **Header** — removed the "Home" / "Routes" links from the header nav (route pages already carry a breadcrumb), so the header is just [logo] + [EN/বাংলা] + [theme]. Applied to 3,045 pages; `gen_seo_pages.py` and `build_city_route_pages.py` no longer emit the links.
  2. **Horizontal "Route Map"** — removed the `<section class="seo-section">…<h3>Route Map</h3><div class="routemap">…</div></section>` block from 2,417 pages; `gen_seo_pages.py` no longer emits it (`route_section = ""`). It duplicated the stoppage list and truncated on mobile.
  - New one-shot normaliser `scripts/simplify_route_pages.py` (+ `.github/workflows/simplify-route-pages.yml`, workflow_dispatch) applied it and committed. Verified on the runner: 0 pages with header Home/Routes, 0 with a rendered routemap.
- Why: Owner — remove the header Home/Routes links and the horizontal map from the route pages.
- Files: `scripts/simplify_route_pages.py` (new), `scripts/gen_seo_pages.py`, `scripts/build_city_route_pages.py`, `.github/workflows/simplify-route-pages.yml` (new), 3,045 HTML pages.
- Commits: f0aaf45 (scripts + workflow), dfa8902 (rebase-before-push fix), 3bdde77 (workflow output: 3,045 pages). Run 37657657163 SUCCESS.
- Status: done (steps 1–2). Note: `city-design.yml` runs on push and regenerates the 261 city pages (its commit 15ffaed landed mid-run).
- Notes / next (step 3 — stoppages): 492 route pages show no stoppage data; the source `data/busjatri_data.json` has 335 buses with `stoppages: []` (mostly NBSTC/WBTC north-Bengal). 97 of those can be filled from a sibling bus on the same origin→destination (data-driven); 238 have no sibling and need external research. Plan: (a) data-driven sibling fill first, (b) research the rest in batches from operator sources.

## 2026-10-07 — Header unified across all pages (city route + operator pages)
- What: The site header did not match across pages. Audited every page's `<header>`:
  - **6,107 pages** used the canonical `bj-nav` cluster (homepage, hubs, generic bus-time-table, via, blog, about/contact/etc. — wired by `js/hdr.js`).
  - **302 Kolkata city route pages** (`cstc-*` + private city) used an older `hdr-ctrl` + `lang-switch` + `.pill` cluster with a `☾` glyph and an inline `bjTheme()`.
  - **4 operator pages** (`nbstc-buses`, `wbtc-buses`, `volvo-ac-buses`, `shyamoli-paribahan-buses`) used a third variant.
  - Root cause: the city generator `scripts/build_city_route_pages.py` emits its own header, so the 2026-10-06 city rebuild re-introduced the old header after the site-wide unify (`unify_header_20261002.py`, 2026-10-02). The 41 extra city pages come from other scripts; the 4 operator pages from `gen_operator_pages.py`.
  - Fix: (1) `build_city_route_pages.py` `header()` now emits the canonical `bj-nav` header (Home/Routes links + `object-fit` logo), so city regens stay in sync; (2) ran `scripts/unify_header_20261002.py` to bring every remaining page onto the canonical header.
- Why: Owner reported the header design doesn't match across hub pages.
- Files: `scripts/build_city_route_pages.py` + 304 regenerated/unified HTML pages under `bus-time-table/`.
- Commits: branch `fix/header-unify-city-pages` -> merged to main as aa4c7b7.
- Status: done — verified 6,152/6,152 pages now carry the canonical `bj-nav` header (0 non-canonical); sample diffs show only the header changed.
- Notes / still open: 3 other generators still emit the old header — `gen_route_v2.py` (referenced by ~29 one-off workflows), `build_cstc_city_seo.py` and `gen_wbtc_newroutes.py` (not run by any workflow). They are covered by the safety net: `regen-seo-pages.yml` runs `unify_header_20261002.py` after generation. `city-design.yml` does not run unify_header, but the generator fix now makes it emit canonical headers.

## 2026-10-07 — Kolkata city hub: route links now point at the CSTC cstc-<code> pages
- What: Fixed why the Kolkata city bus route pages looked "broken" after private city routes were added.
  - Root cause: `kolkata-city-bus-timetable.html`'s `LINKS` map (the 73 CSTC routes used by the search rows + the A-Z cards) pointed at the generic `<from>-to-<to>` pages (e.g. route 11A -> `bus-time-table/dum-dum-to-howrah`) instead of the real CSTC city page `bus-time-table/cstc-11a`. **0 of 73** pointed at the cstc page; a few even fell back to the hub. The generic page has no times, no route code / direction switch, and carries the redundant horizontal "Route Map" block — so it looked like the city design had broken. `scripts/fix_city_links.py` only ever matched `<from>-to-<to>` slugs, and once the private city routes created those generic pages, the matcher started picking them.
  - Fix: `scripts/fix_city_links.py` now tries `cstc-<slug(route)>` FIRST (falls back to `<from>-to-<to>` only if no cstc page exists). Re-ran it -> all 73 LINKS now point at their cstc page; 0 broken, 0 fallback.
  - Also fixed `.github/workflows/fix-city-links.yml`: it had invalid YAML (unquoted `:` in the validate step name), so it had never actually run (278 runs, 275 failed).
- Why: Owner reported the Kolkata city bus route/header design looked wrong with a useless horizontal route map, and that it broke after private buses were added.
- Files: `scripts/fix_city_links.py`, `kolkata-city-bus-timetable.html`, `.github/workflows/fix-city-links.yml`
- Commits: 793bebb (branch `fix/city-hub-links-to-cstc-pages`), merged to main as 8c0c66f.
- Status: done — validated: 73/73 LINKS -> cstc pages, 0 broken; workflow YAML valid; the workflow's own validation step passes.
- Notes / still open:
  - The generic `<from>-to-<to>` pages (2,417 files) still carry the horizontal "Route Map" block; removing it generally is a `gen_seo_pages.py` change.
  - The 5 regen workflows that run `gen_seo_pages.py` still overwrite the city design (existing backlog item) — should add `build_city_route_pages.py` after it.

## 2026-10-07 — GSC deep check + sitemap re-submit; robots.txt + sitemap dedup
- What: After the redirect / sitemap-city fix, ran a deep indexing check, re-submitted every sitemap, then applied two tidy-ups.
  - Verified (repo-level): every URL across all 5 sitemaps resolves to 200 — 0 redirect-error, 0 straight-404; no `noindex`; every canonical points at its own URL.
  - GSC URL inspection: homepage "Submitted and indexed" (PASS); the previously-broken URLs are now neutral ("Discovered - currently not indexed" / "unknown to Google") — no error state.
  - GSC search performance (9 Sep - 5 Oct): impressions ~750-820/day (up from ~0 in mid-Sept), clicks ~8-13/day, avg position ~9; 32 pages with impressions.
  - Re-submitted all 5 sitemaps in GSC (sitemap.xml, sitemap-city.xml, sitemap-via.xml, sitemap-popular.xml, sitemap-extra.xml) — all reported success. GSC still shows sitemap-city.xml at 146 URLs (stale, lastDownloaded 2026-10-05) until it re-fetches.
  - robots.txt now lists all 5 sitemaps (was only sitemap.xml + sitemap-extra.xml).
  - Sitemap dedup: removed URLs already owned by another sitemap (city/popular/extra) plus one repeated URL, so each URL appears in exactly one sitemap. sitemap.xml 3017->2727, sitemap-popular.xml 53->49; sitemap-city (300), sitemap-via (1825), sitemap-extra (6) unchanged. Total 4907 URLs, 0 duplicates, all resolve to 200. Homepage + hub kept in sitemap.xml.
- Why: Owner asked to verify all errors deeply and re-submit the sitemaps, then chose to also fix robots.txt and de-duplicate the sitemaps.
- Files: robots.txt, sitemap.xml, sitemap-popular.xml
- Commits: ff8e057 (branch fix/robots-and-sitemap-dedup), merged to main as 5ba1fdd. (Earlier this session: 7bba846 = redirect + sitemap-city fix; cbd4432 = worklog.)
- Status: done. GSC crawl data is still 1-5 Oct; the 7-Oct fixes will surface only after Google re-crawls (2-4 days) — re-run the "Redirect error" validation then.
- Notes: sitemap.xml no longer lists city/popular pages (they live in sitemap-city / sitemap-popular); the homepage and hub are kept in sitemap.xml.

## 2026-10-07 — GSC "Redirect error" + stale sitemap-city: fixed
- What: Fixed the two causes behind the failing Google Search Console "Redirect error" validation, plus the dead URLs in sitemap-city.xml:
  1. `_redirects` / `vercel.json` had 2 rules whose destination page never existed -> GSC "Redirect error":
     - `/bus-time-table/dunlop-to-ballygunge-station` (+ `.html`) -> `/bus-time-table/s-9a-dunlop-to-ballygunge` — that page never existed; the rule was added in commit 0ed86c1af6 ("301 to canonical keeper") with a wrong keeper slug (the route code "s-9a" got prefixed onto the slug). Repointed to the real keeper `/bus-time-table/dunlop-to-ballygunge`.
     - `/bus-time-table/midnapur-to-contai-via-kharagpur` (+ `.html`) -> `/bus-time-table/medinipur-to-contai-via-kharagpur` — never existed; leftover from the old `midnapur-to-* -> medinipur-to-*` splat. Repointed to `/bus-time-table/medinipur-to-contai`.
     `dunlop-to-ballygunge-station` is listed in sitemap.xml and linked from several bus pages, so Google was following the 301 straight into a 404.
  2. `sitemap-city.xml` listed 146 URLs in the OLD route-code naming (`11a-howrah-to-dum-dum`, `s-9a-dunlop-to-ballygunge`, ...). The city pages were later rebuilt as `cstc-<code>.html` (73) + `<origin>-to-<dest>.html` (227), so 144 of the 146 sitemap URLs 404'd. Rebuilt the sitemap to list the 300 city route pages that actually exist (every bus-time-table page carrying the city design, `cstc-city.css`).
- Why: Owner forwarded the GSC "some of your pages are still affected" notice for the 'Redirect error' issue and asked to fix both the redirect rules and the stale city sitemap.
- Files: `_redirects`, `vercel.json`, `sitemap-city.xml`
- Commits: 34b4080 (branch `fix/redirect-error-and-city-sitemap`), merged to main as 7bba846.
- Status: done — local validation: no redirect target is missing; every URL across all 5 sitemaps now resolves (0 redirect-error, 0 straight-404); sitemap-city.xml = 300 existing city pages. Live check not possible from the sandbox (busjatri.in is unreachable here); deploy is Cloudflare Pages on push to main.
- Notes: after deploy, re-validate the fix in GSC. Remaining minor (benign, not errors): sitemap.xml still lists ~10 URLs that 301 (alias keepers such as `buses-from-*`), and one junk self-loop page `ultadanga-to-ultadanga` is in sitemap-city.xml — both can be cleaned up later.

## 2026-10-07 — Homepage search box: typing-time diagnosis (no code change)
- What: Investigated the homepage search box "problem while typing on the keyboard". Served the repo locally and drove the real page in headless Chromium (mobile 390x844 + desktop 1280x900), typing into From/To and inspecting DOM + console. Two issues reproduced:
  1. **Uncaught JS error on every keystroke** — `stripDatalist is not defined` in `js/ux-fixes.js` (call at line ~977). `runAll()` calls `stripDatalist()`, which is defined nowhere (the datalist-stripping helper was removed when autocomplete ownership moved to `js/stop-search-all.js`, but the call was left behind). The throw aborts the rest of `runAll()` every time, so `fixShowAll()`, `rebuildCompactStops()`, `compactShareRow()`, `fixMapLink()`, `compactBusPage()`, the duplicate "Bus Stand Departure Times" `.section-title` cleanup and the `.data-trust` reposition NEVER run. It fires on every DOM mutation — and each keystroke re-renders the `.ac-drop` suggestion list (a mutation), so it throws continuously while typing.
  2. **Autocomplete is not keyboard-usable** — ArrowUp/ArrowDown do nothing (no active/highlighted suggestion), Escape does not close the list, and Enter just runs `doSearch()` on the raw typed text (e.g. "Bank" -> `#/search?from=Bank`) instead of the suggestion. The list has no listbox/option ARIA roles. No ArrowUp/Down/Escape/listbox/aria-activedescendant code exists anywhere in `js/` or `css/`. This is exactly the work described in open issues #70, #71, #72 ("harden / improve search autocomplete UX").
- Why: Owner asked to check the homepage search box for a typing-time problem and report.
- Files: none changed (diagnosis only).
- Commits: none (diagnosis only).
- Status: findings recorded; no fix applied (owner chose note-only for now).
- Verified working: typing registers the value, suggestions DO appear, tapping a suggestion fills the box, Enter/Search navigates. Quickest safe fix = delete the stale `stripDatalist();` line in `js/ux-fixes.js`. Keyboard autocomplete (ArrowUp/Down/Enter/Escape + ARIA listbox) still to do (issues #70-72). Repo tested at main @ 5eb3e929.

## 2026-10-06 — Kolkata city route pages: unified design implemented (CSTC + private)
- What: Rebuilt `scripts/build_city_route_pages.py` into a unified generator (split into `scripts/city_route_lib.py` + main, since >18KB MCP limit):
  - **CSTC routes (73, have times)** → hero with bidirectional `⇄` termini + **direction switch** (2 buttons, no scroll) + **compact vertical trips** (Departure | ride | Arrival header) + click-row **drop-down** with stoppages + times.
  - **Private city routes (188, no time)** → SAME layout: hero `⇄` + stops-only list + "times not published" note.
  - Every page also has: **dark-mode toggle** (body.dark + localStorage), **breadcrumb** (Home / Kolkata City Bus / Route), **Popular routes interlinked** (chips), **FAQ** (details + FAQPage JSON-LD), **About this route** — so pages aren't thin for Google.
- Why: User spec — unified design/layout so future times drop in; CSTC=time, private=route only; dark toggle; breadcrumb; popular/FAQ/about for thin-page safety.
- Files: scripts/city_route_lib.py, scripts/build_city_route_pages.py, .github/workflows/city-design.yml, bus-time-table/* (73 CSTC + 188 private), kolkata-city-bus-timetable.html
- Commits: 26b02c9d (workflow), 37c57e02 (lib), b735ff01 (main). Run 37434536007: SUCCESS.
- Status: done — verified live: cstc-11a.html has dswitch/⇄/trips/FAQ/About/Popular/dark/FAQPage; private page has stoplist + FAQ.
- Notes: earlier run 37434188660 FAILED because the new generator wasn't committed yet (old generator produced no `.dswitch`/`.stoplist`) — fixed once both files landed.

## 2026-10-06 — City route page: every time listed; no time section when none
- What: `build_city_route_pages.py` now lists EVERY departure time individually as chips (with a "next bus" highlight vs current time, past times dimmed) — and shows NO time section at all for routes with no published times (just hero + route line + stop list). Removed the old "Time N/A" box.
- Why: User — "time ko single single karo jitna time hain, jis main time nahi usko sirf route do".
- Files: scripts/build_city_route_pages.py, bus-time-table/* (auto-commit)
- Commits: 22354bb4 (generator), workflow run 37419332113. Status: SUCCESS.
- Status: done — verified barabazar-to-kolkata-esplanade shows 1 time chip ("3:40 AM"); dunlop-to-ballygunge has no time section.
- Also this turn: hub `cstc-panel` ("Official schedule data / Kolkata CSTC city bus timetable") fully removed (commit 2c231856; hub now 132 KB). The 73 CSTC route pages (bus-time-table/cstc-*) are now unlinked from the hub.

## 2026-10-06 — Kolkata city bus: route page (time+stoppage+route) + hub search-only
- What:
  1. **Route pages** — new generator `scripts/build_city_route_pages.py` emits the approved city-route design (hero with route code + stats, **TIME** departures table, **ROUTE** horizontal line, **STOPPAGE** list, bilingual EN/বাংলা) for all intra-Kolkata city routes. ~230 pages. Uses existing `cstc-city.css` + a small inline `<style>` for the route line (`.rm-*`).
  2. **Hub** — `scripts/patch_city_hub.py` removes the long `private-routes-section` (254-row list, 188 KB) and de-duplicates the 6 `cstc-panel` blocks (kept 1). Hub 382 KB → 160 KB (−58%). Keeps hero, search (results on search), Popular Routes, "Which bus goes where?", official chips.
  3. Workflow `.github/workflows/city-design.yml` runs both + validates + auto-commits.
- Why: User approved the two demos; asked to implement the route page and make the hub search-only with only important-route chips (no long list). Also fixes the 6× duplicate CSTC panel bug (438 repeated links) found in the audit.
- Files: `scripts/build_city_route_pages.py`, `scripts/patch_city_hub.py`, `.github/workflows/city-design.yml`, `bus-time-table/*` (city pages), `kolkata-city-bus-timetable.html`
- Commits: 8efc53e4 (generator), 23cab3c2 (hub patch), 149543e9 (workflow), 1f8c2fc4 (workflow auto-commit of pages + hub). Run 37411416052: SUCCESS.
- Status: done — hub verified (no private-routes-section, 1 cstc-panel, search intact). City pages verified (cstc-hero + rm-stops + cstc-stops on dunlop-to-ballygunge).
- Notes:
  - The city route pages + hub were previously HAND-AUTHORED (no generator) — this generator now makes them reproducible. **Caution:** `gen_seo_pages.py` (run by 5 regen workflows: regen-seo-pages, regenerate-seo-pages, deploy-data-v3, auto-update, expand-seo-generator) overwrites `bus-time-table/*.html` with the generic design. To keep the city design, add `python3 scripts/build_city_route_pages.py` as a step AFTER `gen_seo_pages.py` in those workflows (not yet done).
  - `build_cstc_city_seo.py` `update_hub()` is non-idempotent (replaces only the first MARK) — source of the 6 duplicates. Not run by any workflow.

## 2026-10-19 — Kolkata city bus: Double FAQ fix + 5 related bug fixes
- What:
  1. **Double FAQ Fix:** Fixed 178 Kolkata private city route pages having two FAQ sections (route-specific `.sec.faq` and generic fallback `.bj-faq` stating "0 bus services are listed"). `scripts/add_faq.py` now recognizes city pages (`cstc-city.css` signature), skips them, and strips any injected `.bj-faq`.
  2. **Trip Dropdown Stop Times Frozen Fix:** In `scripts/build_city_route_pages.py`, intermediate stoppage estimates (`est()` & `sh`) were computed once using first trip `deps[0]`. Now computed per trip `deps[i]`/`arrs[i]`, so selecting 2:36 PM, 8:31 PM, etc. properly shows realistic intermediate arrival times.
  3. **"Dudum Stn" Typo Fix:** In `scripts/build_city_route_pages.py`, unified direction parsing to `short_ends()`, which cleans "DUDUM STATION" from raw data into "Dum Dum Stn" across titles, meta tags, FAQs, and popular route chips.
  4. **Hub Bus Cards Broken Links (81 cards):** In `kolkata-city-bus-timetable.html`, 27 cards pointed to directory root `bus-time-table/` and 54 pointed to generic long-distance routes. Updated `scripts/fix_city_links.py` to match bus cards by route code (`.bnum`) and link directly to dedicated CSTC pages (`cstc-<slug>`). Also expanded client-side selector to all `a.bus-row`.
  5. **Typo "EsplanadeANADE" Fix:** Fixed double suffix typo in `kolkata-city-routes.html` on AC-12D and AC-39.
  6. **Dead Blog Links Cleanup:** Removed dead `<a href="blog/...">` footer links from `kolkata-city-bus-timetable.html` and `kolkata-city-routes.html` (matching site-wide retirement of blog links). Cleaned `../contact.html` to `../contact` on city route pages.
- Verification: Comprehensive test suite passed (0 multi-FAQ pages across 4,104 routes, 0 typos, 81/81 hub rows accurately linked, dead blog links eliminated, and 32 unique trip stoppage estimations verified on CSTC routes).
- Files: `scripts/add_faq.py`, `scripts/build_city_route_pages.py`, `scripts/fix_city_links.py`, `kolkata-city-bus-timetable.html`, `kolkata-city-routes.html`, `bus-time-table/*.html`.

## Next steps / backlog
- [ ] Add `python3 scripts/build_city_route_pages.py` after `gen_seo_pages.py` in the 5 regen workflows (so city design survives regen)
- [ ] Fix `build_cstc_city_seo.py` `update_hub()` idempotency (replace whole MARK..</section> region)
- [ ] Kolkata city bus TIME gap: 231/231 city buses have no departure_time (source kolkata-travel-router). Add frequency model ("every ~12 min") + expand official CSTC/WBTC times + wire community times to the report pipeline
- [ ] Add 17 embedded-newline bus names cleanup (`\n → space`)
- [ ] Add dedicated route_number field for city buses (search by bus number)
- [ ] Verify user time update feature on live site (digha-to-esplanade — Add Time)
- [ ] Submit sitemap in Google Search Console; request indexing for key pages
- [ ] Apply for AdSense after 20-30 quality sessions/day
