from pets.commands.base_command import Command
from rest_framework.request import Request
from pets.apiModels.models import Favorite
from pets.serializer.favoriteSerializer import FavoriteSerializer

class PetFavoriteCommand(Command):
    def __init__(self, request: Request, pet_id):
        self.request = request
        self.pet_id = pet_id

    def execute(self):
        user = self.request.user

        if user is None:
            return None, "Invalid request"
        
        favorite = Favorite.objects.filter(user_id=user.id, pet_id=self.pet_id).first()
        if favorite is None:
            favorite = Favorite.objects.create(user_id=user.id, pet_id=self.pet_id)
        else:
            favorite.delete()

        favorite_serializer = FavoriteSerializer(favorite)
        return favorite_serializer.data, None

