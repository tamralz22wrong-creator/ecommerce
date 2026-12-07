import uuid
from decimal import Decimal

from django.conf import settings
from django.db import models, transaction
from django.urls import reverse

from products.models import Product


class Order(models.Model):
    STATUS_NEW = 'new'
    STATUS_CONFIRMED = 'confirmed'
    STATUS_SHIPPED = 'shipped'
    STATUS_DELIVERED = 'delivered'
    STATUS_CANCELED = 'canceled'
    STATUS_CHOICES = [
        (STATUS_NEW, 'جديد'),
        (STATUS_CONFIRMED, 'تم التأكيد'),
        (STATUS_SHIPPED, 'تم الشحن'),
        (STATUS_DELIVERED, 'تم التسليم'),
        (STATUS_CANCELED, 'ملغي'),
    ]

    reference = models.CharField(max_length=12, unique=True, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='orders',
    )
    customer_name = models.CharField('الاسم', max_length=150)
    phone = models.CharField('رقم الهاتف', max_length=30)
    address = models.TextField('العنوان')
    notes = models.TextField('ملاحظات', blank=True)
    total = models.DecimalField('الإجمالي', max_digits=10, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_NEW)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'طلب'
        verbose_name_plural = 'الطلبات'

    def __str__(self):
        return f'{self.reference} - {self.customer_name}'

    def save(self, *args, **kwargs):
        if not self.reference:
            self.reference = uuid.uuid4().hex[:10].upper()
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('orders:detail', args=[self.reference])

    @property
    def items_count(self):
        return sum(item.quantity for item in self.items.all())

    @classmethod
    def create_from_cart(cls, cart, data, user=None):
        """Turn a cart into an order, snapshotting prices and cutting stock."""
        items = list(cart.items.select_related('product'))
        if not items:
            raise ValueError('السلة فارغة.')

        for item in items:
            if item.quantity > item.product.stock:
                raise ValueError(f'الكمية المطلوبة من {item.product.name} غير متاحة.')

        with transaction.atomic():
            order = cls.objects.create(
                user=user if (user and user.is_authenticated) else None,
                customer_name=data['customer_name'],
                phone=data['phone'],
                address=data['address'],
                notes=data.get('notes', ''),
                total=sum((item.subtotal for item in items), Decimal('0.00')),
            )
            for item in items:
                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    name=item.product.name,
                    price=item.product.price,
                    quantity=item.quantity,
                )
                item.product.stock = models.F('stock') - item.quantity
                item.product.save(update_fields=['stock'])
            cart.items.all().delete()
        return order


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(
        Product, on_delete=models.SET_NULL, null=True, blank=True
    )
    name = models.CharField('اسم المنتج', max_length=200)
    price = models.DecimalField('سعر الوحدة', max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField('الكمية', default=1)

    class Meta:
        ordering = ['id']
        verbose_name = 'عنصر في الطلب'
        verbose_name_plural = 'عناصر الطلب'

    def __str__(self):
        return f'{self.name} × {self.quantity}'

    @property
    def subtotal(self):
        return self.price * self.quantity
