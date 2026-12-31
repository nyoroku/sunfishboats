from django.urls import path
from . import views

app_name = 'editorial'

urlpatterns = [
    path('journal/', views.JournalListView.as_view(), name='journal_list'),
    path('journal/<slug:slug>/', views.JournalDetailView.as_view(), name='journal_detail'),
    path('captains/', views.CaptainListView.as_view(), name='captain_list'),
    path('captains/<slug:slug>/', views.CaptainDetailView.as_view(), name='captain_detail'),
]
