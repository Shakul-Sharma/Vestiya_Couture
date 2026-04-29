from django.urls import path
from . import views

app_name = 'banners'

urlpatterns = [
    path('api/', views.banners_api_view, name='api'),
]
