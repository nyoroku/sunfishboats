"""Normalized Experience Catalogue, Options, Pickup Directory, and GBP Readiness models."""
import uuid
from django.core.exceptions import ValidationError
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify


class ExperienceQuerySet(models.QuerySet):
    def published(self):
        return self.filter(is_active=True, status='PUBLISHED')


class Experience(models.Model):
    objects = ExperienceQuerySet.as_manager()

    STATUS_CHOICES = [
        ('DRAFT', 'Draft'),
        ('FACT_CHECK', 'Fact Check'),
        ('READY', 'Ready'),
        ('PUBLISHED', 'Published'),
        ('PAUSED', 'Paused'),
        ('ARCHIVED', 'Archived'),
    ]
    CATEGORY_CHOICES = [
        ('wildlife', 'Wildlife'),
        ('crescent-island', 'Crescent Island'),
        ('sunrise-sunset', 'Sunrise and Sunset'),
        ('private-family', 'Private and Family'),
        ('birding-photography', 'Birding and Photography'),
        ('groups-day-trips', 'Groups and Day Trips'),
    ]

    uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    code = models.CharField(max_length=12, unique=True, help_text='Normalized Sunfish code S01–S15')
    title = models.CharField(max_length=200)
    short_card_title = models.CharField(max_length=120, blank=True, default='')
    slug = models.SlugField(max_length=200, unique=True)
    category = models.CharField(max_length=32, choices=CATEGORY_CHOICES, default='wildlife')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='DRAFT')
    is_active = models.BooleanField(default=True)
    is_featured_on_home = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)

    duration_min_minutes = models.PositiveIntegerField(default=60)
    duration_max_minutes = models.PositiveIntegerField(default=60)
    duration_confirmed = models.BooleanField(default=False)
    max_capacity = models.PositiveIntegerField(default=7)
    capacity_confirmed = models.BooleanField(default=False)

    direct_answer = models.TextField(blank=True, help_text='Concise 40–80 word direct opening answer')
    summary = models.CharField(max_length=320)
    body = models.TextField()
    route_narrative = models.TextField(blank=True)
    wildlife_note = models.TextField(
        blank=True,
        default='Lake Naivasha is home to hippo pods and rich birdlife. Wildlife is wild and sightings are never guaranteed.',
    )
    meeting_instructions = models.TextField(
        blank=True,
        default='Exact departure jetty and arrival instructions are confirmed directly by our team before your ride.',
    )
    accessibility_notes = models.TextField(
        blank=True,
        default='Please tell us about mobility needs or young children when enquiring so we prepare suitable boarding assistance and life-jacket sizing.',
    )
    child_policy = models.TextField(
        blank=True,
        default='Children are welcome with adult supervision. Fitted life jackets are mandatory on open water, and every rider counts toward boat capacity.',
    )
    weather_policy = models.TextField(
        blank=True,
        default='Morning water is typically calmest. If afternoon wind or rain exceeds safe thresholds, departures are rescheduled or adjusted for safety.',
    )
    cancellation_policy = models.TextField(
        blank=True,
        default='Weather-related safety reschedules carry no penalty. Standard cancellation terms are confirmed clearly in writing with your quote.',
    )
    best_for = models.CharField(max_length=200, blank=True, default='Couples, families, wildlife watchers')

    hero_photo_key = models.CharField(max_length=60, default='shoreline')
    gallery_photo_keys = models.CharField(max_length=300, blank=True, default='hippos,fish-eagles,sunset')

    seo_title = models.CharField(max_length=70, blank=True, default='')
    meta_description = models.CharField(max_length=160, blank=True, default='')
    reviewer = models.CharField(max_length=120, blank=True, default='')
    last_reviewed_at = models.DateField(null=True, blank=True)
    google_things_to_do_eligible = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['order', 'code']
        indexes = [
            models.Index(fields=['status', 'is_active', 'order']),
            models.Index(fields=['category', 'status']),
        ]

    def __str__(self):
        return f'{self.code} — {self.title}'

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('catalogue:experience_detail', kwargs={'slug': self.slug})

    @property
    def card_title(self) -> str:
        return self.short_card_title or self.title

    @property
    def duration_display(self) -> str:
        if not self.duration_confirmed:
            return 'Duration confirmed on enquiry'
        if self.duration_min_minutes == self.duration_max_minutes:
            if self.duration_min_minutes % 60 == 0:
                hrs = self.duration_min_minutes // 60
                return f'{hrs} hour' + ('s' if hrs != 1 else '')
            return f'{self.duration_min_minutes} min'
        return f'{self.duration_min_minutes}–{self.duration_max_minutes} min'

    @property
    def capacity_display(self) -> str:
        if not self.capacity_confirmed:
            return 'Capacity confirmed on enquiry'
        return f'Up to {self.max_capacity} guests per boat'

    @property
    def gallery_keys(self) -> list[str]:
        keys = [self.hero_photo_key]
        for k in (self.gallery_photo_keys or '').split(','):
            k = k.strip()
            if k and k not in keys:
                keys.append(k)
        return keys

    def starting_public_tariff(self, currency: str = 'KES', on_date=None):
        """Return lowest approved public retail tariff via the single PricingService date rules."""
        from apps.pricing.models import Tariff
        day = on_date or timezone.localdate()
        qs = (
            Tariff.objects.filter(
                option__experience=self,
                option__is_active=True,
                option__status='APPROVED',
                option__quote_only=False,
                channel='PUBLIC_RETAIL',
                currency=currency.upper(),
                approval_status='APPROVED',
                is_active=True,
                effective_from__lte=day,
            )
            .filter(models.Q(effective_until__isnull=True) | models.Q(effective_until__gte=day))
            .select_related('option')
            .order_by('amount', 'option__order')
        )
        return qs.first()

    def publication_issues(self) -> list[str]:
        issues = []
        if not self.title or not self.summary or not self.body or not self.direct_answer:
            issues.append('Complete title, summary, direct answer, and body.')
        if not self.seo_title or not self.meta_description:
            issues.append('Complete SEO title and meta description.')
        if not self.reviewer or not self.last_reviewed_at:
            issues.append('Record reviewer and last-reviewed date.')
        if not self.options.filter(is_active=True).exists():
            issues.append('Add at least one active booking option.')
        return issues


class ExperienceOption(models.Model):
    """Concrete bookable option (private boat, shared seat, transfer+wait, combined walk, or group)."""

    MODE_CHOICES = [
        ('SHARED', 'Shared Seat'),
        ('PRIVATE', 'Private Boat'),
        ('GROUP', 'Group / Multi-Boat'),
    ]
    UNIT_CHOICES = [
        ('PER_PERSON', 'Per person'),
        ('PER_BOAT', 'Per boat'),
        ('PER_PARTY', 'Per party'),
    ]
    STATUS_CHOICES = [
        ('DRAFT', 'Draft'),
        ('APPROVED', 'Approved'),
        ('RETIRED', 'Retired'),
    ]
    OVERTIME_STATUS_CHOICES = [
        ('VERIFIED', 'Verified Policy'),
        ('PENDING', 'Pending — To Be Confirmed'),
    ]
    GUIDE_STATUS_CHOICES = [
        ('NOT_APPLICABLE', 'Not Applicable'),
        ('INCLUDED', 'Included (Verified)'),
        ('SEPARATE_SANCTUARY', 'Arranged / Paid Separately at Sanctuary'),
        ('OPTIONAL_TIP', 'Optional Guide Tip Only (Verified)'),
        ('PENDING', 'To Be Confirmed'),
    ]

    experience = models.ForeignKey(Experience, on_delete=models.CASCADE, related_name='options')
    code = models.CharField(max_length=40)
    name = models.CharField(max_length=180)
    mode = models.CharField(max_length=20, choices=MODE_CHOICES, default='PRIVATE')
    pricing_unit = models.CharField(max_length=20, choices=UNIT_CHOICES, default='PER_BOAT')
    min_guests = models.PositiveIntegerField(default=1)
    max_guests = models.PositiveIntegerField(default=7)
    equipment_max_guests = models.PositiveIntegerField(null=True, blank=True)

    # §5.1 & §6.1 explicit timing & waiting transparency
    boating_minutes = models.PositiveIntegerField(default=60)
    transfer_included_in_boating = models.BooleanField(default=True)
    walking_minutes = models.PositiveIntegerField(default=0)
    waiting_minutes = models.PositiveIntegerField(default=0)
    waiting_limit_minutes = models.PositiveIntegerField(null=True, blank=True)
    expected_elapsed_minutes = models.PositiveIntegerField(default=60)
    boarding_return_same_jetty = models.BooleanField(default=True)
    sanctuary_landing_included = models.BooleanField(default=False)
    guide_status = models.CharField(max_length=24, choices=GUIDE_STATUS_CHOICES, default='NOT_APPLICABLE')

    overtime_policy_status = models.CharField(max_length=16, choices=OVERTIME_STATUS_CHOICES, default='PENDING')
    overtime_rate_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    overtime_rate_currency = models.CharField(max_length=5, default='KES')
    overtime_billing_unit = models.CharField(max_length=40, blank=True, default='')
    overtime_notes = models.CharField(max_length=240, blank=True, default='')

    quote_only = models.BooleanField(default=False)
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default='DRAFT')
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    fee_components = models.ManyToManyField('pricing.FeeComponent', blank=True, related_name='options')
    verified_at = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ['order', 'pk']
        constraints = [
            models.UniqueConstraint(fields=['experience', 'code'], name='unique_experience_option_code'),
        ]

    def __str__(self):
        return f'{self.experience.code}:{self.code} — {self.name}'

    def clean(self):
        super().clean()
        if self.min_guests < 1 or self.max_guests < self.min_guests:
            raise ValidationError('Guest bounds are invalid.')
        if self.equipment_max_guests is not None and self.equipment_max_guests < 1:
            raise ValidationError('Equipment guest cap must be positive.')

    @property
    def unit_label(self) -> str:
        return {
            'PER_PERSON': 'per person',
            'PER_BOAT': 'per boat',
            'PER_PARTY': 'per party',
        }.get(self.pricing_unit, '')

    @property
    def overtime_display(self) -> str:
        if self.overtime_policy_status == 'VERIFIED' and self.overtime_rate_amount is not None:
            unit = f' {self.overtime_billing_unit}' if self.overtime_billing_unit else ''
            return f'{self.overtime_rate_currency} {self.overtime_rate_amount:,.0f}{unit}'
        return 'To be confirmed (not assumed free)'


class ExperienceDetail(models.Model):
    KIND_CHOICES = [
        ('HIGHLIGHT', 'Highlight'),
        ('INCLUDED', 'Included'),
        ('EXCLUDED', 'Excluded'),
    ]
    experience = models.ForeignKey(Experience, on_delete=models.CASCADE, related_name='details')
    kind = models.CharField(max_length=20, choices=KIND_CHOICES)
    text = models.CharField(max_length=300)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'pk']


class ItineraryStep(models.Model):
    experience = models.ForeignKey(Experience, on_delete=models.CASCADE, related_name='itinerary_steps')
    title = models.CharField(max_length=160)
    description = models.TextField()
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'pk']


class ExperienceFAQ(models.Model):
    experience = models.ForeignKey(Experience, on_delete=models.CASCADE, related_name='faqs')
    question = models.CharField(max_length=240)
    answer = models.TextField()
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'pk']


class DepartureWindowRule(models.Model):
    """Approved operating time window & cutoff rule in Africa/Nairobi local time."""
    STATUS_CHOICES = [('DRAFT', 'Draft'), ('APPROVED', 'Approved'), ('RETIRED', 'Retired')]

    experience = models.ForeignKey(Experience, on_delete=models.CASCADE, related_name='departure_windows')
    option = models.ForeignKey(ExperienceOption, null=True, blank=True, on_delete=models.SET_NULL, related_name='departure_windows')
    route_name = models.CharField(max_length=120, default='Standard Lake Route')
    earliest_start = models.TimeField(null=True, blank=True)
    latest_start = models.TimeField(null=True, blank=True)
    latest_return = models.TimeField(null=True, blank=True)
    outbound_transit_minutes = models.PositiveIntegerField(default=20)
    walk_allowance_minutes = models.PositiveIntegerField(default=90)
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default='DRAFT')

    class Meta:
        ordering = ['experience', 'earliest_start']


class PickupOffering(models.Model):
    """Verified hotel / lakeside property departure guidance (UNKNOWN never implies pickup available)."""

    STATUS_CHOICES = [
        ('UNKNOWN', 'Arrangement Requires Confirmation'),
        ('MEET_AT_LAUNCH', 'Meet at Approved Launch Point'),
        ('DIRECT_JETTY_ON_REQUEST', 'Direct Jetty Boarding on Request'),
        ('TEMPORARILY_UNAVAILABLE', 'Temporarily Unavailable'),
    ]

    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    aliases = models.TextField(blank=True, default='', help_text='Comma or newline separated aliases')
    location_area = models.CharField(max_length=150, default='Moi South Lake Road, Lake Naivasha')
    status = models.CharField(max_length=32, choices=STATUS_CHOICES, default='UNKNOWN')
    instructions = models.TextField(
        blank=True,
        default='Shoreline boarding depends on current lake levels and property permission. Share your hotel name and date and our team will confirm the closest convenient boarding option.',
    )
    supplement_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    supplement_currency = models.CharField(max_length=5, default='KES')
    access_terms = models.CharField(max_length=255, blank=True, default='')
    travel_minutes_min = models.PositiveIntegerField(null=True, blank=True)
    travel_minutes_max = models.PositiveIntegerField(null=True, blank=True)

    marketing_permission = models.BooleanField(default=False)
    public_page_enabled = models.BooleanField(default=False)
    last_reviewed_at = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'name']

    def __str__(self):
        return f'{self.name} ({self.get_status_display()})'

    def clean(self):
        super().clean()
        if self.public_page_enabled and not self.marketing_permission:
            raise ValidationError({'public_page_enabled': 'Cannot enable a public hotel page without verified marketing permission.'})

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('pickup:pickup_detail', kwargs={'slug': self.slug})

    @property
    def is_indexable_detail(self) -> bool:
        return bool(self.is_active and self.marketing_permission and self.public_page_enabled and self.last_reviewed_at)


class GBPService(models.Model):
    """Canonical Google Business Profile service mapping for Sunfish."""
    number = models.PositiveSmallIntegerField(unique=True)
    name = models.CharField(max_length=180, unique=True)
    slug = models.SlugField(max_length=180, unique=True)
    description = models.TextField()
    primary_cluster = models.CharField(max_length=120)
    experience = models.ForeignKey(Experience, null=True, blank=True, on_delete=models.SET_NULL, related_name='gbp_services')
    is_active = models.BooleanField(default=True)
    last_verified_at = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ['number']

    def __str__(self):
        return f'#{self.number} {self.name}'
