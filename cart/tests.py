from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

from products.models import Product

from .models import Cart, CartItem


def make_product(name='شاحن', price='100.00', stock=10, **kwargs):
    return Product.objects.create(name=name, price=Decimal(price), stock=stock, **kwargs)


class CartModelTests(TestCase):
    def setUp(self):
        self.product = make_product(price='100.00', stock=10)

    def test_new_cart_is_empty(self):
        cart = Cart.objects.create(session_key='abc')
        self.assertTrue(cart.is_empty())
        self.assertEqual(cart.count, 0)
        self.assertEqual(cart.total, Decimal('0.00'))

    def test_add_creates_item_and_reuses_it(self):
        cart = Cart.objects.create(session_key='abc')
        cart.add(self.product, 2)
        cart.add(self.product, 3)
        self.assertEqual(cart.items.count(), 1)
        self.assertEqual(cart.items.first().quantity, 5)

    def test_add_never_exceeds_stock(self):
        product = make_product(name='قليل', stock=2)
        cart = Cart.objects.create(session_key='abc')
        cart.add(product, 5)
        self.assertEqual(cart.items.first().quantity, 2)

    def test_total_and_count(self):
        cart = Cart.objects.create(session_key='abc')
        cart.add(self.product, 2)
        cart.add(make_product(name='تاني', price='50.00'), 1)
        self.assertEqual(cart.count, 3)
        self.assertEqual(cart.total, Decimal('250.00'))

    def test_for_request_creates_one_cart_per_session(self):
        request = self._request_with_session('session-key-1')
        first = Cart.for_request(request)
        second = Cart.for_request(request)
        self.assertEqual(first.pk, second.pk)
        self.assertEqual(Cart.objects.count(), 1)

    def test_for_request_merges_guest_cart_after_login(self):
        product = make_product(name='مدمج', stock=5)
        user = User.objects.create_user('mona', password='secret12345')
        request = self._request_with_session('guest-session')
        guest_cart = Cart.for_request(request)
        guest_cart.add(product, 2)

        request.user = user
        cart = Cart.for_request(request)
        self.assertEqual(cart.user, user)
        self.assertEqual(cart.items.get(product=product).quantity, 2)
        self.assertFalse(Cart.objects.filter(session_key='guest-session').exists())

    def _request_with_session(self, key):
        from django.test import RequestFactory

        request = RequestFactory().get('/')
        from django.contrib.sessions.backends.db import SessionStore

        request.session = SessionStore(session_key=key)
        from django.contrib.auth.models import AnonymousUser

        request.user = AnonymousUser()
        return request


class CartViewTests(TestCase):
    def setUp(self):
        self.product = make_product(price='100.00', stock=3)
        self.other = make_product(name='تيشيرت', price='50.00', stock=10)

    def add(self, quantity=1, product=None, follow=False):
        return self.client.post(
            reverse('cart:add', args=[(product or self.product).pk]),
            {'quantity': quantity},
            follow=follow,
        )

    def test_cart_page_is_empty_at_first(self):
        response = self.client.get(reverse('cart:detail'))
        self.assertContains(response, 'السلة فاضية')

    def test_add_product_to_cart(self):
        response = self.add(2, follow=True)
        self.assertEqual(response.status_code, 200)
        item = CartItem.objects.get()
        self.assertEqual(item.quantity, 2)
        self.assertEqual(item.subtotal, Decimal('200.00'))

    def test_add_is_capped_at_stock(self):
        self.add(99)
        self.assertEqual(CartItem.objects.get().quantity, 3)

    def test_add_out_of_stock_product_is_refused(self):
        sold_out = make_product(name='خلصان', stock=0)
        response = self.add(product=sold_out, follow=True)
        self.assertFalse(CartItem.objects.exists())
        self.assertContains(response, 'غير متوفر')

    def test_add_rejects_get_requests(self):
        response = self.client.get(reverse('cart:add', args=[self.product.pk]))
        self.assertEqual(response.status_code, 405)

    def test_buy_now_goes_straight_to_checkout(self):
        response = self.client.post(
            reverse('cart:add', args=[self.product.pk]), {'quantity': 1, 'buy_now': '1'}
        )
        self.assertRedirects(response, reverse('orders:checkout'))

    def test_update_quantity(self):
        self.add(1)
        item = CartItem.objects.get()
        self.client.post(reverse('cart:update', args=[item.pk]), {'quantity': 2})
        item.refresh_from_db()
        self.assertEqual(item.quantity, 2)

    def test_update_to_zero_removes_the_item(self):
        self.add(1)
        item = CartItem.objects.get()
        self.client.post(reverse('cart:update', args=[item.pk]), {'quantity': 0})
        self.assertFalse(CartItem.objects.exists())

    def test_update_cannot_go_above_stock(self):
        self.add(1)
        item = CartItem.objects.get()
        self.client.post(reverse('cart:update', args=[item.pk]), {'quantity': 99})
        item.refresh_from_db()
        self.assertEqual(item.quantity, 3)

    def test_remove_item(self):
        self.add(1)
        item = CartItem.objects.get()
        self.client.post(reverse('cart:remove', args=[item.pk]))
        self.assertFalse(CartItem.objects.exists())

    def test_cart_page_shows_totals(self):
        self.add(2)
        self.client.post(reverse('cart:add', args=[self.other.pk]), {'quantity': 1})
        response = self.client.get(reverse('cart:detail'))
        self.assertContains(response, '250.00 ج.م')
        self.assertContains(response, 'عدد القطع: 3')

    def test_two_visitors_have_separate_carts(self):
        self.add(1)
        second_visitor = self.client_class()
        second_visitor.get(reverse('cart:detail'))
        self.assertEqual(Cart.objects.count(), 2)
        self.assertEqual(CartItem.objects.count(), 1)

    def test_signed_in_user_gets_their_own_cart(self):
        user = User.objects.create_user('ali', password='secret12345')
        self.client.force_login(user)
        self.add(1)
        self.assertEqual(Cart.objects.get().user, user)


class CartAPITests(TestCase):
    def setUp(self):
        self.api = APIClient()
        self.product = make_product(price='100.00', stock=5)

    def test_get_cart_creates_empty_cart(self):
        response = self.api.get('/api/cart/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['items'], [])
        self.assertEqual(response.json()['total'], '0.00')

    def test_post_item_adds_to_cart(self):
        response = self.api.post(
            '/api/cart/items/', {'product': self.product.pk, 'quantity': 2}, format='json'
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()['count'], 2)
        self.assertEqual(response.json()['total'], '200.00')

    def test_post_item_is_capped_at_stock(self):
        response = self.api.post(
            '/api/cart/items/', {'product': self.product.pk, 'quantity': 50}, format='json'
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()['count'], 5)

    def test_post_item_rejects_unknown_product(self):
        response = self.api.post(
            '/api/cart/items/', {'product': 9999, 'quantity': 1}, format='json'
        )
        self.assertEqual(response.status_code, 400)

    def test_post_item_rejects_out_of_stock_product(self):
        sold_out = make_product(name='خلصان', stock=0)
        response = self.api.post(
            '/api/cart/items/', {'product': sold_out.pk, 'quantity': 1}, format='json'
        )
        self.assertEqual(response.status_code, 400)

    def test_post_item_rejects_zero_quantity(self):
        response = self.api.post(
            '/api/cart/items/', {'product': self.product.pk, 'quantity': 0}, format='json'
        )
        self.assertEqual(response.status_code, 400)

    def test_patch_item_updates_quantity(self):
        self.api.post('/api/cart/items/', {'product': self.product.pk, 'quantity': 1}, format='json')
        item = CartItem.objects.get()
        response = self.api.patch(
            f'/api/cart/items/{item.pk}/', {'quantity': 3}, format='json'
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['count'], 3)

    def test_patch_unknown_item_is_404(self):
        self.api.get('/api/cart/')
        response = self.api.patch('/api/cart/items/9999/', {'quantity': 3}, format='json')
        self.assertEqual(response.status_code, 404)

    def test_delete_item_removes_it(self):
        self.api.post('/api/cart/items/', {'product': self.product.pk, 'quantity': 1}, format='json')
        item = CartItem.objects.get()
        response = self.api.delete(f'/api/cart/items/{item.pk}/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['items'], [])

    def test_clear_empties_the_cart(self):
        self.api.post('/api/cart/items/', {'product': self.product.pk, 'quantity': 2}, format='json')
        response = self.api.post('/api/cart/clear/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['count'], 0)
        self.assertFalse(CartItem.objects.exists())
