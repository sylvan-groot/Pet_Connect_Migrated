from rest_framework import status
from rest_framework.test import APIClient
from django.test import TestCase
from django.contrib.auth.models import User
from pets.apiModels.models import AdoptionCenter, Pet
from pets.serializer.petSerializer import PetSerializer
from pets.serializer.shelterSerializer import ShelterSerializer


class AdoptionCenterSetStatusTestCase(TestCase):
    def setUp(self):
        # Create a test user to be the owner
        self.owner_user = User.objects.create_user(username='testowner', email='owner@example.com',
                                                   password='password123')

        self.client = APIClient()
        self.client.force_authenticate(user=self.owner_user)

        self.adoption_center_data = {
            'owner': self.owner_user,
            'name': 'Paws & Claws',
            'email': 'pawsclaws@example.com',
            'phone_number': '987-654-3210',
            'address': '456 Animal Ave',
            'description': 'We care for all furry friends',
            'website': 'https://pawsclaws.com',
            'profile_picture': 'https://pawsclaws.com/logo.jpg',
        }
        self.adoption_center = AdoptionCenter.objects.create(**self.adoption_center_data)
        self.url = f'/api/shelters/{self.adoption_center.center_id}/set-status/'
        self.base_url = '/api/shelters/'
        self.register_url = '/api/shelters/register/'

        self.pet_data = {
            'name': 'Buddy',
            'species': 'Dog',
            'breed': 'Golden Retriever',
            'age': 3,
            'center': self.adoption_center,
        }
        self.pet = Pet.objects.create(**self.pet_data)

    def test_set_status_approved(self):
        # Test for setting the status to 'approved'
        response = self.client.post(self.url, {'status': 'approved'})

        # Check if the status is updated correctly
        self.adoption_center.refresh_from_db()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(self.adoption_center.status, 'approved')
        self.assertEqual(response.data['message'],
                         f"Shelter '{self.adoption_center.name}' status has been updated to 'approved'.")

    def test_set_status_declined(self):
        # Test for setting the status to 'declined'
        response = self.client.post(self.url, {'status': 'declined'})

        # Check if the status is updated correctly
        self.adoption_center.refresh_from_db()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(self.adoption_center.status, 'declined')
        self.assertEqual(response.data['message'],
                         f"Shelter '{self.adoption_center.name}' status has been updated to 'declined'.")

    def test_set_status_invalid(self):
        # Test for an invalid status
        response = self.client.post(self.url, {'status': 'invalid_status'})

        # Check if the proper error message is returned
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], "Invalid status. Allowed values are 'approved' or 'declined'.")

    def test_get_shelter_by_id(self):
        response = self.client.get(f'/api/shelters/{self.adoption_center.center_id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, ShelterSerializer(self.adoption_center).data)

    def test_get_shelter_animals(self):
        response = self.client.get(f'/api/shelters/{self.adoption_center.center_id}/animals/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, PetSerializer([self.pet], many=True).data)

    def test_shelter_count(self):
        response = self.client.get('/api/shelters/count/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, 1)

    def test_registration_success(self):
        data = {
            "owner": self.owner_user.id,
            "name": "Happy Tails",
            "email": "happytails@example.com",
            "phone_number": "06 12345678",
            "address": "123 Pet Street",
            "description": "A friendly place for pets",
            "website": "https://happytails.com",
            "profile_picture": "https://happytails.com/logo.jpg"
        }
        response = self.client.post(self.register_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('center_id', response.data)
        new_id = response.data['center_id']

        shelter = AdoptionCenter.objects.get(center_id=new_id)
        self.assertEqual(shelter.email, "happytails@example.com")
        self.assertEqual(shelter.status, "pending")  # default status

    def test_registration_missing_fields(self):
        # Missing name,address, etc.
        data = {
            "owner": self.owner_user.id,
            "email": "missingfields@example.com",
        }
        response = self.client.post(self.register_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("name", response.data)
        self.assertIn("address", response.data)

    def test_registration_invalid_email_format(self):
        data = {
            "owner": self.owner_user.id,
            "name": "Invalid Email Shelter",
            "email": "invalid-email-format",
            "phone_number": "06 12345678",
            "address": "321 Invalid St",
            "description": "Testing invalid email format",
            "website": "https://invalidemail.com",
            "profile_picture": "https://invalidemail.com/logo.jpg"
        }
        response = self.client.post(self.register_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("email", response.data)
        self.assertEqual(response.data["email"][0], "Enter a valid email address.")

    def test_registration_invalid_website_url(self):
        data = {
            "owner": self.owner_user.id,
            "name": "Invalid Website Shelter",
            "email": "invalidwebsite@example.com",
            "phone_number": "06 87654321",
            "address": "654 Invalid Ave",
            "description": "Testing invalid website URL",
            "website": "ftp://invalidwebsite.com",  # invalid scheme
            "profile_picture": "https://invalidwebsite.com/logo.jpg"
        }
        response = self.client.post(self.register_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("website", response.data)
        self.assertEqual(response.data["website"][0], "Website URL must be a valid HTTPS URL starting with 'https://'.")

    def test_registration_invalid_profile_picture_url(self):
        data = {
            "owner": self.owner_user.id,
            "name": "Invalid Profile Pic Shelter",
            "email": "invalidpic@example.com",
            "phone_number": "06 11223344",
            "address": "987 Pic St",
            "description": "Testing invalid profile picture URL",
            "website": "https://validwebsite.com",
            "profile_picture": "htp:/invalidurl.com/logo.jpg"  # malformed URL
        }
        response = self.client.post(self.register_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("profile_picture", response.data)
        self.assertEqual(response.data["profile_picture"][0], "Enter a valid URL.")

    def test_registration_invalid_phone_number_format(self):
        # Assuming we enforce a format that requires at least 7 digits
        data = {
            "owner": self.owner_user.id,
            "name": "Invalid Phone Shelter",
            "email": "invalidphone@example.com",

            "phone_number": "12345",  # Invalid format: too short
            "address": "159 Phone St",
            "description": "Testing invalid phone number format",
            "website": "https://phonewebsite.com",
            "profile_picture": "https://phonewebsite.com/logo.jpg"
        }
        response = self.client.post(self.register_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("phone_number", response.data)
        self.assertEqual(response.data["phone_number"][0], "Phone number must be at least 7 digits long.")

    def test_registration_extra_fields_provided(self):
        data = {
            "owner": self.owner_user.id,
            "name": "Extra Fields Shelter",
            "email": "extrafields@example.com",
            "phone_number": "06 22334455",
            "address": "369 Extra St",
            "description": "Testing extra fields",
            "website": "https://extrafields.com",
            "profile_picture": "https://extrafields.com/logo.jpg",
            "unexpected_field": "unexpected_value"  # Extra field
        }
        response = self.client.post(self.register_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertNotIn("unexpected_field", response.data)

    def test_is_user_in_shelter(self):
        """
        Ensure we can check if a user is an owner of a shelter.
        """
        url = f'/api/shelters/is-user-in-shelter/'
        self.client.force_login(user=self.owner_user)
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['shelter_id'], self.adoption_center.center_id)

    def test_is_user_not_in_shelter(self):
        """
        Ensure we get None if the user is not an owner of any shelter.
        """
        new_user = User.objects.create_user(username='newuser', password='newpass')
        self.client.force_authenticate(user=new_user)

        url = f'/api/shelters/is-user-in-shelter/'
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsNone(response.data['shelter_id'])

    def test_get_approved_shelters(self):
        # Create additional shelters with different statuses
        approved_center_1 = AdoptionCenter.objects.create(
            name='Approved Shelter 1',
            email='approved1@example.com',
            phone_number='1234567890',
            address='123 Approved Lane',
            description='An approved shelter',
            website='https://approved1.com',
            profile_picture='https://approved1.com/logo.jpg',
            status='approved',
            unique_code='32345678'
        )

        approved_center_2 = AdoptionCenter.objects.create(
            name='Approved Shelter 2',
            email='approved2@example.com',
            phone_number='0987654321',
            address='456 Approved Lane',
            description='Another approved shelter',
            website='https://approved2.com',
            profile_picture='https://approved2.com/logo.jpg',
            status='approved',
            unique_code='22345678'

        )

        pending_center = AdoptionCenter.objects.create(
            name='Pending Shelter',
            email='pending@example.com',
            phone_number='1231231234',
            address='789 Pending Lane',
            description='A pending shelter',
            website='https://pending.com',
            profile_picture='https://pending.com/logo.jpg',
            status='pending',
            unique_code='12345678'
        )

        # Test the endpoint
        url = self.base_url + 'get-approved/'
        response = self.client.get(url, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Verify that only approved shelters are returned
        self.assertEqual(len(response.data), 2)
        self.assertEqual(response.data, ShelterSerializer([approved_center_1, approved_center_2], many=True).data)

    def test_edit_shelter(self):
        edit_url = f'/api/shelters/{self.adoption_center.center_id}/edit/'
        updated_data = {
            'name': 'Paws & Claws Updated',
            'email': 'updated@example.com',
            'phone_number': '123-456-7890',
            'address': '789 Animal Ave',
            'description': 'Updated description',
            'website': 'https://updated.com',
            'profile_picture': 'https://updated.com/logo.jpg',
        }
        response = self.client.put(edit_url, updated_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.adoption_center.refresh_from_db()
        self.assertEqual(self.adoption_center.name, updated_data['name'])
        self.assertEqual(self.adoption_center.email, updated_data['email'])
        self.assertEqual(self.adoption_center.phone_number, updated_data['phone_number'])
        self.assertEqual(self.adoption_center.address, updated_data['address'])
        self.assertEqual(self.adoption_center.description, updated_data['description'])
        self.assertEqual(self.adoption_center.website, updated_data['website'])
        self.assertEqual(self.adoption_center.profile_picture, updated_data['profile_picture'])
