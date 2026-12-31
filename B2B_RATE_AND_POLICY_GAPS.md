# Sunfish Boat Rides Naivasha — Owner Decisions, 2027 Tariff & B2B Policy Gaps

**Phase:** Phase 0 Deliverable (Mandatory Owner Sign-Off Register)  
**Date:** 31 December 2026  
**Governing Spec:** PRD v2.0 §§0, 5.1, 6, 6.1, 6.2, 7.1, 8, 9, 15, 19

> **Strict Governance Rule:** Nothing listed as `OPEN — OWNER CONFIRMATION REQUIRED` below may be invented, extrapolated from 2026 Nova/Vela schedules, or published as confirmed Sunfish inventory. Unverified items remain `DRAFT` or `QUOTE_REQUIRED` / *"to be confirmed"* until signed off in writing by the product owner.

---

## 1. Confirmed vs Open Brand & Operational Identity Gaps

| Gap ID | Category | Current Status | Needed From Product Owner | Impact if Unresolved |
|---|---|---|---|---|
| **G01** | Official business name & design system | **CONFIRMED** (`Sunfish Boat Rides Naivasha`, Electric tokens & approved homepage concept) | None (locked) | — |
| **G02** | Named Captains | **PARTIALLY CONFIRMED** (**Captain Peter** and **Captain James** supplied 31 Dec 2026) | Full public display names (e.g., Captain Peter M.), authorized high-res portraits with written consent, roles, languages spoken, years on lake, verified KMA/coxswain certification references (if publishing credentials), and written review consent for any first-person journal articles | Captain profiles stay `DRAFT` (or minimal name-only pending verification); no credentials or first-person quotes published without evidence |
| **G03** | Production domain & email | **OPEN** | Confirmed canonical HTTPS domain (e.g., `www.sunfishboatridesnaivasha.co.ke`), official reservations email, and legal/trading entity name (if applicable) | Production startup gate blocks deployment |
| **G04** | Verified Sunfish phone & WhatsApp | **OPEN** | Dedicated Sunfish E.164 phone number and WhatsApp Business number (must NOT reuse Nova `+254701215295`, Vela `+254743246291`, or Sunfish Tours number automatically) | Direct WhatsApp & call CTAs cannot go live |
| **G05** | Launch base & directions | **OPEN** | Exact primary boarding jetty / launch point name, driving directions, Google Maps pin link, coordinates (only if verified), and parking/briefing details | Meeting point must display *"Confirmed directly on enquiry"* |
| **G06** | Operating & staffed SLA hours | **OPEN** | Daily boat departure hours (EAT), latest safe departure time, staffed human response window, and approved pilot SLA (e.g., `<= 5 min` useful reply OR `<= 5 min` ack + `<= 15 min` useful human reply) + after-hours expectation | Cannot publish response-time promise; SLA escalations use internal pilot defaults only |
| **G07** | Social & GBP profiles | **OPEN** | Confirmed live Sunfish social URLs (Instagram/Facebook/TikTok) and eligibility decision for independent Google Business Profile | Omit `sameAs` links and social icons for unverified profiles |
| **G08** | Legal & booking policies | **OPEN** | Owner-approved Privacy Notice, Terms, Weather/Cancellation Policy, child/life-jacket policy, and data retention rules | Legal routes remain draft placeholders; blocks launch |
| **G09** | Hosting, PostgreSQL & analytics | **OPEN** | Selected host (supporting PostgreSQL, HTTPS, background worker/cron, encrypted daily backups, RPO/RTO target confirmation) and independent Sunfish GA4/Search Console choice | Staging/production runbook remains pending host confirmation |

---

## 2. 2027 Tariff & External Attraction Fee Gaps (Urgent — 2026 Cliff on 1 Jan 2027)

Phase 0 inspection of both Nova and Vela databases proved that **every verified 2026 Crescent Island tariff expires on `2026-12-31`**, and Vela's DB also contains conflicting KWS Hell's Gate schedules (`USD 26` vs `USD 50` non-resident).

| Gap ID | Tariff / Fee Item | Observed 2026 Source Context (DO NOT PUBLISH AS SUNFISH) | Required 2027 Owner Confirmation | Sunfish Engine Behavior Until Confirmed |
|---|---|---|---|---|
| **T01** | Sunfish launch catalogue (S01–S15) | Nova has 8 published; Vela has 10 published core + 20 concept | Confirm exact Sunfish launch experiences, private vs shared modes, durations (min/max), and per-vessel passenger & photo-gear capacities | All candidates remain `DRAFT` |
| **T02** | 2027 Sunfish public retail rates (KES & USD) | Nova/Vela 2026 rates vary (e.g., KES 2,500 pp, KES 4,500–8,000 per boat) | Approved 2027 retail tariffs by option, unit (`PER_BOAT`/`PER_PERSON`/`PER_PARTY`), currency (`KES` and/or explicit `USD`—never assumed parity), child age bands, and effective dates | Options show *"Request a quote"* (`QUOTE_REQUIRED`) |
| **T03** | 2027 Crescent Island Game Sanctuary entry fees | 2026 source schedules: Citizen KES 800/400, Resident KES 1,100/550, Non-Resident USD 33/16 (`effective_until=2026-12-31`) | Official 2027 Crescent Island tariff schedule URL/evidence, child age bands (e.g., 5–15), opening/last-entry/boarding times, and payee confirmation | Estimator returns `PARTIAL` with known boat subtotal + *"Island admission to be confirmed"* |
| **T04** | 2027 Hell's Gate National Park (KWS) fees & partner ground logistics | Conflicting 2026 source rows (`USD 26` vs `USD 50` NR; `KES 300` vs `KES 500/675` citizen/resident) | Official 2027 KWS conservation tariff (Citizen, EA Citizen, Resident, African Citizen, Non-Resident, Student), cycling/guide/vehicle partner approval | S13 remains `DRAFT` or `PARTIAL`/`QUOTE_REQUIRED` |
| **T05** | Nairobi road transfer & local pickup supplements | Source vehicles excluded from base boat rate | Approved partner vehicle transfer pricing or explicit quote-only confirmation; hotel-by-hotel `PickupOffering` status (`UNKNOWN` / `MEET_AT_LAUNCH` / `DIRECT_JETTY_ON_REQUEST`) & positioning fees | Every hotel defaults to `UNKNOWN` (*"Arrangement requires confirmation"*); road transport always `QUOTE_REQUIRED` |
| **T06** | FX conversion policy (if optional indicative conversion enabled) | Vela uses expiring `FXRate` table | Confirm whether to display dual-currency subtotals only (recommended default) or enable sourced expiring indicative FX conversions | Dual-currency separate subtotals strictly enforced; never sum KES + USD |

---

## 3. B2B Travel Agency, Private Combined Itinerary & Policy Gaps (PRD §§5.1, 6.1, 6.2, 7.1)

Release of `/travel-agency-partnerships/` and live B2B quotations is gated on verifying these exact supplier facts:

| Gap ID | B2B / Operational Question | Why It Matters (Lesson from §6.2 Historical Vela Case) | Required Owner Decision |
|---|---|---|---|
| **B01** | Direct supplier scope vs third-party contracted services | Public B2B page must clearly separate Sunfish-operated boats from third-party sanctuary/park/vehicle services; no unverified affiliation claims | Confirm exact Sunfish-owned/operated fleet capabilities, vessel count/capacity, life-jacket sizing (adult/child), and marine licensing/insurance evidence |
| **B02** | Net agency tariff & exception authority | Public retail rates remain authoritative; net agency rates must be separately authorized, confidential, and never overwrite retail | Confirm whether Sunfish offers standard net agency rates or quote-on-request only; define who may approve net-rate exceptions (Operations Manager role) |
| **B03** | Combined Crescent Island timing & waiting limits | Must state boating minutes (including/excluding transfer legs), included walk/waiting minutes, elapsed trip time, and waiting cap | Confirm approved minutes for S03 (transfer + wait) and S04 (scenic cruise + official landing + walk/wait + same-jetty return) |
| **B04** | **Overtime policy, trigger, rate & rounding** | **Explicit gap in §6.2 historical Vela case** (agency asked about overtime; reply omitted rate) | Confirm exact overtime trigger (e.g., after included wait window), billing unit (per 30 min / per hour), amount & currency, rounding rule, and who authorizes overtime. *Until confirmed, quote desk MUST mark Overtime as `PENDING — TO BE CONFIRMED`, never free.* |
| **B05** | Statutory taxes, jetty/landing fees & guide arrangements | Agencies require certainty on VAT/tourism levy, public/private jetty fees, sanctuary landing permission, and whether a Crescent Island walking guide is included, paid directly, or optional tip | Confirm exact tax/jetty status with evidence, sanctuary landing rules, and official walking-guide arrangement (included vs sanctuary-assigned vs optional tip) |
| **B06** | Quote validity period & payment/settlement terms | Quote validity is strictly separate from any boat hold; agencies need clarity on payer (agency vs traveller) and settlement methods (M-Pesa/bank/cash on arrival) | Confirm standard quote validity (e.g., 7 days / subject to tariff expiry), accepted B2B settlement methods, and weather/cancellation terms for agency bookings |
| **B07** | Captain languages & private-charter standards | Agencies frequently request English/Swahili/French/German-speaking captains | Confirm actual verified languages spoken by Captain Peter, Captain James, and any additional crew |
| **B08** | P1/P2 scope authorization | P1 partner workspace/PDF links, P1 capacity holds, P1 M-Pesa deposits, and P2 Syntra WhatsApp Business require separate written authorization | Confirm launch strictly at P0 (manual quote desk + agency classification + feature flags OFF for P1/P2) |

---

## 4. Mandatory Synthetic Regression Fixture (§6.2 Reference — NEVER Live Inventory)

To prevent commercial regression, Sunfish's automated test suite will include a **sanitized, synthetic, fictional-date** regression test modeling the exact commercial semantics of the 29 December 2026 historical Vela agency scenario (without copying any real agency name, customer record, or live quote):

| Fixture Attribute | Synthetic Test Value | Mandatory Assertion (Gate `B2B02` & `B2B04`) |
|---|---|---|
| Party & itinerary | 3 non-resident adults; private scenic cruise + official Crescent Island landing/walk + same-jetty return (fictional future test date) | Whole-boat net quote **KES 8,000** (NOT multiplied by 3) |
| External sanctuary admission | USD 33 × 3 = **USD 99** paid separately at sanctuary | Strictly separate currencies (`KES 8,000` operator + `USD 99` sanctuary); zero mixed-currency sum |
| Duration & time | 60 min boating + 120 min included walk/wait (~180 min elapsed), candidate `11:00 EAT` | Candidate time labeled unconfirmed; no availability guarantee |
| Overtime, taxes, jetty, guide | Overtime unapproved -> `PENDING` | Quote desk explicitly flags Overtime as pending (never assumed free); cannot mark "all-inclusive" while pending |
| Intent & hold guard | `intent=QUOTE_ONLY`, `hold_permission=DENIED` ("do not reserve or hold until guests decide") | **0 capacity debited**, **0 reservation/voucher/deposit prompt**, **KES 8,000 potential operator pipeline only**, **USD 99 excluded from operator pipeline**, **0 bookings, 0 earned revenue** |
| Attribution | No website session / UTM evidence | Reported as `UNKNOWN` (never guessed as website-sourced) |
