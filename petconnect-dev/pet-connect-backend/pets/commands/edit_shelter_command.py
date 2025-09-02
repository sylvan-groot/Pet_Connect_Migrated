from pets.apiModels.models import AdoptionCenter
from pets.serializer.shelterSerializer import ShelterSerializer
from rest_framework.exceptions import ValidationError

class EditShelterCommand:
    def __init__(self, shelter: AdoptionCenter, data: dict):
        self.shelter = shelter
        self.data = data

    def execute(self):
        serializer = ShelterSerializer(self.shelter, data=self.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return serializer.data
        raise ValidationError(serializer.errors)
