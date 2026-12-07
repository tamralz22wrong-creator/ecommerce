from django.urls import path

from . import views

app_name = 'products'

urlpatterns = [
    path('', views.home, name='home'),
    path('products/<int:pk>/', views.detail, name='detail'),
]
