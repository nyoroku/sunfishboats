"""Audit published experiences for Google Things to do readiness (PRD §12)."""
import json
from django.core.management.base import BaseCommand

from apps.catalogue.models import Experience
from apps.core.identity import build_canonical_url, get_active_business_profile


class Command(BaseCommand):
    help = 'Generate export-ready Google Things to do readiness audit without auto-submitting.'

    def handle(self, *args, **options):
        profile = get_active_business_profile()
        records = []
        for exp in Experience.objects.published().prefetch_related('options__tariffs'):
            tariff = exp.starting_public_tariff('KES')
            issues = exp.publication_issues()
            if not profile.is_production_verified:
                issues.append('BusinessProfile is not yet production verified.')
            if not tariff:
                issues.append('No approved public retail KES tariff.')
            if not exp.google_things_to_do_eligible:
                issues.append('Direct feed flag disabled until connectivity partner & landing parity verified.')
            records.append({
                'product_id': str(exp.uuid),
                'code': exp.code,
                'title': exp.title,
                'landing_url': build_canonical_url(exp),
                'price': f'{tariff.currency} {tariff.amount} ({tariff.pricing_unit})' if tariff else 'QUOTE_REQUIRED',
                'eligible_now': (len(issues) == 0),
                'blockers': issues,
            })
        self.stdout.write(json.dumps({'operator': profile.public_name, 'products': records}, indent=2))
