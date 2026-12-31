from django.urls import path
from . import views

app_name = 'catalogue'

urlpatterns = [
    path('', views.ExperienceListView.as_view(), name='experience_list'),
    path('<slug:slug>/', views.ExperienceDetailView.as_view(), name='experience_detail'),
]
