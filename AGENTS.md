# AGENTS.md — Sunfish Boat Rides Naivasha

## Governing Rules for Implementation & Audit Agents
1. **Independent Brand Identity:** Official name is strictly **Sunfish Boat Rides Naivasha**. Never reuse Nova, Vela, Salambo, or Sunfish Tours phone numbers, WhatsApp digits, domains, emails, logos, captain profiles, articles, reviews, or customer data.
2. **Read-Only Source Policy:** Never modify `C:\nova`, `C:\Vela`, or `C:\sunfishtours` repositories, databases, or deployments.
3. **Single Sources of Truth:**
   - Pricing: `apps/pricing/service.py::PricingService.evaluate()`
   - Canonical URLs & WhatsApp links: `apps/core/identity.py`
   - Business identity: `apps/core/models.py::BusinessProfile`
   - JSON-LD graph: `apps/seo/schema.py`
   - Commercial state & no-hold guards: `apps/bookings/state_machine.py`
   - Responsive media: `apps/core/media.py` + `scripts/build_media_variants.py`
4. **Non-Negotiable Conversion & Commercial Guardrails:**
   - Direct native WhatsApp must remain 1-tap with zero mandatory form, login, consent wall, or analytics gate.
   - `QUOTE_ONLY` and `hold_permission=DENIED` are enforced server-side in `state_machine.py` (`NoHoldGuardViolation`). Never infer hold/booking permission from enquiry prose or allow manual overrides without audited explicit consent.
   - Never sum mixed KES + USD currencies or publish unverified 2027 tariffs as final totals.
5. **Production Release Gate:** Never deploy to production or send real external messages without written owner approval and signed-off Codex independent audit.
