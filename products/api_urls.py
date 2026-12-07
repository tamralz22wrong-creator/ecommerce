from django.urls import path

from .api_views import ProductDetailAPI, ProductListAPI

app_name = 'products_api'

urlpatterns = [
    path('products/', ProductListAPI.as_view(), name='product-list'),
    path('products/<int:pk>/', ProductDetailAPI.as_view(), name='product-detail'),
]
