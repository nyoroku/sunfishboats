# Sunfish Boat Rides Naivasha — Acceptance Test & Verification Report

**Date:** 31 December 2026  
**Repository:** `sunfish-boat-rides-naivasha` (`c:\sunfishboats`)  
**Governing Spec:** PRD v2.0 §§18, 18.1, 18.2, 18.3  
**Ready For:** Independent Codex Audit & Owner Pre-Production Sign-Off *(NOT deployed to production; zero real messages sent)*

---

## 1. Automated Django Acceptance & Security Suite (`manage.py test tests --verbosity=2`)

All **22 automated acceptance tests** pass cleanly against an isolated test database (0 failures, 0 errors, 0 Django system check warnings):

| Test Module & Method | PRD Gates Covered | Verified Outcome |
|---|---|---|
| `test_logo_naivasha_phone_0742410325_and_equal_100_100_captain_split` | Identity, Portraits & 100/100 Split | **PASS** — Verifies `BOAT RIDES NAIVASHA` logo, `+254 742 410 325` / `wa.me/254742410325`, Captain Peter & Captain James portraits (`captain-peter`, `captain-james`), exact **100/100** equal published guide split, captain profile previews (`100`), and paginated `?captain=` filtering (`18`/page). |
| `test_2027_footer_and_enriched_homepage_sections` | Content & 2027 Upgrade | **PASS** — Verifies `© 2027 Sunfish Boat Rides Naivasha`, 2027 Quick Facts answer box, Hotel Jetty Checker, Crescent Island fee table, live homepage estimator, 12+ topic pills, and 10 homepage FAQs. |
| `test_i18n_ten_languages_hreflang_and_arabic_rtl` | i18n & RTL | **PASS** — All 10 locales (`/`, `/sw/`, `/de/`, `/fr/`, `/es/`, `/it/`, `/pt/`, `/nl/`, `/zh-hans/`, `/ar/`) return `200 OK` with translated UI strings, `hreflang` + `x-default`, `dir="rtl"` strictly on `/ar/`, `© 2027` footer, and zero sister-brand leakage. |
| `test_all_200_original_journal_guides_render_200_with_structured_html_and_zero_leaks` | 200-Guide Vela Format & `A11` | **PASS** — All **200** unique original guides pass leak & HTML validation; 20 sampled guides across all clusters render `200 OK` with anchored `<h2 id="...">`, `THE SHORT ANSWER`, `IN THIS GUIDE` TOC, `WRITTEN BY SUNFISH CAPTAIN`, `KEEP EXPLORING`; `/journal/` pagination & 200+ `/sitemap.xml` guide URLs verified. |
| `test_A09_A11_zero_sister_brand_leakage_and_valid_html_seo_jsonld` | `A09`, `A11` | **PASS** — All 28 public HTML/XML/JSON/MD routes return `200 OK`, single H1, absolute canonical, valid JSON-LD (0 fabricated ratings), security headers (`nosniff`, `X-Request-ID`), full official name `Sunfish Boat Rides Naivasha`, 0 Nova/Vela/Salambo leaks, DRAFT tour `S13` returns 404 & excluded from `/sitemap.xml`. |
| `test_A11_static_files_zero_sister_brand_leakage_and_DESIGN01_locked_tokens` | `A11`, `DESIGN01` | **PASS** — All 13 locked Electric hex colors & typography families present in `tokens.css`; zero sister-brand tokens in static assets. |
| `test_IMG01_PERF02_media_variants_and_asset_budgets` | `IMG01`, `PERF02` | **PASS** — `sunfish-bundle.min.css` = **4.7 KB gz** (`<= 60 KB`), `sunfish-motion.min.js` = **0.9 KB gz** (`<= 25 KB`), total JS incl. HTMX/Alpine = **~33 KB gz** (`<= 120 KB`), 250 responsive AVIF/WebP variants all `<= 191.7 KB` (`<= 350 KB`), separate mobile/desktop hero `<source media>` + `fetchpriority="high"`. |
| `test_staging_robots_blocks_all_crawlers` / `test_production_robots_exposes_sitemap_and_blocks_private_paths` | `A09`, `A11` | **PASS** — Staging forces `Disallow: /` + `X-Robots-Tag: noindex, nofollow`; production exposes `Sitemap:` while disallowing `/staff/`, `/booking/`, `/estimate/`, `/quotes/`. |
| `test_health_endpoints_return_minimal_non_sensitive_json` | `A13` | **PASS** — `/health/live/` (`{"status":"ok"}`) and `/health/ready/` (`{"status":"ready"}`) disclose zero config/secrets. |
| `test_debug_mode_homepage_renders_200_with_live_asset_version` | Regression | **PASS** — Caught and fixed `DEBUG=True` `compute_asset_version` lookup during live browser testing. |
| `test_A04_prd_section6_fixture_shared_vs_private_and_separate_admission` | `A04` | **PASS** — PRD §6 fixture: 4 adults shared `KES 6,000` vs private `KES 5,500`, separated Sunfish (`KES 3,500`) vs sanctuary (`KES 2,000`). |
| `test_A05_expired_2026_fee_on_2027_date_returns_partial_not_misleading_total` | `A05`, `A14` | **PASS** — Expired `2026-12-31` fee queried on `2027-01-15` returns `PARTIAL` (`complete_total=None`) with known boat subtotal preserved. |
| `test_A05_mixed_currency_never_added_and_stale_fx_rejected` | `A05`, `B2B03` | **PASS** — KES + USD never summed; stale FX rejected; fresh FX applies indicative conversion cleanly. |
| `test_A04_A05_capacity_infants_count_multi_boat_and_overlapping_tariff_rejected` | `A04`, `A05` | **PASS** — Free infants consume vessel capacity (`4+2=6 > 5` -> `planning_boats=2`, `PARTIAL`); overlapping approved tariffs raise `ValidationError`. |
| `test_A05_time_cutoffs_and_duplicate_fee_key_deduplication` | `A05` | **PASS** — Rejects arrivals past `16:30` last entry; duplicate `stable_key` fee added once only. |
| `test_CV01_CV02_direct_native_whatsapp_zero_form_gate_and_optional_planner` | `CV01`, `CV02` | **PASS** — Native 1-tap `wa.me` link rendered on initial SSR across homepage, detail, prices, planner, and B2B agency page. |
| `test_A06_CV03_idempotent_replay_and_409_payload_conflict_and_A11_token_anti_idor` | `A06`, `A11`, `CV03` | **PASS** — Replay returns same `SF-` lead & 1 outbox event; changed payload with same key returns HTTP `409`; guessing `/booking/SF-XXXXX/` returns `404` (IDOR fixed); `/booking/<32-byte-token>/` returns `200` with `private, no-store, noindex`. |
| `test_A07_CONV01_outbox_smtp_outage_retry_dead_letter_and_sla_escalations` | `A07`, `CONV01` | **PASS** — 4 consecutive SMTP outages preserve lead & move alert through 1m/5m/30m retry to `DEAD_LETTER`; 5m/15m SLA escalations emit deduplicated alerts without marking contacted. |
| `test_B2B02_B2B04_B2B05_B2B08_B2B10_section62_synthetic_regression_and_no_hold_guards` | `B2B02`, `B2B04`–`B2B10` | **PASS** — Exact synthetic §6.2 scenario: `KES 8,000` whole boat + `USD 99` sanctuary separately, 60+120 min, pending overtime disclosed, internal margin notes stripped, `NoHoldGuardViolation` blocks bookings & P1 holds, metrics report `KES 8,000` pipeline / `USD 99` third-party / 0 bookings / 0 holds / 0 revenue; explicit later consent unlocks confirmation & suppresses follow-ups; concurrent same-slot allocation rejected. |
| `test_A08_rbac_least_privilege_and_optimistic_version_lock` | `A08` | **PASS** — Content Editor receives HTTP `403` on `/staff/inbox/`; stale concurrent version raises `StaleVersionConflict`. |
| `test_B2B11_B2B12_syntra_isolation_prompt_injection_and_feature_flag_rollback` | `B2B11`, `B2B12`, `CV04` | **PASS** — Syntra fails closed when `FF_SYNTRA_ASSISTANT=False`; detects & escalates prompt injection with zero writes when enabled; turning off `B2B_AGENCY_PAGE`/`GUIDED_PLANNER`/`PREMIUM_MOTION` leaves consumer native WhatsApp intact. |

---

## 2. Live Real-Browser Verification (`http://127.0.0.1:8017/`)

Independently verified in a real Chromium browser across desktop (`1440×900`) and mobile (`390×844`):
- **Homepage Desktop (`1440×900`):** `200 OK`, 0 console errors, 0 failed network requests, 34 AVIF/WebP assets loaded, `0px` horizontal overflow, all Electric sections & hero direct WhatsApp CTA verified.
- **Homepage Mobile (`390×844`):** `0px` horizontal overflow, hero H1 + WhatsApp CTA immediately usable above the fold, sticky bottom action bar visible, mobile `<details>` menu opens cleanly with all 12 links.
- **Live HTMX `/prices/` Estimator:** Tested 3 non-resident adults on Crescent Island -> `POST /estimate/` returned `200 OK` with `Status: PARTIAL`, `KES 7,500.00` (Sunfish) and `USD 99.00` (Crescent Island) kept strictly separate.
- **Optional 3-Step Alpine `/plan-your-ride/`:** Advanced Steps 1 -> 2 -> 3 with `0` phone/email inputs; verified pre-filled `wa.me` link dynamically updated with selected experience, party, date, and hotel.
- **`/travel-agency-partnerships/` & `/experiences/classic-lake-naivasha-boat-ride/`:** `200 OK`, 0 console errors, `0px` horizontal overflow, visible quote-only agency WhatsApp CTA & *"Request quotation — no boat reserved"* button.

---

## 3. External & Pre-Production Gates Remaining (Require Owner Action Before Cutover)

- **`PERF01` (External HubSpot Website Grader 100/100):** Requires a publicly reachable HTTPS staging/production canonical URL; locally all image-size, CSS/JS byte, and zero-3rd-party-request prerequisites are verified.
- **`A01` / `A13` (Dedicated PostgreSQL & Staging Restore Rehearsal):** `config/settings/prod.py` enforces PostgreSQL via `DATABASE_URL` and `RUNBOOK.md` documents `pg_dump`/`pg_restore`; execute on the owner-selected host before cutover.
- **`A14` (Owner Operational Data & 2027 Tariffs):** Supply confirmed domain, dedicated Sunfish phone/WhatsApp, launch coordinates, verified 2027 tariffs/external fees, authorized Captain Peter & James portraits, and fresh Sunfish boat photography per `B2B_RATE_AND_POLICY_GAPS.md`.
- **Independent Codex Audit (§18.2):** Repository, diff, and full evidence pack are ready for Codex independent verification.
