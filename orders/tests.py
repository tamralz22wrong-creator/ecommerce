from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

from cart.models import Cart
from products.models import Product

from .models import Order

CHECKOUT_DATA = {
    'customer_name': 'أحمد محمود',
    'phone': '01012345678',
    'address': 'القاهرة، مدينة نصر، شارع 9',
    'notes': '',
}


def make_product(name='شاحن', price='100.00', stock=10, **kwargs):
    return Product.objects.create(name=name, price=Decimal(price), stock=stock, **kwargs)


class OrderModelTests(TestCase):
    def setUp(self):
        self.product = make_product(price='100.00', stock=5)
        self.cart = Cart.objects.create(session_key='session-1')
        self.cart.add(self.product, 2)

    def test_reference_is_generated(self):
        order = Order.create_from_cart(self.cart, CHECKOUT_DATA)
        self.assertTrue(order.reference)
        self.assertEqual(len(order.reference), 10)

    def test_order_snapshots_items_and_total(self):
        order = Order.create_from_cart(self.cart, CHECKOUT_DATA)
        item = order.items.get()
        self.assertEqual(item.name, self.product.name)
        self.assertEqual(item.price, Decimal('100.00'))
        self.assertEqual(item.quantity, 2)
        self.assertEqual(order.total, Decimal('200.00'))

    def test_order_reduces_stock_and_empties_cart(self):
        order = Order.create_from_cart(self.cart, CHECKOUT_DATA)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 3)
        self.assertFalse(self.cart.items.exists())
        self.assertEqual(order.status, Order.STATUS_NEW)

    def test_price_change_after_order_does_not_change_the_order(self):
        order = Order.create_from_cart(self.cart, CHECKOUT_DATA)
        self.product.price = Decimal('999.00')
        self.product.save(update_fields=['price'])
        order.refresh_from_db()
        self.assertEqual(order.total, Decimal('200.00'))
        self.assertEqual(order.items.get().price, Decimal('100.00'))

    def test_empty_cart_raises(self):
        empty = Cart.objects.create(session_key='session-2')
        with self.assertRaises(ValueError):
            Order.create_from_cart(empty, CHECKOUT_DATA)

    def test_more_than_stock_raises(self):
        cart = Cart.objects.create(session_key='session-3')
        cart.items.create(product=self.product, quantity=99)
        with self.assertRaises(ValueError):
            Order.create_from_cart(cart, CHECKOUT_DATA)

    def test_anonymous_order_has_no_user(self):
        from django.contrib.auth.models import AnonymousUser

        order = Order.create_from_cart(self.cart, CHECKOUT_DATA, user=AnonymousUser())
        self.assertIsNone(order.user)

    def test_items_count(self):
        self.cart.add(make_product(name='تاني', price='50.00'), 1)
        order = Order.create_from_cart(self.cart, CHECKOUT_DATA)
        self.assertEqual(order.items_count, 3)


class CheckoutViewTests(TestCase):
    def setUp(self):
        self.product = make_product(price='100.00', stock=5)

    def fill_cart(self, quantity=2):
        self.client.post(reverse('cart:add', args=[self.product.pk]), {'quantity': quantity})

    def test_checkout_with_empty_cart_redirects_to_cart(self):
        response = self.client.get(reverse('orders:checkout'))
        self.assertRedirects(response, reverse('cart:detail'))

    def test_checkout_page_shows_cart_summary(self):
        self.fill_cart()
        response = self.client.get(reverse('orders:checkout'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '200.00 ج.م')

    def test_checkout_creates_order_and_redirects(self):
        self.fill_cart()
        response = self.client.post(reverse('orders:checkout'), CHECKOUT_DATA)
        order = Order.objects.get()
        self.assertRedirects(response, order.get_absolute_url())
        self.assertEqual(order.customer_name, 'أحمد محمود')
        self.assertEqual(order.items.count(), 1)

    def test_checkout_with_short_phone_shows_error(self):
        self.fill_cart()
        data = dict(CHECKOUT_DATA, phone='123')
        response = self.client.post(reverse('orders:checkout'), data)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'رقم الهاتف غير صحيح')
        self.assertFalse(Order.objects.exists())

    def test_checkout_requires_name_and_address(self):
        self.fill_cart()
        response = self.client.post(
            reverse('orders:checkout'), {'customer_name': '', 'phone': '01012345678', 'address': ''}
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Order.objects.exists())

    def test_order_is_linked_to_signed_in_user(self):
        user = User.objects.create_user('sara', password='secret12345')
        self.client.force_login(user)
        self.fill_cart()
        self.client.post(reverse('orders:checkout'), CHECKOUT_DATA)
        self.assertEqual(Order.objects.get().user, user)

    def test_order_detail_page_shows_reference_and_items(self):
        self.fill_cart()
        self.client.post(reverse('orders:checkout'), CHECKOUT_DATA)
        order = Order.objects.get()
        response = self.client.get(order.get_absolute_url())
        self.assertContains(response, order.reference)
        self.assertContains(response, self.product.name)
        self.assertContains(response, '200.00 ج.م')

    def test_unknown_order_reference_is_404(self):
        response = self.client.get(reverse('orders:detail', args=['DOESNOTEXIST']))
        self.assertEqual(response.status_code, 404)

    def test_my_orders_requires_login(self):
        response = self.client.get(reverse('orders:mine'))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('users:login'), response.url)

    def test_my_orders_lists_only_the_users_orders(self):
        mine = User.objects.create_user('mine', password='secret12345')
        other = User.objects.create_user('other', password='secret12345')
        Order.objects.create(customer_name='mine', phone='01012345678', address='x', user=mine)
        Order.objects.create(customer_name='other', phone='01012345678', address='y', user=other)

        self.client.force_login(mine)
        response = self.client.get(reverse('orders:mine'))
        orders = list(response.context['orders'])
        self.assertEqual(len(orders), 1)
        self.assertEqual(orders[0].user, mine)


class OrderAPITests(TestCase):
    def setUp(self):
        self.api = APIClient()
        self.product = make_product(price='100.00', stock=5)

    def fill_cart(self, quantity=1):
        self.api.post(
            '/api/cart/items/', {'product': self.product.pk, 'quantity': quantity}, format='json'
        )

    def test_checkout_creates_order(self):
        self.fill_cart(2)
        response = self.api.post('/api/orders/checkout/', CHECKOUT_DATA, format='json')
        self.assertEqual(response.status_code, 201)
        body = response.json()
        self.assertEqual(body['total'], '200.00')
        self.assertEqual(len(body['items']), 1)
        self.assertEqual(Order.objects.count(), 1)

    def test_checkout_with_empty_cart_is_400(self):
        response = self.api.post('/api/orders/checkout/', CHECKOUT_DATA, format='json')
        self.assertEqual(response.status_code, 400)

    def test_checkout_validates_required_fields(self):
        self.fill_cart()
        response = self.api.post('/api/orders/checkout/', {'customer_name': ''}, format='json')
        self.assertEqual(response.status_code, 400)

    def test_my_orders_requires_authentication(self):
        response = self.api.get('/api/orders/')
        self.assertIn(response.status_code, (401, 403))

    def test_my_orders_returns_own_orders(self):
        user = User.objects.create_user('api-user', password='secret12345')
        Order.objects.create(customer_name='a', phone='01012345678', address='x', user=user)
        self.api.force_authenticate(user=user)
        response = self.api.get('/api/orders/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)
