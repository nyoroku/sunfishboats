# Sunfish Boat Rides Naivasha — Target System Architecture

**Document status:** Phase 0 Deliverable (Pre-Implementation Blueprint)  
**Date:** 31 December 2026  
**Target repository:** `sunfish-boat-rides-naivasha` (fresh independent Git repo, created only after Phase 0 owner approval)  
**Stack:** Django 6.x (pinned) · Server-Rendered Templates · HTMX · Alpine.js · Custom Electric CSS / Tailwind Tokens · PostgreSQL · WhiteNoise · Gunicorn · Outbox/Scheduler Worker

---

## 1. Architectural Principles

1. **Conversion-first progressive enhancement:** Every core flow (browsing experiences, reading prices, tapping direct WhatsApp, running `/prices/` comparison, submitting an enquiry) renders complete HTML on initial SSR and works with JavaScript disabled.
2. **Modular monolith, zero duplication:** One pricing engine, one canonical URL & JSON-LD graph builder, one business identity provider, one five-layer booking state machine, and one responsive media pipeline.
3. **Complete isolation from Nova, Vela, and Sunfish Tours:** Independent repository, PostgreSQL database, media storage, worker process, domain, WhatsApp/phone identity, Search Console property, and analytics container. Zero shared tables, secrets, or cross-brand mutations.
4. **Honest operational truth:** No fake live availability, no unverified 2027 tariffs treated as final, no mixed-currency totals, no hidden holds, no auto-sent guest messages, and no fabricated references.
5. **Feature-flagged risk isolation:** Optional guided 3-step planner, selective motion (7 pillars), B2B agency composer, P1 capacity/holds, P1 payments, and P2 Syntra are independently toggleable via server-side flags without affecting the fast native-WhatsApp control path.

---

## 2. Repository & Application Layout

```text
sunfish-boat-rides-naivasha/
├── config/
│   ├── settings/
│   │   ├── base.py          # Core pinned settings, security defaults, feature flags
│   │   ├── dev.py           # Local PostgreSQL/isolated dev settings
│   │   ├── staging.py       # Authenticated staging, ALLOW_INDEXING=False enforced
│   │   └── prod.py          # Strict ALLOWED_HOSTS, HSTS, startup BusinessProfile check
│   ├── urls.py              # Single canonical URL map + health endpoints
│   └── wsgi.py
├── apps/
│   ├── core/                # BusinessProfile, LaunchPoint, FeatureFlag, AuditEvent, ConsentRecord,
│   │                        # SecurityHeadersMiddleware, canonical URL builder, Electric home/static views
│   ├── catalogue/           # Experience, ExperienceOption, Inclusion/Exclusion, ItineraryStep,
│   │                        # ExperienceFAQ, ExperienceMedia, PickupOffering, GBPService/Scorecard
│   ├── pricing/             # Tariff, RateBand, FeeComponent, FXRate, EstimateSnapshot,
│   │                        # PricingService (SINGLE authoritative engine for B2C + B2B)
│   ├── bookings/            # WebsiteIntent, Enquiry, EnquiryActivity, QuoteRevision, QuoteLine,
│   │                        # FollowUpTask, ReservationHold (P1-gated), PaymentRecord (P1-gated),
│   │                        # OutboxEvent, DeliveryAttempt, state_machine.py, staff inbox & quote desk
│   ├── partners/            # PartnerOrganization, PartnerContact (restricted RBAC), agency landing & composer
│   ├── editorial/           # Captain (Peter & James), EditorialArticle, ArticleSource, FAQ, ReviewSnapshot
│   ├── seo/                 # Single JSON-LD @graph builder, sitemaps, robots.txt, RedirectMiddleware,
│   │                        # read-only machine endpoints (index.json, *.md), Things to do readiness export
│   └── syntra/              # Optional P2 feature-flagged read-only/draft adapter (disabled by default)
├── templates/               # Electric UI component templates & HTMX partials
├── static/
│   ├── css/                 # Single clean Electric CSS system (<= 35 KB raw / <= 12 KB gzip)
│   ├── js/                  # Vendored htmx.min.js + alpine.min.js + lean sunfish.js + optional motion.js (<= 25 KB gz)
│   ├── fonts/               # Self-hosted Bricolage Grotesque & IBM Plex Sans WOFF2 + OFL license
│   └── images/              # SVG logo/emblem/favicons + responsive AVIF/WebP manifest assets
├── tests/                   # Unit, integration, acceptance (A01–A15, CV01–CV05, B2B01–B2B12), leak gate
├── docs/                    # ARCHITECTURE.md, DESIGN.md, RUNBOOK.md, DECISIONS.md, TEST_REPORT.md, etc.
└── requirements/            # base.txt, dev.txt, prod.txt (all pinned with hashes/versions)
```

---

## 3. Data Model & Domain Contracts

### 3.1 Core Identity & Governance (`apps/core`)
- **`BusinessProfile` (Singleton):** Exact public name `Sunfish Boat Rides Naivasha`, legal/trading name, canonical domain, E.164 phone, `wa.me` digits, contact email, staffed response hours, departure hours, meeting point, verified social URLs, policy versions, and `verified_at`. **Production startup gate:** refuses to boot/publish if mandatory identity fields (domain, phone, WhatsApp, email, launch point) are unset or contain any sister-brand signature.
- **`LaunchPoint`:** Name, directions summary, Google Maps link (never blocking map embed on page load), optional coordinates, status (`ACTIVE`/`TEMPORARILY_UNAVAILABLE`), `verified_at`.
- **`ConsentRecord`:** `purpose`, `policy_version`, `granted`, `recorded_at`, `source_channel`, `subject_ref` (minimal necessary data; marketing opt-in strictly separate from transactional enquiry permission).
- **`AuditEvent`:** Immutable append-only log (`actor`, `role`, `model_name`, `object_id`, `action`, `before_json`, `after_json`, `reason`, `request_id`, `created_at`). Required on price edits, policy edits, publication changes, quote issuances, no-hold overrides, and reservation state changes.

### 3.2 Experience Catalogue & Pickup (`apps/catalogue`)
- **`Experience`:** `uuid`, `code` (`S01`–`S15`), unique active `slug`, `title`, `category` (`wildlife`, `crescent-island`, `sunrise-sunset`, `private-family`, `birding-photography`, `groups-day-trips`), `status` (`DRAFT`, `FACT_CHECK`, `READY`, `PUBLISHED`, `PAUSED`, `ARCHIVED`), `duration_min_minutes`, `duration_max_minutes`, `duration_confirmed`, `capacity_confirmed`, `direct_answer`, `route_narrative`, `wildlife_note` (no sighting guarantees), `meeting_instructions`, `accessibility_notes`, `weather_policy`, `cancellation_policy`, `reviewer`, `last_reviewed_at`.
- **`ExperienceOption`:** `experience`, `code`, `name`, `mode` (`SHARED`, `PRIVATE`, `GROUP`), `pricing_unit` (`PER_PERSON`, `PER_BOAT`, `PER_PARTY`), `min_guests`, `max_guests`, `equipment_max_guests`, `boating_minutes`, `walking_minutes`, `waiting_minutes`, `waiting_limit_minutes`, `overtime_policy_status` (`VERIFIED`/`PENDING`), `overtime_rate_amount`, `overtime_rate_currency`, `overtime_billing_unit`, `boarding_return_same_jetty`, `quote_only`, `status` (`DRAFT`/`APPROVED`/`RETIRED`).
- **`PickupOffering`:** Deduplicated hotel/launch names + `aliases`, `status` (`UNKNOWN`, `MEET_AT_LAUNCH`, `DIRECT_JETTY_ON_REQUEST`, `TEMPORARILY_UNAVAILABLE`), `instructions`, `supplement_amount`, `supplement_currency`, `access_terms`, `travel_minutes_min/max`, `marketing_permission`, `public_page_enabled`, `last_reviewed_at`. *Rule:* `UNKNOWN` never implies pickup available; `public_page_enabled` requires `marketing_permission=True`.

### 3.3 Single Authoritative Pricing Engine (`apps/pricing`)
- **`Tariff`:** `option`, `channel` (`PUBLIC_RETAIL`, `NET_AGENCY`), `partner_org` (nullable, strictly scoped if custom), `pricing_unit`, `currency` (`KES`/`USD`), `amount` (`Decimal`), `child_amount`, `min_guests`, `max_guests`, `effective_from`, `effective_until`, `approval_status` (`DRAFT`, `APPROVED`, `RETIRED`), `source_evidence`, `approved_by`, `approved_at`. **DB constraint + model clean:** rejects overlapping active approved tariffs for the same `(option, channel, partner_org, currency, audience_band)` date interval.
- **`FeeComponent`:** `stable_key` (e.g., `crescent_island_entry`, `hells_gate_entry`, `hotel_positioning`), `recipient` (`SUNFISH`, `CRESCENT_ISLAND_SANCTUARY`, `KWS`, `PARTNER_OPERATOR`), `payer` (`TRAVELLER`, `AGENCY`, `OPERATOR`), `included_in_boat_rate` (bool), `mandatory` (bool), `visitor_category` (`CITIZEN`, `EA_CITIZEN`, `RESIDENT`, `AFRICAN_CITIZEN`, `NON_RESIDENT`, `STUDENT`, `ALL`), `adult_amount`, `child_amount`, `student_amount`, `currency`, `effective_from`, `effective_until`, `source_url`, `last_verified_at`, `approval_status`. **Rule:** Deduplicated strictly by `stable_key`; never double-charged; expired or missing mandatory fees prevent `COMPLETE`.
- **`FXRate`:** `base_currency`, `quote_currency`, `rate` (`Decimal`), `source`, `captured_at`, `expires_at`, `is_active`. Stale rates are rejected; conversions are always marked indicative.
- **`EstimateSnapshot` (Immutable):** `uuid`, `pricing_version`, `inputs_json`, `tariff_ids`, `fee_ids`, `status` (`COMPLETE`, `PARTIAL`, `QUOTE_REQUIRED`, `INVALID`), `lines_json`, `subtotals_by_recipient_currency`, `warnings_json`, `missing_items_json`, `expires_at`, `created_at`.

**Calculation Sequence (`PricingService.evaluate`):**
1. Validate active option, local `Africa/Nairobi` travel date, passenger counts (all riders including infants count toward vessel capacity), and departure window cutoffs.
2. Select exactly one approved effective tariff for date/channel/currency; missing/expired/overlapping -> `QUOTE_REQUIRED` or `PARTIAL`.
3. Deduplicate mandatory & optional `FeeComponent` items by `stable_key`; separate operator vs external recipients and currencies.
4. Quantize decimal subtotals per `(recipient, currency)` using `ROUND_HALF_UP` to currency precision (`0.01`). Never sum mixed currencies into a single fabricated number.
5. Persist immutable `EstimateSnapshot` when attached to an enquiry or quote.
6. Scheduled tariff governance check emits internal reminders at 30 days and 7 days before any `Tariff` or `FeeComponent` `effective_until`.

### 3.4 Five-Layer Commercial & Operations State Model (`apps/bookings` & `apps/partners`)

```mermaid
flowchart LR
  A["1. WebsiteIntent<br/>(estimate / WA click / draft)"] --> B["2. Enquiry<br/>(SF-XXXXX durable lead,<br/>intent=QUOTE_ONLY|BOOKING_REQUEST,<br/>hold_permission=DENIED|REQUESTED|GRANTED)"]
  B --> C["3. QuoteRevision + QuoteLine<br/>(immutable versioned lines,<br/>draft -> reviewed -> issued -> accepted/expired)"]
  C -. "Explicit later consent +<br/>current availability check" .-> D["4. ReservationHold<br/>(P0 manual ops confirm /<br/>P1 expiring atomic hold)"]
  D -. "Independent settlement" .-> E["5. PaymentRecord<br/>(P1 gated: pending/settled/failed/refunded)"]
```

- **Strict Server-Side `QUOTE_ONLY` / `NO_HOLD` Guard:**
  - `Enquiry.intent_type` (`QUOTE_ONLY`, `AVAILABILITY_CHECK`, `BOOKING_REQUEST`)
  - `Enquiry.hold_permission` (`DENIED`, `NOT_REQUESTED`, `EXPLICITLY_GRANTED`) with `hold_consent_evidence`, `hold_consent_at`, `hold_consent_actor`
  - `Enquiry.booking_permission` (`DENIED`, `NOT_REQUESTED`, `EXPLICITLY_GRANTED`) with separate evidence/timestamp/actor
  - **Enforced in `state_machine.py` & service layer:** Attempting to create a hold, debit capacity, confirm a booking, issue a voucher, or request a deposit while `intent_type == 'QUOTE_ONLY'` or `hold_permission == 'DENIED'` raises `PermissionDenied / GuardViolation`—even for staff manual overrides—until a new, audited, explicit instruction updates consent with recorded evidence.
- **Idempotency & Durable Outbox:**
  - `Enquiry.submission_key` (unique UUID) + `payload_hash` (SHA-256 of normalized request). Same key + same hash -> returns original `SF-XXXXX` reference; same key + different hash -> `HTTP 409 Conflict` with clean new-request recovery path.
  - Inside `transaction.atomic()`: create `Enquiry` + initial `EnquiryActivity` + `OutboxEvent` (stable `event_id` unique constraint). Never perform network/SMTP/webhook I/O inside the DB transaction.
  - Outbox worker delivers with exponential backoff (1m / 5m / 30m), tracking `DeliveryAttempt`, moving exhausted alerts to dead-letter visible in staff inbox with manual retry button.
- **SLA Escalation & Follow-Up Discipline:**
  - `Enquiry` stores `segment` (`B2C`, `B2B_AGENCY`, `UNKNOWN`), `source_channel`, `source_evidence`, `assigned_to`, `backup_owner`, `verified_inbound_at`, `first_meaningful_reply_at` (distinct from automated greetings/alerts!), `awaiting_party` (`STAFF`, `GUEST`, `AGENCY`, `NONE`), `no_contact_requested`.
  - Scheduled job checks SLA thresholds (default configurable: 5 min unacknowledged -> alert backup; 15 min uncontacted -> escalate) with deduplicated alert keys.
  - `FollowUpTask`: `enquiry`, `owner`, `due_at` (UTC stored, EAT rendered), `kind` (`INTERNAL_REVIEW`, `AUTHORIZED_OUTBOUND`), `dedupe_key`, `status` (`OPEN`, `DONE`, `SUPPRESSED`). Automatically suppressed when enquiry closes, declines, confirms, or marks `no_contact_requested=True`. Default for *"we will revert"* / `QUOTE_ONLY` is `INTERNAL_REVIEW` only—never unsolicited guest nudges.
- **Partner Workspace (`apps/partners`):**
  - P0: Agency classification on `Enquiry`, agency landing page (`/travel-agency-partnerships/`), optional agency quote composer, and copyable human-reviewed WhatsApp quote desk from immutable `QuoteRevision` (flagging pending items like overtime).
  - P1 (feature-flagged): `PartnerOrganization`, `PartnerContact` (restricted RBAC, no auto-merge on similar names), revocable/expiring private quote share link/PDF (`private, no-store, noindex`), repeat-partner analytics (defined as >= 2 distinct confirmed/completed trips).

---

## 4. Endpoint Contracts & Security Controls

| Method & Route | Auth / Security | Contract & Headers |
|---|---|---|
| `GET /` | Public | Electric homepage SSR, immediate native WhatsApp CTA, search bar with native GET fallback, experience rail, dark editorial band, planning hub, footer. |
| `GET /experiences/` | Public | Filtered catalogue SSR + HTMX fragment (`Vary: HX-Request`), comparable-unit sorting only, real pagination links. |
| `GET /experiences/<slug>/` | Public | Canonical tour detail, gallery, option selector, transparent fee/payee breakdown, one-tap contextual WhatsApp, visible FAQs, unified JSON-LD. |
| `POST /estimate/` | Public + CSRF + Rate Limit | Validates inputs via `PricingService.evaluate()`, returns `COMPLETE`/`PARTIAL`/`QUOTE_REQUIRED`/`INVALID` + lines + recipient/currency subtotals + snapshot ID. `Cache-Control: private, no-store`, `X-Robots-Tag: noindex`. |
| `POST /booking/request/` | Public + CSRF + Honeypot + Rate Limit + Idempotency | Atomic `Enquiry` + `OutboxEvent` creation. Returns `200` (HTMX) or `303 See Other` -> `/booking/<access_token>/`; `422` validation error; `409` idempotency payload conflict. Never reserves boat. |
| `GET /booking/<access_token>/` | High-entropy opaque token (32+ bytes) | Minimal confirmation receipt + user-reviewed WhatsApp link. `Cache-Control: private, no-store`, `X-Robots-Tag: noindex, nofollow`. Zero enumeration. |
| `GET /travel-agency-partnerships/` | Public (feature-flagged release after supplier facts confirmed) | Substantive B2B operator overview, one-tap quote-only WhatsApp, optional quote composer (`Request quotation — no boat reserved`). Zero confidential net rates exposed. |
| `GET/POST /staff/inbox/` & `/staff/enquiries/<id>/...` | Staff session + RBAC role checks + MFA-ready | Lead queue, assignment, `quotes/` (immutable `QuoteRevision`), `transition/` (optimistic version lock), `confirm/` (explicit consent + accepted quote + atomic ops/capacity check), `hold/` (P1 feature-flagged only). |
| `GET /health/live/` & `/health/ready/` | Public (minimal non-sensitive JSON) | Liveness returns `200 {"status":"ok"}`; readiness verifies PostgreSQL connectivity and critical migrations without disclosing config/secrets. |

### RBAC Roles (Least Privilege)
- **Content Editor:** Draft/edit articles, FAQs, media metadata; cannot publish bookings, alter approved tariffs, confirm reservations, or view guest PII/partner contacts.
- **Booking Coordinator:** View/assign leads, log inbound WhatsApp/calls, draft & issue standard-tariff quotes, log follow-ups; cannot approve exceptional net rates or bypass consent guards.
- **Operations Manager:** Approve tariffs/fees/hotel pickups, approve exceptional agency quotes, confirm bookings/holds, manage fleet/launch status, view revenue/pipeline dashboards.
- **Admin:** Full system configuration, user/role management, audit log inspection, dead-letter recovery.

---

## 5. Responsive Media Pipeline & Website Grader 100/100 Architecture

To prevent Vela's Website Grader image-size failure (`94/100`, portrait image cropped into landscape hero, `758 KB` variants) and hit **100/100** legitimately:

1. **Art-directed ratio presets:**
   - `hero_desktop`: `16:9` landscape (`960, 1280, 1600w`)
   - `hero_mobile`: `4:5` or `1:1` mobile hero (`360, 480, 640, 768w`, target `<= 180 KB` AVIF / `<= 250 KB` WebP, hard cap `<= 350 KB`)
   - `card_4_3`: `4:3` experience & discovery cards (`320, 480, 640, 800w`)
   - `editorial_16_10`: `16:10` dark editorial band & journal lead (`480, 768, 1024, 1280w`)
2. **Idempotent content-hashed generation (`manage.py build_media_variants`):**
   - Never upscales beyond source pixel dimensions.
   - Auto-orients via EXIF transpose, strips non-essential metadata, writes AVIF (`q=55`) + WebP (`q=78`) + safe JPEG fallback atomically, records exact `(width, height, bytes, sha256)` in `media_manifest.json`.
3. **Strict `<picture>` rendering (`{% sunfish_picture %}`):**
   - Exact `sizes` calculated from the 12-column grid (e.g., 4-up desktop card rail = `(max-width: 640px) 88vw, (max-width: 1024px) 46vw, 310px` — never `100vw`).
   - Separate `<source media="(max-width: 767px)">` and `<source media="(min-width: 768px)">` on hero so desktop and mobile NEVER download each other's image.
   - Explicit `width`, `height`, `aspect-ratio`, `fetchpriority="high"` + `loading="eager"` ONLY on the single LCP hero image; `loading="lazy"` + `decoding="async"` on all below-fold images.
4. **Asset Budgets:**
   - Initial compressed JS `<= 120 KB` (vendored HTMX ~16 KB gz + Alpine ~15 KB gz + Sunfish UI ~4 KB gz + optional motion `<= 25 KB` gz = ~60 KB gz total).
   - Initial compressed CSS `<= 60 KB` (single Electric stylesheet target ~10–15 KB gz).
   - Initial homepage transfer `<= 900 KB` (aspiring to `<= 600 KB`, `<= 17` requests, zero third-party requests).

---

## 6. Feature Flag Matrix

| Flag Name | Default at P0 Launch | Purpose & Rollback Behavior |
|---|---|---|
| `FF_GUIDED_PLANNER` | `True` (staging pilot -> controlled rollout) | Optional 3-step guided planner; disabling leaves native direct WhatsApp & simple enquiry form intact. |
| `FF_PREMIUM_MOTION` | `False` until static craft approved; then `True` | Selective 7-pillar progressive motion (`<= 25 KB` gz); disabling or `prefers-reduced-motion` renders 100% static visible HTML. |
| `FF_B2B_AGENCY_PAGE` | `False` until supplier facts verified; then `True` | Public `/travel-agency-partnerships/` route & optional agency quote composer. |
| `FF_PARTNER_WORKSPACE` | `False` (P1) | `PartnerOrganization`/`PartnerContact` directory, private expiring quote PDF/share links, repeat-partner reporting. |
| `FF_CAPACITY_HOLDS` | `False` (P1) | Atomic time-slot capacity tracking & expiring holds (still subordinate to server-side `NO_HOLD` guard). |
| `FF_ONLINE_PAYMENTS` | `False` (P1) | M-Pesa / owner-approved deposit integration with callback signature & replay verification. |
| `FF_SYNTRA_ASSISTANT` | `False` (P2) | Official WhatsApp Business / grounded multilingual draft workflow with mandatory human review. |

---

## 7. Security, Privacy, Reliability & Backup Targets

- **Database & Hosting:** PostgreSQL (separate instance/DB from Nova/Vela), Gunicorn behind HTTPS reverse proxy, daily encrypted `pg_dump` to separate storage + WAL PITR where host supports it (proposed targets: 99.5% monthly uptime, RPO 15 min, RTO 4 hours — subject to hosting selection).
- **Redacted Structured Logging:** Every log line includes `request_id` and (for workers) `outbox_event_id`. Guest phone, email, name, and free-text notes are redacted from application logs, error traces, URLs, and analytics payloads.
- **CI Release Gates:** Automated lint/format, `manage.py check --deploy`, migration check (`--check --dry-run`), unit/integration/acceptance suites (A01–A15, CV01–CV05, B2B01–B2B12), brand/contact leakage scanner, dependency security scan, and crawler/schema smoke checks.
