from django.urls import path
from . import views

app_name = 'seo'

urlpatterns = [
    path('robots.txt', views.robots_txt, name='robots'),
    path('activities/index.json', views.activities_index_json, name='activities_index_json'),
    path('experiences/<slug:slug>.md', views.experience_detail_md, name='experience_detail_md'),
]
