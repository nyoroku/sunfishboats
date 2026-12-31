"""Dedicated B2B Travel Agency & Tour Operator landing page (PRD §7.1, Gate B2B01)."""
import uuid
from django.http import Http404
from django.views.generic import TemplateView

from apps.bookings.forms import AgencyQuoteRequestForm
from apps.catalogue.models import Experience
from apps.core.identity import build_canonical_url, build_whatsapp_url, feature_enabled
from apps.editorial.models import FAQ
from apps.seo.schema import build_faq_graph_json


class TravelAgencyPartnershipsView(TemplateView):
    template_name = 'partners/agency_landing.html'

    def dispatch(self, request, *args, **kwargs):
        if not feature_enabled('B2B_AGENCY_PAGE'):
            raise Http404('Travel agency partnerships page is currently disabled.')
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        agency_faqs = list(FAQ.objects.filter(is_active=True, category='AGENCY_B2B').order_by('order', 'pk'))
        ctx['agency_faqs'] = agency_faqs
        ctx['comparison_experiences'] = list(
            Experience.objects.published()
            .filter(code__in=('S03', 'S04', 'S07', 'S12'))
            .prefetch_related('options')
            .order_by('order')
        )
        ctx['form'] = AgencyQuoteRequestForm(initial={'submission_key': uuid.uuid4(), 'segment': 'B2B_AGENCY', 'intent_type': 'QUOTE_ONLY'})
        ctx['agency_wa_url'] = build_whatsapp_url(is_agency=True)
        if agency_faqs:
            ctx['page_schema_json'] = build_faq_graph_json(
                build_canonical_url('/travel-agency-partnerships/'),
                agency_faqs,
                [('Home', '/'), ('Travel Agency Partnerships', '/travel-agency-partnerships/')],
            )
        return ctx
