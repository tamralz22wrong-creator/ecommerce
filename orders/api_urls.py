from django.urls import path

from .api_views import CheckoutAPI, MyOrdersAPI

app_name = 'orders_api'

urlpatterns = [
    path('', MyOrdersAPI.as_view(), name='my-orders'),
    path('checkout/', CheckoutAPI.as_view(), name='checkout'),
]
