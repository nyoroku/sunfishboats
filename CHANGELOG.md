# Changelog — Sunfish Boat Rides Naivasha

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
