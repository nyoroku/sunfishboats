"""Canonical XML Sitemaps — publishes ONLY 200-OK indexable canonical URLs (PRD §11, Gate A09)."""
from urllib.parse import urlparse
from django.conf import settings
from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from apps.catalogue.models import Experience, PickupOffering
from apps.core.identity import feature_enabled
from apps.editorial.models import Captain, EditorialArticle


class CanonicalSite:
    def __init__(self, domain):
        self.domain = domain
        self.name = settings.SITE_OFFICIAL_NAME


class BaseSunfishSitemap(Sitemap):
    def get_urls(self, page=1, site=None, protocol=None):
        parsed = urlparse(settings.SITE_URL)
        proto = parsed.scheme if parsed.scheme in ('http', 'https') else 'https'
        domain = parsed.netloc or settings.SITE_DOMAIN
        return super().get_urls(page=page, site=CanonicalSite(domain), protocol=proto)


class StaticViewSitemap(BaseSunfishSitemap):
    priority = 0.85
    changefreq = 'weekly'

    def items(self):
        routes = [
            'core:home',
            'catalogue:experience_list',
            'core:prices',
            'bookings:plan_your_ride',
            'core:crescent_island',
            'pickup:pickup_list',
            'core:lake_guide',
            'editorial:journal_list',
            'editorial:captain_list',
            'core:gallery',
            'core:about',
            'core:faqs',
            'core:contact',
            'core:privacy',
            'core:terms',
            'core:booking_policy',
        ]
        if feature_enabled('B2B_AGENCY_PAGE'):
            routes.append('partners:agency_landing')
        return routes

    def location(self, item):
        return reverse(item)


class ExperienceSitemap(BaseSunfishSitemap):
    priority = 0.95
    changefreq = 'weekly'

    def items(self):
        return Experience.objects.published().order_by('order', 'code')

    def lastmod(self, obj):
        return obj.updated_at


class JournalSitemap(BaseSunfishSitemap):
    priority = 0.8
    changefreq = 'monthly'

    def items(self):
        return EditorialArticle.objects.published().order_by('-published_at')

    def lastmod(self, obj):
        return obj.updated_at


class CaptainSitemap(BaseSunfishSitemap):
    priority = 0.7
    changefreq = 'monthly'

    def items(self):
        return Captain.objects.filter(is_active=True, verified_at__isnull=False).exclude(verification_evidence='')


class PickupSitemap(BaseSunfishSitemap):
    priority = 0.7
    changefreq = 'monthly'

    def items(self):
        return PickupOffering.objects.filter(
            is_active=True,
            marketing_permission=True,
            public_page_enabled=True,
            last_reviewed_at__isnull=False,
        )


class LocalizedHomeSitemap(BaseSunfishSitemap):
    priority = 0.8
    changefreq = 'monthly'

    def items(self):
        return [code for code, _ in settings.LANGUAGES if code != 'en']

    def location(self, code):
        return f'/{code}/'
