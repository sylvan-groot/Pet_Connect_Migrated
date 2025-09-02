from rest_framework import serializers

from pets.apiModels.chatConversationModel import ChatConversation
from pets.apiModels.chatMessageModel import ChatMessage
from pets.apiModels.shelterEmployee import ShelterEmployee


class EmployeeSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    is_owner = serializers.SerializerMethodField()

    class Meta:
        model = ShelterEmployee
        fields = '__all__'

    def get_is_owner(self, obj):
        return obj.shelter.owner_id == obj.user.id