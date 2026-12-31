# Sunfish Boat Rides Naivasha — Risk Register & Prioritized Implementation Backlog

**Phase:** Phase 0 Deliverable  
**Date:** 31 December 2026  
**Governing Spec:** PRD v2.0 §§2, 14–18

---

## 1. Risk Register (Identified From Phase 0 Code & Operational Audit)

| Risk ID | Severity | Category | Risk Description & Phase 0 Evidence | Mitigation & Release Gate |
|---|---|---|---|---|
| **R01** | **P0 Critical** | Security | **CSRF origin bypass & wildcard hosts inherited from source:** Vela `tours/attribution.py:27–38` dynamically appends arbitrary `Origin` headers to `CSRF_TRUSTED_ORIGINS` whenever `ALLOWED_HOSTS=['*']`. | Greenfield settings enforce explicit `ALLOWED_HOSTS` per environment; remove dynamic `CSRF_TRUSTED_ORIGINS` mutation completely. Verified in `A11` + automated security test. |
| **R02** | **P0 Critical** | Security / Privacy | **Enquiry status enumeration (IDOR):** Vela `EnquiryThanksView` fetches leads solely by short 5-char `reference` without enforcing session or token ownership. | Use high-entropy opaque `access_token` (`secrets.token_urlsafe(32)`) on `/booking/<access_token>/`, `private, no-store, noindex`, and minimal non-PII response. Verified in `A11`. |
| **R03** | **P0 Critical** | Commercial / Pricing | **2026 -> 2027 Tariff Expiry Cliff (1 Jan 2027):** All Crescent Island 2026 source fees expire tomorrow (`2026-12-31`), and Vela DB holds conflicting KWS Hell's Gate fees (`USD 26` vs `USD 50`). Publishing stale fees creates wrong totals. | Import source prices strictly as `DRAFT`; enforce DB overlap validation; return `PARTIAL` / *"Final total to be confirmed"* when mandatory 2027 fees are unverified; trigger 30d & 7d expiry alerts. Verified in `A04`, `A05`, `A14`, `B2B03`. |
| **R04** | **P0 Critical** | Commercial / Ops | **Unauthorized holds, double-booking, or phantom revenue from `QUOTE_ONLY` agency enquiries:** Historical Vela §6.2 case showed explicit *"do not hold"* instruction and missing overtime rate. | Enforce server-side `intent_type=QUOTE_ONLY` & `hold_permission=DENIED` guard across UI, API, staff inbox, and future Syntra; separate 5 state layers; flag unknown overtime as `PENDING`. Verified in `B2B02`, `B2B04`–`B2B07`. |
| **R05** | **P0 Critical** | Brand / SEO | **Cross-brand leakage or Google multi-brand spam risk (`[S1]`):** Copying Nova's 30 guides, Vela's 338 bulk SERP guides, sister contacts, or captain profiles risks manual/algorithmic search penalties and identity contamination. | Zero copied copy/articles/FAQs/captains; write 8–12 genuinely original Sunfish guides; run automated CI leakage gate blocking Nova, Vela, Salambo, and Sunfish Tours phones/domains/brand tokens across all HTML/JSON/XML/static files. Verified in `A09`, `A11`. |
| **R06** | **P1 Major** | Performance | **Website Grader Image-Size failure (Vela scored 94/100, 24/30 perf):** Phase 0 audit found Vela serves a 3:4 portrait photo (`3072×4096`) into a landscape hero (`392 KB`) and `758 KB` 1600w files, plus `76.1 KB` stacked legacy CSS. | Build art-directed landscape (`16:9`, `4:3`, `16:10`) + mobile (`4:5`) AVIF/WebP variants with exact grid `sizes` (`<= 350 KB` mobile hero), and one clean Electric CSS file (`<= 35 KB` raw). Verified in `IMG01`, `PERF01`, `PERF02`. |
| **R07** | **P1 Major** | Conversion | **Motion, planner steps, or analytics blocking direct mobile WhatsApp:** Adding forced forms, splash loaders, or blocking trackers degrades high-intent conversions. | Keep 1-tap native `wa.me` link on initial SSR hero/detail/prices/sticky bar with 0 form/JS/analytics gate; feature-flag optional 3-step planner (`FF_GUIDED_PLANNER`) & motion (`FF_PREMIUM_MOTION`). Verified in `CV01`–`CV04`, `DESIGN01`. |
| **R08** | **P1 Major** | Reliability | **Lost enquiries or duplicate leads during mobile network drops or SMTP outage:** Mobile travelers on Lake Naivasha frequently experience flaky 3G/4G connections. | Atomic DB transaction (`Enquiry` + `EnquiryActivity` + `OutboxEvent`), unique `(submission_key, payload_hash)` with HTTP 409 conflict handling, retry backoff (1m/5m/30m), dead-letter visibility + manual retry in staff inbox. Verified in `A06`, `A07`, `CV03`. |
| **R09** | **P1 Major** | Content / Legal | **Unverified Sunfish launch assets & operational data:** Domain, phone/WhatsApp, launch point, 2027 tariffs, Captain Peter & James portraits/credentials, and fresh Sunfish boat photos are not yet supplied. | Track every item in `B2B_RATE_AND_POLICY_GAPS.md`; build full system against safe synthetic fixtures in staging; enforce production startup identity gate so unconfigured production cannot launch. Verified in `A13`, `A14`. |
| **R10** | **P2 Medium** | Infrastructure | **Local toolchain gaps:** Local Windows machine currently lacks `psql` (PostgreSQL) and `node`/`npm` on PATH (Docker is installed). | Use Python-native build/minification (`scripts/build_assets.py`) + PostgreSQL via Docker container or managed staging Postgres (never rely on SQLite for staging/production validation of `select_for_update` / Postgres constraints). Verified in `A01`, `A13`. |

---

## 2. Prioritized Implementation Backlog (Phases 1–7)

> **Execution Hold:** Phase 1 begins ONLY after the product owner reviews Phase 0 deliverables and approves creation of the independent `sunfish-boat-rides-naivasha` repository and base architecture.

### Phase 1 — Foundation, Independent Repo & Static Electric UI (P0)
- **P1.1** Initialize independent `sunfish-boat-rides-naivasha` repo with clean `config/settings/{base,dev,staging,prod}.py`, pinned `requirements/`, PostgreSQL setup, `BusinessProfile` + `LaunchPoint` startup guard, `SecurityHeadersMiddleware`, `/health/live/` & `/health/ready/`, and CI leakage gate (`tests/test_leak_gate.py`). *(Gates: `A01`, `A11`)*
- **P1.2** Lock Electric design tokens (`#131218`, `#6750E8`, `#C8F04A`, `#EEF1FF`, `#5138C9`, Bricolage Grotesque + IBM Plex Sans self-hosted WOFF2), create `sunfish. BOAT RIDES` SVG lockups/favicons, build `DESIGN.md` & token tests. *(Gate: `DESIGN01`)*
- **P1.3** Build single responsive media pipeline (`build_media_variants` + `{% sunfish_picture %}`) with art-directed `16:9` / `4:5` / `4:3` / `16:10` AVIF/WebP crops and accurate grid `sizes`. *(Gates: `IMG01`, `PERF01`, `PERF02`)*
- **P1.4** Implement static Electric homepage matching `Sunfish Boat Adventures on Lake Naivasha.png` (hero + immediate 1-tap WhatsApp + floating search with GET fallback + assurance strip + experience rail + dark editorial band + discovery tiles + lavender planning strip + violet final CTA + obsidian footer) and verify 6-viewport captures (`360/390/768/1024/1440/1920`), 200% zoom, keyboard/a11y, and JS-off. **Pause for owner static visual approval before adding motion.** *(Gates: `A02`, `A10`, `CV01`, `DESIGN01`)*

### Phase 2 — Normalized Catalogue, Unified Pricing Engine & Pickup Directory (P0)
- **P2.1** Build `Experience`, `ExperienceOption` (with boating/walk/wait/overtime fields), `PickupOffering`, `Tariff`, `FeeComponent`, `FXRate`, and immutable `EstimateSnapshot` with PostgreSQL overlap constraints. *(Gates: `A03`, `A04`)*
- **P2.2** Build single authoritative `PricingService.evaluate()` handling per-person/per-boat/per-party, child/infant capacity, shared minimums, multi-boat planning count, departure cutoffs, attraction deduplication, recipient/currency separation, expired/missing 2027 fees (`COMPLETE`/`PARTIAL`/`QUOTE_REQUIRED`/`INVALID`), hotel positioning, and 30d/7d tariff expiry reminders. *(Gates: `A04`, `A05`, `B2B03`)*
- **P2.3** Build `/experiences/`, `/experiences/<slug>/`, `/prices/`, `/crescent-island/`, `/hotel-pickup/`, and `POST /estimate/` with comparable-unit sorting, HTMX stale-response cancellation, and native GET/POST fallbacks. *(Gates: `A03`, `A04`, `CV03`)*

### Phase 3 — Conversion Flows, Idempotent Enquiries, Staff Inbox & B2B Quote Guardrails (P0)
- **P3.1** Build direct 1-tap native WhatsApp handoff across all priority surfaces + optional feature-flagged 3-step planner (`/plan-your-ride/`, `FF_GUIDED_PLANNER`) with direct WhatsApp escape on every step and zero mandatory contact before chat. *(Gates: `CV01`, `CV02`)*
- **P3.2** Build `POST /booking/request/` (CSRF, honeypot, rate limit, `submission_key` + `payload_hash` 409 conflict, atomic `Enquiry` + `EnquiryActivity` + `OutboxEvent`), high-entropy `/booking/<access_token>/`, and retryable outbox worker (1m/5m/30m backoff + dead-letter). *(Gates: `A06`, `A07`, `A11`)*
- **P3.3** Build five-layer state machine (`WebsiteIntent`, `Enquiry`, `QuoteRevision`/`QuoteLine`, `ReservationHold`, `PaymentRecord`), server-side `QUOTE_ONLY` & `NO_HOLD` guardrails, RBAC roles, mobile-friendly staff lead inbox, copyable WhatsApp quote desk, SLA escalation scheduler (5m/15m deduplicated), `FollowUpTask` with auto-suppression, and attribution/pipeline/revenue dashboard. *(Gates: `A08`, `CONV01`, `CV05`, `B2B02`, `B2B04`–`B2B10`)*
- **P3.4** Implement synthetic §6.2 regression test suite (3 non-resident adults, KES 8,000 whole boat + USD 99 sanctuary separately, 60+120 min, pending overtime, `QUOTE_ONLY`/`NO_HOLD` -> zero booking/hold/revenue). *(Gates: `B2B02`, `B2B04`)*

### Phase 4 — Original Editorial Content, B2B Landing & Technical SEO/AEO/GEO (P0/P1)
- **P4.1** Seed verified Captain Peter & Captain James profiles (once owner supplies details/photos/consent), author 8–12 original fact-checked Captain's Journal guides, `/lake-guide/`, `/gallery/`, `/about/`, `/faqs/`, `/contact/`, and legal pages (`/privacy/`, `/terms/`, `/booking-policy/`). *(Gates: `A09`, `A14`)*
- **P4.2** Build unified JSON-LD `@graph` builder (`seo/schema.py`), canonical sitemaps, `ALLOW_INDEXING`-aware `robots.txt`, single-hop `RedirectMiddleware`, read-only truth endpoints, and Google Things to do readiness validator (`developers.google.com/travel/things-to-do` compliance check). *(Gate: `A09`)*
- **P4.3** Build feature-flagged `/travel-agency-partnerships/` (`FF_B2B_AGENCY_PAGE`) + optional agency quote composer + private combined Crescent Island comparison (`S03`/`S04`/`S07`) — release only once supplier/overtime/jetty facts are verified. *(Gates: `B2B01`, `B2B12`)*
- **P4.4** Implement deduplicated PII-free first-party analytics dispatch layer (`CV05`, `A12`).

### Phase 5 — Selective Premium Motion, Hardening & Independent Codex Audit (P0 Release Gate)
- **P5.1** Selectively implement the 7 premium interaction pillars (`FF_PREMIUM_MOTION`, custom motion `<= 25 KB` gz) with `prefers-reduced-motion`, offscreen pause, HTMX cleanup, and zero regression on mobile contact task time. *(Gates: `DESIGN01`, `CV04`)*
- **P5.2** Execute full pre-launch verification: Website Grader 100/100 external test (or documented owner waiver if staging private), repeated Lighthouse mobile/desktop runs, slow-Android + JS-off manual tests, full crawl graph audit, security scan, PostgreSQL backup/restore & rollback rehearsal, and complete evidence pack. *(Gates: `A09`–`A13`, `PERF01`, `PERF02`)*
- **P5.3** Hand off to **Codex Independent Audit** (§18.2 scorecard >= 85/100, aspire 95+, zero P0/P1 critical/high blockers), remediate & re-verify all findings, then **stop for owner sign-off before production cutover**.

### Phase 6 — Post-Launch Baseline, Controlled Pilots & P1 Expansion (P1 — Owner Gated)
- Observe 14–30 day clean production baseline (`RELEASE_METRICS.md`), run controlled feature rollouts (`CONVERSION_BASELINE_PLAN.md`), then evaluate P1 features separately: `PartnerOrganization`/`PartnerContact` workspace, revocable private quote PDF/links, repeat-partner analytics, verified slot capacity/holds (`FF_CAPACITY_HOLDS`), M-Pesa/deposit payments (`FF_ONLINE_PAYMENTS`, Gate `A15`), reviewed translations, and Things to do feed connectivity.

### Phase 7 — Optional Syntra Assisted Sales (P2 — Separately Authorized)
- Official WhatsApp Business API webhook integration (`FF_SYNTRA_ASSISTANT`), grounded read-only/draft extraction with mandatory human review, server-side `NO_HOLD` enforcement, prompt-injection & provider-outage resilience evals (`B2B11`).
