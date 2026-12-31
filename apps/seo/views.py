"""SEO utility views: ALLOW_INDEXING-aware robots.txt, XML sitemap wrapper, and read-only truth endpoints."""
import json
from django.conf import settings
from django.contrib.sitemaps.views import sitemap as django_sitemap
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone

from apps.catalogue.models import Experience
from apps.core.identity import build_canonical_url, get_active_business_profile


def sitemap_view(request, sitemaps, section=None):
    return django_sitemap(request, sitemaps=sitemaps, section=section)


def robots_txt(request):
    base = settings.SITE_URL.rstrip('/')
    if not getattr(settings, 'ALLOW_INDEXING', False):
        body = 'User-agent: *\nDisallow: /\n'
    else:
        body = '\n'.join([
            'User-agent: *',
            'Allow: /',
            'Disallow: /admin/',
            'Disallow: /staff/',
            'Disallow: /booking/',
            'Disallow: /estimate/',
            'Disallow: /quotes/',
            'Disallow: /health/',
            f'Sitemap: {base}/sitemap.xml',
            '',
        ])
    return HttpResponse(body, content_type='text/plain; charset=utf-8')


def activities_index_json(request):
    """Read-only published catalogue truth endpoint with explicit freshness & availability semantics (zero PII)."""
    profile = get_active_business_profile()
    items = []
    for exp in Experience.objects.published().prefetch_related('options__tariffs').order_by('order', 'code'):
        start = exp.starting_public_tariff('KES')
        items.append({
            'code': exp.code,
            'uuid': str(exp.uuid),
            'title': exp.title,
            'canonical_url': build_canonical_url(exp),
            'category': exp.get_category_display(),
            'duration_display': exp.duration_display,
            'capacity_display': exp.capacity_display,
            'starting_rate': {
                'amount': str(start.amount),
                'currency': start.currency,
                'unit': start.pricing_unit,
                'effective_until': start.effective_until.isoformat() if start.effective_until else None,
            } if start else None,
            'availability_semantics': 'Enquiry and staff confirmation required — not live instant availability.',
            'last_reviewed_at': exp.last_reviewed_at.isoformat() if exp.last_reviewed_at else None,
        })
    payload = {
        'operator': profile.public_name,
        'site_url': settings.SITE_URL.rstrip('/') + '/',
        'generated_at': timezone.localdate().isoformat(),
        'count': len(items),
        'experiences': items,
    }
    resp = HttpResponse(json.dumps(payload, indent=2, ensure_ascii=False), content_type='application/json; charset=utf-8')
    resp['Cache-Control'] = 'public, max-age=300'
    return resp


def experience_detail_md(request, slug):
    exp = get_object_or_404(Experience.objects.published().prefetch_related('options__tariffs', 'faqs'), slug=slug)
    profile = get_active_business_profile()
    lines = [
        f'# {exp.title} — {profile.public_name}',
        '',
        f'Canonical URL: {build_canonical_url(exp)}',
        f'Duration: {exp.duration_display} | Capacity: {exp.capacity_display}',
        f'Last Reviewed: {exp.last_reviewed_at or "Pending review"}',
        '',
        exp.direct_answer or exp.summary,
        '',
        '## Booking & Availability Semantics',
        'Availability, exact departure jetty, and final prices are confirmed directly by our team before your ride.',
        '',
    ]
    resp = HttpResponse('\n'.join(lines), content_type='text/markdown; charset=utf-8')
    resp['Cache-Control'] = 'public, max-age=300'
    return resp
