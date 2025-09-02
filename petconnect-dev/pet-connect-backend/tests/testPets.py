from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status
from io import BytesIO
from django.core.files.uploadedfile import SimpleUploadedFile
from django.contrib.auth.models import User
from pets.apiModels.models import AdoptionCenter, Pet, Favorite
from pets.apiModels.shelterEmployee import ShelterEmployee


class PetViewSetTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()

        self.user = User.objects.create_user(username='testuser', password='testpassword')

        self.owner_user = User.objects.create_user(username='owner', password='ownerpassword')
        self.employee_user = User.objects.create_user(username='employee', password='employeepassword')
        self.regular_user = User.objects.create_user(username='regular', password='regularpassword')
        self.non_related_user = User.objects.create_user(username='nonrelated', password='nonrelatedpassword')

        #create adoption center
        self.adoption_center_data = {
            'name': 'Happy Tails',
            'email': 'happytails@example.com',
            'phone_number': '123-456-7890',
            'address': '123 Pet Lane',
            'description': 'A loving place for pets',
            'website': 'https://happytails.com',
            'profile_picture': 'https://happytails.com/profile.jpg',
            'unique_code': 'aabbccdd',
            'owner': self.owner_user
        }
        self.adoption_center = AdoptionCenter.objects.create(**self.adoption_center_data)

        # Add user as an employee of the adoption center
        ShelterEmployee.objects.create(user=self.user, shelter=self.adoption_center, approved=True)

        # Assign employee to the shelter
        self.employee = ShelterEmployee.objects.create(
            user=self.employee_user,
            shelter=self.adoption_center,
            approved=True
        )

        self.pet_data = {
            'center_id': self.adoption_center.center_id,
            'name': 'John',
            'species': 'Dog',
            'breed': 'Golden Retriever',
            'age': 3,
            'gender': 'Male',
            'size': 'Large',
            'color': 'Golden',
            'adoption_status': 'Available',
            'description': 'Friendly and playful',
            'weight': 20.0,
        }

        self.pet = Pet.objects.create(**self.pet_data)

    # Test to get all pets
    def test_get_pets(self):
        response = self.client.get('/api/pets/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['name'], self.pet_data['name'])

    def test_create_pet_with_images(self):
        test_image_1 = SimpleUploadedFile('test_image_1.jpg', b'image_content_1', content_type='image/jpeg')
        test_image_2 = SimpleUploadedFile('test_image_2.jpg', b'image_content_2', content_type='image/jpeg')

        new_pet_data = {
            'center': self.adoption_center.center_id,
            'name': 'Brick',
            'species': 'Cat',
            'breed': 'Siamese',
            'age': 2,
            'gender': 'Male',
            'size': 'Medium',
            'color': 'Gray',
            'adoption_status': 'Available',
            'description': 'STUPID CAT',
            'weight': 10,
            'images': [test_image_1, test_image_2],
        }

        response = self.client.post('/api/pets/', new_pet_data, format='multipart')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Pet.objects.count(), 2)

    def test_create_pet_with_invalid_image(self):
        invalid_file = SimpleUploadedFile('invalid_file.txt', b'invalid_content', content_type='text/plain')

        new_pet_data = {
            'center': self.adoption_center.center_id,
            'name': 'Brick',
            'species': 'Cat',
            'breed': 'Siamese',
            'age': 2,
            'gender': 'Male',
            'size': 'Medium',
            'color': 'Gray',
            'adoption_status': 'Available',
            'description': 'STUPID CAT',
            'weight': 10,
            'images': [invalid_file],
        }

        response = self.client.post('/api/pets/', new_pet_data, format='multipart')

        # Assert that the request fails with a 400 Bad Request
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        # Check if the correct error message is returned
        self.assertIn('Invalid file extension', response.data.get('detail', ''))

    def test_create_pet_with_negative_age(self):
        new_pet_data = {
            'center': self.adoption_center.center_id,
            'name': 'Brick',
            'species': 'Cat',
            'breed': 'Siamese',
            'age': -1,
            'gender': 'Male',
            'size': 'Medium',
            'color': 'Gray',
            'adoption_status': 'Available',
            'description': 'STUPID CAT',
            'weight': 10.0,
        }
        response = self.client.post('/api/pets/', new_pet_data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('age', response.data)

    def test_create_pet_with_negative_weight(self):
        new_pet_data = {
            'center': self.adoption_center.center_id,
            'name': 'Brick',
            'species': 'Cat',
            'breed': 'Siamese',
            'age': 2,
            'gender': 'Male',
            'size': 'Medium',
            'color': 'Gray',
            'adoption_status': 'Available',
            'description': 'STUPID CAT',
            'weight': -1,
        }
        response = self.client.post('/api/pets/', new_pet_data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('weight', response.data)
            

    def test_get_breeds(self):
        response = self.client.get('/api/pets/breeds/Golden Retriever/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['breed'], 'Golden Retriever')

        response = self.client.get('/api/pets/breeds/Unknown/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, [])

    def test_get_search(self):
        search_params = {
            'species': 'Dog',
            'search': 'John'
        }
        response = self.client.post('/api/pets/search/', search_params, format='multipart')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['name'], 'John')

        # Test search with no matching results
        search_params = {
            'species': 'Dog',
            'search': 'aaaaaaa'
        }
        response = self.client.post('/api/pets/search/', search_params, format='multipart')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, [])

    def test_pet_count(self):
        response = self.client.get('/api/pets/count/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, 1)

    def test_filter_pets(self):
        Pet.objects.create(
            center=self.adoption_center,
            name='Max',
            species='Dog',
            breed='Labrador',
            age=5,
            gender='Male',
            size='Large',
            color='Black',
            adoption_status='Available',
            description='Friendly and energetic',
            weight=30.0
        )
        Pet.objects.create(
            center=self.adoption_center,
            name='Bella',
            species='Cat',
            breed='Siamese',
            age=2,
            gender='Female',
            size='Small',
            color='Gray',
            adoption_status='Adopted',
            description='Calm and affectionate',
            weight=5.0
        )

        # Test filtering by species
        response = self.client.get('/api/pets/filter/', {'species': 'Dog'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)  # John and Max

        # Test filtering by weight range
        response = self.client.get('/api/pets/filter/', {'weightMin': 10, 'weightMax': 40})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)  # John and Max

        # Test filtering by adoption status
        response = self.client.get('/api/pets/filter/', {'adoption_status': 'Adopted'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)  # Bella

        # Test filtering by multiple criteria
        response = self.client.get('/api/pets/filter/', {'species': 'Cat', 'color': 'Gray'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)  # Bella

        # Test filtering with no matching results
        response = self.client.get('/api/pets/filter/', {'species': 'Bird'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, [])

    def test_update_pet(self):
        self.client.force_authenticate(user=self.user)

        # Prepare data and file for multipart/form-data
        update_data = {
            'name': 'Johnny',
            'age': 4,
            'description': 'Very friendly and playful',
        }

        update_data['images'] = SimpleUploadedFile('test_image.jpg', b'test content', content_type='image/jpeg')

        response = self.client.put(
            f'/api/pets/{self.pet.pet_id}/edit/',
            update_data,
            format='multipart'  # Specify multipart/form-data
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.pet.refresh_from_db()
        self.assertEqual(self.pet.name, 'Johnny')
        self.assertEqual(self.pet.age, 4)
        self.assertEqual(self.pet.description, 'Very friendly and playful')

    def test_add_favorite_pet(self):
        """Test adding a pet to favorites and toggling the favorite status."""
        self.client.force_authenticate(user=self.user)

        # Test adding a favorite
        response = self.client.put(f'/api/pets/favorite/{self.pet.pet_id}/', format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Favorite.objects.filter(user=self.user, pet=self.pet).exists())

        # Test toggling (removing) the favorite status of a pet
        response = self.client.put(f'/api/pets/favorite/{self.pet.pet_id}/', format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertFalse(Favorite.objects.filter(user=self.user, pet=self.pet).exists())
        
    def test_delete_pet_as_owner(self):
        """Test that the shelter owner can delete a pet."""
        self.client.force_authenticate(user=self.owner_user)
        response = self.client.delete(f'/api/pets/{self.pet.pet_id}/delete/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['detail'], "Pet deleted successfully.")
        self.assertFalse(Pet.objects.filter(pet_id=self.pet.pet_id).exists())

    def test_delete_pet_as_approved_employee(self):
        """Test that an approved employee can delete a pet."""
        self.client.force_authenticate(user=self.employee_user)
        response = self.client.delete(f'/api/pets/{self.pet.pet_id}/delete/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['detail'], "Pet deleted successfully.")
        self.assertFalse(Pet.objects.filter(pet_id=self.pet.pet_id).exists())

    def test_delete_pet_as_regular_user(self):
        """Test that a regular authenticated user cannot delete a pet."""
        self.client.force_authenticate(user=self.regular_user)
        response = self.client.delete(f'/api/pets/{self.pet.pet_id}/delete/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(response.data['detail'], "You do not have permission to delete this pet.")
        self.assertTrue(Pet.objects.filter(pet_id=self.pet.pet_id).exists())

    def test_delete_pet_as_non_related_employee(self):
        """Test that a user who is an employee of a different shelter cannot delete the pet."""
        # Create another shelter with a different owner and a unique_code
        other_shelter = AdoptionCenter.objects.create(
            name='Safe Paws',
            email='safepaws@example.com',
            phone_number='987-654-3210',
            address='456 Animal Ave',
            description='Safe haven for animals',
            website='https://safepaws.com',
            profile_picture='https://safepaws.com/profile.jpg',
            unique_code='newcodeb',  # different unique code
            owner=self.non_related_user  # different owner
        )
        # Mark this non_related_user as employee in the other shelter
        ShelterEmployee.objects.create(
            user=self.non_related_user,
            shelter=other_shelter,
            approved=True
        )
        self.client.force_authenticate(user=self.non_related_user)
        response = self.client.delete(f'/api/pets/{self.pet.pet_id}/delete/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(response.data['detail'], "You do not have permission to delete this pet.")
        self.assertTrue(Pet.objects.filter(pet_id=self.pet.pet_id).exists())

    def test_delete_pet_unauthenticated(self):
        """Test that an unauthenticated user cannot delete a pet."""
        self.client.force_authenticate(user=None)
        response = self.client.delete(f'/api/pets/{self.pet.pet_id}/delete/')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertIn('detail', response.data)
        self.assertTrue(Pet.objects.filter(pet_id=self.pet.pet_id).exists())

    def test_delete_nonexistent_pet_as_owner(self):
        """Test that deleting a non-existent pet returns a 404 error."""
        self.client.force_authenticate(user=self.owner_user)
        non_existent_pet_id = self.pet.pet_id + 999
        response = self.client.delete(f'/api/pets/{non_existent_pet_id}/delete/')
        # By default, DRF’s get_object() raises: "No Pet matches the given query."
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(response.data['detail'], "No Pet matches the given query.")

    def test_delete_pet_without_permissions(self):
        """Test that a user without proper permissions cannot delete a pet."""
        self.client.force_authenticate(user=self.regular_user)
        response = self.client.delete(f'/api/pets/{self.pet.pet_id}/delete/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(response.data['detail'], "You do not have permission to delete this pet.")
        self.assertTrue(Pet.objects.filter(pet_id=self.pet.pet_id).exists())

    def test_delete_pet_as_owner_after_becoming_employee(self):
        """Test that a user who is both owner and employee can delete a pet."""
        ShelterEmployee.objects.create(
            user=self.owner_user,
            shelter=self.adoption_center,
            approved=True
        )
        self.client.force_authenticate(user=self.owner_user)
        response = self.client.delete(f'/api/pets/{self.pet.pet_id}/delete/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['detail'], "Pet deleted successfully.")
        self.assertFalse(Pet.objects.filter(pet_id=self.pet.pet_id).exists())

    def test_delete_pet_as_approved_employee_after_revocation(self):
        """Test that an employee cannot delete a pet after their approval is revoked."""
        self.employee.approved = False
        self.employee.save()
        self.client.force_authenticate(user=self.employee_user)
        response = self.client.delete(f'/api/pets/{self.pet.pet_id}/delete/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(response.data['detail'], "You do not have permission to delete this pet.")
        self.assertTrue(Pet.objects.filter(pet_id=self.pet.pet_id).exists())
