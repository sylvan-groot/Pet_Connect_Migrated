import axios from 'axios'
import { ref } from 'vue'
import socketService from '@/services/socketService.js'
import SocketService from '@/services/socketService.js'

class ChatService {
  currentChat = ref(null)
  errorMessages = ref(null)
  templateMessage = ref(null)

  constructor() {
    if (ChatService.instance) {
      return ChatService.instance
    }
    ChatService.instance = this
  }

  async openChat(shelterId, convoId, templateMessage,isFromUserProfile) {
    try {
      const response = await axios.post(`/api/chat/create/`, {
        isFromUserProfile:isFromUserProfile,
        receiverId: shelterId,
        convoId: convoId,
      })
      this.currentChat.value = response.data
      this.templateMessage.value = templateMessage

      socketService.connect(response.data.conversation)
    } catch (error) {
      console.error(error)
      this.errorMessages.value = error
    }
  }

  async sendMessage(message) {
    try {
      const msg = await axios.post(`/api/chat/message/`, {
        chatId: this.currentChat.value.conversation,
        message: message,
      })

      this.currentChat.value.messages.push(msg.data)
      socketService.sendMessage(message)
      return true
    } catch (error) {
      console.error(error)
      this.errorMessages.value = error
      return false
    }
  }

  closeChat() {
    socketService.disconnect()
    this.currentChat.value = null
  }

  async getAllChatsFromShelter(shelterId) {
    try {
      const response = await axios.get(`/api/chat/shelter/${shelterId}/`)
      return response.data
    } catch (error) {
      console.error(error)
    }
  }

  async getAllChatsFromUser() {
    try {
      const response = await axios.get(`/api/chat/user/`)
      return response.data
    } catch (error) {
      console.error(error)
    }
  }

  async deleteChat(id) {
    try {
      await axios.delete(`/api/chat/delete/${id}/`)
    } catch (error) {
      console.error(error)
    }
  }
}

const chatService = new ChatService()
export default chatService
