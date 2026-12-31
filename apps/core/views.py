"""Core public views (Electric Homepage, Prices, Crescent Island Hub, Lake Guide, Gallery, About, FAQs, Contact, Legal, Health)."""
from django.db import connection
from django.http import JsonResponse
from django.shortcuts import render
from django.utils import timezone
from django.views.generic import TemplateView

from apps.catalogue.models import Experience, PickupOffering
from apps.core.identity import build_canonical_url, build_whatsapp_url
from apps.editorial.models import Captain, EditorialArticle, FAQ, ReviewSnapshot
from apps.pricing.models import FeeComponent
from apps.seo.schema import build_breadcrumb_node, build_collection_graph_json, build_faq_graph_json, _safe_json_ld


def health_live(request):
    resp = JsonResponse({'status': 'ok'})
    resp['Cache-Control'] = 'no-store'
    resp['X-Robots-Tag'] = 'noindex, nofollow'
    return resp


def health_ready(request):
    try:
        with connection.cursor() as cursor:
            cursor.execute('SELECT 1')
            cursor.fetchone()
        resp = JsonResponse({'status': 'ready'})
        resp['Cache-Control'] = 'no-store'
        resp['X-Robots-Tag'] = 'noindex, nofollow'
        return resp
    except Exception:
        resp = JsonResponse({'status': 'unavailable'}, status=503)
        resp['Cache-Control'] = 'no-store'
        resp['X-Robots-Tag'] = 'noindex, nofollow'
        return resp


class HomeView(TemplateView):
    template_name = 'core/home.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        published = list(Experience.objects.published().prefetch_related('options__tariffs').order_by('order', 'code'))
        featured = [e for e in published if e.is_featured_on_home][:4] or published[:4]

        from apps.core.media import load_media_manifest
        manifest = load_media_manifest()
        gallery_keys = ['hippos', 'fish-eagles', 'giraffes', 'sunset', 'zebras', 'pelican']
        published_guides = list(EditorialArticle.objects.published().select_related('related_experience', 'author_captain').order_by('-is_featured', '-published_at'))
        guide_by_slug = {g.slug: g for g in published_guides}
        captains = list(Captain.objects.filter(is_active=True).order_by('order', 'name'))
        for cap in captains:
            cap.guide_count = sum(1 for g in published_guides if g.author_captain_id == cap.pk and g.captain_review_consent)

        ctx['is_home_hero'] = True
        ctx['all_experiences'] = published
        ctx['featured_experiences'] = featured
        ctx['pickups'] = list(PickupOffering.objects.filter(is_active=True).order_by('order', 'name'))
        ctx['crescent_fees'] = list(
            FeeComponent.objects.filter(stable_key='crescent_island_entry', approval_status='APPROVED', is_active=True)
            .order_by('visitor_category')
        )
        ctx['featured_guides'] = published_guides[:6]
        ctx['total_guides_count'] = len(published_guides)
        ctx['topic_guides'] = guide_by_slug
        ctx['home_faqs'] = list(FAQ.objects.filter(is_active=True).exclude(category='AGENCY_B2B').order_by('order', 'pk')[:10])
        ctx['gallery_preview'] = [
            {'key': k, 'alt': manifest[k]['alt']} for k in gallery_keys if k in manifest
        ]
        ctx['captains'] = captains
        ctx['published_reviews'] = list(ReviewSnapshot.objects.filter(is_published=True).exclude(verification_evidence='')[:4])
        ctx['page_schema_json'] = build_collection_graph_json(
            build_canonical_url('/'),
            'Lake Naivasha Boat Rides and Safaris | Sunfish Boat Rides Naivasha',
            featured,
            [('Home', '/')],
        )
        return ctx


class PricesView(TemplateView):
    template_name = 'core/prices.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        today = timezone.localdate()
        experiences = list(Experience.objects.published().prefetch_related('options__tariffs', 'options__fee_components').order_by('order', 'code'))
        fees = list(FeeComponent.objects.filter(approval_status='APPROVED', is_active=True).order_by('provider_name', 'visitor_category'))
        pickups = list(PickupOffering.objects.filter(is_active=True).order_by('order', 'name'))
        ctx['experiences'] = experiences
        ctx['external_fees'] = fees
        ctx['pickups'] = pickups
        ctx['today'] = today
        ctx['price_faqs'] = list(FAQ.objects.filter(is_active=True, category='PRICES').order_by('order')[:6])
        ctx['page_schema_json'] = _safe_json_ld([
            build_breadcrumb_node(build_canonical_url('/prices/'), [('Home', '/'), ('Prices', '/prices/')])
        ])
        return ctx


class CrescentIslandHubView(TemplateView):
    template_name = 'core/crescent_island.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        island_exps = list(
            Experience.objects.published()
            .filter(code__in=('S03', 'S04', 'S07'))
            .prefetch_related('options__tariffs')
            .order_by('order')
        )
        ctx['comparison_experiences'] = island_exps
        ctx['sanctuary_fees'] = list(
            FeeComponent.objects.filter(stable_key='crescent_island_entry', approval_status='APPROVED', is_active=True)
            .order_by('visitor_category')
        )
        ctx['island_faqs'] = list(FAQ.objects.filter(is_active=True, category='CRESCENT_ISLAND').order_by('order'))
        ctx['island_whatsapp_url'] = build_whatsapp_url(experience_title='Crescent Island Boat Ride & Walking Safari')
        ctx['page_schema_json'] = _safe_json_ld([
            build_breadcrumb_node(build_canonical_url('/crescent-island/'), [('Home', '/'), ('Crescent Island', '/crescent-island/')])
        ])
        return ctx


class LakeGuideView(TemplateView):
    template_name = 'core/lake_guide.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['guides'] = list(EditorialArticle.objects.published().order_by('-is_featured', '-published_at')[:8])
        ctx['experiences'] = list(Experience.objects.published().order_by('order')[:4])
        ctx['page_schema_json'] = _safe_json_ld([
            build_breadcrumb_node(build_canonical_url('/lake-guide/'), [('Home', '/'), ('Lake Guide', '/lake-guide/')])
        ])
        return ctx


class GalleryView(TemplateView):
    template_name = 'core/gallery.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        from apps.core.media import load_media_manifest
        manifest = load_media_manifest()
        ctx['gallery_items'] = [
            {'key': k, 'alt': v.get('alt', ''), 'provenance': v.get('provenance', '')}
            for k, v in manifest.items()
        ]
        return ctx


class AboutView(TemplateView):
    template_name = 'core/about.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['captains'] = list(Captain.objects.filter(is_active=True).order_by('order', 'name'))
        return ctx


class FAQListView(TemplateView):
    template_name = 'core/faqs.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        faqs = list(FAQ.objects.filter(is_active=True).order_by('order', 'pk'))
        ctx['faqs'] = faqs
        ctx['faq_groups'] = [
            {'code': code, 'label': label, 'items': [f for f in faqs if f.category == code]}
            for code, label in FAQ.CATEGORY_CHOICES
            if any(f.category == code for f in faqs)
        ]
        if faqs:
            ctx['page_schema_json'] = build_faq_graph_json(
                build_canonical_url('/faqs/'), faqs, [('Home', '/'), ('FAQs', '/faqs/')]
            )
        return ctx


class ContactView(TemplateView):
    template_name = 'core/contact.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        from apps.bookings.forms import PublicEnquiryForm
        ctx['form'] = PublicEnquiryForm()
        return ctx


class LegalPageView(TemplateView):
    page_title = 'Policy'
    page_slug = 'privacy'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['page_title'] = self.page_title
        ctx['page_slug'] = self.page_slug
        return ctx


class SearchFallbackView(TemplateView):
    """Noindex native GET search fallback for the homepage floating search bar."""
    template_name = 'core/search.html'

    def render_to_response(self, context, **response_kwargs):
        resp = super().render_to_response(context, **response_kwargs)
        resp['X-Robots-Tag'] = 'noindex, follow'
        return resp

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        exp_slug = (self.request.GET.get('experience') or '').strip()
        date_str = (self.request.GET.get('date') or '').strip()
        guests_raw = (self.request.GET.get('guests') or '').strip()

        qs = Experience.objects.published().prefetch_related('options__tariffs').order_by('order')
        if exp_slug:
            qs = qs.filter(slug=exp_slug) | Experience.objects.published().filter(category=exp_slug)
        results = list(qs.distinct())
        ctx.update({
            'results': results,
            'selected_experience': exp_slug,
            'requested_date': date_str,
            'requested_guests': guests_raw,
            'noindex_page': True,
        })
        return ctx
