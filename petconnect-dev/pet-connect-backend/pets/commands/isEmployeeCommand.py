from pets.apiModels.shelterEmployee import ShelterEmployee
from pets.commands.base_command import Command
from rest_framework.request import Request



class isEmployeeCommand(Command):
    def __init__(self, request: Request, shelter_id: int):
        self.request = request
        self.shelter_id = shelter_id

    def execute(self):
        user_id = self.request.user.id
        employee = ShelterEmployee.objects.filter(user_id=user_id, shelter_id=self.shelter_id, approved=True).first()
        return {"is_employee": employee is not None}

