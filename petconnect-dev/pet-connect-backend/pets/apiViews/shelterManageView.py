from django.contrib.auth.models import User
from rest_framework.permissions import IsAuthenticated
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action

from pets.apiModels.shelterEmployee import ShelterEmployee
from pets.commands.isShelterOwnerCommand import IsShelterOwnerCommand
from pets.commands.shelters.joinByCodeCommand import JoinByCodeCommand
from pets.serializer.conversationSerializer import ConversationSerializer
from pets.serializer.employeeSerializer import EmployeeSerializer


class ShelterManageViewSet(viewsets.GenericViewSet):
    serializer_class = ConversationSerializer

    @action(detail=False, methods=['get'], url_path="join/(?P<code>[^/.]+)", permission_classes=[IsAuthenticated])
    def join_by_code(self, request, code):
        """
        Join a shelter by code.

        This endpoint allows an authenticated user to join a shelter using a unique code.

        Args:
            code (str): The unique code to join the shelter.

        Returns:
            Response: A response object with status 201 if successful, or 400 if there is an error.
        """
        filter_command = JoinByCodeCommand(request, code)
        success, error = filter_command.execute()

        if error:
            return Response(
                {
                    "error": error,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['get'], url_path='employees/(?P<shelter_id>\d+)',
            permission_classes=[IsAuthenticated])
    def get_employees(self, request, shelter_id):
        """
        Retrieve a list of employees for a given shelter.

        This endpoint allows an authenticated user to retrieve a list of employees
        associated with a specific shelter. User must be shelter owner!

        Args:
            shelter_id (int): The ID of the shelter.

        Returns:
            Response: A response object containing a list of employees if successful,
                      or an error message with status 400 if there is an error.
        """
        permission_command = IsShelterOwnerCommand(request, shelter_id)
        success, error = permission_command.execute()

        if error:
            return Response(
                {
                    "error": error,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        employees = ShelterEmployee.objects.filter(shelter_id=shelter_id)
        serializer = EmployeeSerializer(employees, many=True)

        return Response(serializer.data)

    @action(detail=False, methods=['post'], url_path='employee/status', permission_classes=[IsAuthenticated])
    def change_employee_status(self, request):
        """
        Change the approval status of an employee.

        This endpoint allows an authenticated user to change the status of an employee
        (approve or delete) based on the provided employee ID and approval status.

        Returns:
            Response: A response object with status 200 if successful, or 400 if there is an error.
        """
        employee_id = request.data.get('employee_id')
        approved_status = request.data.get('approved')

        employee = ShelterEmployee.objects.filter(id=employee_id).first()

        if employee is None:
            return Response(
                {
                    "error": "Employee not found",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        shelter_id = employee.shelter_id

        permission_command = IsShelterOwnerCommand(request, shelter_id)
        success, error = permission_command.execute()

        if error:
            return Response(
                {
                    "error": error,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        if approved_status:
            employee.approved = True
            employee.save()
        else:
            employee.delete()

        return Response(status=status.HTTP_200_OK)

    @action(detail=False, methods=['delete'], url_path=r'employee/(?P<employee_id>\d+)',
            permission_classes=[IsAuthenticated])
    def delete_employee(self, request, employee_id):
        """
        Delete an employee.

        This endpoint allows an authenticated user to delete an employee from the shelter.
        The user must be the owner of the shelter to perform this action.

        Args:
            employee_id (int): The ID of the employee to be deleted.

        Returns:
            Response: A response object with status 200 if successful, or 400 if there is an error.
        """

        employee = ShelterEmployee.objects.filter(id=employee_id).first()

        if employee is None:
            return Response(
                {
                    "error": "Employee not found",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        permission_command = IsShelterOwnerCommand(request, employee.shelter.center_id)
        success, error = permission_command.execute()

        if employee.shelter.owner_id == employee.user.id:
            return Response(
                {
                    "error": "You can't delete the owner of the shelter",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        if error:
            return Response(
                {
                    "error": error,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        employee.delete()
        return Response(status=status.HTTP_200_OK)

    @action(detail=False, methods=['get'], url_path=r'transfer/(?P<employee_id>\d+)',
            permission_classes=[IsAuthenticated])
    def transfer_ownership(self, request, employee_id):
        """
        Transfer ownership to another employee.

        This endpoint allows an authenticated user to transfer the ownership of a shelter
        to another employee. The user must be the current owner of the shelter to perform this action.
        And the target user must be an employee.

        Args:
            employee_id (int): The ID of the employee to whom the ownership will be transferred.

        Returns:
            Response: A response object with status 200 if successful, or 400 if there is an error.
        """
        employee = ShelterEmployee.objects.filter(id=employee_id).first()

        if employee is None:
            return Response(
                {
                    "error": "Employee not found",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        permission_command = IsShelterOwnerCommand(request, employee.shelter.center_id)
        success, error = permission_command.execute()

        if error:
            return Response(
                {
                    "error": error,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        if employee.user.id == request.user.id:
            return Response(
                {
                    "error": "You are already the owner of this shelter",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        employee.shelter.owner_id = employee.user.id
        employee.shelter.save()
        return Response(status=status.HTTP_200_OK)
