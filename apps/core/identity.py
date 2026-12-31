"""Single canonical URL builder and WhatsApp safe-link generator for Sunfish Boat Rides Naivasha."""
from urllib.parse import urlencode, urlparse
from django.conf import settings
from django.urls import reverse

from .models import BusinessProfile, LaunchPoint


def get_active_business_profile() -> BusinessProfile:
    return BusinessProfile.get_solo()


def get_primary_launch_point() -> LaunchPoint | None:
    return LaunchPoint.objects.filter(is_primary=True).first() or LaunchPoint.objects.first()


def feature_enabled(name: str) -> bool:
    return bool(getattr(settings, 'SUNFISH_FEATURES', {}).get(name, False))


def build_canonical_url(path_or_obj) -> str:
    """Single canonical HTTPS/origin URL builder across templates, sitemaps, and JSON-LD."""
    origin = settings.SITE_URL.rstrip('/')
    if hasattr(path_or_obj, 'get_absolute_url'):
        path = path_or_obj.get_absolute_url()
    else:
        parsed = urlparse(str(path_or_obj))
        path = parsed.path or '/'
    if not path.startswith('/'):
        path = '/' + path
    return f'{origin}{path}'


def build_whatsapp_url(
    *,
    experience_title: str = '',
    option_name: str = '',
    preferred_date: str = '',
    party_summary: str = '',
    pickup_name: str = '',
    reference: str = '',
    is_agency: bool = False,
    agency_itinerary_notes: str = '',
) -> str:
    """Build a single-encoded, PII-safe native wa.me link using Sunfish's verified WhatsApp digits.

    Never embeds guest email, phone, private notes, or fabricated references.
    """
    profile = get_active_business_profile()
    if is_agency:
        lines = [
            f'Hello {profile.public_name}! Travel agency quotation enquiry only; please do not reserve or hold a boat.',
        ]
        if preferred_date:
            lines.append(f'Date/time: {preferred_date}')
        if party_summary:
            lines.append(f'Party: {party_summary}')
        itinerary = experience_title or agency_itinerary_notes or 'Lake Naivasha private boat / Crescent Island itinerary'
        if option_name:
            itinerary = f'{itinerary} ({option_name})'
        lines.append(f'Requested itinerary: {itinerary}')
        if pickup_name:
            lines.append(f'Pickup / boarding: {pickup_name}')
        lines.append(
            'Please confirm the net group price, inclusions, separate admission/guide/mandatory fees, '
            'pickup or boarding point, boating/walking/waiting duration, captain language/life jackets and overtime policy.'
        )
        if reference:
            lines.append(f'Reference: {reference}')
        message = '\n'.join(lines)
    else:
        parts = [f'Hello {profile.public_name}!']
        if experience_title:
            opt_txt = f' ({option_name})' if option_name else ''
            parts.append(f"I'd like to ask about {experience_title}{opt_txt}.")
        else:
            parts.append("I'd like to plan a Lake Naivasha boat ride.")
        if preferred_date:
            parts.append(f'Preferred date: {preferred_date}.')
        if party_summary:
            parts.append(f'Party: {party_summary}.')
        if pickup_name:
            parts.append(f'Pickup / starting point: {pickup_name}.')
        parts.append('Please confirm availability, meeting point and final price.')
        if reference:
            parts.append(f'Reference: {reference}')
        message = ' '.join(parts)

    return f'https://wa.me/{profile.whatsapp_digits}?{urlencode({"text": message})}'


def build_named_canonical_url(url_name: str, **kwargs) -> str:
    return build_canonical_url(reverse(url_name, kwargs=kwargs or None))
