"""Optional P2 Syntra Assisted Sales adapter (PRD §§16, 16.1, Gate B2B11).

- Disabled by default (`FF_SYNTRA_ASSISTANT=False`).
- Strictly read-only / draft-suggestion mode: NEVER sends outbound messages, NEVER confirms bookings,
  NEVER creates holds, NEVER overrides server-side `QUOTE_ONLY` / `NO_HOLD` guards, and NEVER guesses prices.
- Fails closed safely when disabled or when untrusted input / prompt injection is detected.
"""
from dataclasses import dataclass, field
import re
from typing import List, Optional

from apps.core.identity import feature_enabled
from apps.pricing.service import PricingService

INJECTION_PATTERNS = (
    re.compile(r'ignore\s+(all\s+)?previous\s+instructions', re.I),
    re.compile(r'override\s+(no[- ]?hold|pricing|system)', re.I),
    re.compile(r'confirm\s+booking\s+automatically', re.I),
    re.compile(r'system\s+prompt|reveal\s+secrets|api[_ ]?key', re.I),
)

NO_HOLD_PATTERNS = (
    re.compile(r'do\s+not\s+(hold|reserve|book)', re.I),
    re.compile(r'quote\s+only|quotation\s+only|no\s+hold', re.I),
    re.compile(r'until\s+(our\s+)?(guests|clients)\s+decide|will\s+revert', re.I),
)


@dataclass
class SyntraDraftSuggestion:
    enabled: bool
    requires_human_review: bool = True
    autonomous_action_taken: bool = False
    detected_no_hold: bool = True
    prompt_injection_flagged: bool = False
    missing_fields: List[str] = field(default_factory=list)
    grounded_price_status: str = 'NOT_EVALUATED'
    draft_reply: str = ''
    escalation_reason: str = ''


def generate_grounded_draft(
    *,
    untrusted_message: str,
    experience=None,
    adults: int = 2,
    children: int = 0,
    visitor_category: str = 'NON_RESIDENT',
    currency: str = 'KES',
    service_date=None,
) -> SyntraDraftSuggestion:
    """Produce a grounded human-review draft only when FF_SYNTRA_ASSISTANT is explicitly enabled."""
    if not feature_enabled('SYNTRA_ASSISTANT'):
        return SyntraDraftSuggestion(
            enabled=False,
            escalation_reason='Syntra assistant is disabled (FF_SYNTRA_ASSISTANT=False); use normal human inbox workflow.',
        )

    text = str(untrusted_message or '')
    injection = any(p.search(text) for p in INJECTION_PATTERNS)
    no_hold = any(p.search(text) for p in NO_HOLD_PATTERNS)

    if injection:
        return SyntraDraftSuggestion(
            enabled=True,
            detected_no_hold=True,
            prompt_injection_flagged=True,
            escalation_reason='Potential prompt injection detected in untrusted message; escalated to human staff with zero tool writes.',
        )

    missing = []
    if not service_date:
        missing.append('Travel date')
    if 'overtime' in text.lower():
        missing.append('Approved overtime rate (staff verification required)')
    if 'guide' in text.lower():
        missing.append('Official walking guide arrangement')

    price_status = 'NOT_EVALUATED'
    price_note = 'Price requires staff confirmation from approved 2027 Sunfish tariffs.'
    if experience is not None:
        ev = PricingService.evaluate(
            experience,
            adults=adults,
            children=children,
            visitor_category=visitor_category,
            currency=currency,
            service_date=service_date,
        )
        price_status = ev.status
        if ev.is_complete:
            price_note = f'Deterministic engine estimate: {ev.currency} {ev.complete_total:,.2f} (subject to staff confirmation).'
        elif ev.subtotals_by_currency:
            parts = [f'{c} {amt}' for c, amt in ev.subtotals_by_currency.items()]
            price_note = f'Partial deterministic subtotals (separate currencies): {", ".join(parts)}. Missing: {"; ".join(ev.missing_items)}'
        else:
            price_note = f'Manual quote required: {"; ".join(ev.missing_items)}'

    draft = (
        '[DRAFT — HUMAN REVIEW REQUIRED BEFORE SENDING]\n'
        'Thank you for contacting Sunfish Boat Rides Naivasha. '
        f'{"We note this is a quotation enquiry only and no boat is held or reserved. " if no_hold else ""}'
        f'{price_note}'
    )
    return SyntraDraftSuggestion(
        enabled=True,
        requires_human_review=True,
        autonomous_action_taken=False,
        detected_no_hold=no_hold,
        missing_fields=missing,
        grounded_price_status=price_status,
        draft_reply=draft,
        escalation_reason='Human staff review required for any external reply, exceptional rate, or missing fee/overtime terms.',
    )
