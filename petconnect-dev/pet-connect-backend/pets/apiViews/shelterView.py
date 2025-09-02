from django.contrib.auth.models import User
from rest_framework.permissions import IsAuthenticated

from rest_framework.permissions import IsAuthenticated

from pets.apiModels.shelterEmployee import ShelterEmployee
from pets.commands.getShelterCodeCommand import GetShelterCodeCommand
from pets.commands.isShelterOwnerCommand import IsShelterOwnerCommand
from pets.serializer.shelterSerializer import ShelterSerializer
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from pets.apiModels.models import AdoptionCenter, Pet

from rest_framework.exceptions import ValidationError
from pets.serializer.petSerializer import PetSerializer
from pets.commands.edit_shelter_command import EditShelterCommand
from pets.commands.isEmployeeCommand import isEmployeeCommand


class ShelterViewSet(viewsets.ModelViewSet):
    queryset = AdoptionCenter.objects.all()
    serializer_class = ShelterSerializer

    @action(detail=False, methods=['post'], url_path='register', permission_classes=[IsAuthenticated])
    def register(self, request):
        """
        Allows a shelter to register. The account will be pending approval.
        """
        request.data['owner'] = request.user.id
        serializer = self.get_serializer(data=request.data)

        if serializer.is_valid():
            adoption_center = serializer.save()
            ShelterEmployee.objects.create(user=request.user, shelter=adoption_center,approved=True)

            return Response(
                {
                    "message": "Registration successful. Awaiting admin approval.",
                    "center_id": adoption_center.center_id
                },
                status=status.HTTP_201_CREATED
            )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def retrieve(self, request, *args, **kwargs):
        center_id = kwargs.get('pk')
        try:
            shelter = AdoptionCenter.objects.get(center_id=center_id)
        except AdoptionCenter.DoesNotExist:
            return Response({"error": "Shelter not found."}, status=status.HTTP_404_NOT_FOUND)

        serializer = self.get_serializer(shelter)
        return Response(serializer.data)

    @action(detail=True, methods=['post'], url_path='set-status')
    def set_status(self, request, pk=None):
        """
        Update the status of a shelter to 'approved' or 'declined'.
        """
        try:
            shelter = self.get_object()
            new_status = request.data.get('status')

            if new_status not in ['approved', 'declined']:
                return Response(
                    {"error": "Invalid status. Allowed values are 'approved' or 'declined'."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            shelter.status = new_status
            shelter.save()

            return Response(
                {"message": f"Shelter '{shelter.name}' status has been updated to '{new_status}'."},
                status=status.HTTP_200_OK
            )
        except AdoptionCenter.DoesNotExist:
            return Response(
                {"error": "Shelter not found."},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )

    @action(detail=False, methods=['get'], url_path='(?P<pk>[^/.]+)/animals')
    def get_shelter_animals(self, request, pk):
        """
        Retrieve all animals for a specific shelter.

        This method handles GET requests to the URL path containing the shelter's primary key (center_id)
        and returns a list of animals associated with that shelter. If no animals are found, it returns an empty list.

        Args:
            pk (str): The primary key (center_id) of the shelter.

        Returns:
            Response: A Response object containing a list of animals in the shelter.
        """
        shelter = AdoptionCenter.objects.get(center_id=pk)
        animals = Pet.objects.filter(center=shelter.center_id)

        if not animals:
            return Response([])

        serializer = PetSerializer(animals, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'], url_path='get-approved')
    def get_approved_shelters(self, request):
        # Filter for shelters with status='approved'
        approved_shelters = AdoptionCenter.objects.filter(status='approved')
        serializer = ShelterSerializer(approved_shelters, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'], url_path='count')
    def get_shelter_count(self, request):
        """
       Retrieve the total count of shelters.

       This method handles GET requests to the 'count' URL path and returns the total number of shelters
       in the AdoptionCenter model. If no shelters are found, it returns 0.

       Returns:
           Response: The count of the shelters
       """
        shelter = AdoptionCenter.objects.all()

        if not shelter:
            return Response(0)
        return Response(shelter.count())

    @action(detail=False, methods=['get'], url_path='is-user-in-shelter')
    def is_user_in_shelter(self, request):
        """
        Check if a user is an owner of a shelter and return the shelter ID if true.
        """
        if not request.user.is_authenticated:
            return Response(
                {
                    "error": "Unauthorized",
                },
                status=status.HTTP_401_UNAUTHORIZED,
            )

        user_id = request.user.id
        try:
            shelter = AdoptionCenter.objects.filter(owner_id=user_id).first()
            if shelter:
                return Response({"shelter_id": shelter.center_id}, status=status.HTTP_200_OK)
            else:
                employee=ShelterEmployee.objects.filter(user_id=user_id,approved=True).first()
                if employee:
                    return Response({"shelter_id": employee.shelter.center_id}, status=status.HTTP_200_OK)
            return Response({"shelter_id": None}, status=status.HTTP_200_OK)
        except AdoptionCenter.DoesNotExist:
            return Response({"shelter_id": None}, status=status.HTTP_200_OK)

    @action(detail=False, methods=['get'], url_path="(?P<shelter_id>[^/.]+)/code",
            permission_classes=[IsAuthenticated])
    def get_shelter_code(self, request, shelter_id):

        perm_command = IsShelterOwnerCommand(request, shelter_id)
        response, error = perm_command.execute()

        if error:
            return Response(
                {
                    "error": error,
                },
                status=status.HTTP_401_UNAUTHORIZED,
            )

        filter_command = GetShelterCodeCommand(request, shelter_id)
        response, error = filter_command.execute()

        if error:
            return Response(
                {
                    "error": error,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(response)

    @action(detail=False, methods=['get'], url_path="is-employee/(?P<shelter_id>[^/.]+)",
            permission_classes=[IsAuthenticated])
    def is_employee(self, request, shelter_id):
        command = isEmployeeCommand(request, shelter_id)
        response = command.execute()
        return Response(response, status=status.HTTP_200_OK)

    @action(detail=True, methods=['put'], url_path='edit', permission_classes=[IsAuthenticated])
    def edit_shelter(self, request, pk=None):
        """
        Update a shelter's information.

        This method handles PUT requests to the 'edit' URL path and updates the shelter's information
        based on the provided data.

        Args:
            request (Request): The HTTP request object containing the updated shelter data.
            pk (str): The primary key of the shelter to be updated.

        Returns:
            Response: A JSON response containing the updated shelter data.
        """
        perm_command = IsShelterOwnerCommand(request, pk)
        response, error = perm_command.execute()

        if error:
            return Response(    
                {
                    "error": error,
                },
                status=status.HTTP_401_UNAUTHORIZED,
            )
            

        shelter = self.get_object()  # Fetch the shelter instance
        command = EditShelterCommand(shelter=shelter, data=request.data)

        try:
            updated_data = command.execute()
            return Response(updated_data)
        except ValidationError as e:
            return Response(e.detail, status=400)
