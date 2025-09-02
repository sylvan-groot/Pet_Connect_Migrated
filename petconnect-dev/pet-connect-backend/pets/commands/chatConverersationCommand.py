from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.db.models import Q

from pets.apiModels.chatConversationModel import ChatConversation
from pets.apiModels.chatMessageModel import ChatMessage
from pets.apiModels.models import User, AdoptionCenter
from pets.commands.base_command import Command
from rest_framework.request import Request

from pets.serializer.messageSerializer import MessageSerializer


class ChatConversationCommand(Command):
    def __init__(self, request: Request):
        self.request = request

    def execute(self):
        userId = self.request.user.id
        receiverId = self.request.data.get('receiverId')
        convoId = self.request.data.get('convoId')
        isFromUserProfile = self.request.data.get('isFromUserProfile')
        existingConversation = None

        if userId is None:
            return None, "Invalid request"

        # check if user exists in the database
        user = User.objects.filter(id=userId).first()
        if user is None:
            return None, "Invalid user"

        if convoId is None and receiverId is not None:
            receiver = AdoptionCenter.objects.filter(center_id=receiverId).first()
            if receiver is None:
                return None, "Invalid receiver"

        if receiverId is not None:
            existingConversation = ChatConversation.objects.filter(
                Q(user_id=userId) & Q(shelter_id=receiverId)
            ).first()
        elif convoId is not None:
            existingConversation = ChatConversation.objects.get(id=convoId)

        if existingConversation is None:
            existingConversation = ChatConversation.objects.create(
                user_id=userId,
                shelter_id=receiverId)

        if isFromUserProfile:
            receiver = existingConversation.shelter.name
        elif convoId is None:
            receiver = AdoptionCenter.objects.get(center_id=receiverId).name
        else:
            receiver = existingConversation.user.username

        messages = ChatMessage.objects.filter(conversation=existingConversation)

        convo = {
            'receiver': receiver,
            'receiverId': receiverId,
            'conversation': existingConversation.id,
            'messages': MessageSerializer(messages, many=True).data
        }

        return convo, None
