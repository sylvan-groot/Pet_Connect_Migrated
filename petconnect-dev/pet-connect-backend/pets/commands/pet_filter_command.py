# pets/commands/pet_filter_command.py
from pets.commands.base_command import Command
from pets.apiModels.models import Pet
from pets.filters import PetFilter
from rest_framework.request import Request

class PetFilterCommand(Command):
    def __init__(self, request: Request):
        self.request = request

    def execute(self):
        filter_params = self.request.query_params
        filtered_qs = PetFilter(filter_params, queryset=Pet.objects.all()).qs
        return filtered_qs
