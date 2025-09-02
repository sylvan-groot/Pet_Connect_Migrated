from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient
from django.contrib.auth.models import User

class userProfileTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.username = 'test'
        self.password = 'testpassword'
        self.email = 'test@example.com'

        self.user = User.objects.create_user(username=self.username, email=self.email, password=self.password)
        self.client.force_authenticate(user=self.user)

    def test_user_profile_endpoint_exists(self):
        """
        Test that the user profile endpoint exists.
        """
        response = self.client.put('/api/userdata/update/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_update_user_success(self):
        """
        Test updating a user with valid data.
        """
        update_data = {
            "username": "updatedtest",
            "email": "updatedtest@example.com"
        }
        response = self.client.put('/api/userdata/update/', update_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        user = User.objects.get(id=self.user.id)
        self.assertEqual(user.username, "updatedtest")
        self.assertEqual(user.email, "updatedtest@example.com")

    def test_update_user_invalid_data(self):
        """
        Test updating a user with invalid data.
        """
        update_data = {
            "username": "",
            "email": "invalid-email"
        }
        response = self.client.put('/api/userdata/update/', update_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)