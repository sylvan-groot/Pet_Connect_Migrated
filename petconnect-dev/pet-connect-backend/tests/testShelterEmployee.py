import json
from rest_framework import status
from rest_framework.test import APIClient, APITestCase
from django.contrib.auth.models import User
from pets.apiModels.models import AdoptionCenter
from pets.apiModels.shelterEmployee import ShelterEmployee


class ShelterManageViewSetTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username='testuser', password='testpass')
        test_employee = User.objects.create_user(username='testemployee', password='testpass')
        self.client.force_authenticate(user=self.user)
        self.shelter = AdoptionCenter.objects.create(name='Test Shelter',unique_code="12345678", owner=self.user)
        self.employee = ShelterEmployee.objects.create(user=self.user, shelter=self.shelter, approved=True)
        self.employee2 = ShelterEmployee.objects.create(user=test_employee, shelter=self.shelter, approved=True)

    def test_join_by_code(self):
        new_user = User.objects.create_user(username='newuser2', password='newpass2')
        self.client.force_authenticate(user=new_user)

        response = self.client.get(f'/api/shelters/manage/join/12345678/')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_get_employees(self):
        response = self.client.get(f'/api/shelters/manage/employees/{self.shelter.center_id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_change_employee_status(self):
        data = {'employee_id': self.employee.id, 'approved': False}
        response = self.client.post('/api/shelters/manage/employee/status/', data=json.dumps(data), content_type='application/json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(ShelterEmployee.objects.filter(id=self.employee.id).exists())

    def test_delete_owner(self):
        response = self.client.delete(f'/api/shelters/manage/employee/{self.employee.id}/')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertTrue(ShelterEmployee.objects.filter(id=self.employee.id).exists())

    def test_delete_employee(self):
        response = self.client.delete(f'/api/shelters/manage/employee/{self.employee2.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(ShelterEmployee.objects.filter(id=self.employee2.id).exists())

    def test_transfer_ownership(self):
        new_user = User.objects.create_user(username='newuser', password='newpass')
        new_employee = ShelterEmployee.objects.create(user=new_user, shelter=self.shelter, approved=True)
        response = self.client.get(f'/api/shelters/manage/transfer/{new_employee.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.shelter.refresh_from_db()
        self.assertEqual(self.shelter.owner, new_user)

    def test_join_by_code_invalid_code(self):
        response = self.client.get(f'/api/shelters/manage/join/invalidcode/')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_get_employees_invalid_shelter(self):
        response = self.client.get('/api/shelters/manage/employees/999/')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_change_employee_status_invalid_employee(self):
        data = {'employee_id': 999, 'approved': False}
        response = self.client.post('/api/shelters/manage/employee/status/', data=json.dumps(data), content_type='application/json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_delete_employee_invalid_employee(self):
        response = self.client.delete('/api/shelters/manage/employee/999/')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_transfer_ownership_invalid_employee(self):
        response = self.client.get('/api/shelters/manage/transfer/999/')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)