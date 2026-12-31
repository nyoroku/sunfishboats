from django.urls import path
from . import views

app_name = 'pickup'

urlpatterns = [
    path('', views.PickupDirectoryView.as_view(), name='pickup_list'),
    path('<slug:slug>/', views.PickupDetailView.as_view(), name='pickup_detail'),
]
