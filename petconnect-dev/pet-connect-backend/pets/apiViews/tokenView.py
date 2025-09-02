from rest_framework_simplejwt.views import TokenObtainPairView
from pets.serializer.tokenSerializer import CustomTokenObtainPairSerializer


class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer
