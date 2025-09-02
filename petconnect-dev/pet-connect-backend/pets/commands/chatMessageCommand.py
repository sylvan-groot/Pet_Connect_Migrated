from datetime import datetime

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.db.models import Q

from pets.apiModels.chatConversationModel import ChatConversation
from pets.apiModels.chatMessageModel import ChatMessage
from pets.apiModels.models import User, AdoptionCenter
from pets.commands.base_command import Command
from rest_framework.request import Request

from pets.serializer.messageSerializer import MessageSerializer


class ChatMessageCommand(Command):
    def __init__(self, request: Request):
        self.request = request

    def execute(self):
        userId = self.request.user.id
        chatId = self.request.data.get('chatId')
        message = self.request.data.get('message')

        if userId is None or chatId is None or message is None:
            return None, "Invalid request"

        if message.strip() == "":
            return None, "Empty message"

        conversation = ChatConversation.objects.filter(id=chatId).first()
        if conversation is None:
            return None, "Invalid chatId"

        conversation.last_updated = datetime.now()
        conversation.save()

        message = ChatMessage.objects.create(
            conversation=conversation,
            message=message,
            user_id=userId
        )

        return message, None
