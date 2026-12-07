from django.db.models import Q
from rest_framework import generics

from .models import Product
from .serializers import ProductSerializer


class ProductListAPI(generics.ListAPIView):
    """GET /api/products/?q=&category=&sort="""

    serializer_class = ProductSerializer

    def get_queryset(self):
        products = Product.objects.filter(is_active=True).select_related('category')
        query = (self.request.query_params.get('q') or '').strip()
        if query:
            products = products.filter(
                Q(name__icontains=query) | Q(description__icontains=query)
            )
        category = (self.request.query_params.get('category') or '').strip()
        if category:
            products = products.filter(category__slug=category)
        sort = self.request.query_params.get('sort')
        if sort == 'price_asc':
            products = products.order_by('price')
        elif sort == 'price_desc':
            products = products.order_by('-price')
        elif sort == 'newest':
            products = products.order_by('-created_at')
        else:
            products = products.order_by('name')
        return products


class ProductDetailAPI(generics.RetrieveAPIView):
    """GET /api/products/<id>/"""

    serializer_class = ProductSerializer

    def get_queryset(self):
        return Product.objects.filter(is_active=True).select_related('category')
