from decimal import Decimal

from django.conf import settings
from django.db import models

from products.models import Product


class Cart(models.Model):
    """A cart belongs to a signed-in user, or to a guest session."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='cart',
    )
    session_key = models.CharField(max_length=64, null=True, blank=True, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'سلة'
        verbose_name_plural = 'السلات'

    def __str__(self):
        return f"سلة {self.user or self.session_key or self.pk}"

    @classmethod
    def for_request(cls, request):
        """Return the cart for this request, creating it when needed.

        A guest cart is merged into the user's cart the first time that user
        is seen signed in on the same session, so items added before login are
        not lost.
        """
        if request.user.is_authenticated:
            cart, _ = cls.objects.get_or_create(user=request.user)
            key = request.session.session_key if request.session else None
            guest = cls.objects.filter(session_key=key).first() if key else None
            if guest:
                for item in guest.items.select_related('product'):
                    cart.add(item.product, item.quantity)
                guest.delete()
            return cart

        if not request.session.session_key:
            request.session.create()
        cart, _ = cls.objects.get_or_create(session_key=request.session.session_key)
        return cart

    @property
    def count(self):
        return sum(item.quantity for item in self.items.all())

    @property
    def total(self):
        return sum((item.subtotal for item in self.items.all()), Decimal('0.00'))

    def add(self, product, quantity=1):
        """Add a product, never going above the stock on hand."""
        item, _ = self.items.get_or_create(product=product, defaults={'quantity': 0})
        item.quantity = min(item.quantity + max(quantity, 1), max(product.stock, 1))
        item.save(update_fields=['quantity'])
        return item

    def is_empty(self):
        return not self.items.exists()


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ['id']
        unique_together = [('cart', 'product')]
        verbose_name = 'عنصر في السلة'
        verbose_name_plural = 'عناصر السلة'

    def __str__(self):
        return f"{self.product} × {self.quantity}"

    @property
    def subtotal(self):
        return self.product.price * self.quantity
