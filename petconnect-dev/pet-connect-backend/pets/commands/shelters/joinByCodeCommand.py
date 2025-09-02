from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.db.models import Q

from pets.apiModels.chatConversationModel import ChatConversation
from pets.apiModels.chatMessageModel import ChatMessage
from pets.apiModels.models import User, AdoptionCenter
from pets.apiModels.shelterEmployee import ShelterEmployee
from pets.commands.base_command import Command
from rest_framework.request import Request

from pets.serializer.messageSerializer import MessageSerializer


class JoinByCodeCommand(Command):
    def __init__(self, request: Request,code):
        self.request = request
        self.code = code

    def execute(self):
        userId = self.request.user.id
        code = self.code

        shelter = AdoptionCenter.objects.filter(unique_code=code).first()
        if shelter is None:
            return None, "Invalid code"

        existingEmployee = ShelterEmployee.objects.filter(user_id=userId, shelter_id=shelter.center_id).first()
        if existingEmployee is not None:
            return None, "You are already an employee of this shelter or waiting for approval"

        ShelterEmployee.objects.create(user_id=userId, shelter=shelter)
        return True, None
