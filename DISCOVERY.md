# Sunfish Boat Rides Naivasha — Phase 0 Engineering Discovery Report

**Document status:** Phase 0 Deliverable (Pre-Implementation, Pre-Repo Creation)  
**Date:** 31 December 2026  
**Governing specification:** Sunfish Boat Rides Naivasha PRD & Technical Specification v2.0 (31 December 2026)  
**Design authority:** Approved Electric homepage concept (`Sunfish Boat Adventures on Lake Naivasha.png`) and PRD §3 locked tokens  
**Source isolation verification:** Both reference repositories were inspected strictly read-only. Zero files, databases, migrations, secrets, or git states were modified in `C:\nova` or `C:\Vela`.

---

## 1. Source Repository Provenance & Test Baseline

| Attribute | Nova Boat Rides Naivasha (`C:\nova`) | Vela Boat Rides Naivasha (`C:\Vela`) |
|---|---|---|
| Local path (read-only) | `C:\nova` | `C:\Vela` |
| Branch | `main` | `main` |
| Commit SHA (verified before & after) | `71b8de0af1812ca99985320be3fe01567ca9a5a1` | `deab64bf4e8e3e83b64916e888ba58767af5aeaa` |
| Working tree status (before & after) | Clean (0 modified/untracked) | Clean at Phase 0 start & test completion (`deab64bf`); an external concurrent process later modified `core/templatetags/lake.py` and `static/images/lake/*` outside this session. Zero writes were made by Antigravity to `C:\nova` or `C:\Vela`. |
| Framework & dependencies | Django (unpinned `requirements.txt`: 10 packages) | Django `6.0.1` (pinned `requirements.txt`: 10 packages, Pillow `12.1.0`, WhiteNoise `6.11.0`, Gunicorn `23.0.0`, TinyMCE `5.0.0`, Taggit `6.1.0`) |
| Python runtime | Python 3.12 (`.venv`) | Python 3.12 (`.venv`) |
| Database (source dev/local) | SQLite (`db.sqlite3`, 6.89 MB) | SQLite (`db.sqlite3`, 5.26 MB) |
| Isolated automated test run (`PYTHONDONTWRITEBYTECODE=1 manage.py test`) | **57 tests in 30.342s — OK** (exit code `0`) | **75 tests in 64.133s — OK** (exit code `0`) |
| Root directory hygiene | Cluttered (~50+ ad-hoc root scripts: `seed_pillar_batch1..20.py`, `audit_site.py`, `fix_db_typo.py`, `quarantine_legacy_*`, `media.zip`) | Clean modular layout (`docs/`, `scripts/`, `tests/`, `templates/`, `static/`, 8 Django apps) |
| Third-party runtime requests | Uses external CDN/font references in templates | **0 third-party requests** (vendored `htmx.min.js`, `alpine.min.js`, self-hosted `.woff2` fonts) |

### Shared Architectural Ancestry
Both repositories descend from the same 8-app Django monolith structure (`boats` project package + `core`, `tours`, `bookings`, `partners`, `stays`, `packages`, `content`, `seo`). Vela represents a significantly newer, refactored evolution of the shared architecture—adding v2 pricing (`tours/estimator_v2.py`), atomic idempotent enquiry submission + retriable notification outbox (`bookings/services.py`, `EnquiryEvent`, `EnquiryNotification`), `SecurityHeadersMiddleware`, `ALLOW_INDEXING` environment guards, `test_leak_gate.py`, responsive AVIF/WebP image helpers (`core/templatetags/lake.py`), and comprehensive acceptance tests (`tests/test_vela_v2_acceptance.py`).

---

## 2. Actual Codebase Inventory (Apps, Models, Routes, Workflows)

### 2.1 Django Apps Comparison

| App | Nova (`C:\nova`) | Vela (`C:\Vela`) | Sunfish Phase 0 Assessment |
|---|---|---|---|
| `boats` (config) | `settings.py` (unpinned, hardcoded `DEBUG=True` default, `ALLOWED_HOSTS=['*']`, no HSTS/CSP, no `ALLOW_INDEXING`), `urls.py` | `settings.py` (`ENVIRONMENT`, `ALLOW_INDEXING`, HSTS/SSL guards, `SecurityHeadersMiddleware`, `GZipMiddleware`, `health/` check, `i18n_patterns`), `urls.py` | **Base on Vela**, strip `ALLOWED_HOSTS=['*']`, move to PostgreSQL, split dev/staging/prod settings, enforce startup check on Sunfish identity fields. |
| `core` | `SiteSettings`, `ExternalFee`, `BusinessFact`, `ClaimEvidence`; 7 views | Same + `FXRate`, `AuditLog`, `SecurityHeadersMiddleware`, `lake.py` responsive `<picture>` tag, `optimize_vela_images`, `travel.py`; 10 views (`gallery`, `discover_lake`, `faqs`, `privacy`, `terms`) | **Base on Vela**, replace `SiteSettings` with Sunfish `BusinessProfile` + `LaunchPoint`, add strict single-source identity enforcement and `FeatureFlag` controls. |
| `tours` | `Tour` (8 published / 10 total), `TourOption` (10), `ExperienceRate` (19), `ActivityDetail`, `ItineraryStep`, `ActivityFAQ`, `ActivityImage`, `ServiceIntent` (30), `GBPService` (16), `GBPQueryScorecard`, `GBPPostTheme`, `TourPriceTier` (legacy duplicate!), `AddOn`, `pricing.py`, `readiness.py` | Same + `Tour.key`, `Tour.uuid`, `duration_confirmed`, `capacity_confirmed`, `DepartureWindowRule`, `ExperienceRate.age_band`/`status`/`source`/`reviewer`/`approved_at`, `TourOption.unit`/`equipment_max_guests`/`quote_only`, `estimator_v2.py` + `pricing.py` (duplicate!), `catalogue.py`, 10 published core / 20 concept / 80 total tours | **Base on Vela**, **eliminate duplicate pricing engines** (`pricing.py`, `estimator_v2.py`, `packages/estimator.py`, legacy `TourPriceTier`) into ONE authoritative pricing service; port Nova's `GBPQueryScorecard`/`GBPPostTheme` & hotel positioning calculation cleanly; add B2B net tariff eligibility & effective-date expiry reminders. |
| `bookings` | `BookingLead` (`NOV-YYYYMMDD-XXXXXXXX`), basic `get_or_create` idempotency (no payload hash conflict!), no outbox, no `EnquiryEvent` audit model, basic `operations_overview` | `BookingLead` (`VEL-XXXXX`), `payload_hash` conflict detection (HTTP 409), `EnquiryEvent` append-only audit, `EnquiryNotification` outbox with 1m/5m/30m backoff + `send_enquiry_notifications` command, `EnquirySubmitView` (303/HTMX), `booking_live_estimate`, enhanced Django Admin inbox with retry actions | **Base on Vela**, fix `EnquiryThanksView` IDOR/enumeration (add high-entropy access token), separate state layers (Website Intent, Conversation/Enquiry, QuoteRevision/QuoteLine, Inventory Reservation/Hold, Payments), add explicit server-side `intent=QUOTE_ONLY` + `hold_permission=DENIED` guards, SLA escalation job, FollowUpTask, and PartnerOrganization/PartnerContact (P0 classification / P1 workspace). |
| `partners` | `HotelPartner` (6 active), `HotelAccess` (6, with verified positioning fees), `HotelServicePoint` | `HotelPartner` (13 active, with `aliases` search), `HotelAccess` (13, with `pickup_state`, `transit_min/max_minutes`, `expires_at`), `HotelServicePoint`, HTMX hotel checker | **Base on Vela** + port Nova's hotel positioning fee integration into the unified pricing service; seed Sunfish hotel directory as `UNKNOWN` until owner verification. |
| `content` | `Captain` (2: Aizo Gateru, Josphat Muriuki), `GuideArticle` (30), `QuestionAnswer` (13), `Testimonial`, `ReviewSnapshot`, `ArticleSource` | `Captain` (2: Peninah, Kennedy), `GuideArticle` (338 across 200+ SERP scripts — too bulk-generated for Sunfish!), `QuestionAnswer` (116), `Testimonial`, `ReviewSnapshot`, `ArticleSource`, `captain_credit_approved` editorial gate, `captain_urls.py` | **Use Vela's models & editorial gates only** (`captain_credit_approved`, `ArticleSource`, `ReviewSnapshot` inactive by default). **Do NOT copy Nova or Vela articles, FAQs, or captain profiles.** Seed Captain Peter & Captain James as draft/pending verification and author 8–12 original Sunfish guides. |
| `seo` | `robots.txt`, `sitemaps.py` (6 sitemaps), `machine_views.py` (`llms.txt`, `activities/*.json`, `*.md`), `RedirectMiddleware` (basic) | `robots.txt` (`ALLOW_INDEXING`-aware), `sitemaps.py` (7 sitemaps + canonical origin + XSL), `machine_views.py` (ETag + `Last-Modified` + `ALLOW_INDEXING` header), hardened `RedirectMiddleware` (GET/HEAD only, single-hop loop-safe resolution, UTM preservation, blocks `//` open redirects) | **Base on Vela**; simplify to Sunfish canonical routes (`/experiences/<slug>/`, `/hotel-pickup/`, `/lake-guide/`, `/travel-agency-partnerships/`); consolidate JSON-LD generation into one unified graph builder (removing scattered JSON-LD dicts across `core/views.py`, `tours/views.py`, `core/context_processors.py`). |
| `stays` & `packages` | `AccommodationProperty` (4), `Package` (4) | `AccommodationProperty` (6), `Package` (5), `packages/estimator.py` (3rd pricing path!) | **Exclude/archive for Sunfish P0** — PRD §1 explicitly excludes hotel booking inventory and national safari marketplace. Combined boat + island / Hell's Gate / Nairobi day trips live cleanly in `tours` (`Experience` + `ExperienceOption`). |

---

## 3. Critical Defects & Security/Performance Findings in Source Repositories

Phase 0 code inspection surfaced **9 concrete defects** in the source repositories that MUST NOT be carried into Sunfish:

1. **[CRITICAL SECURITY — Vela `tours/attribution.py:27–38`] Dynamic CSRF Origin Bypass:** When `'*'` is in `ALLOWED_HOSTS`, `AttributionMiddleware` appends any incoming HTTP `Origin` header directly into `settings.CSRF_TRUSTED_ORIGINS` at runtime—completely defeating Django's CSRF origin validation. Also retains legacy `request.salambo_attribution`.
   - *Sunfish fix:* Strict `ALLOWED_HOSTS` from environment; never mutate `CSRF_TRUSTED_ORIGINS` at runtime; remove all legacy attribute names.
2. **[HIGH SECURITY — Vela `bookings/views.py::EnquiryThanksView`] Unauthenticated Reference Enumeration (IDOR):** `EnquirySubmitView` stores allowed references in `request.session['vela_enquiry_refs']`, but `EnquiryThanksView` queries `get_object_or_404(BookingLead, reference=reference)` without checking the session or a high-entropy access token, exposing guest trip summaries to 5-char `VEL-XXXXX` brute-force.
   - *Sunfish fix:* Require a signed/high-entropy opaque access token (`secrets.token_urlsafe(32)`) or authenticated staff session for `/booking/<token>/`, returning minimal non-PII status with `Cache-Control: private, no-store` and `X-Robots-Tag: noindex, nofollow`.
3. **[HIGH ARCHITECTURE — Vela & Nova] Duplicate Pricing Services:** Vela has three separate pricing paths (`tours/pricing.py::quote_activity`, `tours/estimator_v2.py::estimate_trip`, and `packages/estimator.py`), while `bookings/views.py` and `bookings/services.py` still call the older `tours/pricing.py` (missing `estimator_v2.py`'s FX staleness, timing cutoffs, and recipient subtotals). Nova also retains unused legacy `TourPriceTier`.
   - *Sunfish fix:* Exactly **one** unified `pricing` domain service (`apps/pricing/service.py`) used by cards, detail pages, `/prices/`, `/estimate/`, `/booking/request/`, staff quotes, and channel exports.
4. **[HIGH DATA INTEGRITY — Nova & Vela DBs] 2026 Tariff Expiry Cliff & Duplicate Active External Fees:** Today is 31 December 2026. All Crescent Island 2026 rates in Nova and Vela expire `2026-12-31` (tomorrow). Worse, Vela's DB contains duplicate active Crescent Island rows (one `effective_until=None`, one `effective_until=2026-12-31`) AND conflicting KWS Hell's Gate fees (`USD 26` vs `USD 50` non-resident, `KES 300` vs `KES 500/675`).
   - *Sunfish fix:* Import source tariffs only as `DRAFT` candidates; enforce DB/model uniqueness constraints against overlapping active rates and fees; auto-return `PARTIAL` / "Final total to be confirmed" when 2027 fees are unverified; add 30-day & 7-day expiry reminders.
5. **[HIGH PERFORMANCE — Vela `templates/core/home.html` & `static/images/lake/`] Root Cause of Vela's 94/100 Website Grader Image-Size Failure:**
   - Vela renders `lake-ride` (natural **3072×4096 portrait 3:4**) into a **landscape** hero (`1600w` WebP = `392 KB`), wasting >50% of decoded pixels to vertical cropping.
   - `family-1600.webp` is `758 KB` (`family-960.webp` = `331 KB`), and card `sizes='(max-width: 700px) 86vw, (max-width: 1000px) 48vw, 400px'` forces 2× DPR desktops (`800px` CSS-scaled) to fetch `960w` portrait images instead of properly cropped landscape card variants (`320/480/640/800w`).
   - *Sunfish fix:* Art-directed aspect-ratio crops (`16:9` hero desktop, `4:5` hero mobile, `4:3` experience cards, `16:10` editorial bands) with exact breakpoint widths (`320, 480, 640, 768, 960, 1280, 1600`), never upscaling, strict `<= 350 KB` mobile hero budget, and accurate `sizes` matched to actual grid column widths.
6. **[MEDIUM PERFORMANCE — Vela `static/css/vela-bundle.min.css`] Bloated Legacy CSS Concatenation (76.1 KB):** Vela concatenates 5 overlapping legacy design-system stylesheets (`design-tokens.css` + `voyage-fonts.css` + `vela-maison.css` + `lake-atelier.css` + `azure-voyage.css`), exceeding Sunfish's `<= 60 KB` CSS budget and leaving legacy inline `rgba(105, 64, 93, ...)` styles in templates.
   - *Sunfish fix:* Build one clean Electric CSS system from scratch using locked PRD §3 tokens (~20–35 KB raw, ~7–12 KB compressed).
7. **[MEDIUM SECURITY — Vela `boats/settings.py` & `core/middleware.py`] Production Settings Gaps:** `ALLOWED_HOSTS` forces `'*'`, SQLite is hardcoded in `DATABASES`, and CSP allows `'unsafe-inline' 'unsafe-eval'` globally (needed only if Alpine uses full build rather than CSP-safe patterns or scoped nonces).
   - *Sunfish fix:* PostgreSQL primary via `DATABASE_URL`, environment-separated settings (`base.py`, `dev.py`, `staging.py`, `prod.py`), strict `ALLOWED_HOSTS`, and CSP documented & tested with HTMX/Alpine.
8. **[HIGH PRODUCT GAP — Both Repos] Missing Sunfish v2.0 Commercial & Operational Architecture:** Neither repo implements:
   - Immediate one-tap native WhatsApp CTA on hero/cards/detail without going through `/book/` first (Vela's hero has `#experiences` and `#boat-prices`, and header has `Book Now` -> `/book/`).
   - Separate state layers (Website Intent vs Conversation/Enquiry vs QuoteRevision/QuoteLine vs Inventory Reservation/Hold vs Payments).
   - Server-side `intent=QUOTE_ONLY` & `hold_permission=DENIED` guards with explicit consent audit.
   - Travel agency landing page (`/travel-agency-partnerships/`), optional B2B quote composer, copyable complete staff WhatsApp quote desk, PartnerOrganization/PartnerContact, FollowUpTask with suppression, and SLA escalation job.
   - Independent feature flags for optional planner, selective motion, B2B workflows, P1 holds/payments, and P2 Syntra.
9. **[HIGH SEO/BRAND RISK — Vela `content/`] Bulk-Generated 338 Journal Guides & Brand Identity Leakage:** Vela contains 338 seeded articles (200+ bulk SERP templates attributed to Peninah/Kennedy) and hardcoded Vela/Salambo references in `llms.txt`, `core/views.py`, and `utils.py`. Copying these would violate Google Search spam policy `[S1]` and Sunfish's independent brand gate.
   - *Sunfish fix:* Zero copied copy, articles, FAQs, or captain profiles. Author 8–12 genuinely original Sunfish launch guides reviewed against real Sunfish operations, with an automated CI leakage scanner blocking Nova, Vela, and Salambo signatures.

---

## 4. Base Architecture Recommendation & Rationale

### Recommended Base: **Clean Greenfield Sunfish Repository, Selectively Porting Verified Patterns from Vela (`deab64bf`) + Specific Verified Capabilities from Nova (`71b8de0a`)**

Rather than cloning Vela's 80-tour / 338-guide / 5-CSS-theme repository and stripping out legacy migrations (`stays`, `packages`, `salambo` remnants, `TourPriceTier`, `CONCEPT` tours, 153 Vela redirects), Sunfish should be initialized as a **fresh, clean Django monolith repository (`sunfish-boat-rides-naivasha`)** with:
- **Zero inherited migration baggage** (fresh `0001_initial` schema validated against empty PostgreSQL, satisfying PRD §2 *"Avoid merging two incompatible sets of migrations or carrying duplicate implementations forward"* and Gate `A01`).
- **Vela (`deab64bf`) as primary architectural & code reference** for:
  - `estimator_v2.py` core algorithm (recipient/currency grouping, FX expiry, attraction deduplication, departure window cutoffs, planning boat counts).
  - `bookings/services.py` atomic idempotency + `payload_hash` conflict detection (HTTP 409) + `EnquiryEvent` + `EnquiryNotification` outbox backoff.
  - `core/templatetags/lake.py` + `prepare_lake_photos.py` AVIF/WebP responsive `<picture>` pipeline (upgraded with art-directed aspect crops and accurate breakpoints).
  - `seo/middleware.py` single-hop loop-safe redirect resolver + `seo/sitemaps.py` canonical origin handling + `seo/views.py` `ALLOW_INDEXING`-aware `robots.txt`.
  - `tests/test_leak_gate.py` automated brand/contact/domain leakage scanner + `tests/test_vela_v2_acceptance.py` acceptance testing style.
  - Vendored `htmx.min.js` + `alpine.min.js` zero-third-party-request asset strategy.
- **Nova (`71b8de0a`) as secondary reference** for:
  - Hotel boat positioning fee calculation inside the pricing service (`tours/pricing.py:114–129`).
  - `GBPQueryScorecard` & `GBPPostTheme` models + `activity_reports.py` operational reporting concepts.
  - `HotelSitemap` strict `marketing_permission=True & public_page_enabled=True` indexing gate.
- **Net-new Sunfish v2.0 architecture** for:
  - Approved **Electric** design system (`#131218`, `#6750E8`, `#C8F04A`, `#EEF1FF`, `#5138C9`, Bricolage Grotesque + IBM Plex Sans self-hosted WOFF2) matching `Sunfish Boat Adventures on Lake Naivasha.png`.
  - Direct one-tap WhatsApp conversion control + optional 3-step planner + contextual web enquiry.
  - Five-layer commercial state model, `QuoteRevision`/`QuoteLine`, server-side `QUOTE_ONLY`/`NO_HOLD` enforcement, B2B agency landing page & composer, staff lead inbox with SLA escalations & `FollowUpTask`, and independent feature flags.

### Rejected Alternatives
1. **Direct fork of Nova (`C:\nova`):** Rejected due to unpinned dependencies, cluttered root scripts, missing `EnquiryNotification` outbox, missing `payload_hash` conflict detection, weaker pricing engine (no FX expiry, no multi-recipient subtotals, no departure cutoffs), 45 oversized >350 KB images with zero AVIF support, and legacy `TourPriceTier` duplication.
2. **Direct fork of Vela (`C:\Vela`) keeping migrations/DB:** Rejected because Vela carries 5 stacked CSS systems (`76.1 KB`), 3 duplicate pricing services, 80 legacy tour rows / 153 Vela redirects / 338 Vela guides, `stays`/`packages` apps outside Sunfish scope, `ALLOWED_HOSTS=['*']` + CSRF bypass middleware bug, and SQLite-coupled assumptions. Porting Vela's best verified modules into a clean greenfield Sunfish schema yields dramatically higher maintainability, security, and Codex audit cleanliness.

---

## 5. Confirmed Inputs Received vs Pending Owner Sign-Off

### Already Confirmed by Owner
- **Brand identity:** `Sunfish Boat Rides Naivasha` (wordmark `sunfish.` + `BOAT RIDES`, approved Electric tokens & homepage concept image supplied).
- **Captains (names supplied):** **Captain Peter** and **Captain James** (profiles remain draft until photos, consent, roles, languages, and verified credentials are supplied).

### Required Owner Sign-Off Before Phase 1/2/Launch (Tracked in `B2B_RATE_AND_POLICY_GAPS.md`)
- Approval of this Phase 0 Discovery recommendation and greenfield `sunfish-boat-rides-naivasha` repository creation.
- Confirmed Sunfish domain, WhatsApp/phone number, email, physical launch base/coordinates, operating hours, staffed SLA hours, social URLs, and legal/policy texts.
- Confirmation of first-party reuse rights for any Lake Naivasha scenery/wildlife photographs from the owner's 29 Oct 2026 asset set (`Vela/static/images/lake/`), plus genuine Sunfish boat/captain photography (Peter & James).
- Approved launch tour subset from S01–S15, confirmed 2027 KES/USD tariffs, 2027 Crescent Island & Hell's Gate external fee schedules, hotel pickup statuses, and B2B/overtime/guide/jetty terms.
