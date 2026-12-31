"""Authoritative Pricing & Tariff Governance Models (PRD §§6, 6.1, 10)."""
import uuid
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class Tariff(models.Model):
    """Versioned, effective-dated decimal tariff for B2C public retail or restricted B2B net agency rates."""

    CHANNEL_CHOICES = [
        ('PUBLIC_RETAIL', 'Public Retail (B2C)'),
        ('NET_AGENCY', 'Net Agency (B2B Confidential)'),
    ]
    AUDIENCE_CHOICES = [
        ('ALL', 'All Visitors'),
        ('CITIZEN', 'Kenyan Citizen'),
        ('RESIDENT', 'Kenya / EA Resident'),
        ('NON_RESIDENT', 'Non-Resident / International'),
        ('GROUP', 'Group / Charter'),
    ]
    UNIT_CHOICES = [
        ('PER_PERSON', 'Per Person'),
        ('PER_BOAT', 'Per Boat'),
        ('PER_PARTY', 'Per Party'),
    ]
    STATUS_CHOICES = [
        ('DRAFT', 'Draft'),
        ('APPROVED', 'Approved'),
        ('RETIRED', 'Retired'),
    ]

    option = models.ForeignKey('catalogue.ExperienceOption', on_delete=models.CASCADE, related_name='tariffs')
    channel = models.CharField(max_length=20, choices=CHANNEL_CHOICES, default='PUBLIC_RETAIL')
    partner_org = models.ForeignKey(
        'partners.PartnerOrganization',
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name='custom_tariffs',
        help_text='Optional partner-specific net tariff; never exposed publicly.',
    )
    audience_band = models.CharField(max_length=20, choices=AUDIENCE_CHOICES, default='ALL')
    pricing_unit = models.CharField(max_length=20, choices=UNIT_CHOICES, default='PER_BOAT')
    currency = models.CharField(max_length=5, default='KES')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    child_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        help_text='Explicit child seat rate; blank triggers manual review when per-person children are present.',
    )

    effective_from = models.DateField(default=timezone.localdate)
    effective_until = models.DateField(null=True, blank=True)
    approval_status = models.CharField(max_length=16, choices=STATUS_CHOICES, default='DRAFT')
    is_active = models.BooleanField(default=True)
    source_evidence = models.CharField(max_length=255, blank=True, default='')
    approved_by = models.CharField(max_length=120, blank=True, default='')
    approved_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['option', 'channel', 'currency', 'effective_from']
        indexes = [
            models.Index(fields=['option', 'channel', 'currency', 'approval_status', 'is_active']),
            models.Index(fields=['effective_from', 'effective_until']),
        ]

    def __str__(self):
        return f'{self.option} [{self.channel}] {self.currency} {self.amount:,.2f} ({self.effective_from}..{self.effective_until or "open"})'

    def clean(self):
        super().clean()
        errors = {}
        if self.amount is None or self.amount < 0:
            errors['amount'] = 'Tariff amount cannot be negative.'
        if self.child_amount is not None and self.child_amount < 0:
            errors['child_amount'] = 'Child amount cannot be negative.'
        if self.effective_until and self.effective_until < self.effective_from:
            errors['effective_until'] = 'Effective-until date must be on or after effective-from date.'
        if self.channel == 'PUBLIC_RETAIL' and self.partner_org_id:
            errors['partner_org'] = 'Public retail tariffs cannot be tied to a specific partner organization.'
        if self.is_active and self.approval_status == 'APPROVED' and self.option_id:
            qs = Tariff.objects.filter(
                option_id=self.option_id,
                channel=self.channel,
                partner_org_id=self.partner_org_id,
                audience_band=self.audience_band,
                currency=self.currency,
                approval_status='APPROVED',
                is_active=True,
            )
            if self.pk:
                qs = qs.exclude(pk=self.pk)
            if self.effective_until:
                qs = qs.filter(effective_from__lte=self.effective_until)
            qs = qs.filter(models.Q(effective_until__isnull=True) | models.Q(effective_until__gte=self.effective_from))
            if qs.exists():
                errors['effective_from'] = 'Overlapping active approved tariff exists for this option, channel, audience, and currency.'
        if errors:
            raise ValidationError(errors)

    def days_until_expiry(self, today=None) -> int | None:
        if not self.effective_until:
            return None
        return (self.effective_until - (today or timezone.localdate())).days


class FeeComponent(models.Model):
    """Deduplicated by stable_key; separates Sunfish vs sanctuary/park/partner fees & currencies."""

    RECIPIENT_CHOICES = [
        ('SUNFISH', 'Sunfish Boat Rides Naivasha'),
        ('CRESCENT_ISLAND_SANCTUARY', 'Crescent Island Game Sanctuary'),
        ('KWS', 'Kenya Wildlife Service'),
        ('PARTNER_OPERATOR', 'Third-Party Partner'),
    ]
    PAYER_CHOICES = [
        ('TRAVELLER', 'Traveller (Direct)'),
        ('AGENCY', 'Travel Agency'),
        ('OPERATOR', 'Operator Included'),
    ]
    VISITOR_CHOICES = [
        ('ALL', 'All Visitors'),
        ('CITIZEN', 'Kenyan Citizen'),
        ('EA_CITIZEN', 'East African Citizen'),
        ('RESIDENT', 'Kenya Resident'),
        ('AFRICAN_CITIZEN', 'African Citizen'),
        ('NON_RESIDENT', 'Non-Resident (International)'),
        ('STUDENT', 'Student'),
    ]
    STATUS_CHOICES = [
        ('DRAFT', 'Draft'),
        ('APPROVED', 'Approved'),
        ('RETIRED', 'Retired'),
    ]

    stable_key = models.SlugField(max_length=80, help_text='Stable deduplication key, e.g. crescent_island_entry')
    provider_name = models.CharField(max_length=150)
    service_name = models.CharField(max_length=150)
    recipient = models.CharField(max_length=32, choices=RECIPIENT_CHOICES, default='CRESCENT_ISLAND_SANCTUARY')
    payer = models.CharField(max_length=16, choices=PAYER_CHOICES, default='TRAVELLER')
    visitor_category = models.CharField(max_length=24, choices=VISITOR_CHOICES, default='ALL')
    included_in_boat_rate = models.BooleanField(default=False)
    mandatory = models.BooleanField(default=True)

    currency = models.CharField(max_length=5, default='KES')
    adult_amount = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    child_amount = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    student_amount = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)

    effective_from = models.DateField(null=True, blank=True)
    effective_until = models.DateField(null=True, blank=True)
    opening_time = models.TimeField(null=True, blank=True)
    last_entry_time = models.TimeField(null=True, blank=True)
    boarding_deadline = models.TimeField(null=True, blank=True)

    source_url = models.URLField(blank=True, default='')
    last_verified_at = models.DateField(null=True, blank=True)
    approved_by = models.CharField(max_length=120, blank=True, default='')
    approval_status = models.CharField(max_length=16, choices=STATUS_CHOICES, default='DRAFT')
    is_active = models.BooleanField(default=True)
    notes = models.TextField(blank=True, default='')

    class Meta:
        ordering = ['stable_key', 'visitor_category', '-effective_from']
        indexes = [
            models.Index(fields=['stable_key', 'visitor_category', 'approval_status', 'is_active']),
        ]

    def __str__(self):
        return f'{self.provider_name} — {self.service_name} ({self.visitor_category}): {self.currency} {self.adult_amount}'

    def clean(self):
        super().clean()
        errors = {}
        for fld in ('adult_amount', 'child_amount', 'student_amount'):
            val = getattr(self, fld)
            if val is not None and val < 0:
                errors[fld] = 'Fee amounts cannot be negative.'
        if self.effective_from and self.effective_until and self.effective_until < self.effective_from:
            errors['effective_until'] = 'Effective-until must follow effective-from.'
        if self.is_active and self.approval_status == 'APPROVED':
            qs = FeeComponent.objects.filter(
                stable_key=self.stable_key,
                visitor_category=self.visitor_category,
                approval_status='APPROVED',
                is_active=True,
            )
            if self.pk:
                qs = qs.exclude(pk=self.pk)
            if self.effective_until:
                qs = qs.filter(models.Q(effective_from__isnull=True) | models.Q(effective_from__lte=self.effective_until))
            if self.effective_from:
                qs = qs.filter(models.Q(effective_until__isnull=True) | models.Q(effective_until__gte=self.effective_from))
            if qs.exists():
                errors['effective_from'] = 'Overlapping active approved FeeComponent exists for this stable_key and visitor category.'
        if errors:
            raise ValidationError(errors)


class FXRate(models.Model):
    """Explicitly sourced, expiring indicative conversion rate; stale FX is never used."""
    base_currency = models.CharField(max_length=5, default='USD')
    quote_currency = models.CharField(max_length=5, default='KES')
    multiplier = models.DecimalField(max_digits=12, decimal_places=6)
    source = models.CharField(max_length=150)
    captured_at = models.DateTimeField()
    expires_at = models.DateTimeField()
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-captured_at']

    def clean(self):
        super().clean()
        if self.multiplier is None or self.multiplier <= 0:
            raise ValidationError({'multiplier': 'FX multiplier must be positive.'})
        if self.captured_at and self.expires_at and self.expires_at <= self.captured_at:
            raise ValidationError({'expires_at': 'FX expiry must follow capture timestamp.'})


class EstimateSnapshot(models.Model):
    """Immutable server-calculated pricing snapshot bound to enquiries and quotes."""

    STATUS_CHOICES = [
        ('COMPLETE', 'Complete'),
        ('PARTIAL', 'Partial — Missing / External Pending'),
        ('QUOTE_REQUIRED', 'Manual Quote Required'),
        ('INVALID', 'Invalid Input'),
    ]

    uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    pricing_version = models.CharField(max_length=24, default='v2.0')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    inputs_json = models.JSONField(default=dict)
    tariff_ids = models.JSONField(default=list)
    fee_ids = models.JSONField(default=list)
    lines_json = models.JSONField(default=list)
    subtotals_by_recipient = models.JSONField(default=dict)
    subtotals_by_currency = models.JSONField(default=dict)
    warnings_json = models.JSONField(default=list)
    missing_items_json = models.JSONField(default=list)
    expires_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Snapshot {str(self.uuid)[:8]} [{self.status}]'
