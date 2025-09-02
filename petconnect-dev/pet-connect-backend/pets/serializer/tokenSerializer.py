from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from rest_framework.exceptions import AuthenticationFailed
from pets.apiModels.models import Adoption, AdoptionCenter


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        username_or_email = attrs.get("username", "")
        password = attrs.get("password", "")
        
        # Check if the input is an email or username
        user = User.objects.filter(email=username_or_email).first()
        if user:
            username_or_email = user.username

        # Authenticate user
        user = authenticate(username=username_or_email, password=password)
        if user is None:
            raise AuthenticationFailed("Invalid credentials")

        # Generate token
        data = super().validate({"username": user.username, "password": password})
        return data

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token['username'] = user.username
        token['email'] = user.email

        return token
