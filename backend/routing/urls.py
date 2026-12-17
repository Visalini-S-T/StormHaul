from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='routing-home'),
    path('calculate/', views.calculate_routes, name='calculate-routes'),
]