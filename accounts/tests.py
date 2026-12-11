
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group

from rest_framework.test import APITestCase, APIClient


User = get_user_model()


class AuthenticationTests(APITestCase):

    def setUp(self):

        group, _ = Group.objects.get_or_create(
            name='User'
        )

        self.user = User.objects.create_user(
            username='test_user',
            password='TestPassword123!',
        )

        self.user.groups.add(group)

    def login_client(self, client):

        response = client.get(
            '/api/v1/auth/csrf/'
        )

        token = response.data['csrfToken']

        return client.post(
            '/api/v1/auth/login/',
            {
                'username': 'test_user',
                'password': 'TestPassword123!',
            },
            format='json',
            HTTP_X_CSRFTOKEN=token,
        )

    def test_login(self):

        client = APIClient(enforce_csrf_checks=True)

        response = self.login_client(client)

        self.assertEqual(response.status_code, 200)

    def test_invalid_password(self):

        response = self.client.post(
            '/api/v1/auth/login/',
            {
                'username': 'test_user',
                'password': 'wrong-password',
            },
            format='json',
        )

        self.assertEqual(response.status_code, 401)

    def test_login_requires_csrf(self):

        client = APIClient(enforce_csrf_checks=True)

        response = client.post(
            '/api/v1/auth/login/',
            {
                'username': 'test_user',
                'password': 'TestPassword123!',
            },
            format='json',
        )

        self.assertEqual(response.status_code, 403)

    def test_multiple_sessions(self):

        device_a = APIClient(enforce_csrf_checks=True)
        device_b = APIClient(enforce_csrf_checks=True)

        self.assertEqual(
            self.login_client(device_a).status_code,
            200,
        )

        self.assertEqual(
            self.login_client(device_b).status_code,
            200,
        )

        self.assertEqual(
            device_a.get('/api/v1/auth/me/').status_code,
            200,
        )

        self.assertEqual(
            device_b.get('/api/v1/auth/me/').status_code,
            200,
        )

    def test_logout_only_current_session(self):

        device_a = APIClient(enforce_csrf_checks=True)
        device_b = APIClient(enforce_csrf_checks=True)

        login_a = self.login_client(device_a)
        self.login_client(device_b)

        response = device_a.post(
            '/api/v1/auth/logout/',
            {},
            format='json',
            HTTP_X_CSRFTOKEN=login_a.data['csrfToken'],
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            device_a.get('/api/v1/auth/me/').status_code,
            403,
        )

        self.assertEqual(
            device_b.get('/api/v1/auth/me/').status_code,
            200,
        )
