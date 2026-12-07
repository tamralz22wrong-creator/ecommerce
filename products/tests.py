from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

from .models import Category, Product


def make_product(name='لابتوب', price='100.00', stock=5, **kwargs):
    return Product.objects.create(
        name=name, price=Decimal(price), stock=stock, **kwargs
    )


class ProductModelTests(TestCase):
    def test_in_stock_is_true_only_when_stock_is_positive(self):
        self.assertTrue(make_product(stock=1).in_stock)
        self.assertFalse(make_product(name='خلصان', stock=0).in_stock)

    def test_initial_is_first_letter_of_name(self):
        self.assertEqual(make_product(name='سماعة').initial, 'س')

    def test_absolute_url_points_to_detail_page(self):
        product = make_product()
        self.assertEqual(
            product.get_absolute_url(), reverse('products:detail', args=[product.pk])
        )

    def test_str_is_the_product_name(self):
        self.assertEqual(str(make_product(name='شاحن')), 'شاحن')


class StorefrontTests(TestCase):
    def setUp(self):
        self.electronics = Category.objects.create(name='إلكترونيات', slug='electronics')
        self.clothes = Category.objects.create(name='ملابس', slug='clothes')
        self.phone = make_product(
            name='شاحن سريع', price='189.00', stock=4, category=self.electronics,
            description='شاحن USB-C',
        )
        self.shirt = make_product(name='تيشيرت قطن', price='249.00', stock=0, category=self.clothes)

    def test_home_lists_active_products(self):
        hidden = make_product(name='منتج مخفي', is_active=False)
        response = self.client.get(reverse('products:home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'شاحن سريع')
        self.assertNotContains(response, hidden.name)

    def test_home_shows_price_with_two_decimals_and_currency(self):
        response = self.client.get(reverse('products:home'))
        self.assertContains(response, '189.00 ج.م')

    def test_search_matches_name(self):
        response = self.client.get(reverse('products:home'), {'q': 'شاحن'})
        self.assertContains(response, 'شاحن سريع')
        self.assertNotContains(response, 'تيشيرت قطن')

    def test_search_matches_description(self):
        response = self.client.get(reverse('products:home'), {'q': 'USB-C'})
        self.assertContains(response, 'شاحن سريع')

    def test_search_with_no_matches_shows_empty_state(self):
        response = self.client.get(reverse('products:home'), {'q': 'حاجة مش موجودة'})
        self.assertContains(response, 'مفيش منتجات مطابقة')
        self.assertEqual(response.context['total'], 0)

    def test_category_filter(self):
        response = self.client.get(reverse('products:home'), {'category': 'clothes'})
        self.assertContains(response, 'تيشيرت قطن')
        self.assertNotContains(response, 'شاحن سريع')

    def test_unknown_category_returns_no_products(self):
        response = self.client.get(reverse('products:home'), {'category': 'nope'})
        self.assertEqual(response.context['total'], 0)

    def test_sort_by_price_ascending(self):
        response = self.client.get(reverse('products:home'), {'sort': 'price_asc'})
        prices = [p.price for p in response.context['products']]
        self.assertEqual(prices, sorted(prices))

    def test_sort_by_price_descending(self):
        response = self.client.get(reverse('products:home'), {'sort': 'price_desc'})
        prices = [p.price for p in response.context['products']]
        self.assertEqual(prices, sorted(prices, reverse=True))

    def test_unknown_sort_falls_back_to_default(self):
        response = self.client.get(reverse('products:home'), {'sort': 'bogus'})
        self.assertEqual(response.context['sort'], 'name')

    def test_products_are_paginated(self):
        for index in range(15):
            make_product(name=f'منتج {index}')
        response = self.client.get(reverse('products:home'))
        self.assertEqual(len(response.context['products']), 12)
        self.assertTrue(response.context['page'].has_next)

    def test_out_of_stock_product_shows_unavailable_label(self):
        response = self.client.get(reverse('products:home'))
        self.assertContains(response, 'غير متوفر')

    def test_detail_page_renders(self):
        response = self.client.get(self.phone.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'شاحن سريع')
        self.assertContains(response, 'شاحن USB-C')

    def test_detail_page_hides_inactive_product(self):
        hidden = make_product(name='مخفي', is_active=False)
        response = self.client.get(hidden.get_absolute_url())
        self.assertEqual(response.status_code, 404)

    def test_detail_page_shows_related_products_from_same_category(self):
        make_product(name='سماعة', category=self.electronics)
        response = self.client.get(self.phone.get_absolute_url())
        self.assertContains(response, 'سماعة')

    def test_empty_store_shows_empty_state(self):
        Product.objects.all().delete()
        response = self.client.get(reverse('products:home'))
        self.assertContains(response, 'مفيش منتجات مطابقة')


class ProductAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.electronics = Category.objects.create(name='إلكترونيات', slug='electronics')
        self.phone = make_product(
            name='شاحن سريع', price='189.00', stock=4, category=self.electronics,
            description='شاحن USB-C',
        )
        self.shirt = make_product(name='تيشيرت قطن', price='249.00', stock=3)

    def test_list_returns_active_products(self):
        make_product(name='مخفي', is_active=False)
        response = self.client.get('/api/products/')
        self.assertEqual(response.status_code, 200)
        names = [row['name'] for row in response.json()]
        self.assertIn('شاحن سريع', names)
        self.assertNotIn('مخفي', names)

    def test_list_search(self):
        response = self.client.get('/api/products/', {'q': 'شاحن'})
        self.assertEqual([row['name'] for row in response.json()], ['شاحن سريع'])

    def test_list_filter_by_category(self):
        response = self.client.get('/api/products/', {'category': 'electronics'})
        self.assertEqual([row['name'] for row in response.json()], ['شاحن سريع'])

    def test_list_sort_by_price(self):
        response = self.client.get('/api/products/', {'sort': 'price_desc'})
        prices = [Decimal(row['price']) for row in response.json()]
        self.assertEqual(prices, sorted(prices, reverse=True))

    def test_detail_returns_product(self):
        response = self.client.get(f'/api/products/{self.phone.pk}/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['name'], 'شاحن سريع')
        self.assertTrue(response.json()['in_stock'])

    def test_detail_of_inactive_product_is_404(self):
        hidden = make_product(name='مخفي', is_active=False)
        response = self.client.get(f'/api/products/{hidden.pk}/')
        self.assertEqual(response.status_code, 404)


# --- seed_demo: real product photos -----------------------------------------

import tempfile
from io import StringIO
from pathlib import Path

from django.core.management import call_command
from django.test import override_settings

from products.models import Product as _SeedProduct


class SeedDemoImagesTests(TestCase):
    def test_seed_demo_gives_every_product_a_photo(self):
        with tempfile.TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                call_command('seed_demo', stdout=StringIO())

                self.assertEqual(_SeedProduct.objects.count(), 10)
                for product in _SeedProduct.objects.all():
                    self.assertTrue(product.image, f'{product.name} بلا صورة')
                    self.assertTrue(
                        Path(media_root, product.image.name).exists(),
                        f'ملف الصورة مش موجود: {product.image.name}',
                    )

    def test_seed_demo_is_idempotent(self):
        with tempfile.TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                call_command('seed_demo', stdout=StringIO())
                call_command('seed_demo', stdout=StringIO())
                self.assertEqual(_SeedProduct.objects.count(), 10)
