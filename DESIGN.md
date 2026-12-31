# Sunfish Boat Rides Naivasha — Electric Design System & Craft Specification

**Status:** Implemented & Token-Locked (`tests/test_leak_gate_and_seo.py::test_A11_static_files_zero_sister_brand_leakage_and_DESIGN01_locked_tokens`)  
**Visual Guide:** `Sunfish Boat Adventures on Lake Naivasha.png` (approved concept, 27 Dec 2026)

## 1. Locked Color & Typography Tokens (`static/css/tokens.css`)
| Token | Hex | Application |
|---|---|---|
| `--sf-obsidian` | `#131218` | Headlines, dark editorial band, sticky header, footer |
| `--sf-ultraviolet` | `#6750E8` | Primary search CTA, final banner, focus ring |
| `--sf-acid-lime` | `#C8F04A` | High-priority CTAs (`#131218` text ONLY — never lime text on white) |
| `--sf-ice-lavender` | `#EEF1FF` | Assurance strip, planning strip, estimator & composer bands |
| `--sf-white` | `#FFFFFF` | Page surfaces & cards |
| `--sf-muted-ink` | `#515266` | Secondary body & metadata |
| `--sf-border` | `#DDE1EB` | 1px card borders & dividers |
| `--sf-accessible-violet` | `#5138C9` | Links & accessible solid violet text |
| Semantic | `#16734B` / `#945700` / `#B42318` | Success, warning, error |

- **Display headings:** `Bricolage Grotesque` (600–800, self-hosted OFL WOFF2)
- **Body & UI:** `IBM Plex Sans` (400–600, self-hosted OFL WOFF2)

## 2. Measured Asset Budgets (Zero Third-Party Requests)
- `sunfish-bundle.min.css`: **17.7 KB raw | 4.3 KB gzipped** (Budget: `<= 60 KB`)
- `sunfish-bundle.min.js`: **4.5 KB raw | 1.5 KB gzipped**
- `sunfish-motion.min.js` (`FF_PREMIUM_MOTION`): **2.3 KB raw | 0.9 KB gzipped** (Budget: `<= 25 KB` gz)
- Vendored `htmx.min.js` + `alpine.min.js` + custom JS: **~33 KB gzipped total** (Budget: `<= 120 KB`)
- Responsive art-directed Lake Naivasha variants: **250 AVIF+WebP files across 16 keys**, largest 1600w desktop hero WebP = **191.7 KB**, mobile 4:5 hero = **<= 60 KB** (Budget: `<= 350 KB`), separate `<source media="(max-width: 767px)">` and `<source media="(min-width: 768px)">` so mobile & desktop never download each other's hero!

## 3. Selective 7-Pillar Progressive Motion (`static/js/sunfish-motion.js`)
1. **Section transitions:** Ultraviolet/obsidian/lavender architectural bands with clean spacing and zero CLS.
2. **Page transitions:** Native fast navigation with zero exit delay; direct URLs, back/forward, and middle-click preserved.
3. **Parallax:** Restrained hero crop shift (`<= 24px`, bounded `rAF`, fine-pointer desktop only, disabled on save-data/low-memory/reduced-motion).
4. **Scroll reveals:** Once-only `IntersectionObserver` (`16px` slide, `380ms`, capped `55ms` peer stagger <= `165ms`); content renders 100% visible in static HTML & print if JS is disabled.
5. **Cursor interactions:** `@media (hover: hover) and (pointer: fine)` card lift & image zoom only; native cursor retained.
6. **Media showcase:** Art-directed responsive `<picture>` with explicit `width`/`height` and `aspect-ratio`; zero autoplay video.
7. **Micro-interactions:** Instant HTMX server-side estimator updates (`hx-sync="this:replace"`), anti-double-tap pending submit state, keyboard-aware mobile sticky bar dismissal, copy-to-clipboard quote button feedback.
