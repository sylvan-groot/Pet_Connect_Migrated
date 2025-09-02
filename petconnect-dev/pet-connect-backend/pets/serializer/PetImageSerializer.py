from rest_framework import serializers
from pets.apiModels.models import PetImage

class PetImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = PetImage
        fields = ['id', 'image_url']