from django.db.models import Q

from pets.apiModels.chatConversationModel import ChatConversation
from pets.apiModels.chatMessageModel import ChatMessage
from pets.apiModels.models import User, AdoptionCenter
from pets.apiModels.shelterEmployee import ShelterEmployee
from pets.commands.base_command import Command
from rest_framework.request import Request

from pets.serializer.messageSerializer import MessageSerializer


class GetShelterChatsCommand(Command):
    def __init__(self, request: Request,shelter_id:int):
        self.request = request
        self.shelter_id = shelter_id

    def execute(self):
        user_id = self.request.user.id
        shelter_id = self.shelter_id

        if user_id is None or shelter_id is None:
            return "Invalid request"

        convos = ChatConversation.objects.filter(shelter_id=shelter_id)
        if not convos.exists():
            return []
        return convos
