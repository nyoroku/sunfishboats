"""Global template context processor supplying Sunfish identity, i18n alternates, feature flags, and unified JSON-LD."""
from django.conf import settings
from django.urls import reverse, translate_url
from django.utils.translation import get_language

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
    site_origin = settings.SITE_URL.rstrip('/')
    lang_code = get_language() or 'en'

    # Keep localized canonical on translated homepages; English canonical on English editorial articles
    is_localized_home = request.path == reverse('core:home')
    if is_localized_home:
        canonical = build_canonical_url(request.path)
    else:
        canonical = site_origin + (translate_url(request.path, 'en') or request.path)

    language_choices = []
    for code, name in settings.LANGUAGES:
        t_url = translate_url(request.path, code) or (f'/{code}/' if code != 'en' else '/')
        language_choices.append({'code': code, 'name': name, 'url': t_url})

    language_alternates = (
        [{'code': item['code'], 'url': site_origin + item['url']} for item in language_choices]
        if is_localized_home
        else []
    )

    from apps.seo.schema import build_base_graph_json

    return {
        'business': profile,
        'primary_launch': launch,
        'canonical_url': canonical,
        'site_origin': site_origin,
        'language_code': lang_code,
        'language_choices': language_choices,
        'language_alternates': language_alternates,
        'default_language_url': site_origin + (translate_url(request.path, 'en') or '/'),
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
