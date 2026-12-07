from django.urls import include, path
from rest_framework.routers import SimpleRouter

from .api_views import CartViewSet

app_name = 'cart_api'

router = SimpleRouter()
router.register('', CartViewSet, basename='cart')

urlpatterns = [
    path('', include(router.urls)),
]
