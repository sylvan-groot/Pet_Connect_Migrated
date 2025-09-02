from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status
from django.contrib.auth.models import User


class UserDataViewSetTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()

        self.valid_user_data = {
            "username": "Dirk",
            "email": "Hector@yahoo.com",
            "password": "Password123",
            "phone_number": "123456789"
        }

        self.invalid_user_data = {
            "username": "",
            "email": "invalid-email",
            "password": "www",
            "phone_number": "null"
        }

    def test_create_user_success(self):
        """Test creating a user with valid data."""
        response = self.client.post('/api/userdata/register/', self.valid_user_data, format='json')
        self.assertEqual(response.status_code, 201)
        user = User.objects.filter(email="Hector@yahoo.com").first()
        self.assertEqual(user.username, "Dirk")
        self.assertEqual(user.email, "Hector@yahoo.com")
        # self.assertEqual(user.phone_number, "123456789")
        self.assertNotEqual(user.password, "Password123")

    def test_create_user_invalid_data(self):
        """Test creating a user with invalid data."""
        response = self.client.post('/api/userdata/register/', self.invalid_user_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(User.objects.count(), 0)

    def test_duplicate_email(self):
        """Test creating a user with duplicate email."""
        self.client.post('/api/userdata/register/', self.valid_user_data, format='json')
        response = self.client.post('/api/userdata/register/', self.valid_user_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(User.objects.count(), 1)

    def test_get_user_list(self):
        """Test retrieving a list of users."""
        self.client.post('/api/userdata/register/', self.valid_user_data, format='json')
        response = self.client.get('/api/userdata/', format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)



