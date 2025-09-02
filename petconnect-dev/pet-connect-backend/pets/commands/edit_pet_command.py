from pets.commands.base_command import Command
from pets.apiModels.models import Pet  # Assuming the Pet model is in pets.models
from pets.serializer.petSerializer import PetSerializer
from rest_framework.exceptions import ValidationError

class EditPetCommand(Command):
    def __init__(self, pet, data, context=None):
        self.pet = pet
        self.data = data
        self.context = context or {}

    def execute(self):
        serializer = PetSerializer(self.pet, data=self.data, partial=True, context=self.context)
        if serializer.is_valid():
            serializer.save()
            return serializer.data
        raise ValidationError(serializer.errors)