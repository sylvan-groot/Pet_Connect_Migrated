from http.client import responses

from django.db.models.fields import return_None
from rest_framework.permissions import IsAuthenticated
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action

from pets.apiModels.chatConversationModel import ChatConversation
from pets.apiModels.chatMessageModel import ChatMessage
from pets.apiModels.models import Adoption, AdoptionCenter
from pets.apiModels.shelterEmployee import ShelterEmployee
from pets.commands.DeleteConvoCommand import DeleteConvoCommand
from pets.commands.chatConverersationCommand import ChatConversationCommand
from pets.commands.chatMessageCommand import ChatMessageCommand
from pets.commands.getShelterChatsCommand import GetShelterChatsCommand
from pets.commands.getShelterCodeCommand import GetShelterCodeCommand
from pets.serializer.conversationSerializer import ConversationSerializer
from pets.serializer.messageSerializer import MessageSerializer
from pets.commands.getUserChatsCommand import GetUserChatsCommand

class ChatViewSet(viewsets.GenericViewSet):
    queryset = ChatConversation.objects.all()
    serializer_class = ConversationSerializer
    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=['post'], url_path="create")
    def create_chat(self, request):
        """
        Create a new chat conversation.

        This endpoint allows an authenticated user to create a new chat conversation.
        The conversation details are provided in the request body.

        Args:
            request (Request): The HTTP request object containing the conversation details.
                - userId (int): The ID of the user creating the conversation.
                - receiverId (int): The ID of the receiver (shelter) for the conversation.
                - convoId (int, optional): The ID of an existing conversation to continue a chat.

        Returns:
            Response: A response object with the created conversation and status 201 if successful,
                      or an error message with status 400 if there is an error.
        """
        filter_command = ChatConversationCommand(request)
        convo, error = filter_command.execute()

        if error:
            return Response(
                {
                    "error": error,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(convo, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['post'], url_path="message")
    def create_message(self, request):
        """
        Create a new chat message.

        This endpoint allows an authenticated user to create a new message in an existing chat conversation.
        The message details are provided in the request body.

        Args:
            request (Request): The HTTP request object containing the message details.
                - userId (int): The ID of the user creating the message.
                - chatId (int): The ID of the chat conversation.
                - message (str): The content of the message.

        Returns:
            Response: A response object with the created message and status 201 if successful,
                      or an error message with status 400 if there is an error.
        """
        filter_command = ChatMessageCommand(request)
        chatMessage, error = filter_command.execute()

        if error:
            return Response(
                {
                    "error": error,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(MessageSerializer(chatMessage).data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['get'], url_path="shelter/(?P<shelter_id>[^/.]+)")
    def get_shelter_convos(self, request, shelter_id):
        """
        Retrieve chat conversations for a specific shelter.

        This endpoint allows an authenticated user to retrieve all chat conversations
        associated with a specific shelter.
        This is only allowed for shelter employees or the owner.
        Args:
            request (Request): The HTTP request object.
            shelter_id (int): The ID of the shelter.

        Returns:
            Response: A response object containing a list of chat conversations if successful,
                      or an error message with status 404 if the shelter is not found,
                      or status 401 if the user is unauthorized,
                      or status 400 if there is an error.
        """
        shelter = AdoptionCenter.objects.filter(center_id=shelter_id).first()

        if shelter is None:
            return Response(
                {
                    "error": "Shelter not found",
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        employee = ShelterEmployee.objects.filter(user_id=request.user.id, approved=True).first()
        if employee is None:
            return Response(
                {
                    "error": "Unauthorized",
                },
                status=status.HTTP_401_UNAUTHORIZED,
            )

        filter_command = GetShelterChatsCommand(request, shelter_id)
        response = filter_command.execute()

        if isinstance(response, str):
            return Response(
                {
                    "error": response,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(ConversationSerializer(response, many=True).data)

    @action(detail=False, methods=['get'], url_path="user")
    def get_user_convos(self, request):
        """
        Retrieve chat conversations for a specific user.

        This endpoint allows an authenticated user to retrieve all chat conversations
        associated with a specific shelter.
        This is only allowed for shelter employees or the owner.
        Args:
            request (Request): The HTTP request object.

        Returns:
            Response: A response object containing a list of chat conversations if successful,
                      or an error message with status 404 if the shelter is not found,
                      or status 401 if the user is unauthorized,
                      or status 400 if there is an error.
        """

        convo_command = GetUserChatsCommand(request, request.user.id)
        response = convo_command.execute()

        return Response(ConversationSerializer(response, many=True).data)

    @action(detail=False, methods=['delete'], url_path="delete/(?P<convo_id>[^/.]+)")
    def delete_convo(self, request, convo_id):
        """
        Delete a chat conversation.

        This endpoint allows an authenticated user to delete a specific chat conversation.
        The conversation ID is provided in the URL path.
        Only shelter employees or the owner can delete conversations.

        Args:
            request (Request): The HTTP request object.
            convo_id (int): The ID of the conversation to be deleted.

        Returns:
            Response: A response object with a success message and status 200 if successful,
                      or an error message with status 404 if the conversation or shelter is not found,
                      or status 401 if the user is unauthorized,
                      or status 400 if there is an error.
        """
        convo = ChatConversation.objects.filter(id=convo_id).first()

        if convo is None:
            return Response(
                {
                    "error": "Conversation not found",
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        if convo.user_id != request.user.id:
            shelter = AdoptionCenter.objects.get(center_id=convo.shelter_id)

            if shelter is None:
                return Response(
                    {
                        "error": "Shelter not found",
                    },
                    status=status.HTTP_404_NOT_FOUND,
                )

            employee = ShelterEmployee.objects.filter(user_id=request.user.id, approved=True).first()
            if employee is None:
                return Response(
                    {
                        "error": "Unauthorized",
                    },
                    status=status.HTTP_401_UNAUTHORIZED,
                )

        filter_command = DeleteConvoCommand(request, convo_id)
        response = filter_command.execute()

        if isinstance(response, str):
            return Response(
                {
                    "error": response,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(response)