import axios from 'axios'
import chatService from '@/services/chatService.js'

class SocketService {
  constructor() {
    this.socket = null;
  }

  connect(convoId) {
    let url = axios.defaults.baseURL.split("//")[1]
    url = url.split(":")[0] + ":8000"
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const socketUrl = `${protocol}//${url}/ws/chat/${convoId}/`;

    if(this.socket){
      this.disconnect()
    }

    this.socket = new WebSocket(socketUrl);

    this.socket.onmessage = (event) => {
      const data = JSON.parse(event.data);
      this.onMessage(data.message);

      window.dispatchEvent( new CustomEvent('message-added'))
    };

    this.socket.onerror = (error) => {
      console.error('WebSocket error:', error);
    };
  }

  disconnect() {
    if (this.socket) {
      this.socket.close();
    }
  }

  sendMessage(message) {
    if (this.socket && this.socket.readyState === WebSocket.OPEN) {
      this.socket.send(JSON.stringify({ message }));
    } else {
      console.error('WebSocket is not open. Ready state:', this.socket.readyState);
    }
  }

  onMessage(message) {
    chatService.currentChat.value.messages.push({
      message: message,
      sender: chatService.currentChat.value.receiver,
      receiver: chatService.currentChat.value.sender,
      created: new Date().toISOString(),
    });
  }
}

const socketService = new SocketService()
export default socketService
