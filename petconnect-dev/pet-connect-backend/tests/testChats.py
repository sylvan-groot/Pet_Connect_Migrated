import json
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.contrib.auth.models import User
from pets.apiModels.models import AdoptionCenter
from pets.apiModels.chatConversationModel import ChatConversation
from pets.apiModels.chatMessageModel import ChatMessage
from pets.apiModels.shelterEmployee import ShelterEmployee


class ChatViewSetTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username='testuser', password='testpassword')
        self.adoption_center = AdoptionCenter.objects.create(center_id=1, name='Test Shelter',unique_code="12345678", owner=self.user)
        ShelterEmployee.objects.create(user=self.user, shelter=self.adoption_center, approved=True)

        self.client.login(username='testuser', password='testpassword')

    def test_create_chat(self):
        data = {'receiverId': self.adoption_center.center_id}
        response = self.client.post('/api/chat/create/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('conversation', response.data)

    def test_create_message(self):
        conversation = ChatConversation.objects.create(user=self.user, shelter=self.adoption_center)
        data = {'chatId': conversation.id, 'message': 'Hello'}
        response = self.client.post('/api/chat/message/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('message', response.data)

    def test_get_shelter_convos(self):
        response = self.client.get(f'/api/chat/shelter/{self.adoption_center.center_id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_delete_convo(self):
        conversation = ChatConversation.objects.create(user=self.user, shelter=self.adoption_center)
        response = self.client.delete(f'/api/chat/delete/{conversation.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data)

    def test_unauthorized_access(self):
        self.client.logout()
        response = self.client.post('/api/chat/create/', {}, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_chat_invalid_receiver(self):
        data = {'receiverId': 9999}  # Non-existent receiverId
        response = self.client.post('/api/chat/create/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_message_invalid_chat(self):
        data = {'chatId': 9999, 'message': 'Hello'}  # Non-existent chatId
        response = self.client.post('/api/chat/message/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_message_empty_message(self):
        conversation = ChatConversation.objects.create(user=self.user, shelter=self.adoption_center)
        data = {'chatId': conversation.id, 'message': ''}  # Empty message
        response = self.client.post('/api/chat/message/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_get_shelter_convos_invalid_shelter(self):
        response = self.client.get('/api/chat/shelter/9999/')  # Non-existent shelter_id
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_delete_convo_invalid_convo(self):
        response = self.client.delete('/api/chat/9999/')  # Non-existent convo_id
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_create_chat_unauthenticated(self):
        self.client.logout()
        data = {'receiverId': self.adoption_center.center_id}
        response = self.client.post('/api/chat/create/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
