import React, { useState, useEffect, useRef } from 'react';
import { useTeam } from '../context/TeamContext';
import { useAuth } from '../context/AuthContext';
import { messagesAPI } from '../services/api';
import socketService from '../services/socket';
import MessageInput from './MessageInput';
import TypingIndicator from './TypingIndicator';
import { formatMessageTime } from '../utils/formatDate';
import { FileText, Download, Image as ImageIcon, Hash } from 'lucide-react';

const ChatBox = () => {
  const { currentTeam, currentChannel } = useTeam();
  const { user } = useAuth();
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [typingUsers, setTypingUsers] = useState([]);
  const messagesEndRef = useRef(null);
  const messagesContainerRef = useRef(null);

  useEffect(() => {
    if (currentTeam && currentChannel) {
      fetchMessages();
      setupSocketListeners();
    }

    return () => {
      cleanupSocketListeners();
    };
  }, [currentTeam?.id, currentChannel?.id]);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const fetchMessages = async () => {
    if (!currentTeam || !currentChannel) return;

    try {
      setLoading(true);
      const response = await messagesAPI.getAll(currentTeam.id, currentChannel.id, { limit: 50 });
      setMessages(response.data.reverse());
    } catch (error) {
      console.error('Error fetching messages:', error);
    } finally {
      setLoading(false);
    }
  };

  const setupSocketListeners = () => {
    socketService.onNewMessage((data) => {
      if (data.message.channel_id === currentChannel?.id) {
        setMessages((prev) => [...prev, data.message]);
      }
    });

    socketService.onTypingUsers((data) => {
      if (data.users) {
        setTypingUsers(data.users);
      }
    });
  };

  const cleanupSocketListeners = () => {
    // Socket listeners are cleaned up in the socket service
  };

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const handleSendMessage = async (content, file) => {
    if (!currentTeam || !currentChannel) return;

    try {
      const messageData = {
        content: content || null,
        file_url: file?.file_url || null,
        file_name: file?.file_name || null,
      };

      await messagesAPI.send(currentTeam.id, currentChannel.id, messageData);
    } catch (error) {
      console.error('Error sending message:', error);
    }
  };

  const renderFilePreview = (message) => {
    if (!message.file_url) return null;

    const fileExtension = message.file_name?.split('.').pop()?.toLowerCase();
    const imageExtensions = ['jpg', 'jpeg', 'png', 'gif', 'webp'];

    if (imageExtensions.includes(fileExtension)) {
      return (
        <div className="mt-2">
          <img
            src={message.file_url}
            alt={message.file_name}
            className="max-w-sm rounded-lg cursor-pointer hover:opacity-90"
            onClick={() => window.open(message.file_url, '_blank')}
          />
        </div>
      );
    }

    return (
      <div className="mt-2 flex items-center gap-2 p-3 bg-gray-100 rounded-lg max-w-sm">
        <FileText className="h-5 w-5 text-gray-600" />
        <div className="flex-1 min-w-0">
          <p className="text-sm font-medium text-gray-900 truncate">{message.file_name}</p>
        </div>
        <a
          href={message.file_url}
          download={message.file_name}
          className="p-1 hover:bg-gray-200 rounded"
          title="Download"
        >
          <Download className="h-4 w-4 text-gray-600" />
        </a>
      </div>
    );
  };

  if (!currentChannel) {
    return (
      <div className="flex-1 flex items-center justify-center bg-gray-50">
        <div className="text-center">
          <Hash className="h-16 w-16 text-gray-400 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">No channel selected</h3>
          <p className="text-gray-500">Select a channel from the sidebar to start chatting</p>
        </div>
      </div>
    );
  }

  return (
    <div className="flex-1 flex flex-col bg-white">
      {/* Channel Header */}
      <div className="h-16 border-b border-gray-200 flex items-center px-6">
        <div className="flex items-center">
          <Hash className="h-5 w-5 text-gray-500 mr-2" />
          <h2 className="text-lg font-semibold text-gray-900">{currentChannel.name}</h2>
        </div>
      </div>

      {/* Messages Area */}
      <div
        ref={messagesContainerRef}
        className="flex-1 overflow-y-auto px-6 py-4 space-y-4"
      >
        {loading ? (
          <div className="flex items-center justify-center h-full">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
          </div>
        ) : messages.length === 0 ? (
          <div className="flex items-center justify-center h-full">
            <div className="text-center">
              <p className="text-gray-500">No messages yet. Start the conversation!</p>
            </div>
          </div>
        ) : (
          messages.map((message, index) => {
            const isOwnMessage = message.user_id === user?.id;
            const showAvatar = index === 0 || messages[index - 1].user_id !== message.user_id;

            return (
              <div
                key={message.id}
                className={`flex items-start gap-3 message-enter ${
                  isOwnMessage ? 'flex-row-reverse' : ''
                }`}
              >
                {showAvatar ? (
                  message.user_avatar ? (
                    <img
                      src={message.user_avatar}
                      alt={message.user_name}
                      className="h-8 w-8 rounded-full object-cover flex-shrink-0"
                    />
                  ) : (
                    <div className="h-8 w-8 rounded-full bg-primary-600 flex items-center justify-center flex-shrink-0">
                      <span className="text-white font-medium text-sm">
                        {message.user_name?.charAt(0).toUpperCase()}
                      </span>
                    </div>
                  )
                ) : (
                  <div className="h-8 w-8 flex-shrink-0"></div>
                )}

                <div className={`flex-1 ${isOwnMessage ? 'items-end' : 'items-start'} flex flex-col`}>
                  {showAvatar && (
                    <div className={`flex items-baseline gap-2 mb-1 ${isOwnMessage ? 'flex-row-reverse' : ''}`}>
                      <span className="font-semibold text-sm text-gray-900">
                        {message.user_name}
                      </span>
                      <span className="text-xs text-gray-500">
                        {formatMessageTime(message.created_at)}
                      </span>
                    </div>
                  )}

                  <div
                    className={`rounded-lg px-4 py-2 max-w-2xl ${
                      isOwnMessage
                        ? 'bg-primary-600 text-white'
                        : 'bg-gray-100 text-gray-900'
                    }`}
                  >
                    {message.content && (
                      <p className="text-sm whitespace-pre-wrap break-words">{message.content}</p>
                    )}
                    {renderFilePreview(message)}
                  </div>
                </div>
              </div>
            );
          })
        )}

        {typingUsers.length > 0 && <TypingIndicator users={typingUsers} />}
        <div ref={messagesEndRef} />
      </div>

      {/* Message Input */}
      <MessageInput onSendMessage={handleSendMessage} />
    </div>
  );
};

export default ChatBox;
