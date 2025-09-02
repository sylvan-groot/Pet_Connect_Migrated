from rest_framework import serializers
from pets.apiModels.models import Favorite

class FavoriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Favorite
        fields = ['pet_id']

