# Sunfish Boat Rides Naivasha — Content & Asset Provenance Register

**Phase:** Phase 0 Deliverable  
**Date:** 31 December 2026  
**Governing Spec:** PRD v2.0 §§1, 2, 3, 13, 14.1, 18.1, 19

---

## 1. Brand, Typography & Interface Assets

| Asset ID | Asset / Family | Source & Provenance | License / Rights Status | Sunfish Action |
|---|---|---|---|---|
| **A-BRAND-01** | Approved homepage concept (`Sunfish Boat Adventures on Lake Naivasha.png`) | Owner-uploaded 31 Dec 2026 (`media_1798702940697_697669a7.jpg`) | Approved visual design guide only — **NOT** evidence of actual boats, staff, wildlife sightings, or guest reviews | Use strictly as visual composition/token guide; recreate as responsive HTML/CSS components (never rasterize mockup) |
| **A-BRAND-02** | Electric color tokens (`#131218`, `#6750E8`, `#C8F04A`, `#EEF1FF`, `#FFFFFF`, `#515266`, `#DDE1EB`, `#5138C9`, `#16734B`, `#945700`, `#B42318`) | PRD v2.0 §3 locked specification | Approved & locked | Implement as CSS custom properties in single Electric stylesheet; lock with automated token tests |
| **A-BRAND-03** | `sunfish.` + `BOAT RIDES` SVG wordmark, sun-over-waves emblem & favicons | Net-new vector creation for Sunfish Phase 1 | Original first-party vector | Author clean inline/static SVG variants (light/dark lockups, icon, favicon.ico, 32×32, 180×180 Apple touch, OG template); never carry over Nova/Vela logos |
| **A-FONT-01** | `Bricolage Grotesque` (weights 600–800) & `IBM Plex Sans` (weights 400–600) WOFF2 | SIL Open Font License 1.1 (`C:\sunfishtours\static\fonts\` has `bricolage-grotesque-600`, `ibm-plex-sans-400`, `OFL-LICENSE.txt`) | Open-source OFL 1.1 (preserve license file) | Self-host licensed WOFF2 subsets (include 600/700/800 Bricolage + 400/500/600 IBM Plex Sans); zero Google Fonts third-party network calls |
| **A-JS-01** | `htmx.min.js` (47 KB raw) & `alpine.min.js` (43.6 KB raw) | Vendored in `C:\Vela\static\js\vendor\` | BSD-2-Clause (HTMX) & MIT (Alpine) | Vendor clean pinned copies in `static/js/vendor/` with license notices preserved; zero CDN runtime calls |

---

## 2. Photography & Visual Media Register (See `MEDIA_AUDIT.csv` for File-Level Diagnostics)

| Asset Class | Source Location Inspected | Provenance & Rights Status | Sunfish Reuse Decision |
|---|---|---|---|
| **Owner Lake Naivasha scenery & wildlife set (20 keys)** | `C:\Vela\static\images\lake\` (`manifest.json`: *"Supplied by site owner in redesign request, 29 October 2026"*) | First-party owner-supplied real Lake Naivasha photos (hippos, fish eagles, pelicans, zebras, giraffes, waterbuck, wildebeest, sunset, shoreline, jetty, open-water ride, family in life jackets). **Pending explicit owner confirmation** that Sunfish Boat Rides Naivasha has rights to reuse these first-party lake photos and consent for any identifiable guests. | **HOLD PENDING OWNER CONFIRMATION.** If approved, regenerate art-directed landscape (`16:9` hero, `4:3` cards, `16:10` editorial) and mobile (`4:5`) AVIF/WebP variants—fixing Vela's portrait-hero & oversized-file defects. |
| **Vela `collection/` set (22 keys)** | `C:\Vela\static\images\collection\` | Unverified separate provenance (`manifest.json` has alt text only, no source/SHA/rights record) | **DO NOT REUSE** unless owner provides original rights & guest-consent verification |
| **Fresh Sunfish boat & captain shoot (Peter & James)** | *Not yet supplied* | **REQUIRED BEFORE LAUNCH** | Owner to supply authentic Lake Naivasha Sunfish boat hero photo, Captain Peter portrait, Captain James portrait, and boarding/life-jacket photos with explicit rights/consent |
| **Nova branded images (`hero_nova.*`, `nova-logo.*`, `captain_family.*`, `captain-aizo*`, `captain-josphat*`)** | `C:\nova\static\images\` & `C:\nova\media\` | Belongs strictly to Nova Boat Rides Naivasha | **PROHIBITED** — excluded & blocked by CI leak gate |
| **Vela branded images (`vela-*.svg/png`, `captain-peninah.*`, `captain-kennedy.*`)** | `C:\Vela\static\images\` & `C:\Vela\media\` | Belongs strictly to Vela Boat Rides Naivasha | **PROHIBITED** — excluded & blocked by CI leak gate |

---

## 3. People, Editorial & Knowledge Content Register

### 3.1 Sunfish Captains (Owner Confirmed Names: Peter & James)
| Record | Status | Confirmed Facts | Pending Owner Verification Before Publishing |
|---|---|---|---|
| **Captain Peter** | `DRAFT` (seeded as draft) | Name (`Peter`) confirmed by owner 31 Dec 2026 | Full public display name, role title, authorized portrait + consent, verified bio/years on lake, languages, KMA/safety credential evidence (only if published), assigned experiences |
| **Captain James** | `DRAFT` (seeded as draft) | Name (`James`) confirmed by owner 31 Dec 2026 | Full public display name, role title, authorized portrait + consent, verified bio/years on lake, languages, KMA/safety credential evidence (only if published), assigned experiences |

*Prohibited:* Captain Aizo Gateru, Captain Josphat Muriuki (Nova), Captain Peninah, and Captain Kennedy (Vela) must NEVER appear anywhere in Sunfish code, seeds, templates, or tests.

### 3.2 Initial Captain's Journal Launch Plan (8–12 Original Guides — PRD §13)
Zero articles will be copied or paraphrased from Nova's 30 guides or Vela's 338 guides. Sunfish will publish **10 original, answer-first, fact-checked guides** (8–12 target) only after operational review:

| # | Proposed Sunfish Guide Slug | Cluster | Primary Reader Question | Conversion Link | Author / Review Rule |
|---|---|---|---|---|---|
| 1 | `lake-naivasha-boat-ride-prices-guide` | Price & planning | Per-boat vs per-person pricing, family cost breakdown & separated external fees | `/prices/` + Estimator | Sunfish Editorial (dated tariff evidence) |
| 2 | `crescent-island-boat-transfer-and-walking-safari` | Crescent Island | How boat return transfers work, sanctuary entry, waiting & safe return timing | `/crescent-island/` + S03/S04 | Sunfish Editorial + Captain review |
| 3 | `best-time-for-a-lake-naivasha-boat-ride` | Time of day | Morning calm vs midday island walks vs sunset light & afternoon wind patterns | `/experiences/` + S05/S06 | Captain-reviewed field guide |
| 4 | `lake-naivasha-wildlife-hippos-and-birdwatching` | Wildlife | Responsible hippo viewing distances, fish eagles, waterbirds (no sighting guarantees) | S02 + S10/S11 | Captain-reviewed field guide |
| 5 | `getting-to-lake-naivasha-from-nairobi-boat-launch` | Travel logistics | Road routes from Nairobi, arrival timing, meeting point & hotel pickup guidance | `/hotel-pickup/` + S14 | Sunfish Operations verified |
| 6 | `private-vs-shared-boat-rides-lake-naivasha` | Occasion planning | When a private boat beats per-person seats for couples, families & small groups | `/prices/` + S01/S07 | Sunfish Editorial |
| 7 | `family-boat-rides-lake-naivasha-safety-guide` | Occasion planning | Child life jackets, boat stability, duration choices & what to pack for kids | S08 | Sunfish Operations verified |
| 8 | `lake-naivasha-photography-and-sunrise-light` | Wildlife / Occasion | Gear limits, seating, golden-hour light & calm-water bird photography | S05 + S10/S11 | Captain-reviewed field guide |
| 9 | `lake-naivasha-weather-safety-and-cancellation-guide` | Local expertise | Afternoon squalls, mandatory life jackets, weather rescheduling & lake water levels | `/booking-policy/` + `/faqs/` | Sunfish Operations verified |
| 10 | `planning-a-group-or-agency-boat-charter-naivasha` | Occasion / B2B | Multi-boat coordination, waiting limits, separate park fees & net quote process | `/travel-agency-partnerships/` + S12 | Sunfish Operations verified |

### 3.3 Hotel Pickup Directory Candidates (Deduplicated from Nova 6 + Vela 13)
All 13 deduplicated Lake Naivasha lakeside properties observed in source references (e.g., Lake Naivasha Sopa Resort, Enashipai Resort & Spa, Lake Naivasha Resort, Sawela Lodges, Lake Naivasha Simba Lodge, Naivasha Kongoni Lodge, Lake Naivasha Country Club, Lake Naivasha Crescent Camp, Muthu Lake Naivasha Country Club [alias check vs Country Club!], Elsamere Conservation Centre, Chui Lodge, Kiboko Luxury Camp, Great Rift Valley Lodge) will be imported strictly as **`status=UNKNOWN`, `marketing_permission=False`, `public_page_enabled=False`** until Sunfish operations confirms actual boarding access, aliases, supplements, and marketing permission.

### 3.4 Strictly Prohibited Source Content (Blocked by Automated CI Leakage Gate)
- All Nova/Vela/Salambo/Sunfish Tours phone numbers, WhatsApp links, emails, domains, analytics IDs (`G-*`), and GBP URLs.
- All real customer enquiries (`BookingLead` rows), historical quotes, guest testimonials, and review ratings from Nova or Vela.
- All Nova/Vela CSS themes, brand logos, captain profiles, and bulk-seeded journal articles.
