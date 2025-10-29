import React from 'react';

const TypingIndicator = ({ users }) => {
  if (!users || users.length === 0) return null;

  const getTypingText = () => {
    if (users.length === 1) {
      return `${users[0].name} is typing`;
    } else if (users.length === 2) {
      return `${users[0].name} and ${users[1].name} are typing`;
    } else {
      return `${users[0].name} and ${users.length - 1} others are typing`;
    }
  };

  return (
    <div className="flex items-center gap-3 px-4 py-2">
      <div className="h-8 w-8 rounded-full bg-gray-300 flex items-center justify-center">
        <span className="text-gray-600 font-medium text-sm">
          {users[0].name?.charAt(0).toUpperCase()}
        </span>
      </div>
      <div className="flex items-center gap-2">
        <span className="text-sm text-gray-600">{getTypingText()}</span>
        <div className="flex gap-1">
          <div className="w-2 h-2 bg-gray-400 rounded-full typing-dot"></div>
          <div className="w-2 h-2 bg-gray-400 rounded-full typing-dot"></div>
          <div className="w-2 h-2 bg-gray-400 rounded-full typing-dot"></div>
        </div>
      </div>
    </div>
  );
};

export default TypingIndicator;
