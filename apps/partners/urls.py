from django.urls import path
from . import views

app_name = 'partners'

urlpatterns = [
    path('', views.TravelAgencyPartnershipsView.as_view(), name='agency_landing'),
]
