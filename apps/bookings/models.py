"""Five-layer commercial booking, quotation, no-hold guardrail, follow-up, and outbox models (PRD §§7, 8, 10)."""
import secrets
import uuid
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

_REF_ALPHABET = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'


def generate_sunfish_reference() -> str:
    return 'SF-' + ''.join(secrets.choice(_REF_ALPHABET) for _ in range(6))


def generate_access_token() -> str:
    return secrets.token_urlsafe(32)


class WebsiteIntent(models.Model):
    """Layer 1: Anonymous website intent / WhatsApp click attempt — NEVER counted as inbound lead or booking."""

    EVENT_CHOICES = [
        ('ESTIMATE_RUN', 'Estimate Calculated'),
        ('WHATSAPP_CLICK', 'WhatsApp Click / Open Attempt'),
        ('CALL_CLICK', 'Call Link Clicked'),
        ('PLANNER_DRAFT', 'Guided Planner Draft'),
    ]

    event_id = models.CharField(max_length=64, unique=True)
    event_type = models.CharField(max_length=24, choices=EVENT_CHOICES)
    segment = models.CharField(max_length=16, default='B2C', choices=[('B2C', 'Consumer'), ('B2B', 'Agency'), ('UNKNOWN', 'Unknown')])
    experience_code = models.CharField(max_length=20, blank=True, default='')
    option_code = models.CharField(max_length=40, blank=True, default='')
    landing_path = models.CharField(max_length=200, blank=True, default='')
    utm_source = models.CharField(max_length=100, blank=True, default='')
    utm_medium = models.CharField(max_length=100, blank=True, default='')
    utm_campaign = models.CharField(max_length=100, blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']


class Enquiry(models.Model):
    """Layer 2: Durable conversation/enquiry record with strict server-side QUOTE_ONLY & NO_HOLD guards."""

    SEGMENT_CHOICES = [
        ('B2C', 'Leisure Guest (B2C)'),
        ('B2B_AGENCY', 'Travel Agency / Tour Operator (B2B)'),
        ('UNKNOWN', 'Unknown'),
    ]
    CHANNEL_CHOICES = [
        ('WEB_FORM', 'Website Enquiry Form'),
        ('WEB_PLANNER', 'Guided Planner Enquiry'),
        ('WEB_AGENCY_FORM', 'Agency Quote Composer'),
        ('WHATSAPP_MANUAL', 'WhatsApp (Staff Verified Inbound)'),
        ('PHONE_MANUAL', 'Phone Call (Staff Logged)'),
        ('EMAIL_MANUAL', 'Email (Staff Logged)'),
    ]
    STAGE_CHOICES = [
        ('NEW', 'New / Unassigned'),
        ('ASSIGNED', 'Assigned'),
        ('VERIFIED_INBOUND', 'Verified Inbound'),
        ('FIRST_REPLY_SENT', 'First Meaningful Reply Sent'),
        ('AWAITING_INFO', 'Awaiting Information'),
        ('QUOTED', 'Quote Sent'),
        ('AWAITING_DECISION', 'Awaiting Guest / Agency Decision'),
        ('FOLLOWUP_DUE', 'Follow-Up Due'),
        ('CONVERTED', 'Confirmed Booking Created'),
        ('LOST', 'Lost'),
        ('CLOSED', 'Closed / Withdrawn'),
    ]
    INTENT_CHOICES = [
        ('QUOTE_ONLY', 'Quote Only — Do Not Hold or Reserve'),
        ('AVAILABILITY_CHECK', 'Availability Check Only'),
        ('BOOKING_REQUEST', 'Booking Request (Subject to Confirmation)'),
    ]
    CONSENT_STATE_CHOICES = [
        ('DENIED', 'Explicitly Denied / No Hold'),
        ('NOT_REQUESTED', 'Not Requested'),
        ('EXPLICITLY_GRANTED', 'Explicitly Granted (With Evidence)'),
    ]
    AWAITING_PARTY_CHOICES = [
        ('STAFF', 'Sunfish Staff'),
        ('GUEST', 'Guest'),
        ('AGENCY', 'Travel Agency'),
        ('NONE', 'None'),
    ]
    LOST_REASON_CHOICES = [
        ('', '—'),
        ('NO_REPLY', 'No Reply'),
        ('PRICE', 'Price / Budget'),
        ('UNAVAILABLE', 'Unavailable / Full'),
        ('WEATHER_OPS', 'Weather / Operational Cancellation'),
        ('CLIENT_CHANGED_PLANS', 'Client Changed Plans'),
        ('DECLINED_WITHDRAWN', 'Declined / Withdrawn'),
    ]

    reference = models.CharField(max_length=24, unique=True, default=generate_sunfish_reference)
    access_token = models.CharField(max_length=64, unique=True, default=generate_access_token, editable=False)
    submission_key = models.UUIDField(null=True, blank=True, unique=True, editable=False)
    payload_hash = models.CharField(max_length=64, blank=True, default='', editable=False)
    version = models.PositiveIntegerField(default=1, help_text='Optimistic concurrency lock version')

    segment = models.CharField(max_length=16, choices=SEGMENT_CHOICES, default='B2C')
    source_channel = models.CharField(max_length=24, choices=CHANNEL_CHOICES, default='WEB_FORM')
    source_evidence = models.CharField(
        max_length=200,
        blank=True,
        default='unknown',
        help_text='Verified acquisition provenance or "unknown" — never guessed.',
    )
    partner_org = models.ForeignKey(
        'partners.PartnerOrganization',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='enquiries',
    )
    agency_name_raw = models.CharField(max_length=200, blank=True, default='')
    agent_reference = models.CharField(max_length=100, blank=True, default='')

    stage = models.CharField(max_length=24, choices=STAGE_CHOICES, default='NEW', db_index=True)
    awaiting_party = models.CharField(max_length=16, choices=AWAITING_PARTY_CHOICES, default='STAFF')
    lost_reason = models.CharField(max_length=32, choices=LOST_REASON_CHOICES, blank=True, default='')
    no_contact_requested = models.BooleanField(default=False)

    # Server-Side No-Hold & Consent Guardrails (§8.2, Gates B2B04 & B2B05)
    intent_type = models.CharField(max_length=24, choices=INTENT_CHOICES, default='BOOKING_REQUEST')
    hold_permission = models.CharField(max_length=24, choices=CONSENT_STATE_CHOICES, default='NOT_REQUESTED')
    hold_consent_evidence = models.CharField(max_length=255, blank=True, default='')
    hold_consent_at = models.DateTimeField(null=True, blank=True)
    hold_consent_actor = models.CharField(max_length=120, blank=True, default='')

    booking_permission = models.CharField(max_length=24, choices=CONSENT_STATE_CHOICES, default='NOT_REQUESTED')
    booking_consent_evidence = models.CharField(max_length=255, blank=True, default='')
    booking_consent_at = models.DateTimeField(null=True, blank=True)
    booking_consent_actor = models.CharField(max_length=120, blank=True, default='')

    # Minimal Necessary Contact Details (never collected for direct click-to-chat)
    contact_name = models.CharField(max_length=150)
    contact_phone = models.CharField(max_length=50, blank=True, default='')
    contact_email = models.EmailField(blank=True, default='')
    preferred_language = models.CharField(max_length=40, blank=True, default='English')

    # Trip Context
    experience = models.ForeignKey('catalogue.Experience', null=True, blank=True, on_delete=models.SET_NULL, related_name='enquiries')
    option = models.ForeignKey('catalogue.ExperienceOption', null=True, blank=True, on_delete=models.SET_NULL, related_name='enquiries')
    pickup = models.ForeignKey('catalogue.PickupOffering', null=True, blank=True, on_delete=models.SET_NULL, related_name='enquiries')
    custom_pickup_note = models.CharField(max_length=200, blank=True, default='')
    preferred_date = models.DateField(null=True, blank=True)
    preferred_time_window = models.CharField(max_length=80, blank=True, default='Morning')
    adults = models.PositiveIntegerField(default=2)
    children = models.PositiveIntegerField(default=0)
    infants = models.PositiveIntegerField(default=0)
    visitor_category = models.CharField(max_length=24, default='CITIZEN')
    requested_currency = models.CharField(max_length=5, default='KES')
    private_requested = models.BooleanField(default=True)
    itinerary_flags = models.JSONField(default=dict, blank=True, help_text='Optional B2B checkboxes: scenic_cruise, island_landing, same_jetty_return, walk_wait')
    private_notes = models.TextField(blank=True, default='', help_text='Never logged, never placed in URLs or WhatsApp links.')
    estimate_snapshot = models.ForeignKey('pricing.EstimateSnapshot', null=True, blank=True, on_delete=models.SET_NULL, related_name='enquiries')

    # Staff Ownership & SLA Timestamps
    assigned_to = models.CharField(max_length=120, blank=True, default='', db_index=True)
    backup_owner = models.CharField(max_length=120, blank=True, default='')
    verified_inbound_at = models.DateTimeField(null=True, blank=True)
    acknowledged_at = models.DateTimeField(null=True, blank=True)
    first_meaningful_reply_at = models.DateTimeField(null=True, blank=True)
    sla_ack_escalated_at = models.DateTimeField(null=True, blank=True)
    sla_reply_escalated_at = models.DateTimeField(null=True, blank=True)
    unanswered_questions = models.TextField(blank=True, default='')

    # Attribution (Non-PII)
    landing_path = models.CharField(max_length=200, blank=True, default='')
    utm_source = models.CharField(max_length=100, blank=True, default='')
    utm_medium = models.CharField(max_length=100, blank=True, default='')
    utm_campaign = models.CharField(max_length=100, blank=True, default='')
    utm_content = models.CharField(max_length=100, blank=True, default='')

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['stage', 'assigned_to', 'created_at']),
            models.Index(fields=['segment', 'stage']),
        ]
        permissions = [
            ('confirm_booking', 'Can verify consent and confirm bookings'),
            ('create_inventory_hold', 'Can create authorized P1 inventory holds'),
            ('issue_quote', 'Can issue approved quotations'),
        ]

    def __str__(self):
        return f'{self.reference} [{self.segment}] {self.contact_name} ({self.stage})'

    @property
    def is_no_hold_locked(self) -> bool:
        return self.intent_type == 'QUOTE_ONLY' or self.hold_permission == 'DENIED'

    @property
    def latest_issued_quote(self):
        return self.quote_revisions.filter(status__in=('ISSUED', 'ACCEPTED')).order_by('-revision_number').first()

    @property
    def party_summary(self) -> str:
        bits = [f'{self.adults} adult' + ('s' if self.adults != 1 else '')]
        if self.children:
            bits.append(f'{self.children} child' + ('ren' if self.children != 1 else ''))
        if self.infants:
            bits.append(f'{self.infants} infant' + ('s' if self.infants != 1 else ''))
        return ', '.join(bits)


class EnquiryActivity(models.Model):
    """Append-only audit trail for every enquiry transition, inbound verification, reply, or consent update."""

    KIND_CHOICES = [
        ('CREATED', 'Enquiry Created'),
        ('INBOUND_VERIFIED', 'Verified Inbound Recorded'),
        ('AUTO_GREETING', 'Automated Greeting (Does Not Count as Useful Reply)'),
        ('MEANINGFUL_REPLY', 'Substantive Human Reply'),
        ('STAGE_CHANGE', 'Stage Transition'),
        ('CONSENT_CHANGE', 'Hold / Booking Consent Updated'),
        ('QUOTE_EVENT', 'Quote Event'),
        ('SLA_ESCALATION', 'SLA Escalation Alert'),
        ('RESERVATION_EVENT', 'Reservation / Hold Event'),
        ('NOTE', 'Internal Note'),
    ]

    enquiry = models.ForeignKey(Enquiry, on_delete=models.CASCADE, related_name='activities')
    kind = models.CharField(max_length=24, choices=KIND_CHOICES)
    actor = models.CharField(max_length=120, default='system')
    previous_stage = models.CharField(max_length=24, blank=True, default='')
    new_stage = models.CharField(max_length=24, blank=True, default='')
    summary = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at', 'pk']


class QuoteRevision(models.Model):
    """Layer 3: Immutable versioned quotation — creating/issuing/sharing NEVER holds or reserves inventory."""

    STATUS_CHOICES = [
        ('DRAFT', 'Draft'),
        ('REVIEWED', 'Reviewed'),
        ('ISSUED', 'Issued to Customer / Agency'),
        ('ACCEPTED', 'Explicitly Accepted'),
        ('EXPIRED', 'Expired'),
        ('SUPERSEDED', 'Superseded'),
        ('WITHDRAWN', 'Withdrawn'),
    ]

    enquiry = models.ForeignKey(Enquiry, on_delete=models.CASCADE, related_name='quote_revisions')
    revision_number = models.PositiveIntegerField(default=1)
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default='DRAFT')
    share_token = models.CharField(max_length=64, unique=True, default=generate_access_token, editable=False)
    share_link_revoked = models.BooleanField(default=False)

    # Scope & Operational Disclosure (§6.1 & §8.2)
    scope_summary = models.TextField()
    boarding_point = models.CharField(max_length=200, default='To be confirmed')
    return_point = models.CharField(max_length=200, default='Same jetty')
    is_private = models.BooleanField(default=True)
    captain_languages = models.CharField(max_length=120, default='English, Swahili (subject to assignment)')
    safety_equipment_note = models.CharField(max_length=240, default='Fitted adult & child life jackets provided; mandatory on open water.')

    candidate_datetime_note = models.CharField(
        max_length=200,
        blank=True,
        default='',
        help_text='Suggested departure time with as-of observation date — NOT a confirmed reservation.',
    )
    availability_observed_at = models.DateTimeField(null=True, blank=True)

    boating_minutes = models.PositiveIntegerField(default=60)
    walking_waiting_minutes = models.PositiveIntegerField(default=0)
    expected_elapsed_minutes = models.PositiveIntegerField(default=60)

    overtime_status = models.CharField(max_length=16, default='PENDING', choices=[('VERIFIED', 'Verified'), ('PENDING', 'Pending')])
    overtime_terms = models.CharField(max_length=240, default='Pending confirmation — overtime rate not yet approved; not assumed free.')
    taxes_status = models.CharField(max_length=24, default='PENDING', choices=[('VERIFIED_ZERO', 'No Additional Compulsory Tax'), ('VERIFIED_INCLUDED', 'Included'), ('PENDING', 'Pending Confirmation')])
    jetty_fee_status = models.CharField(max_length=24, default='PENDING', choices=[('VERIFIED_ZERO', 'No Extra Jetty Fee'), ('VERIFIED_SEPARATE', 'Separate Jetty Fee'), ('PENDING', 'Pending Confirmation')])
    guide_status = models.CharField(max_length=24, default='PENDING', choices=[('INCLUDED', 'Included'), ('SEPARATE', 'Paid Separately'), ('OPTIONAL_TIP', 'Optional Guide Tip'), ('PENDING', 'Pending Confirmation')])

    is_rate_exception = models.BooleanField(default=False)
    exception_approved_by = models.CharField(max_length=120, blank=True, default='')
    exception_reason = models.CharField(max_length=255, blank=True, default='')
    internal_margin_notes = models.TextField(blank=True, default='', help_text='Confidential — NEVER included in customer/agency copy or PDF.')

    valid_until = models.DateTimeField()
    issued_at = models.DateTimeField(null=True, blank=True)
    issued_by = models.CharField(max_length=120, blank=True, default='')
    accepted_at = models.DateTimeField(null=True, blank=True)
    acceptance_evidence = models.CharField(max_length=255, blank=True, default='')
    created_by = models.CharField(max_length=120, default='staff')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['enquiry', '-revision_number']
        constraints = [
            models.UniqueConstraint(fields=['enquiry', 'revision_number'], name='unique_enquiry_quote_revision'),
        ]

    def __str__(self):
        return f'{self.enquiry.reference} Rev {self.revision_number} ({self.status})'

    @property
    def is_expired(self) -> bool:
        return timezone.now() > self.valid_until

    @property
    def pending_items(self) -> list[str]:
        items = []
        if self.overtime_status == 'PENDING':
            items.append('Overtime trigger, billing unit, and rate')
        if self.taxes_status == 'PENDING':
            items.append('Statutory taxes / levy status')
        if self.jetty_fee_status == 'PENDING':
            items.append('Jetty / landing fee status')
        if self.guide_status == 'PENDING':
            items.append('Walking guide arrangement')
        for ln in self.lines.filter(status='PENDING'):
            items.append(ln.label)
        return items

    @property
    def operator_subtotals(self) -> dict[str, str]:
        totals = {}
        for ln in self.lines.filter(recipient='SUNFISH').exclude(status='PENDING'):
            totals[ln.currency] = totals.get(ln.currency, 0) + ln.amount
        return {c: f'{v:,.2f}' for c, v in totals.items()}

    @property
    def third_party_subtotals(self) -> dict[str, str]:
        totals = {}
        for ln in self.lines.exclude(recipient='SUNFISH').exclude(status='PENDING'):
            totals[ln.currency] = totals.get(ln.currency, 0) + ln.amount
        return {c: f'{v:,.2f}' for c, v in totals.items()}

    def render_shareable_whatsapp_quote(self) -> str:
        """Render complete, honest, copyable human-reviewed WhatsApp quote (zero internal notes or margins)."""
        from apps.core.identity import get_active_business_profile
        profile = get_active_business_profile()
        lines_out = [
            f'{profile.public_name} — Quotation ({self.enquiry.reference} / Rev {self.revision_number})',
            f'Valid until: {timezone.localtime(self.valid_until).strftime("%d %b %Y %H:%M EAT")} (Quote only — no boat is held or reserved until explicitly confirmed).',
            '',
            f'Scope: {self.scope_summary}',
            f'Party: {self.enquiry.party_summary} ({self.enquiry.visitor_category})',
            f'Boat arrangement: {"Private whole boat" if self.is_private else "Shared boat"} | Boarding/Return: {self.boarding_point} -> {self.return_point}',
            f'Duration: {self.boating_minutes} min boating'
            + (f' + {self.walking_waiting_minutes} min walk/wait' if self.walking_waiting_minutes else '')
            + f' (approx. {self.expected_elapsed_minutes} min total elapsed, excluding separate road transport).',
        ]
        if self.candidate_datetime_note:
            lines_out.append(f'Suggested departure (subject to recheck before booking): {self.candidate_datetime_note}')
        lines_out.append('')
        lines_out.append('Pricing Breakdown (Separate Currencies & Payees):')
        for ln in self.lines.all():
            amt_txt = 'TO BE CONFIRMED' if ln.status == 'PENDING' else f'{ln.currency} {ln.amount:,.2f}'
            lines_out.append(f'- {ln.label}: {amt_txt} ({ln.unit_basis} | Paid to: {ln.get_recipient_display()} | Payer: {ln.get_payer_display()})')

        lines_out.append('')
        lines_out.append(f'Taxes: {self.get_taxes_status_display()} | Jetty fees: {self.get_jetty_fee_status_display()} | Guide: {self.get_guide_status_display()}')
        lines_out.append(f'Overtime: {self.overtime_terms}')
        lines_out.append(f'Safety & Captain: {self.safety_equipment_note} Languages: {self.captain_languages}.')

        pending = self.pending_items
        if pending:
            lines_out.append('')
            lines_out.append('Pending items requiring confirmation (quote is NOT all-inclusive): ' + '; '.join(pending))
        return '\n'.join(lines_out)


class QuoteLine(models.Model):
    """Immutable line item on a QuoteRevision."""

    RECIPIENT_CHOICES = [
        ('SUNFISH', 'Sunfish Boat Rides Naivasha'),
        ('CRESCENT_ISLAND_SANCTUARY', 'Crescent Island Game Sanctuary'),
        ('KWS', 'Kenya Wildlife Service'),
        ('PARTNER_OPERATOR', 'Third-Party Partner'),
    ]
    PAYER_CHOICES = [
        ('AGENCY', 'Agency'),
        ('TRAVELLER', 'Traveller'),
        ('OPERATOR', 'Included by Operator'),
    ]
    STATUS_CHOICES = [
        ('INCLUDED', 'Included'),
        ('EXCLUDED_SEPARATE', 'Payable Separately'),
        ('PENDING', 'Pending Confirmation'),
    ]

    quote = models.ForeignKey(QuoteRevision, on_delete=models.CASCADE, related_name='lines')
    label = models.CharField(max_length=220)
    amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    currency = models.CharField(max_length=5, default='KES')
    unit_basis = models.CharField(max_length=80, default='whole boat')
    recipient = models.CharField(max_length=32, choices=RECIPIENT_CHOICES, default='SUNFISH')
    payer = models.CharField(max_length=16, choices=PAYER_CHOICES, default='TRAVELLER')
    mandatory = models.BooleanField(default=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='INCLUDED')
    fee_evidence = models.CharField(max_length=255, blank=True, default='')

    class Meta:
        ordering = ['pk']


class FollowUpTask(models.Model):
    """Internal review / permitted follow-up task with automatic dedupe and suppression on closure."""

    KIND_CHOICES = [
        ('INTERNAL_REVIEW', 'Internal Staff Review (No Unsolicited Guest Nudge)'),
        ('AUTHORIZED_OUTBOUND', 'Human-Reviewed Permitted Outbound'),
    ]
    STATUS_CHOICES = [
        ('OPEN', 'Open'),
        ('DONE', 'Completed'),
        ('SUPPRESSED', 'Suppressed (Closed / No-Contact / Confirmed)'),
    ]

    enquiry = models.ForeignKey(Enquiry, on_delete=models.CASCADE, related_name='follow_up_tasks')
    owner = models.CharField(max_length=120)
    due_at = models.DateTimeField()
    kind = models.CharField(max_length=24, choices=KIND_CHOICES, default='INTERNAL_REVIEW')
    purpose = models.CharField(max_length=240)
    dedupe_key = models.CharField(max_length=140, unique=True)
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default='OPEN')
    outcome_note = models.CharField(max_length=255, blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['due_at', 'pk']


class ReservationHold(models.Model):
    """Layer 4: Independent inventory hold (P1) or confirmed reservation — strictly decoupled from QuoteRevision."""

    STATE_CHOICES = [
        ('HELD', 'Authorized Expiring Hold (P1)'),
        ('CONFIRMED', 'Confirmed Reservation'),
        ('RESCHEDULED', 'Rescheduled'),
        ('CANCELLED', 'Cancelled'),
        ('COMPLETED', 'Completed'),
        ('NO_SHOW', 'No-Show'),
        ('EXPIRED_HOLD', 'Hold Expired'),
    ]

    enquiry = models.ForeignKey(Enquiry, on_delete=models.PROTECT, related_name='reservations')
    accepted_quote = models.ForeignKey(QuoteRevision, on_delete=models.PROTECT, related_name='reservations')
    state = models.CharField(max_length=20, choices=STATE_CHOICES, default='CONFIRMED')

    service_date = models.DateField(db_index=True)
    departure_slot = models.CharField(max_length=40, default='09:00')
    resource_label = models.CharField(max_length=80, default='Vessel-1', help_text='Allocated vessel/crew key for overlap checks')
    boats_allocated = models.PositiveSmallIntegerField(default=1)
    operator_confirmed_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    operator_currency = models.CharField(max_length=5, default='KES')

    hold_expires_at = models.DateTimeField(null=True, blank=True)
    consent_evidence = models.CharField(max_length=255)
    confirmed_by = models.CharField(max_length=120)
    confirmed_at = models.DateTimeField(default=timezone.now)
    completed_at = models.DateTimeField(null=True, blank=True)
    cancellation_reason = models.CharField(max_length=255, blank=True, default='')

    class Meta:
        ordering = ['-confirmed_at']
        constraints = [
            # Prevents double allocation of the same vessel/date/slot under concurrent transactions
            models.UniqueConstraint(
                fields=['service_date', 'departure_slot', 'resource_label'],
                condition=models.Q(state__in=('HELD', 'CONFIRMED')),
                name='unique_active_vessel_slot_allocation',
            ),
        ]

    def __str__(self):
        return f'Reservation {self.enquiry.reference} [{self.state}] {self.service_date} {self.departure_slot} ({self.resource_label})'


class PaymentRecord(models.Model):
    """Layer 5: Independent verified payment record (P1 feature-flagged; never implied by quote or click)."""

    STATE_CHOICES = [
        ('NOT_REQUIRED', 'Not Required'),
        ('PENDING', 'Pending'),
        ('SETTLED', 'Verified Settled'),
        ('FAILED', 'Failed'),
        ('REFUNDED', 'Refunded / Reversed'),
    ]

    reservation = models.ForeignKey(ReservationHold, on_delete=models.PROTECT, related_name='payments')
    idempotency_key = models.CharField(max_length=80, unique=True)
    provider = models.CharField(max_length=40, default='MANUAL_VERIFIED')
    provider_reference = models.CharField(max_length=120, blank=True, default='', db_index=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=5, default='KES')
    state = models.CharField(max_length=20, choices=STATE_CHOICES, default='PENDING')
    verified_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']


class OutboxEvent(models.Model):
    """Durable transactional outbox for staff notifications & SLA escalations (zero lost leads on SMTP outage)."""

    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('DELIVERED', 'Delivered'),
        ('RETRYING', 'Failed (Retrying)'),
        ('DEAD_LETTER', 'Dead Letter (Staff Attention)'),
    ]
    RETRY_BACKOFF_MINUTES = (1, 5, 30)

    event_id = models.CharField(max_length=120, unique=True)
    enquiry = models.ForeignKey(Enquiry, null=True, blank=True, on_delete=models.CASCADE, related_name='outbox_events')
    event_type = models.CharField(max_length=48)
    channel = models.CharField(max_length=24, default='email')
    payload_json = models.JSONField(default=dict, blank=True, help_text='Non-PII operational summary only')
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default='PENDING', db_index=True)
    attempt_count = models.PositiveSmallIntegerField(default=0)
    next_retry_at = models.DateTimeField(null=True, blank=True)
    last_error = models.TextField(blank=True, default='')
    delivered_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at', 'pk']

    def record_success(self):
        self.attempt_count += 1
        self.status = 'DELIVERED'
        self.delivered_at = timezone.now()
        self.next_retry_at = None
        self.last_error = ''
        self.save(update_fields=['attempt_count', 'status', 'delivered_at', 'next_retry_at', 'last_error'])

    def record_failure(self, err: str):
        from datetime import timedelta
        self.attempt_count += 1
        self.last_error = str(err)[:500]
        if self.attempt_count <= len(self.RETRY_BACKOFF_MINUTES):
            self.status = 'RETRYING'
            self.next_retry_at = timezone.now() + timedelta(minutes=self.RETRY_BACKOFF_MINUTES[self.attempt_count - 1])
        else:
            self.status = 'DEAD_LETTER'
            self.next_retry_at = None
        self.save(update_fields=['attempt_count', 'status', 'next_retry_at', 'last_error'])


class DeliveryAttempt(models.Model):
    outbox_event = models.ForeignKey(OutboxEvent, on_delete=models.CASCADE, related_name='attempts')
    attempted_at = models.DateTimeField(auto_now_add=True)
    succeeded = models.BooleanField(default=False)
    detail = models.TextField(blank=True, default='')

    class Meta:
        ordering = ['-attempted_at']
