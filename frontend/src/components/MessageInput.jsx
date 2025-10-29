import React, { useState, useRef } from 'react';
import { useTeam } from '../context/TeamContext';
import { useAuth } from '../context/AuthContext';
import { filesAPI } from '../services/api';
import socketService from '../services/socket';
import { Send, Paperclip, X, Smile } from 'lucide-react';
import toast from 'react-hot-toast';

const MessageInput = ({ onSendMessage }) => {
  const { currentChannel } = useTeam();
  const { user } = useAuth();
  const [message, setMessage] = useState('');
  const [uploading, setUploading] = useState(false);
  const [selectedFile, setSelectedFile] = useState(null);
  const fileInputRef = useRef(null);
  const typingTimeoutRef = useRef(null);

  const handleTyping = () => {
    if (!currentChannel || !user) return;

    // Emit typing start event
    socketService.startTyping(currentChannel.id, user.id, user.name);

    // Clear existing timeout
    if (typingTimeoutRef.current) {
      clearTimeout(typingTimeoutRef.current);
    }

    // Set timeout to stop typing after 3 seconds of inactivity
    typingTimeoutRef.current = setTimeout(() => {
      socketService.stopTyping(currentChannel.id, user.id, user.name);
    }, 3000);
  };

  const handleStopTyping = () => {
    if (!currentChannel || !user) return;

    if (typingTimeoutRef.current) {
      clearTimeout(typingTimeoutRef.current);
    }
    socketService.stopTyping(currentChannel.id, user.id, user.name);
  };

  const handleFileSelect = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;

    // Check file size (10MB limit)
    if (file.size > 10 * 1024 * 1024) {
      toast.error('File size must be less than 10MB');
      return;
    }

    try {
      setUploading(true);
      const formData = new FormData();
      formData.append('file', file);

      const response = await filesAPI.upload(formData);
      setSelectedFile(response.data);
      toast.success('File uploaded successfully');
    } catch (error) {
      console.error('Error uploading file:', error);
      toast.error('Failed to upload file');
    } finally {
      setUploading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!message.trim() && !selectedFile) return;

    handleStopTyping();

    await onSendMessage(message.trim(), selectedFile);

    setMessage('');
    setSelectedFile(null);
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  const removeSelectedFile = () => {
    setSelectedFile(null);
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  return (
    <div className="border-t border-gray-200 p-4 bg-white">
      {/* File Preview */}
      {selectedFile && (
        <div className="mb-2 flex items-center gap-2 p-2 bg-gray-100 rounded-lg">
          <Paperclip className="h-4 w-4 text-gray-600" />
          <span className="text-sm text-gray-700 flex-1 truncate">{selectedFile.file_name}</span>
          <button
            onClick={removeSelectedFile}
            className="p-1 hover:bg-gray-200 rounded"
            type="button"
          >
            <X className="h-4 w-4 text-gray-600" />
          </button>
        </div>
      )}

      <form onSubmit={handleSubmit} className="flex items-end gap-2">
        <div className="flex-1 relative">
          <textarea
            value={message}
            onChange={(e) => {
              setMessage(e.target.value);
              handleTyping();
            }}
            onKeyPress={handleKeyPress}
            onBlur={handleStopTyping}
            placeholder={`Message #${currentChannel?.name || 'channel'}`}
            className="w-full px-4 py-3 pr-20 border border-gray-300 rounded-lg resize-none focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent"
            rows="1"
            style={{ minHeight: '44px', maxHeight: '120px' }}
            disabled={uploading}
          />

          {/* Action Buttons */}
          <div className="absolute right-2 bottom-2 flex items-center gap-1">
            <input
              ref={fileInputRef}
              type="file"
              onChange={handleFileSelect}
              className="hidden"
              accept="image/*,.pdf,.doc,.docx,.xls,.xlsx,.txt,.zip"
            />
            <button
              type="button"
              onClick={() => fileInputRef.current?.click()}
              className="p-2 text-gray-500 hover:text-primary-600 hover:bg-gray-100 rounded-lg transition-colors"
              disabled={uploading}
              title="Attach file"
            >
              {uploading ? (
                <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-primary-600"></div>
              ) : (
                <Paperclip className="h-5 w-5" />
              )}
            </button>
            <button
              type="button"
              className="p-2 text-gray-500 hover:text-primary-600 hover:bg-gray-100 rounded-lg transition-colors"
              title="Add emoji"
            >
              <Smile className="h-5 w-5" />
            </button>
          </div>
        </div>

        <button
          type="submit"
          disabled={(!message.trim() && !selectedFile) || uploading}
          className="btn btn-primary flex items-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          <Send className="h-5 w-5" />
          <span className="hidden sm:inline">Send</span>
        </button>
      </form>

      <p className="text-xs text-gray-500 mt-2">
        Press <kbd className="px-1 py-0.5 bg-gray-200 rounded text-xs">Enter</kbd> to send,{' '}
        <kbd className="px-1 py-0.5 bg-gray-200 rounded text-xs">Shift + Enter</kbd> for new line
      </p>
    </div>
  );
};

export default MessageInput;
