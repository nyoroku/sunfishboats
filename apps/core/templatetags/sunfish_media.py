"""Template tags for art-directed responsive <picture> delivery and safe formatting."""
from django import template
from django.templatetags.static import static
from django.utils.html import format_html

from apps.core.media import build_srcset, get_fallback_variant, get_media_entry

register = template.Library()


@register.filter
def get_item(mapping, key):
    if isinstance(mapping, dict):
        return mapping.get(key)
    return None


@register.simple_tag
def sunfish_picture(
    key: str,
    preset: str = 'card_4_3',
    sizes: str = '(max-width: 640px) 92vw, (max-width: 1024px) 46vw, 310px',
    css_class: str = '',
    eager: bool = False,
    alt_override: str = '',
):
    """Render an art-directed responsive <picture> element with AVIF + WebP + explicit dimensions."""
    entry = get_media_entry(key)
    if not entry:
        return ''
    fallback = get_fallback_variant(entry, preset)
    if not fallback:
        return ''

    avif_srcset = build_srcset(entry, preset, 'avif')
    webp_srcset = build_srcset(entry, preset, 'webp')
    alt = alt_override or entry.get('alt', 'Lake Naivasha boat safari scenery')
    loading = 'eager' if eager else 'lazy'
    priority = 'high' if eager else 'auto'

    avif_source = format_html('<source type="image/avif" srcset="{}" sizes="{}">', avif_srcset, sizes) if avif_srcset else ''
    return format_html(
        '<picture class="{}">{}{}</picture>',
        css_class,
        avif_source,
        format_html(
            '<img src="{}" srcset="{}" sizes="{}" width="{}" height="{}" alt="{}" loading="{}" fetchpriority="{}" decoding="async">',
            static('images/lake/' + fallback['file']),
            webp_srcset,
            sizes,
            fallback['width'],
            fallback['height'],
            alt,
            loading,
            priority,
        ),
    )


@register.simple_tag
def sunfish_hero_picture(key: str = 'shoreline', alt_override: str = ''):
    """Art-directed hero <picture>: downloads ONLY mobile 4:5 on <768px and desktop 16:9 on >=768px."""
    entry = get_media_entry(key)
    if not entry:
        return ''
    mob_fallback = get_fallback_variant(entry, 'hero_mobile')
    desk_fallback = get_fallback_variant(entry, 'hero_desktop')
    if not desk_fallback:
        return ''

    alt = alt_override or entry.get('alt', 'Lake Naivasha scenic shoreline and boat safari')
    mob_avif = build_srcset(entry, 'hero_mobile', 'avif')
    mob_webp = build_srcset(entry, 'hero_mobile', 'webp')
    desk_avif = build_srcset(entry, 'hero_desktop', 'avif')
    desk_webp = build_srcset(entry, 'hero_desktop', 'webp')

    return format_html(
        '<picture class="sf-hero__picture">'
        '<source media="(max-width: 767px)" type="image/avif" srcset="{}" sizes="100vw">'
        '<source media="(max-width: 767px)" type="image/webp" srcset="{}" sizes="100vw">'
        '<source media="(min-width: 768px)" type="image/avif" srcset="{}" sizes="100vw">'
        '<img src="{}" srcset="{}" sizes="100vw" width="{}" height="{}" alt="{}" loading="eager" fetchpriority="high" decoding="async">'
        '</picture>',
        mob_avif,
        mob_webp,
        desk_avif,
        static('images/lake/' + desk_fallback['file']),
        desk_webp,
        desk_fallback['width'],
        desk_fallback['height'],
        alt,
    )
