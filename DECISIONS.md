# Architecture & Product Decisions Log (ADR)

| ADR | Date | Decision | Rationale & Alternatives Rejected |
|---|---|---|---|
| **ADR-001** | 2026-12-31 | Greenfield Django 6 monolith (`sunfish-boat-rides-naivasha`) selectively porting Vela (`deab64bf`) & Nova (`71b8de0a`) patterns | Avoids Vela's 5 stacked CSS systems (76.1 KB), 3 duplicate pricing engines, 80 legacy tours, 153 redirects, 338 bulk guides, and `stays`/`packages` scope creep while keeping clean initial PostgreSQL migrations. |
| **ADR-002** | 2026-12-31 | Single authoritative `PricingService.evaluate()` (`apps/pricing/service.py`) | Eliminates multi-calculator drift observed in Vela; enforces decimal money, recipient/currency separation, expired 2026->2027 partial handling, overlap rejection, and shared B2C/B2B rules. |
| **ADR-003** | 2026-12-31 | High-entropy 32-byte `access_token` on `/booking/<token>/` | Fixes Vela `EnquiryThanksView` short-reference enumeration (IDOR). |
| **ADR-004** | 2026-12-31 | Strict `ALLOWED_HOSTS` & zero runtime `CSRF_TRUSTED_ORIGINS` mutation | Fixes critical CSRF origin bypass discovered in Vela `tours/attribution.py:27–38`. |
| **ADR-005** | 2026-12-31 | Five separated commercial state layers + server-side `NoHoldGuardViolation` | Enforces PRD §§6.2, 7, 8.2: `QUOTE_ONLY` / `hold_permission=DENIED` cannot be bypassed by UI, retries, staff override, or future P2 Syntra until explicit audited consent is recorded. |
| **ADR-006** | 2026-12-31 | Art-directed `16:9` / `4:5` / `4:3` / `16:10` AVIF+WebP pipeline via Pillow | Fixes root cause of Vela's 94/100 Website Grader image-size failure (portrait photo cropped into landscape hero + 758 KB files); largest Sunfish desktop hero is 191.7 KB. |
| **ADR-007** | 2026-12-31 | Zero-Node Python asset bundler (`scripts/build_assets.py`) + self-hosted OFL WOFF2 + vendored HTMX/Alpine | Delivers 0 third-party network requests, 4.3 KB gz CSS, 33 KB gz total JS, repeatable deploys without Node runtime dependency. |
| **ADR-008** | 2026-12-31 | Independent server-side feature flags (`SUNFISH_FEATURES`) | Allows toggling optional planner, motion, B2B page, P1 partner workspace/holds/payments, and P2 Syntra without risking direct native WhatsApp control path. |
