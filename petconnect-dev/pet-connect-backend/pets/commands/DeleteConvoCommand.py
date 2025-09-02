from datetime import datetime

from django.db.models import Q

from pets.apiModels.chatConversationModel import ChatConversation
from pets.apiModels.chatMessageModel import ChatMessage
from pets.apiModels.models import User, AdoptionCenter
from pets.commands.base_command import Command
from rest_framework.request import Request


class DeleteConvoCommand(Command):
    def __init__(self, request: Request,convo_id):
        self.request = request
        self.convo_id = convo_id

    def execute(self):
        userId = self.request.user.id

        if userId is None or self.convo_id is None:
            return "Invalid data"

        conversation = ChatConversation.objects.filter(id=self.convo_id).first()
        if conversation is None:
            return "Invalid chat id"

        convoMessages = ChatMessage.objects.filter(conversation=conversation)
        for message in convoMessages:
            message.delete()
        conversation.delete()

        return True
