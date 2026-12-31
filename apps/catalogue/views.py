"""Catalogue views (Experiences listing with comparable-unit sorting, detail pages, and Hotel Pickup directory)."""
from django.db.models import Q
from django.shortcuts import get_object_or_404, render
from django.utils.cache import patch_vary_headers
from django.views.generic import DetailView, ListView

from apps.catalogue.models import Experience, PickupOffering
from apps.core.identity import build_canonical_url, build_whatsapp_url
from apps.editorial.models import EditorialArticle
from apps.pricing.service import PricingService
from apps.seo.schema import build_collection_graph_json, build_experience_graph_json


class ExperienceListView(ListView):
    model = Experience
    template_name = 'catalogue/experience_list.html'
    context_object_name = 'experiences'
    paginate_by = 12

    def get_queryset(self):
        qs = Experience.objects.published().prefetch_related('options__tariffs', 'details').order_by('order', 'code')
        cat = (self.request.GET.get('category') or '').strip()
        mode = (self.request.GET.get('mode') or '').strip().upper()
        max_dur = (self.request.GET.get('duration') or '').strip()
        party_raw = (self.request.GET.get('guests') or '').strip()

        valid_cats = dict(Experience.CATEGORY_CHOICES)
        if cat in valid_cats:
            qs = qs.filter(category=cat)
        if mode in ('PRIVATE', 'SHARED', 'GROUP'):
            qs = qs.filter(options__mode=mode, options__is_active=True).distinct()
        if max_dur.isdigit():
            qs = qs.filter(duration_min_minutes__lte=int(max_dur))
        if party_raw.isdigit() and int(party_raw) >= 1:
            guests = int(party_raw)
            qs = qs.filter(options__is_active=True, options__min_guests__lte=guests).distinct()
        return qs

    def get_template_names(self):
        if self.request.headers.get('HX-Request') == 'true':
            return ['catalogue/partials/experience_grid.html']
        return [self.template_name]

    def render_to_response(self, context, **response_kwargs):
        resp = super().render_to_response(context, **response_kwargs)
        patch_vary_headers(resp, ['HX-Request'])
        if self.request.GET:
            resp['X-Robots-Tag'] = 'noindex, follow'
        return resp

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['categories'] = [('', 'All experiences')] + list(Experience.CATEGORY_CHOICES)
        ctx['current_category'] = (self.request.GET.get('category') or '').strip()
        ctx['current_mode'] = (self.request.GET.get('mode') or '').strip().upper()
        ctx['current_duration'] = (self.request.GET.get('duration') or '').strip()
        ctx['current_guests'] = (self.request.GET.get('guests') or '').strip()
        ctx['sort_by'] = (self.request.GET.get('sort') or '').strip()
        ctx['has_filters'] = bool(self.request.GET)

        # Comparable-unit sorting ONLY (never mix per-boat and per-person as equivalent!)
        items = list(ctx['experiences'])
        if ctx['sort_by'] == 'party_total' and ctx['current_guests'].isdigit():
            pax = max(1, min(50, int(ctx['current_guests'])))
            scored = []
            for exp in items:
                ev = PricingService.evaluate(exp, adults=pax, currency='KES')
                key = (0, ev.complete_total) if ev.is_complete else (1, 999999999)
                scored.append((key, exp, ev))
            scored.sort(key=lambda t: t[0])
            ctx['experiences'] = [t[1] for t in scored]
            ctx['party_estimates'] = {t[1].pk: t[2] for t in scored}

        ctx['page_schema_json'] = build_collection_graph_json(
            build_canonical_url('/experiences/'),
            'Lake Naivasha Boat Safari Experiences | Sunfish Boat Rides Naivasha',
            ctx['experiences'],
            [('Home', '/'), ('Experiences', '/experiences/')],
        )
        return ctx


class ExperienceDetailView(DetailView):
    model = Experience
    template_name = 'catalogue/experience_detail.html'
    context_object_name = 'experience'

    def get_queryset(self):
        return Experience.objects.published().prefetch_related(
            'options__tariffs', 'options__fee_components', 'details', 'itinerary_steps', 'faqs', 'captains'
        )

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        exp = self.object
        options = list(exp.options.filter(is_active=True).order_by('order', 'pk'))
        faqs = list(exp.faqs.all())
        ctx['options'] = options
        ctx['highlights'] = list(exp.details.filter(kind='HIGHLIGHT'))
        ctx['inclusions'] = list(exp.details.filter(kind='INCLUDED'))
        ctx['exclusions'] = list(exp.details.filter(kind='EXCLUDED'))
        ctx['itinerary'] = list(exp.itinerary_steps.all())
        ctx['faqs'] = faqs
        ctx['pickups'] = list(PickupOffering.objects.filter(is_active=True).order_by('order', 'name'))
        ctx['related_experiences'] = list(Experience.objects.published().exclude(pk=exp.pk).order_by('order')[:3])
        ctx['related_guides'] = list(EditorialArticle.objects.published().order_by('-is_featured')[:2])
        ctx['default_evaluation'] = PricingService.evaluate(exp, adults=2, currency='KES')
        ctx['contextual_whatsapp_url'] = build_whatsapp_url(experience_title=exp.title)
        ctx['page_schema_json'] = build_experience_graph_json(exp, visible_faqs=faqs)
        return ctx


class PickupDirectoryView(ListView):
    model = PickupOffering
    template_name = 'catalogue/pickup_list.html'
    context_object_name = 'pickups'

    def get_queryset(self):
        qs = PickupOffering.objects.filter(is_active=True).order_by('order', 'name')
        q = (self.request.GET.get('q') or '').strip()
        if q:
            qs = qs.filter(Q(name__icontains=q) | Q(aliases__icontains=q) | Q(location_area__icontains=q))
        return qs

    def get_template_names(self):
        if self.request.headers.get('HX-Request') == 'true':
            return ['catalogue/partials/pickup_results.html']
        return [self.template_name]

    def render_to_response(self, context, **response_kwargs):
        resp = super().render_to_response(context, **response_kwargs)
        patch_vary_headers(resp, ['HX-Request'])
        return resp

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['query'] = (self.request.GET.get('q') or '').strip()
        return ctx


class PickupDetailView(DetailView):
    model = PickupOffering
    template_name = 'catalogue/pickup_detail.html'
    context_object_name = 'pickup'

    def get_queryset(self):
        return PickupOffering.objects.filter(is_active=True, marketing_permission=True, public_page_enabled=True)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['pickup_whatsapp_url'] = build_whatsapp_url(pickup_name=self.object.name)
        return ctx
