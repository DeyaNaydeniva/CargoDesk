from rest_framework.test import APITestCase

from accounts.models import User


class AuthTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='ivan', password='pass12345', role=User.Role.DISPATCHER,
            first_name='Иван', last_name='Иванов',
        )

    def test_login_returns_tokens(self):
        resp = self.client.post('/api/v1/auth/login/', {
            'username': 'ivan', 'password': 'pass12345',
        }, format='json')
        self.assertEqual(resp.status_code, 200, resp.content)
        self.assertIn('access', resp.data)
        self.assertIn('refresh', resp.data)

    def test_login_wrong_password(self):
        resp = self.client.post('/api/v1/auth/login/', {
            'username': 'ivan', 'password': 'wrong',
        }, format='json')
        self.assertEqual(resp.status_code, 401)

    def test_me_requires_auth(self):
        resp = self.client.get('/api/v1/auth/me/')
        self.assertEqual(resp.status_code, 401)

    def test_me_returns_profile(self):
        self.client.force_authenticate(self.user)
        resp = self.client.get('/api/v1/auth/me/')
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.data['username'], 'ivan')
        self.assertEqual(resp.data['role'], 'dispatcher')
        self.assertEqual(resp.data['role_display'], 'Диспечер')

    def test_token_refresh(self):
        login = self.client.post('/api/v1/auth/login/', {
            'username': 'ivan', 'password': 'pass12345',
        }, format='json')
        resp = self.client.post('/api/v1/auth/refresh/', {
            'refresh': login.data['refresh'],
        }, format='json')
        self.assertEqual(resp.status_code, 200)
        self.assertIn('access', resp.data)
