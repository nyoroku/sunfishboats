# Changelog — Sunfish Boat Rides Naivasha

## [2.0.0-rc4] — 2026-12-31
### 200-Guide Captain's Journal Expansion (100 Captain Peter / 100 Captain James)
- Built modular Vela-format renderer (`apps/editorial/renderer.py`) and 9 specialized content clusters (`apps/editorial/clusters/cluster_01..09`) adding 180 distinct guides to the 20 flagship guides for an exact total of **200 original Sunfish Boat Rides Naivasha guides** (`100 Captain Peter` on pricing, budgets, Nairobi/regional transport, hotels/jetties, Crescent Island combos & group/B2B occasions; `100 Captain James` on hippo/freshwater ecology, 400+ bird species, sunrise/sunset photography, 12 monthly weather guides, safety & reviews).
- Created fail-closed bulk seeder `apps/editorial/management/commands/seed_200_guides.py` verifying 200 unique slugs/titles, exact 100/100 split, and zero sister-brand leakage, integrated into `seed_sunfish_staging`.
- Added accessible pagination (`18` per page) to `/journal/` preserving `?captain=` and `?cluster=` filters, and capped captain profile previews to 12 featured guides with a link to all 100 guides per captain.
- Verified **22/22** automated tests passing including full 200-guide leak scan, Vela article format, pagination, and 200+ `/journal/` sitemap entries.

## [2.0.0-rc3] — 2026-12-31
### Vela/Nova Homepage Spin, Vela Article Format, 10/10 Captain Authorship, Logo & Dedicated Phone
- Updated brand logo in header and footer (`templates/base.html`) to **`sunfish. BOAT RIDES NAIVASHA`**.
- Configured owner-confirmed dedicated phone & WhatsApp line **`+254 742 410 325`** (`0742410325` / `wa.me/254742410325`) across `config/settings/base.py`, `BusinessProfile`, `seed_sunfish_staging.py`, and all native WhatsApp CTAs.
- Added CC0 StockSnap portraits of smiling Black men for **Captain Peter** and **Captain James**, processed through `scripts/build_media_variants.py` into responsive AVIF/WebP (`278` variants across `18` keys).
- Rebuilt homepage copywriting (`templates/core/home.html`) with an original Sunfish spin on Vela & Nova's persuasive commercial flow: Hotel-First prompt, 2027 Quick Facts, 3-pillar Sunfish Lake-Access Standard, 3-card Morning/Midday/Sunset Timing Guide, Crescent Island volcanic-rim walking safari + fee table, **Meet Captain Peter & Captain James** portrait cards, live HTMX estimator, Captain's Journal with captain filter pills, and Direct Reservations Desk (`+254 742 410 325`).
- Rebuilt Captain's Journal detail (`templates/editorial/journal_detail.html`), list (`journal_list.html`), and Captain profiles (`captain_list.html`, `captain_detail.html`) in the Vela editorial format (`THE SHORT ANSWER`, auto-anchored `IN THIS GUIDE` TOC, `RECOMMENDED NEXT STEP`, `WRITTEN BY SUNFISH CAPTAIN` portrait bio card with peer-reviewer attribution, `SOURCES & FACT CHECKING`, and `KEEP EXPLORING`).
- Divided all 20 guides equally (**10 Captain Peter** on pricing, Crescent Island, family, groups & Nairobi logistics; **10 Captain James** on wildlife, birding, crocodiles, swimming, malaria, photography & weather safety) with `?captain=` filtering on `/journal/`.
- Verified **22/22** passing automated tests (`manage.py test tests`).

## [2.0.0-rc2] — 2026-12-31
### Content Breadth, 2027 Footer & 10-Language Internationalization
- Upgraded footer copyright and policy notes to **`© 2027 Sunfish Boat Rides Naivasha`** and reinforced `Sunfish Boat Rides Naivasha` branding across header, hero, body copy, and footer.
- Enabled full **10-language Django internationalization (`i18n_patterns`)**: English (`en`, default without prefix), Swahili (`sw`), German (`de`), French (`fr`), Spanish (`es`), Italian (`it`), Portuguese (`pt`), Dutch (`nl`), Simplified Chinese (`zh-hans`), and Arabic (`ar` with automatic `dir="rtl"`), complete with header language switcher, `hreflang` alternates + `x-default`, `LocalizedHomeSitemap`, and compiled `.mo` catalogs (`scripts/compile_i18n.py`).
- Enriched homepage (`templates/core/home.html`) to 14 sections matching Vela/Nova's commercial and informational breadth in 100% original Sunfish copy inside the locked Electric design system (`sunfish-bundle.min.css` = `4.7 KB` gz): 2027 Quick Facts AEO/GEO box, collapsible HTMX Hotel Jetty Checker, 3-card timings section, Crescent Island fee table, live homepage HTMX Trip Cost Estimator, 6-photo gallery strip, 12 topic quick-navigation pills, 6 featured guides, and 10 homepage FAQs.
- Authored **20 deep, structured HTML original Lake Naivasha guides** (`apps/editorial/sunfish_guides_data.py`) covering hourly cruise cost, zero general lake entrance fee, crocodiles, swimming/bilharzia, malaria altitude facts, Nairobi matatu & road access, Hell's Gate & Ol Njorowa Gorge, Great Rift Valley Viewpoint, operator comparison, photography, weather, family safety, and B2B agency charters—plus **17 comprehensive FAQs**.
- Expanded automated test suite to **21 passing tests** verifying all 10 locales, Arabic RTL, `hreflang`, `© 2027` footer, enriched homepage sections, and all 20 original guides with zero sister-brand leaks.

## [2.0.0-rc1] — 2026-12-31
### Phase 0 — Discovery & Governance
- Completed read-only inspection & isolated tests of Nova (`71b8de0a`, 57/57 OK) and Vela (`deab64bf`, 75/75 OK).
- Delivered full Phase 0 pack: `DISCOVERY.md`, `SOURCE_COMPONENT_MATRIX.md`, `ARCHITECTURE.md`, `CONVERSION_BASELINE_PLAN.md`, `MEDIA_AUDIT.csv`, `B2B_RATE_AND_POLICY_GAPS.md`, `CONTENT_AND_ASSET_REGISTER.md`, `CATALOGUE_MAPPING.md`, `SEO_URL_MANIFEST.csv`, `RISK_REGISTER_AND_BACKLOG.md`.

### Phase 1–4 — Independent Electric Platform Build
- Initialized independent `sunfish-boat-rides-naivasha` repository with environment-split settings (`dev`, `staging`, `prod`), PostgreSQL support, production startup identity guard, strict `ALLOWED_HOSTS`, `SecurityHeadersMiddleware`, and PII-redacting structured logging.
- Built locked Electric Design System (`4.3 KB` gz CSS, self-hosted OFL Bricolage Grotesque & IBM Plex Sans WOFF2, vendored HTMX/Alpine, zero third-party requests) matching approved homepage concept.
- Built art-directed AVIF/WebP responsive media pipeline (`250` variants across `16` Lake Naivasha keys; largest 1600w desktop hero `191.7 KB`).
- Built single authoritative `PricingService`, normalized `S01`–`S13` catalogue, 13 hotel pickup candidates (`UNKNOWN` default), `/prices/`, `/crescent-island/`, `/hotel-pickup/`, and `POST /estimate/`.
- Built 1-tap direct WhatsApp across all surfaces, optional 3-step `/plan-your-ride/`, atomic idempotent `POST /booking/request/` (replay + HTTP 409 conflict + outbox retry worker), high-entropy `/booking/<access_token>/` (eliminating Vela IDOR), 5-layer commercial state model with server-side `NoHoldGuardViolation`, RBAC Staff Lead Inbox, copyable WhatsApp Quote Desk, SLA 5m/15m escalations, and Commercial Dashboard.
- Built feature-flagged `/travel-agency-partnerships/` & agency quote composer, Captains **Peter & James**, 10 original Captain's Journal launch guides, unified JSON-LD `@graph`, canonical XML sitemaps, `ALLOW_INDEXING`-aware `robots.txt`, and P2-gated fail-closed Syntra adapter.

### Phase 5 — Selective Motion, Acceptance Tests & Audit Readiness
- Implemented feature-flagged 7-pillar progressive motion (`sunfish-motion.min.js`, `0.9 KB` gz) with strict `prefers-reduced-motion` and JS-off degradation.
- Verified all 17 acceptance & regression tests (covering A01–A15, CV01–CV05, CONV01, DESIGN01, IMG01, PERF02, B2B01–B2B12, §6.2 synthetic B2B fixture, and sister-brand leakage scanner).
