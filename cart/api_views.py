from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Cart
from .serializers import CartItemSerializer, CartSerializer


class CartViewSet(viewsets.GenericViewSet):
    """Session cart for the current visitor.

    GET    /api/cart/                 read the cart
    POST   /api/cart/items/           {"product": 1, "quantity": 2} add a product
    PATCH  /api/cart/items/<id>/      {"quantity": 3} change quantity
    DELETE /api/cart/items/<id>/      remove the item
    POST   /api/cart/clear/           empty the cart
    """

    serializer_class = CartSerializer

    def get_cart(self):
        return Cart.for_request(self.request)

    def list(self, request):
        return Response(self.get_serializer(self.get_cart()).data)

    @action(detail=False, methods=['post'], url_path='items')
    def add_item(self, request):
        serializer = CartItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        product = serializer.validated_data['product']
        quantity = serializer.validated_data.get('quantity', 1)

        if not product.is_active or not product.in_stock:
            return Response(
                {'detail': 'المنتج غير متوفر حالياً.'}, status=status.HTTP_400_BAD_REQUEST
            )

        cart = self.get_cart()
        cart.add(product, min(quantity, product.stock))
        return Response(self.get_serializer(cart).data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['patch', 'delete'], url_path='items/(?P<item_id>[^/.]+)')
    def item(self, request, item_id=None):
        """Change the quantity of one item (PATCH) or drop it (DELETE)."""
        cart = self.get_cart()
        item = cart.items.filter(pk=item_id).select_related('product').first()
        if item is None:
            return Response(
                {'detail': 'العنصر غير موجود في السلة.'}, status=status.HTTP_404_NOT_FOUND
            )

        if request.method == 'DELETE':
            item.delete()
            return Response(self.get_serializer(cart).data)

        serializer = CartItemSerializer(item, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        quantity = serializer.validated_data.get('quantity', item.quantity)
        item.quantity = min(quantity, max(item.product.stock, 1))
        item.save(update_fields=['quantity'])
        return Response(self.get_serializer(cart).data)

    @action(detail=False, methods=['post'])
    def clear(self, request):
        cart = self.get_cart()
        cart.items.all().delete()
        return Response(self.get_serializer(cart).data)
