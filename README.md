# Sunfish Boat Rides Naivasha (`sunfish-boat-rides-naivasha`)

Independent specialist Lake Naivasha boat-rides web application built with Django 6, HTMX, Alpine.js, PostgreSQL, and the locked **Electric** design system.

## Quickstart (Local Development / Staging)

```powershell
# 1. Activate environment & install pinned dependencies
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements\dev.txt

# 2. Build responsive AVIF/WebP variants & minified Electric CSS/JS bundles
.\.venv\Scripts\python.exe scripts\build_media_variants.py
.\.venv\Scripts\python.exe scripts\build_assets.py

# 3. Apply migrations, set up least-privilege RBAC roles & seed synthetic staging data
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py setup_rbac_roles
.\.venv\Scripts\python.exe manage.py seed_sunfish_staging

# 4. Run full automated acceptance & leak-gate test suite
.\.venv\Scripts\python.exe manage.py test tests --verbosity=2

# 5. Start local server
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

## Key Operational Commands
- `manage.py run_ops_worker` — Processes outbox email retries (1m/5m/30m backoff), runs 5m/15m SLA escalations, and creates 30d/7d tariff/fee expiry alerts.
- `manage.py check_things_to_do` — Generates export-ready Google Things to do readiness report (never auto-submits).
- `manage.py check --deploy` — Validates production security & startup identity gates (use with `DJANGO_SETTINGS_MODULE=config.settings.prod`).

## Documentation Index
- Phase 0 Discovery & Strategy: [DISCOVERY.md](DISCOVERY.md), [SOURCE_COMPONENT_MATRIX.md](SOURCE_COMPONENT_MATRIX.md), [ARCHITECTURE.md](ARCHITECTURE.md), [CONVERSION_BASELINE_PLAN.md](CONVERSION_BASELINE_PLAN.md), [MEDIA_AUDIT.csv](MEDIA_AUDIT.csv), [B2B_RATE_AND_POLICY_GAPS.md](B2B_RATE_AND_POLICY_GAPS.md), [CONTENT_AND_ASSET_REGISTER.md](CONTENT_AND_ASSET_REGISTER.md), [CATALOGUE_MAPPING.md](CATALOGUE_MAPPING.md), [SEO_URL_MANIFEST.csv](SEO_URL_MANIFEST.csv), [RISK_REGISTER_AND_BACKLOG.md](RISK_REGISTER_AND_BACKLOG.md).
- Build, Craft & Audit Pack: [DESIGN.md](DESIGN.md), [DECISIONS.md](DECISIONS.md), [RUNBOOK.md](RUNBOOK.md), [CHANGELOG.md](CHANGELOG.md), [CONTENT_MATRIX.csv](CONTENT_MATRIX.csv), [TEST_REPORT.md](TEST_REPORT.md).
