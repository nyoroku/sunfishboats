from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.HomeView.as_view(), name='home'),
    path('prices/', views.PricesView.as_view(), name='prices'),
    path('crescent-island/', views.CrescentIslandHubView.as_view(), name='crescent_island'),
    path('lake-guide/', views.LakeGuideView.as_view(), name='lake_guide'),
    path('gallery/', views.GalleryView.as_view(), name='gallery'),
    path('about/', views.AboutView.as_view(), name='about'),
    path('faqs/', views.FAQListView.as_view(), name='faqs'),
    path('contact/', views.ContactView.as_view(), name='contact'),
    path('search/', views.SearchFallbackView.as_view(), name='search'),
    path('privacy/', views.LegalPageView.as_view(template_name='core/legal.html', page_title='Privacy Notice', page_slug='privacy'), name='privacy'),
    path('terms/', views.LegalPageView.as_view(template_name='core/legal.html', page_title='Terms of Service', page_slug='terms'), name='terms'),
    path('booking-policy/', views.LegalPageView.as_view(template_name='core/legal.html', page_title='Booking, Weather & Cancellation Policy', page_slug='booking-policy'), name='booking_policy'),
]
