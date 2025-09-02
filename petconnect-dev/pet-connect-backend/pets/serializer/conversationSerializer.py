from rest_framework import serializers

from pets.apiModels.chatConversationModel import ChatConversation
from pets.apiModels.chatMessageModel import ChatMessage


class ConversationSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    last_message = serializers.SerializerMethodField()
    last_message_sender = serializers.SerializerMethodField()
    shelter_name = serializers.CharField(source='shelter.name', read_only=True)

    class Meta:
        model = ChatConversation
        fields = '__all__'

    def get_last_message(self, obj):
        last_message = ChatMessage.objects.filter(conversation=obj).order_by('-created').first()
        return last_message.message if last_message else None

    def get_last_message_sender(self, obj):
        last_message = ChatMessage.objects.filter(conversation=obj).order_by('-created').first()
        return last_message.user.username if last_message else None

