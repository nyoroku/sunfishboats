"""Restricted B2B Partner Organization & Contact models (P0 agency classification / P1 workspace)."""
from django.db import models


class PartnerOrganization(models.Model):
    """Verified travel agency, DMC, hotel concierge, or tour operator (never auto-merged by name)."""

    STATUS_CHOICES = [
        ('PROSPECT', 'Enquiry Only (Not Signed Partner)'),
        ('VERIFIED', 'Verified Trade Partner'),
        ('SUSPENDED', 'Suspended'),
    ]

    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    organization_type = models.CharField(
        max_length=32,
        default='TRAVEL_AGENCY',
        choices=[
            ('TRAVEL_AGENCY', 'Travel Agency'),
            ('DMC', 'Destination Management Company'),
            ('TOUR_OPERATOR', 'Inbound Tour Operator'),
            ('HOTEL_CONCIERGE', 'Hotel / Concierge Desk'),
        ],
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PROSPECT')
    relationship_owner = models.CharField(max_length=120, blank=True, default='')
    accepted_business_terms = models.TextField(blank=True, default='')
    confidential_commercial_notes = models.TextField(
        blank=True,
        default='',
        help_text='Restricted to Operations Manager / Admin; never exposed in public HTML or shared quotes.',
    )
    preferred_currency = models.CharField(max_length=5, default='KES')
    verified_at = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        permissions = [
            ('view_confidential_partner_terms', 'Can view confidential partner commercial terms & net rates'),
            ('approve_net_rate_exception', 'Can approve exceptional net agency tariffs and quotes'),
        ]

    def __str__(self):
        return f'{self.name} ({self.get_status_display()})'


class PartnerContact(models.Model):
    """Restricted B2B contact record with explicit communication permission."""

    organization = models.ForeignKey(PartnerOrganization, on_delete=models.CASCADE, related_name='contacts')
    full_name = models.CharField(max_length=150)
    role_title = models.CharField(max_length=120, blank=True, default='')
    phone = models.CharField(max_length=50, blank=True, default='')
    whatsapp = models.CharField(max_length=50, blank=True, default='')
    email = models.EmailField(blank=True, default='')
    permission_provenance = models.CharField(max_length=200, blank=True, default='')
    do_not_contact = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['organization', 'full_name']

    def __str__(self):
        return f'{self.full_name} ({self.organization.name})'
