"""Canonical URL routing for Sunfish Boat Rides Naivasha (PRD v2.0 §4 & §10)."""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView

from apps.core import views as core_views
from apps.seo.sitemaps import (
    CaptainSitemap,
    ExperienceSitemap,
    JournalSitemap,
    PickupSitemap,
    StaticViewSitemap,
)
from apps.seo.views import sitemap_view

sitemaps = {
    'static': StaticViewSitemap,
    'experiences': ExperienceSitemap,
    'journal': JournalSitemap,
    'captains': CaptainSitemap,
    'pickup': PickupSitemap,
}

urlpatterns = [
    # Non-sensitive health probes
    path('health/live/', core_views.health_live, name='health_live'),
    path('health/ready/', core_views.health_ready, name='health_ready'),

    # Admin
    path('admin/', admin.site.urls),

    # SEO utility & read-only truth endpoints
    path('', include('apps.seo.urls')),
    path('sitemap.xml', sitemap_view, {'sitemaps': sitemaps}, name='sitemap'),
    path('sitemap-<section>.xml', sitemap_view, {'sitemaps': sitemaps}, name='sitemap_section'),
    path('favicon.ico', RedirectView.as_view(url='/static/images/favicon.svg', permanent=False)),

    # Public canonical commercial & editorial routes
    path('', include('apps.core.urls')),
    path('experiences/', include('apps.catalogue.urls')),
    path('hotel-pickup/', include('apps.catalogue.pickup_urls')),
    path('estimate/', include('apps.pricing.urls')),
    path('travel-agency-partnerships/', include('apps.partners.urls')),
    path('', include('apps.bookings.urls')),
    path('', include('apps.editorial.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

admin.site.site_header = settings.ADMIN_HEADER
admin.site.site_title = settings.ADMIN_TITLE
admin.site.index_title = settings.ADMIN_INDEX_TITLE
