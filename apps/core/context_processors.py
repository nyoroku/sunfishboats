"""Global template context processor supplying Sunfish identity, feature flags, and unified JSON-LD."""
from django.conf import settings

from config.settings.base import compute_asset_version
from .identity import (
    build_canonical_url,
    build_whatsapp_url,
    get_active_business_profile,
    get_primary_launch_point,
)


def sunfish_context(request):
    profile = get_active_business_profile()
    launch = get_primary_launch_point()
    canonical = build_canonical_url(request.path)

    from apps.seo.schema import build_base_graph_json

    return {
        'business': profile,
        'primary_launch': launch,
        'canonical_url': canonical,
        'site_origin': settings.SITE_URL.rstrip('/'),
        'allow_indexing': getattr(settings, 'ALLOW_INDEXING', False),
        'features': getattr(settings, 'SUNFISH_FEATURES', {}),
        'asset_version': (
            compute_asset_version()
            if settings.DEBUG
            else settings.SUNFISH_ASSET_VERSION
        ),
        'direct_whatsapp_url': build_whatsapp_url(),
        'agency_whatsapp_url': build_whatsapp_url(is_agency=True),
        'base_schema_json': build_base_graph_json(request, canonical, profile, launch),
    }
