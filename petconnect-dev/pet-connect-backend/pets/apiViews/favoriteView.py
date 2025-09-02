from rest_framework.permissions import IsAuthenticated
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from pets.apiModels.models import Favorite
from pets.serializer.favoriteSerializer import FavoriteSerializer

class FavoritePetViewSet(viewsets.ModelViewSet):
    queryset = Favorite.objects.all()
    serializer_class = FavoriteSerializer

    @action(detail=False, methods=['get'], url_path='get-favorites', permission_classes=[IsAuthenticated])
    def getFavorites(self, request):
        """
        Handles GET requests to retrieve the user's favorite pets.
        """
        user = request.user
        favorites = Favorite.objects.filter(user_id=user.id)
        serializer = self.get_serializer(favorites, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)