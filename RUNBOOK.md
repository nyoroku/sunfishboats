# Sunfish Boat Rides Naivasha — Operations, Backup, Restore & Rollback Runbook

## 1. Pre-Production Checklist (MANDATORY OWNER SIGN-OFF BEFORE CUTOVER)
Production settings (`config/settings/prod.py`) enforce hard startup gates and will refuse to boot unless ALL of the following are configured via environment / secrets manager (never committed to Git):
- [ ] `DJANGO_SETTINGS_MODULE=config.settings.prod`, `DEBUG=False`, `SECRET_KEY` (>= 40 random chars)
- [ ] Explicit `ALLOWED_HOSTS` (no `*`) and `CSRF_TRUSTED_ORIGINS` (HTTPS canonical domain)
- [ ] Dedicated PostgreSQL `DATABASE_URL` (completely separate from Nova and Vela)
- [ ] `SUNFISH_PRODUCTION_IDENTITY_VERIFIED=True` with owner-confirmed domain, phone, WhatsApp digits, email, and launch point (zero placeholder or sister-brand signatures)
- [ ] Replace synthetic staging tariffs in `Tariff` and `FeeComponent` with verified 2027 Sunfish & sanctuary schedules
- [ ] Upload owner-authorized Sunfish boat hero photo & Captain Peter / Captain James portraits with consent
- [ ] Configure scheduled cron/worker to run `python manage.py run_ops_worker` every 1–5 minutes
- [ ] Enable `ALLOW_INDEXING=True` ONLY on production cutover (keep `False` + HTTP auth on staging)
- [ ] Run external HubSpot Website Grader on live canonical HTTPS homepage (target 100/100) and record in `RELEASE_METRICS.md`

## 2. Deployment Sequence (Low-Risk / Zero-Data-Loss)
```bash
git fetch origin && git checkout <approved-release-tag>
pip install -r requirements/prod.txt
python scripts/build_assets.py
python manage.py collectstatic --noinput
python manage.py migrate --noinput
python manage.py check --deploy
# Reload Gunicorn & background ops worker
curl -fsS https://<domain>/health/live/
curl -fsS https://<domain>/health/ready/
```

## 3. PostgreSQL Backup & Restore Rehearsal
```bash
# Encrypted daily backup (store off-host in separate bucket)
pg_dump --format=custom --no-owner "$DATABASE_URL" | gpg --symmetric --cipher-algo AES256 -o sunfish_$(date +%F_%H%M).dump.gpg

# Restore rehearsal into isolated test DB
gpg --decrypt sunfish_YYYY-MM-DD.dump.gpg | pg_restore --clean --if-exists --dbname="$RESTORE_TEST_DB_URL"
python manage.py check
```
- Proposed targets (confirm with chosen host): **99.5% uptime**, **RPO 15 minutes** (with PITR WAL archiving), **RTO 4 hours**.

## 4. Incident Playbooks & Rollback
- **Conversion / UI regression:** Immediately flip `FF_PREMIUM_MOTION=False` or `FF_GUIDED_PLANNER=False` or `FF_B2B_AGENCY_PAGE=False` and reload app workers. Native direct WhatsApp remains 100% intact with zero DB rollback required.
- **SMTP / notification outage:** Enquiries continue committing atomically into PostgreSQL & `OutboxEvent`. Staff monitor `/staff/inbox/` directly and trigger `/staff/outbox/retry/` once email recovers.
- **Incorrect tariff published:** Mark tariff `RETIRED` or `is_active=False` in Django Admin (creates `AuditEvent`), causing `PricingService` to immediately fall back to `QUOTE_REQUIRED` / `PARTIAL` rather than showing a wrong total.
- **Code rollback:** Re-deploy prior release tag + static bundle. Only use backwards-compatible migrations; never drop tables/columns containing live enquiries, quotes, or reservations during rollback.
