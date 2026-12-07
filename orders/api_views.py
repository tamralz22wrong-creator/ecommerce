from rest_framework import status
from rest_framework.generics import ListAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from cart.models import Cart

from .models import Order
from .serializers import CheckoutSerializer, OrderSerializer


class MyOrdersAPI(ListAPIView):
    """GET /api/orders/ - orders of the signed-in customer."""

    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).prefetch_related('items')


class CheckoutAPI(APIView):
    """POST /api/orders/checkout/ - turn the current cart into an order."""

    def post(self, request):
        serializer = CheckoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        cart = Cart.for_request(request)
        try:
            order = Order.create_from_cart(
                cart, serializer.validated_data, user=request.user
            )
        except ValueError as error:
            return Response({'detail': str(error)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)
