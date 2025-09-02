from collections import defaultdict
from django.core.exceptions import PermissionDenied
from django.db.models import QuerySet, Q
from typing import List

from django.template.context_processors import media
from rest_framework import viewsets, status
from rest_framework.exceptions import ValidationError, NotFound
from rest_framework.response import Response
from rest_framework.decorators import action
from collections import defaultdict

from rest_framework import viewsets, status
from pets.apiModels.shelterEmployee import ShelterEmployee
from pets.commands.isShelterOwnerCommand import IsShelterOwnerCommand
from pets.apiModels.models import Pet
from pets.filters import PetFilter
from django_filters.rest_framework import DjangoFilterBackend
from pets.serializer.petSerializer import PetSerializer
from pets.commands.pet_filter_command import PetFilterCommand
from rest_framework.parsers import MultiPartParser, FormParser
from django.db import transaction
from rest_framework.exceptions import ValidationError
from rest_framework.parsers import MultiPartParser, FormParser
from django.db import transaction
from pets.commands.edit_pet_command import EditPetCommand
from rest_framework.permissions import IsAuthenticated
from pets.commands.isEmployeeCommand import isEmployeeCommand
from pets.commands.petFavoriteCommand import PetFavoriteCommand


# Create your views here.
class PetViewSet(viewsets.ModelViewSet):
    queryset = Pet.objects.all()
    serializer_class = PetSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_class = PetFilter
    parser_classes = (MultiPartParser, FormParser)

    def create(self, request, *args, **kwargs):
        """
        Handles the creation of a Pet and associated image uploads.
        This operation is wrapped in a transaction to ensure atomicity.
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # Use a transaction to ensure all-or-nothing behavior
        try:
            with transaction.atomic():
                pet = serializer.save()
        except ValidationError as e:
            return Response({'detail': str(e.detail)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'detail': f"An error occurred: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)

        return Response(serializer.data, status=status.HTTP_201_CREATED)

    """
     Retrieves the list of species and their associated breeds.
    
     This endpoint returns a list of pet species and the corresponding breeds available for each species.
    
     **Response Format:**
     - `label`: The name of the species.
     - `items`: A list of breeds for that species.
    
     **Example Response:**
     ```
     [
         {
             "label": "Dog",
             "items": [
                 {"label": "Golden Retriever"}
             ]
         }
     ]
     ```
     """

    @action(detail=False, methods=['get'], url_path='species-breeds')
    def species_breeds(self, request):
        species_breeds_map = defaultdict(set)

        for pet in Pet.objects.all():
            if pet.breed:
                species_breeds_map[pet.species].add(pet.breed)

        response_data = [
            {
                "label": species,
                "items": [{"label": breed} for breed in breeds]
            }
            for species, breeds in species_breeds_map.items()
        ]

        return Response(response_data)

    @action(detail=False, methods=['get'], url_path='breeds/(?P<species_name>[^/.]+)')
    def get_breeds_api(self, request, species_name=None):
        """
        Retrieve a list of breeds for a given species.

        This method queries the database for pets of the specified species and returns their breeds.
        If no breeds are found, an empty list is returned.

        Args:
            request (Request): The HTTP request object.
            species_name (str, optional): The name of the species to filter breeds by.

        Returns:
            Response: A JSON response containing the list of breeds.
        """
        breeds = self.get_breeds(species_name)
        if not breeds:
            return Response([])
        return Response(list(PetSerializer(breeds, many=True).data))

    @action(detail=False, methods=['get'], url_path='species-and-breeds')
    def get_species_and_breeds(self, request):
        """
       Retrieve a list of species and their corresponding breeds.

       This method queries the database for all species and their breeds, and returns the data.
       If no data is found, an empty list is returned.

       Args:
           request (Request): The HTTP request object.

       Returns:
           Response: A JSON response containing the species and their breeds.
       """
        data = self.get_species_breeds()
        if not data:
            return Response([])
        return Response(list(data))

    @action(detail=False, methods=['post'], url_path='search')
    def get_search(self, request):
        """
        Search for pets based on the provided search parameters.

        This method accepts search parameters in the request body, queries the database for matching pets,
        and returns the results.

        Args:
            request (Request): The HTTP request object containing search parameters.
            species (str): The species(or breed, combined search) to search for.
            search (str): The text to search for in the pet's name description, size etc.

        Returns:
            Response: A JSON response containing the animals matching the search results.
        """
        search_params = request.data
        data = self.get_pet_search(search_params)
        serializer = PetSerializer(data, many=True)
        return Response(serializer.data)

    def get_species(self):
        species = Pet.objects.values_list('species', flat=True).distinct()
        if not species:
            return []
        return list(species)

    def get_breeds(self, breed_name):
        animals = Pet.objects.filter(breed=breed_name)
        if not animals:
            return []
        return list(animals)

    def get_species_breeds(self):
        species_dict = defaultdict(dict)

        # Loop through all pets to organize them by species and breed
        for pet in Pet.objects.all():
            species = pet.species
            breed = pet.breed

            # Add breed to the species entry
            if breed:
                if breed not in species_dict[species]:
                    species_dict[species][breed] = []
                species_dict[species][breed].append(pet)

        # Prepare the final list structure
        result = []
        for species, breeds in species_dict.items():
            breed_data = []
            for breed, animals in breeds.items():
                images = []

                for animal in animals:
                    if animal.images:
                        for image in animal.images.all():
                            images.append(image.image_url)

                breed_data.append({
                    "name": breed,
                    "images": images
                })
            result.append({
                "name": species,
                "items": breed_data
            })

        return result

    def get_pet_search(self, search_params) -> List[Pet]:
        animals: QuerySet[Pet] = Pet.objects.all()
        breed_species_search_query = search_params.get('species')
        text_search = search_params.get('search')

        species_breed_search: QuerySet[Pet] = animals.none()
        general_search: QuerySet[Pet] = animals.none()

        if breed_species_search_query:
            species_breed_search = animals.filter(
                Q(breed=breed_species_search_query) |
                Q(species=breed_species_search_query)
            )
        else:
            species_breed_search = animals

        if text_search:
            general_search = species_breed_search.filter(
                Q(name__icontains=text_search) |
                Q(color__icontains=text_search) |
                Q(size__icontains=text_search) |
                Q(description__icontains=text_search)
            )
        else:
            general_search = species_breed_search

        if not general_search.exists():
            return []
        return list(general_search)

    @action(detail=False, methods=['get'], url_path='filter')
    def filter(self, request):
        """
        Filter pets using query parameters.

        Query Parameters:
        - All parameters defined in the PetFilter class (e.g., species, breed, weight range, etc.).

        Example Request:
        GET /api/pets/filter/?species=Dog&gender=male&weightMin=5&weightMax=20

        Response:
        A paginated, filtered list of pets serialized using the `PetSerializer`.
        """
        filter_command = PetFilterCommand(request)
        filtered_qs = filter_command.execute()
        page = self.paginate_queryset(filtered_qs)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(filtered_qs, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'], url_path='count')
    def get_animals_count(self, request):
        """
        Retrieve the total count of pets.

        This method handles GET requests to the 'count' URL path and returns the total number of pets
        in the Pet model. If no pets are found, it returns 0.

        Returns:
            Response: The count of all the animals known to the system.
        """

        pets = Pet.objects.all()

        if not pets:
            return Response(0)
        return Response(pets.count())

    @action(detail=True, methods=['put'], url_path='edit', permission_classes=[IsAuthenticated])
    def edit_pet(self, request, pk=None):
        """
        Update a pet's information.

        This method handles PUT requests to the 'edit' URL path and updates the pet's information
        based on the provided data.

        Args:
            request (Request): The HTTP request object containing the updated pet data.
            pk (str): The primary key of the pet to be updated.

        Returns:
            Response: A JSON response containing the updated pet data.
        """
        pet = self.get_object()
        shelter_id = pet.center_id  # Assuming pet has a center_id attribute

        perm_command = isEmployeeCommand(request, shelter_id)
        response = perm_command.execute()

        if not response["is_employee"]:
            return Response(
                {
                    "error": "Unauthorized",
                },
                status=status.HTTP_401_UNAUTHORIZED,
            )

        command = EditPetCommand(pet=pet, data=request.data,context={'request': request})

        try:
            updated_data = command.execute()
            return Response(updated_data)
        except ValidationError as e:
            return Response({'detail': str(e)}, status=400)
        
    @action(detail=False, methods=['put'], url_path='favorite/(?P<pet_id>[^/.]+)', permission_classes=[IsAuthenticated])
    def create_favorite_pet(self, request, pet_id):
        """
        Create a favorite pet entry for the authenticated user.

        This method creates a favorite pet entry for the authenticated user based on the provided pet ID.

        Args:
            request (Request): The HTTP request object containing the pet ID.

        Returns:
            Response: A JSON response indicating the success or failure of the operation.
        """
        favorite_command = PetFavoriteCommand(request,pet_id)
        favorite, err = favorite_command.execute()

        if err:
            return Response(
                {
                    "error": err,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(favorite, status=status.HTTP_201_CREATED)
    
    @action(detail=True, methods=['delete'], url_path='delete', permission_classes=[IsAuthenticated])
    def delete_pet(self, request, pk=None):
        """
        Delete a pet if the requesting user is the owner or an approved employee of the shelter.
        """
        try:
            pet = self.get_object()  # Retrieves the Pet instance based on pk
        except Pet.DoesNotExist:
            raise NotFound("Pet not found.")

        shelter = pet.center  # Assuming Pet has a ForeignKey 'center' to AdoptionCenter

        # Check if the user is the owner of the shelter using IsShelterOwnerCommand
        owner_command = IsShelterOwnerCommand(request, shelter.center_id)
        is_owner, error = owner_command.execute()

        if not is_owner:
            employee_command = isEmployeeCommand(request, shelter.center_id)
            employee_response = employee_command.execute()

            if not employee_response.get("is_employee", False):
                raise PermissionDenied("You do not have permission to delete this pet.")
        # If user is owner or employee, proceed to delete the pet
        pet.delete()

        return Response({"detail": "Pet deleted successfully."}, status=200)
