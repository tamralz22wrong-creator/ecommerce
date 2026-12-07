from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from orders.models import Order


class RegisterTests(TestCase):
    def test_register_page_renders(self):
        response = self.client.get(reverse('users:register'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'حساب جديد')

    def test_register_creates_user_and_signs_them_in(self):
        response = self.client.post(
            reverse('users:register'),
            {
                'username': 'mona',
                'first_name': 'منى',
                'password1': 'a-strong-pass-123',
                'password2': 'a-strong-pass-123',
            },
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        user = User.objects.get(username='mona')
        self.assertEqual(user.first_name, 'منى')
        self.assertEqual(int(self.client.session['_auth_user_id']), user.pk)

    def test_register_rejects_duplicate_username(self):
        User.objects.create_user('mona', password='a-strong-pass-123')
        response = self.client.post(
            reverse('users:register'),
            {
                'username': 'mona',
                'password1': 'a-strong-pass-123',
                'password2': 'a-strong-pass-123',
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(User.objects.filter(username='mona').count(), 1)

    def test_register_rejects_mismatched_passwords(self):
        response = self.client.post(
            reverse('users:register'),
            {
                'username': 'mona',
                'password1': 'a-strong-pass-123',
                'password2': 'another-pass-456',
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='mona').exists())

    def test_signed_in_user_is_sent_home_from_register(self):
        user = User.objects.create_user('mona', password='a-strong-pass-123')
        self.client.force_login(user)
        response = self.client.get(reverse('users:register'))
        self.assertRedirects(response, reverse('products:home'))


class LoginTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('mona', password='a-strong-pass-123')

    def test_login_page_renders(self):
        response = self.client.get(reverse('users:login'))
        self.assertEqual(response.status_code, 200)

    def test_login_with_valid_credentials(self):
        response = self.client.post(
            reverse('users:login'), {'username': 'mona', 'password': 'a-strong-pass-123'}
        )
        self.assertRedirects(response, reverse('products:home'))
        self.assertEqual(int(self.client.session['_auth_user_id']), self.user.pk)

    def test_login_redirects_to_next(self):
        response = self.client.post(
            reverse('users:login'),
            {'username': 'mona', 'password': 'a-strong-pass-123', 'next': reverse('cart:detail')},
        )
        self.assertRedirects(response, reverse('cart:detail'))

    def test_login_with_wrong_password_shows_error(self):
        response = self.client.post(
            reverse('users:login'), {'username': 'mona', 'password': 'wrong'}
        )
        self.assertEqual(response.status_code, 200)
        self.assertNotIn('_auth_user_id', self.client.session)


class LogoutAndProfileTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('mona', password='a-strong-pass-123')

    def test_logout_requires_post(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse('users:logout'))
        self.assertEqual(response.status_code, 405)

    def test_logout_signs_the_user_out(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse('users:logout'))
        self.assertRedirects(response, reverse('products:home'))
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_profile_requires_login(self):
        response = self.client.get(reverse('users:profile'))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('users:login'), response.url)

    def test_profile_shows_the_users_orders(self):
        Order.objects.create(
            customer_name='منى', phone='01012345678', address='القاهرة', user=self.user
        )
        self.client.force_login(self.user)
        response = self.client.get(reverse('users:profile'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['orders']), 1)
