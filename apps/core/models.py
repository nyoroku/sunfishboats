"""Core identity, governance, consent, and audit models for Sunfish Boat Rides Naivasha."""
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class BusinessProfile(models.Model):
    """Single authoritative Sunfish Boat Rides Naivasha business identity provider."""

    public_name = models.CharField(max_length=150, default='Sunfish Boat Rides Naivasha')
    legal_name = models.CharField(max_length=150, blank=True, default='')
    tagline = models.CharField(max_length=200, default='Lake Naivasha. A different kind of adventure.')
    supporting_text = models.CharField(
        max_length=320,
        default='Wildlife encounters, Crescent Island escapes and private boat safaris on Lake Naivasha with local captains.',
    )
    canonical_domain = models.CharField(max_length=150, default='localhost:8000')
    phone_display = models.CharField(max_length=50, default='+254 742 410 325')
    phone_e164 = models.CharField(max_length=30, default='+254742410325')
    whatsapp_digits = models.CharField(max_length=30, default='254742410325')
    email = models.EmailField(default='reservations@sunfish-staging.invalid')

    office_hours = models.CharField(max_length=120, blank=True, default='')
    departure_hours = models.CharField(max_length=120, blank=True, default='')
    response_expectation = models.CharField(
        max_length=200,
        blank=True,
        default='',
        help_text='Publish only an owner-approved staffed response expectation.',
    )
    after_hours_notice = models.CharField(
        max_length=240,
        blank=True,
        default='Outside staffed hours, our team replies at the start of the next operating window (EAT).',
    )

    facebook_url = models.URLField(blank=True, default='')
    instagram_url = models.URLField(blank=True, default='')
    tiktok_url = models.URLField(blank=True, default='')
    google_business_profile_url = models.URLField(blank=True, default='')

    accepted_payment_methods = models.CharField(
        max_length=255,
        blank=True,
        default='Confirmed directly on booking (no unverified online payment commitment).',
    )
    privacy_policy_version = models.CharField(max_length=32, default='2027.1-draft')
    terms_version = models.CharField(max_length=32, default='2027.1-draft')
    booking_policy_version = models.CharField(max_length=32, default='2027.1-draft')
    config_version = models.PositiveIntegerField(default=1)

    is_production_verified = models.BooleanField(default=False)
    verified_at = models.DateField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Business Profile'
        verbose_name_plural = 'Business Profile'

    def __str__(self):
        return self.public_name

    def clean(self):
        super().clean()
        blob = ' '.join([
            self.public_name,
            self.legal_name,
            self.canonical_domain,
            self.phone_display,
            self.phone_e164,
            self.whatsapp_digits,
            self.email,
        ]).lower()
        for sig in getattr(settings, 'FORBIDDEN_SISTER_BRAND_SIGNATURES', ()):
            if sig in blob:
                raise ValidationError(f'Prohibited sister-brand signature "{sig}" is not allowed in Sunfish BusinessProfile.')

    def save(self, *args, **kwargs):
        self.pk = 1
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def tel_url(self) -> str:
        return f'tel:{self.phone_e164}'

    @property
    def whatsapp_base_url(self) -> str:
        return f'https://wa.me/{self.whatsapp_digits}'

    @property
    def same_as_urls(self) -> list[str]:
        urls = []
        for u in (self.facebook_url, self.instagram_url, self.tiktok_url, self.google_business_profile_url):
            if u and u.startswith('https://') and u not in urls:
                urls.append(u)
        return urls

    @classmethod
    def get_solo(cls) -> 'BusinessProfile':
        obj, created = cls.objects.get_or_create(
            pk=1,
            defaults={
                'public_name': settings.SITE_OFFICIAL_NAME,
                'canonical_domain': settings.SITE_DOMAIN,
                'phone_display': settings.SUNFISH_PHONE_DISPLAY,
                'phone_e164': settings.SUNFISH_PHONE_E164,
                'whatsapp_digits': settings.SUNFISH_WHATSAPP_DIGITS,
                'email': settings.SUNFISH_EMAIL,
                'is_production_verified': settings.SUNFISH_PRODUCTION_IDENTITY_VERIFIED,
            },
        )
        return obj


class LaunchPoint(models.Model):
    """Verified Sunfish departure / meeting location on Lake Naivasha."""

    STATUS_CHOICES = [
        ('ACTIVE', 'Active'),
        ('TEMPORARILY_UNAVAILABLE', 'Temporarily Unavailable'),
        ('DRAFT', 'Pending Verification'),
    ]

    name = models.CharField(max_length=150)
    slug = models.SlugField(max_length=150, unique=True)
    directions_summary = models.TextField(blank=True)
    maps_url = models.URLField(blank=True, default='', help_text='External Google Maps link (never render-blocking iframe)')
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    parking_and_boarding_notes = models.TextField(blank=True)
    is_primary = models.BooleanField(default=False)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='DRAFT')
    verified_at = models.DateField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-is_primary', 'name']

    def __str__(self):
        return f'{self.name} ({self.get_status_display()})'


class ConsentRecord(models.Model):
    """Explicit, purpose-scoped consent record (transactional vs marketing strictly separated)."""

    PURPOSE_CHOICES = [
        ('ENQUIRY_REPLY', 'Transactional Enquiry Reply'),
        ('MARKETING_UPDATES', 'Optional Marketing Updates'),
        ('REVIEW_FOLLOWUP', 'Optional Post-Trip Review Follow-up'),
        ('BOOKING_TERMS', 'Explicit Booking Confirmation Terms'),
    ]

    purpose = models.CharField(max_length=32, choices=PURPOSE_CHOICES)
    policy_version = models.CharField(max_length=32, default='2027.1-draft')
    granted = models.BooleanField(default=False)
    source_channel = models.CharField(max_length=40, default='web_form')
    subject_reference = models.CharField(max_length=64, db_index=True, help_text='Opaque enquiry reference — no raw PII')
    recorded_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-recorded_at']

    def __str__(self):
        return f'{self.subject_reference} | {self.purpose} = {self.granted}'


class AuditEvent(models.Model):
    """Append-only immutable audit log for tariffs, policies, publications, quotes, and bookings."""

    actor = models.CharField(max_length=120, default='system')
    actor_role = models.CharField(max_length=60, blank=True, default='')
    model_name = models.CharField(max_length=80, db_index=True)
    object_id = models.CharField(max_length=64, db_index=True)
    action = models.CharField(max_length=60, db_index=True)
    reason = models.CharField(max_length=255, blank=True, default='')
    request_id = models.CharField(max_length=64, blank=True, default='')
    before_data = models.JSONField(default=dict, blank=True)
    after_data = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at', '-pk']
        indexes = [
            models.Index(fields=['model_name', 'object_id', '-created_at']),
        ]

    def __str__(self):
        return f'[{self.action}] {self.model_name}#{self.object_id} by {self.actor}'
