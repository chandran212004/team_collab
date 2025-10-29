import { io } from 'socket.io-client';

const SOCKET_URL = import.meta.env.VITE_SOCKET_URL || 'http://localhost:8000';

class SocketService {
  constructor() {
    this.socket = null;
    this.listeners = new Map();
  }

  connect(token) {
    if (this.socket?.connected) {
      return this.socket;
    }

    this.socket = io(SOCKET_URL, {
      auth: { token },
      transports: ['websocket', 'polling'],
    });

    this.socket.on('connect', () => {
      console.log('Socket connected:', this.socket.id);
    });

    this.socket.on('disconnect', () => {
      console.log('Socket disconnected');
    });

    this.socket.on('connect_error', (error) => {
      console.error('Socket connection error:', error);
    });

    return this.socket;
  }

  disconnect() {
    if (this.socket) {
      this.socket.disconnect();
      this.socket = null;
      this.listeners.clear();
    }
  }

  on(event, callback) {
    if (!this.socket) {
      console.warn('Socket not connected');
      return;
    }

    // Store listener for cleanup
    if (!this.listeners.has(event)) {
      this.listeners.set(event, []);
    }
    this.listeners.get(event).push(callback);

    this.socket.on(event, callback);
  }

  off(event, callback) {
    if (!this.socket) return;

    this.socket.off(event, callback);

    // Remove from listeners map
    if (this.listeners.has(event)) {
      const callbacks = this.listeners.get(event);
      const index = callbacks.indexOf(callback);
      if (index > -1) {
        callbacks.splice(index, 1);
      }
    }
  }

  emit(event, data) {
    if (!this.socket) {
      console.warn('Socket not connected');
      return;
    }

    this.socket.emit(event, data);
  }

  // Channel-specific methods
  joinChannel(channelId) {
    this.emit('join_channel', { channel_id: channelId });
  }

  leaveChannel(channelId) {
    this.emit('leave_channel', { channel_id: channelId });
  }

  sendMessage(channelId, message) {
    this.emit('send_message', {
      channel_id: channelId,
      ...message,
    });
  }

  startTyping(channelId, userId, userName) {
    this.emit('typing', {
      type: 'typing_start',
      channel_id: channelId,
      user_id: userId,
      user_name: userName,
    });
  }

  stopTyping(channelId, userId, userName) {
    this.emit('typing', {
      type: 'typing_stop',
      channel_id: channelId,
      user_id: userId,
      user_name: userName,
    });
  }

  // Event listeners
  onNewMessage(callback) {
    this.on('new_message', callback);
  }

  onUserTyping(callback) {
    this.on('user_typing', callback);
  }

  onTypingUsers(callback) {
    this.on('typing_users', callback);
  }

  onUserStatus(callback) {
    this.on('user_status', callback);
  }

  onTaskUpdate(callback) {
    this.on('task_update', callback);
  }

  onNotification(callback) {
    this.on('notification', callback);
  }
}

// Export singleton instance
const socketService = new SocketService();
export default socketService;
