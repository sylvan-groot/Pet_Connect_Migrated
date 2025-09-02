from pets.apiModels.chatConversationModel import ChatConversation

class GetUserChatsCommand:
    def __init__(self, request, user_id):
        self.request = request
        self.user_id = user_id

    def execute(self):
        convos = ChatConversation.objects.filter(user_id=self.user_id)
        if not convos.exists():
            return []
        return convos