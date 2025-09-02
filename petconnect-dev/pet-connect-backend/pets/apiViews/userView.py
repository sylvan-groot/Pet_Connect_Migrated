from pets.apiModels.models import User
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.permissions import IsAuthenticated
from pets.serializer.userSerializer import UserDataSerializer
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from django.db.utils import IntegrityError

import logging

logger = logging.getLogger(__name__)


class UserDataViewSet(viewsets.ModelViewSet):
    """
    Handles POST requests to save user-submitted details.
    """
    queryset = User.objects.all()
    serializer_class = UserDataSerializer

    @action(detail=False, methods=['post'], url_path='register')
    def create_user(self, request):
        serializer = UserDataSerializer(data=request.data)
        username = request.data.get('username')
        email = request.data.get('email')

        # Check if the username or email already exists
        if User.objects.filter(username=username).exists():
            return Response(
                {
                    "error": "Username already exists",
                    "details": f"The username '{username}' is already taken.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        if User.objects.filter(email=email).exists():
            return Response(
                {
                    "error": "Email already exists",
                    "details": f"The email '{email}' is already registered.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_201_CREATED)

            # If validation fails, return specific error messages
            return Response(
                {
                    "error": "Serializer is not valid",
                    "details": serializer.errors,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        
        except Exception as e:
            return Response(
                {
                    "error": "Internal server error",
                    "details": "An unexpected error occurred. Please try again later.",
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

    @action(detail=False, methods=['post'], url_path='logout')
    def logout(self, request):
        """
        Handles POST requests to logout the user.
        """
        refresh_token = request.data.get('refresh_token')

        if not refresh_token:
            return Response(
                {"error": "Refresh token is required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response(
                {"message": "Logout successful"},
                status=status.HTTP_200_OK
            )
        except Exception as e:
            return Response(
                {"error": "Invalid refresh token"},
                status=status.HTTP_400_BAD_REQUEST
            )

    @action(detail=False, methods=['get'], url_path='user', permission_classes=[IsAuthenticated])
    def user(self, request):
        """
        Handles GET requests to retrieve the user's details.
        """
        if request.user.is_authenticated:
            return Response(
                {
                    "username": request.user.username,
                    "email": request.user.email,
                },
                status=status.HTTP_200_OK
            )
        else:
            return Response(
                {"error": "User is not authenticated"},
                status=status.HTTP_401_UNAUTHORIZED
            )

    @action(detail=False, methods=['put'], url_path='update')
    def update_user(self, request):
        """
        Handles PUT requests to update the user's details.
        """
        user = request.user
        serializer = UserDataSerializer(user, data=request.data, partial=True)
        username = request.data.get('username')
        email = request.data.get('email')

        if User.objects.filter(username=username).exclude(id=user.id).exists():
            return Response(
                {
                    "error": "Username already exists",
                    "details": f"The username '{username}' is already taken.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        if User.objects.filter(email=email).exclude(id=user.id).exists():
            return Response(
                {
                    "error": "Email already exists",
                    "details": f"The email '{email}' is already registered.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        
        try:
            if serializer.is_valid():
                try:
                    serializer.save()
                    return Response(
                        {
                            "success": True,
                            "data": serializer.data,
                        }, status=status.HTTP_200_OK)
                except Exception as e:
                    return Response(
                        {
                            "error": "Internal server error",
                            "details": str(e),
                        },
                        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    )
                
            return Response(
                {
                    "error": "Serializer is not valid",
                    "details": serializer.errors,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        
        except Exception as e:
            return Response(
                {
                    "error": "Internal server error",
                    "details": "An unexpected error occurred. Please try again later.",
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )