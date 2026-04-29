from django.urls import path
from . import views

app_name = 'cart'

urlpatterns = [
    path('', views.cart_detail_view, name='detail'),
    path('add/', views.add_to_cart_view, name='add'),
    path('update/', views.update_cart_view, name='update'),
    path('remove/', views.remove_from_cart_view, name='remove'),
]
