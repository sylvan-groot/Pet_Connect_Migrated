from django.core.validators import MaxLengthValidator
from django.db import models
from django.contrib.auth.models import User

from pets.apiModels.chatConversationModel import ChatConversation


class ChatMessage(models.Model):
    id = models.AutoField(primary_key=True)
    conversation = models.ForeignKey(ChatConversation, on_delete=models.CASCADE, related_name='messages')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='messages')
    created = models.DateTimeField(auto_now_add=True)
    message = models.TextField(validators=[MaxLengthValidator(200)])

    class Meta:
        db_table = 'chat_messages'
