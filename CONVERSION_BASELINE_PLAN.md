# Sunfish Boat Rides Naivasha — Conversion Baseline & Pilot Protocol

**Phase:** Phase 0 Deliverable  
**Date:** 31 December 2026  
**Governing Spec:** PRD v2.0 §§0, 7, 14.2, 14.3, 14.4, 18.1 (CV01–CV05, CONV01, B2B10)

---

## 1. Non-Negotiable Baseline Integrity Rules

1. **Zero inherited baseline:** At launch, Sunfish Boat Rides Naivasha has **no** verified live SEO, traffic, conversion, response-time, lab-score, or revenue baseline.
2. **Never import Nova or Vela metrics:** Any reported Nova or Vela search traction, enquiry volumes, conversion rates, or Website Grader scores (e.g., Vela's 29 Dec 94/100 score or 29 Dec agency enquiry) are historical reference context only—never Sunfish baselines, targets, or proof of uplift.
3. **No premature uplift claims:** Sunfish must not claim conversion or revenue improvement before establishing its own post-launch cohort and completing an owner-approved controlled evaluation.
4. **Native direct WhatsApp is the rollback control:** No visual effect, guided planner step, agency composer, lead-capture gate, cookie/analytics consent prompt, or backend API dependency may ever delay or block one-tap native WhatsApp contact.

---

## 2. Phase 0–5 Pre-Launch Staging Benchmark Protocol (Control vs Enhanced)

Before public launch, measure repeatable high-intent journeys on the isolated Sunfish staging environment across mobile (`360px` / `390px` throttled 4G + slow Android CPU 4×) and desktop (`1440px`), comparing **Control (Lean Static + Native Direct WhatsApp)** against **Enhanced (Static + Optional Guided Planner + Selective Motion)**:

| Benchmark Task | Required Control Standard | Enhanced Variant Acceptance Gate |
|---|---|---|
| **T1 — Hero to WhatsApp chat** | 1 deliberate tap from initial SSR paint (`<= 2.5s` LCP); opens verified Sunfish `wa.me` with safe context; 0 form fields, 0 modals, 0 analytics wait | Must require **0 additional taps** and **no statistically worse time-to-tap**; works identically with JS disabled and analytics blocked |
| **T2 — Experience detail to price + WhatsApp** | Clear rate basis (per boat / per person / quote), separated third-party fee, 1-tap contextual WhatsApp carrying tour/option slug | Must preserve exact option/party context; no layout shift (`CLS <= 0.1`); stale HTMX responses discarded cleanly |
| **T3 — Optional 3-step guided planner** | Direct WhatsApp escape visible on Step 1, Step 2, and Step 3; no phone/email required to open WhatsApp | Completing 3 steps <= 45 seconds on mobile; Back/reload retains safe selections; backend failure still leaves native WhatsApp clickable without fabricated `SF-` reference |
| **T4 — Explicit web enquiry submission** | Reachable contact required ONLY here; atomic commit returns genuine `SF-XXXXX` reference; double-tap returns same reference | 0 duplicate leads on double-tap/reload/retry; changed payload with same key returns HTTP 409 recovery path |
| **T5 — B2B agency quote-only enquiry** | 1-tap agency quote-only WhatsApp on `/travel-agency-partnerships/`; zero added taps or script weight on consumer routes | Optional agency composer defaults to *"Request quotation — no boat reserved"* (`QUOTE_ONLY` + `NO_HOLD`); consumer task timings unchanged |
| **T6 — Failure-mode resilience** | JS off, `/estimate/` 500 error, outbox SMTP down, analytics blocked, slow 3G | Native direct WhatsApp, call link, and SSR pricing tables remain 100% functional |

*Decision rule:* Any motion pillar or UI enhancement that increases mobile contact task time, introduces layout shift, or degrades LCP/INP beyond budget is disabled via `FF_PREMIUM_MOTION` before launch.

---

## 3. Measurement & Event Taxonomy Contract

All events flow through one deduplicated first-party dispatch layer (`sunfishAnalytics.dispatch(eventName, payload)`). **PII prohibition:** never transmit phone numbers, emails, guest names, agency names, confidential net tariffs, or free-text notes to analytics or third-party scripts.

| Event Name | Trigger & Source of Truth | Distinct From |
|---|---|---|
| `page_view` | Initial page load (single dispatch per URL, never duplicated on HTMX fragment swaps) | — |
| `experience_selected` | Selecting a tour card or option (opaque `experience_code`, `option_code`) | — |
| `estimate_started` / `estimate_completed` / `estimate_partial` | Server-side `/estimate/` response status (`COMPLETE` vs `PARTIAL`/`QUOTE_REQUIRED`) | Never treated as quote issued |
| `whatsapp_direct_clicked` / `whatsapp_guided_clicked` / `agency_whatsapp_clicked` | Click/open attempt on native `wa.me` link (non-blocking beacon; link navigates immediately) | **NOT** an inbound message, qualified lead, or booking |
| `phone_clicked` | Click on `tel:` link | **NOT** a verified call/booking |
| `enquiry_submitted` | **Server-side only** after atomic DB commit of a new `Enquiry` (1 event per unique `SF-XXXXX` reference; replays suppressed) | **NOT** a confirmed booking |
| `enquiry_inbound_verified` | **Backend authoritative:** Staff logs genuine inbound WhatsApp/call or official P2 webhook verifies inbound | Deduplicated from link clicks |
| `first_meaningful_reply_sent` | **Backend authoritative:** Human substantive reply recorded (excludes automated greetings & internal alerts) | Excludes auto-responders |
| `quote_created` / `quote_issued` / `quote_accepted` | **Backend authoritative:** `QuoteRevision` lifecycle transitions | Creating/issuing quote allocates **0** inventory |
| `no_hold_recorded` | **Backend authoritative:** `intent=QUOTE_ONLY` / `hold_permission=DENIED` logged | Blocks hold/confirmation |
| `reservation_confirmed` | **Backend authoritative:** Atomic commit after explicit booking consent + accepted quote + ops/capacity check | Distinct from quote & click |
| `payment_verified` | **Backend authoritative (P1):** Verified provider callback or reconciled receipt (at most 1 purchase event per settled payment) | Separate from booking & third-party sanctuary fees |
| `trip_completed` / `reservation_cancelled` | **Backend authoritative:** Operational completion or cancellation with required structured reason | — |

---

## 4. Post-Launch Baseline Cohort & Controlled Pilot Plan

### Stage 1: Authorized Launch & Clean Baseline Observation (~14–30 Days, Longer if Traffic Is Sparse)
- Run with verified static Electric site, native direct WhatsApp control, and approved P0 scope.
- Capture: eligible sessions (by device, landing page, UTM/source, unknown cleanly labeled `unknown`), verified inbound & qualified unique conversations, median/p90 time to first meaningful human reply, median/p90 time to complete quote, unanswered/overdue queue, confirmed distinct bookings, completed trips, settled operator revenue (KES/USD separated; third-party sanctuary fees excluded), and verified loss/cancellation reasons.
- Document confounding factors: seasonal dates (holidays/weekends), staffing coverage, tariff updates, ad campaigns, and Search Console indexing ramp.
- **No significance claims on low volume:** Report raw counts, denominators, confidence limitations, and unknowns honestly in `RELEASE_METRICS.md`.

### Stage 2: Controlled Feature Rollout (Owner-Approved Written Gate at Each Step)
- **Step A (5–10% exposure or comparable controlled cohort):** Enable candidate enhancement flag (`FF_GUIDED_PLANNER`, `FF_PREMIUM_MOTION`, or `FF_B2B_AGENCY_PAGE` independently). Never remove direct WhatsApp in any variant.
- **Step B (25% -> 50% -> 100%):** Advance only after minimum owner-agreed sample size is reached, no guardrail breaches occur, and response SLA holds.
- **Illustrative commercial ambition (not a promise):** Meaningful measurable improvement in qualified conversation rate or confirmed booking conversion (e.g., 10–20% relative after baseline) with zero degradation in response quality or revenue accuracy.

---

## 5. Primary KPIs, Leading Indicators & Automatic Stop/Rollback Triggers

| Category | Metric Definition (Authoritative Unit) |
|---|---|
| **Primary Commercial KPI** | Confirmed distinct bookings ÷ eligible sessions (unit = booking, not headcount); fallback when session attribution is incomplete: verified qualified leads -> confirmed bookings. |
| **Qualified Conversation KPI** | Unique deduplicated genuine inbound enquiries with trip intent (excluding spam and click-only events). |
| **Service Quality KPI** | Median & p90 time to first meaningful human reply; median & p90 time to complete quote; overdue unanswered queue count; verified lost reasons. |
| **Revenue & Pipeline KPI** | Tracked strictly separately: (a) Active operator pipeline = latest active issued quote operator subtotal per unique open lead (never sum revisions; exclude third-party sanctuary fees); (b) Confirmed operator booking value; (c) Verified received/settled operator revenue net of refunds, separated by currency. |
| **Leading Indicators** | Hero/mobile CTA visibility on first paint, time/taps to WhatsApp, `/estimate/` p95 latency, form validation error rate, lab/field Core Web Vitals (`LCP <= 2.5s`, `INP <= 200ms`, `CLS <= 0.1`), fallback rate. |

### Immediate Stop & Rollback Triggers
Immediately disable the offending feature flag and revert to the native-contact control if ANY of the following occur:
1. Broken contact link, wrong phone/WhatsApp number, or mobile CTA obscured/unclickable.
2. Incorrect price calculation, mixed-currency addition, expired tariff shown as final, or leaked confidential partner rate.
3. Any `QUOTE_ONLY` / `NO_HOLD` enquiry debits capacity, emits a voucher/deposit request, or appears in booked/paid revenue.
4. Duplicate leads, duplicate outbox alerts, lost submissions, or duplicate payment events.
5. Security, PII exposure, accessibility blocker, or SEO indexation/canonical regression.
6. Sustained speed decline impairing booking (`LCP > 3.5s` mobile or estimator timeout) or credible decline in qualified leads / confirmed bookings / human response SLA.

*Rollback data safety:* UI/flag rollbacks never run destructive migrations and always preserve every committed `Enquiry`, `QuoteRevision`, `ReservationHold`, and `PaymentRecord`.
