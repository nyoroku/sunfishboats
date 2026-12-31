"""Single authoritative JSON-LD @graph generator for Sunfish Boat Rides Naivasha (PRD §11).

Generates structured data strictly from real visible database records and active BusinessProfile.
Never outputs fabricated AggregateRating, unverified addresses, or draft prices.
"""
import json
from django.conf import settings
from django.utils.html import strip_tags

from apps.core.identity import build_canonical_url


def _safe_json_ld(graph_nodes: list[dict]) -> str:
    payload = {'@context': 'https://schema.org', '@graph': graph_nodes}
    return json.dumps(payload, ensure_ascii=False).replace('<', '\\u003c')


def build_base_graph_json(request, canonical_url: str, profile, launch) -> str:
    origin = settings.SITE_URL.rstrip('/')
    org_node = {
        '@type': 'Organization',
        '@id': f'{origin}/#organization',
        'name': profile.public_name,
        'url': f'{origin}/',
        'telephone': profile.phone_e164,
        'logo': f'{origin}/static/images/favicon.svg',
    }
    if profile.same_as_urls:
        org_node['sameAs'] = profile.same_as_urls

    business_node = {
        '@type': 'LocalBusiness',
        '@id': f'{origin}/#business',
        'name': profile.public_name,
        'description': profile.supporting_text,
        'url': f'{origin}/',
        'telephone': profile.phone_e164,
        'areaServed': {'@type': 'Place', 'name': 'Lake Naivasha, Nakuru County, Kenya'},
        'address': {
            '@type': 'PostalAddress',
            'addressLocality': 'Lake Naivasha',
            'addressRegion': 'Nakuru County',
            'addressCountry': 'KE',
        },
    }
    if profile.legal_name:
        business_node['legalName'] = profile.legal_name
    if profile.email and 'invalid' not in profile.email:
        business_node['email'] = profile.email
    if launch and launch.latitude is not None and launch.longitude is not None and launch.status == 'ACTIVE':
        business_node['geo'] = {
            '@type': 'GeoCoordinates',
            'latitude': float(launch.latitude),
            'longitude': float(launch.longitude),
        }
    if profile.same_as_urls:
        business_node['sameAs'] = profile.same_as_urls

    nodes = [
        org_node,
        business_node,
        {
            '@type': 'WebSite',
            '@id': f'{origin}/#website',
            'url': f'{origin}/',
            'name': profile.public_name,
            'publisher': {'@id': f'{origin}/#organization'},
        },
        {
            '@type': 'WebPage',
            '@id': f'{canonical_url}#webpage',
            'url': canonical_url,
            'inLanguage': 'en',
            'isPartOf': {'@id': f'{origin}/#website'},
        },
    ]
    return _safe_json_ld(nodes)


def build_breadcrumb_node(canonical_url: str, crumbs: list[tuple[str, str]]) -> dict:
    return {
        '@type': 'BreadcrumbList',
        '@id': f'{canonical_url}#breadcrumb',
        'itemListElement': [
            {'@type': 'ListItem', 'position': idx, 'name': label, 'item': build_canonical_url(path)}
            for idx, (label, path) in enumerate(crumbs, start=1)
        ],
    }


def build_experience_graph_json(experience, visible_faqs=None) -> str:
    origin = settings.SITE_URL.rstrip('/')
    canonical = build_canonical_url(experience)
    trip_node = {
        '@type': 'TouristTrip',
        '@id': f'{canonical}#trip',
        'name': experience.title,
        'description': experience.direct_answer or experience.summary,
        'url': canonical,
        'provider': {'@id': f'{origin}/#business'},
        'touristType': experience.best_for,
    }
    tariff = experience.starting_public_tariff('KES')
    if tariff:
        trip_node['offers'] = {
            '@type': 'Offer',
            'price': str(tariff.amount),
            'priceCurrency': tariff.currency,
            'url': canonical,
            'priceSpecification': {
                '@type': 'UnitPriceSpecification',
                'price': str(tariff.amount),
                'priceCurrency': tariff.currency,
                'unitText': tariff.option.unit_label,
            },
        }
    nodes = [
        trip_node,
        build_breadcrumb_node(canonical, [('Home', '/'), ('Experiences', '/experiences/'), (experience.title, experience.get_absolute_url())]),
    ]
    if visible_faqs:
        nodes.append({
            '@type': 'FAQPage',
            '@id': f'{canonical}#faq',
            'mainEntity': [
                {'@type': 'Question', 'name': f.question, 'acceptedAnswer': {'@type': 'Answer', 'text': strip_tags(f.answer)}}
                for f in visible_faqs
            ],
        })
    return _safe_json_ld(nodes)


def build_collection_graph_json(canonical_url: str, name: str, items: list, crumbs: list[tuple[str, str]]) -> str:
    origin = settings.SITE_URL.rstrip('/')
    list_items = [
        {
            '@type': 'ListItem',
            'position': idx,
            'name': getattr(item, 'title', str(item)),
            'url': build_canonical_url(item),
        }
        for idx, item in enumerate(items, start=1)
    ]
    nodes = [
        {
            '@type': 'CollectionPage',
            '@id': f'{canonical_url}#collection',
            'name': name,
            'url': canonical_url,
            'isPartOf': {'@id': f'{origin}/#website'},
            'mainEntity': {
                '@type': 'ItemList',
                'numberOfItems': len(list_items),
                'itemListElement': list_items,
            },
        },
        build_breadcrumb_node(canonical_url, crumbs),
    ]
    return _safe_json_ld(nodes)


def build_article_graph_json(article) -> str:
    origin = settings.SITE_URL.rstrip('/')
    canonical = build_canonical_url(article)
    nodes = [
        {
            '@type': 'Article',
            '@id': f'{canonical}#article',
            'headline': article.title,
            'description': article.meta_description or article.excerpt,
            'datePublished': article.published_at.isoformat(),
            'dateModified': article.last_reviewed_at.isoformat(),
            'author': {'@type': 'Organization', 'name': article.public_byline},
            'publisher': {'@id': f'{origin}/#organization'},
            'mainEntityOfPage': canonical,
        },
        build_breadcrumb_node(canonical, [('Home', '/'), ("Captain's Journal", '/journal/'), (article.title, article.get_absolute_url())]),
    ]
    return _safe_json_ld(nodes)


def build_faq_graph_json(canonical_url: str, faqs: list, crumbs: list[tuple[str, str]]) -> str:
    nodes = [
        {
            '@type': 'FAQPage',
            '@id': f'{canonical_url}#faq',
            'mainEntity': [
                {'@type': 'Question', 'name': f.question, 'acceptedAnswer': {'@type': 'Answer', 'text': strip_tags(f.answer)}}
                for f in faqs
            ],
        },
        build_breadcrumb_node(canonical_url, crumbs),
    ]
    return _safe_json_ld(nodes)
