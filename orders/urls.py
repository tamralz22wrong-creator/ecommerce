from django.urls import path

from . import views

app_name = 'orders'

urlpatterns = [
    path('checkout/', views.checkout, name='checkout'),
    path('mine/', views.my_orders, name='mine'),
    path('<str:reference>/', views.detail, name='detail'),
]
