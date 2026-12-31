"""POST /estimate/ endpoint backed strictly by PricingService (never trusts client amounts)."""
from django.core.cache import cache
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.utils.cache import patch_vary_headers
from django.views import View

from apps.catalogue.models import Experience, PickupOffering
from apps.core.identity import build_whatsapp_url
from apps.pricing.service import PricingService


class EstimateView(View):
    def _is_rate_limited(self, request) -> bool:
        ip = (request.META.get('REMOTE_ADDR') or 'local').strip()
        key = f'sf:est_rate:{ip}'
        count = cache.get(key, 0)
        if count >= 60:
            return True
        cache.set(key, count + 1, timeout=60)
        return False

    def post(self, request):
        if self._is_rate_limited(request):
            resp = JsonResponse({'status': 'INVALID', 'errors': ['Too many estimate requests. Please wait a moment or chat on WhatsApp.']}, status=429)
            resp['Cache-Control'] = 'private, no-store'
            resp['X-Robots-Tag'] = 'noindex, nofollow'
            return resp

        data = request.POST
        exp_val = (data.get('experience') or data.get('experience_slug') or data.get('experience_code') or '').strip()
        experience = (
            Experience.objects.published().filter(slug=exp_val).first()
            or Experience.objects.published().filter(code=exp_val).first()
        )
        if not experience:
            resp = JsonResponse({'status': 'INVALID', 'errors': ['Please select a valid active experience.']}, status=422)
            resp['Cache-Control'] = 'private, no-store'
            resp['X-Robots-Tag'] = 'noindex, nofollow'
            return resp

        def _int(name, default):
            try:
                return int(data.get(name, default) or default)
            except (ValueError, TypeError):
                return -1

        pickup = None
        pickup_slug = (data.get('pickup') or '').strip()
        if pickup_slug:
            pickup = PickupOffering.objects.filter(slug=pickup_slug, is_active=True).first()

        evaluation = PricingService.evaluate(
            experience,
            option_code=(data.get('option') or '').strip() or None,
            adults=_int('adults', 2),
            children=_int('children', 0),
            infants=_int('infants', 0),
            students=_int('students', 0),
            visitor_category=(data.get('visitor_category') or 'CITIZEN').strip(),
            currency=(data.get('currency') or 'KES').strip(),
            service_date=(data.get('service_date') or '').strip() or None,
            requested_time=(data.get('requested_time') or '').strip() or None,
            pickup=pickup,
            convert_indicative_fx=str(data.get('convert_fx') or '').lower() in ('1', 'true', 'on'),
            persist_snapshot=True,
        )

        status_code = 422 if evaluation.status == 'INVALID' else 200

        if request.headers.get('HX-Request') == 'true':
            wa_url = build_whatsapp_url(
                experience_title=experience.title,
                option_name=evaluation.selected_option_code or '',
                preferred_date=(data.get('service_date') or '').strip(),
                party_summary=f"{max(0, _int('adults', 2))} adults" + (f", {_int('children', 0)} children" if _int('children', 0) > 0 else ''),
                pickup_name=pickup.name if pickup else '',
            )
            resp = render(
                request,
                'pricing/partials/estimate_result.html',
                {'evaluation': evaluation, 'experience': experience, 'whatsapp_url': wa_url},
                status=status_code,
            )
            resp['Cache-Control'] = 'private, no-store'
            resp['X-Robots-Tag'] = 'noindex, nofollow'
            patch_vary_headers(resp, ['HX-Request'])
            return resp

        resp = JsonResponse(evaluation.to_dict(), status=status_code)
        resp['Cache-Control'] = 'private, no-store'
        resp['X-Robots-Tag'] = 'noindex, nofollow'
        return resp
