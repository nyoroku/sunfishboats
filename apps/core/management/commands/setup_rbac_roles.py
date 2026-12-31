"""Create least-privilege Sunfish RBAC groups (Content Editor, Booking Coordinator, Operations Manager)."""
from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand


ROLE_PERMS = {
    'Content Editor': [
        ('editorial', 'editorialarticle', ('add', 'change', 'view')),
        ('editorial', 'articlesource', ('add', 'change', 'view')),
        ('editorial', 'faq', ('add', 'change', 'view')),
        ('editorial', 'captain', ('view',)),
        ('catalogue', 'experience', ('view',)),
    ],
    'Booking Coordinator': [
        ('bookings', 'enquiry', ('add', 'change', 'view')),
        ('bookings', 'enquiryactivity', ('add', 'view')),
        ('bookings', 'quoterevision', ('add', 'change', 'view')),
        ('bookings', 'quoteline', ('add', 'view')),
        ('bookings', 'followuptask', ('add', 'change', 'view')),
        ('bookings', 'outboxevent', ('view',)),
    ],
    'Operations Manager': [
        ('bookings', 'enquiry', ('add', 'change', 'view')),
        ('bookings', 'quoterevision', ('add', 'change', 'view')),
        ('bookings', 'reservationhold', ('add', 'change', 'view')),
        ('bookings', 'paymentrecord', ('add', 'change', 'view')),
        ('pricing', 'tariff', ('add', 'change', 'view')),
        ('pricing', 'feecomponent', ('add', 'change', 'view')),
        ('catalogue', 'experience', ('add', 'change', 'view')),
        ('catalogue', 'pickupoffering', ('add', 'change', 'view')),
        ('partners', 'partnerorganization', ('add', 'change', 'view')),
        ('partners', 'partnercontact', ('add', 'change', 'view')),
    ],
}

CUSTOM_ROLE_PERMS = {
    'Booking Coordinator': [('bookings', 'issue_quote')],
    'Operations Manager': [
        ('bookings', 'issue_quote'),
        ('bookings', 'confirm_booking'),
        ('bookings', 'create_inventory_hold'),
        ('partners', 'view_confidential_partner_terms'),
        ('partners', 'approve_net_rate_exception'),
    ],
}


class Command(BaseCommand):
    help = 'Create or update least-privilege Sunfish RBAC permission groups.'

    def handle(self, *args, **options):
        for role_name, specs in ROLE_PERMS.items():
            group, _ = Group.objects.get_or_create(name=role_name)
            perms = []
            for app_label, model, actions in specs:
                for act in actions:
                    p = Permission.objects.filter(content_type__app_label=app_label, codename=f'{act}_{model}').first()
                    if p:
                        perms.append(p)
            for app_label, codename in CUSTOM_ROLE_PERMS.get(role_name, []):
                p = Permission.objects.filter(content_type__app_label=app_label, codename=codename).first()
                if p:
                    perms.append(p)
            group.permissions.set(perms)
            self.stdout.write(self.style.SUCCESS(f'Configured RBAC group "{role_name}" with {len(perms)} permissions.'))
