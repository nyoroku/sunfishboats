"""Run durable outbox delivery worker, SLA escalation monitor, and 30d/7d tariff expiry reminders."""
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.bookings.models import OutboxEvent
from apps.bookings.state_machine import dispatch_outbox_events, run_sla_escalation_check
from apps.pricing.models import FeeComponent, Tariff


class Command(BaseCommand):
    help = 'Process pending outbox alerts, check 5m/15m SLA escalations, and flag tariffs/fees expiring within 30 or 7 days.'

    def handle(self, *args, **options):
        sla = run_sla_escalation_check()
        outbox = dispatch_outbox_events()

        # Tariff & external fee expiry governance (30-day & 7-day reminders per PRD §6)
        today = timezone.localdate()
        expiring_count = 0
        for label, qs in (
            ('tariff', Tariff.objects.filter(is_active=True, approval_status='APPROVED', effective_until__isnull=False)),
            ('fee', FeeComponent.objects.filter(is_active=True, approval_status='APPROVED', effective_until__isnull=False)),
        ):
            for item in qs:
                days = (item.effective_until - today).days
                for threshold in (30, 7):
                    if 0 <= days <= threshold:
                        _, created = OutboxEvent.objects.get_or_create(
                            event_id=f'expiry:{label}:{item.pk}:{threshold}d:{item.effective_until.isoformat()}',
                            defaults={
                                'event_type': f'{label}_expiry_{threshold}d',
                                'payload_json': {
                                    'reference': f'{label.upper()}-{item.pk}',
                                    'experience': str(item),
                                    'expires': item.effective_until.isoformat(),
                                    'days_remaining': days,
                                },
                            },
                        )
                        if created:
                            expiring_count += 1

        self.stdout.write(self.style.SUCCESS(
            f'Ops cycle complete | SLA={sla} | Outbox={outbox} | New expiry alerts={expiring_count}'
        ))
