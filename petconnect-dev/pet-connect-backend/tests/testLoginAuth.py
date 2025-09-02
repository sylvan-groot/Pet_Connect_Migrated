from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import RefreshToken

class loginAuthTest(APITestCase):
    def setUp(self):
        self.username = 'test'
        self.password = 'testpassword'
        self.email = 'test@example.com'

        self.user = User.objects.create_user(username=self.username, email=self.email, password=self.password)

    def test_login_endpoint_exists(self):
        """
        Test that the login endpoint exists.
        """
        response = self.client.get('/api/token/')
        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)

    def test_login_success_with_username(self):
        """
        Test that a user can log in with valid username credentials.
        """
        data = {
            'username': self.username,
            'password': self.password
        }
        
        response = self.client.post('/api/token/', data)        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

    def test_login_success_with_email(self):
        """
        Test that a user can log in with valid email credentials.
        """
        data = {
            'username': self.email,
            'password': self.password
        }
        
        response = self.client.post('/api/token/', data)        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

    def test_login_invalid_credentials(self):
        """
        Test that the login fails with invalid credentials.
        """
        data = {
            'username': self.username,
            'password': 'wrongpassword'
        }
        
        response = self.client.post('/api/token/', data)
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_login_missing_field(self):
        """
        Test that login fails when required fields are missing.
        """
        data = {
            'username': self.username
        }
        
        response = self.client.post('/api/token/', data)
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

