import React, { useState } from 'react';
import { useTeam } from '../context/TeamContext';
import { useAuth } from '../context/AuthContext';
import { Hash, Lock, Plus, ChevronDown, ChevronRight, Users } from 'lucide-react';

const Sidebar = () => {
  const { teams, currentTeam, channels, selectTeam, selectChannel, currentChannel, createChannel } = useTeam();
  const { isAdmin } = useAuth();
  const [showCreateChannel, setShowCreateChannel] = useState(false);
  const [newChannelName, setNewChannelName] = useState('');
  const [isPrivate, setIsPrivate] = useState(false);
  const [expandedTeams, setExpandedTeams] = useState({});

  const toggleTeam = (teamId) => {
    setExpandedTeams(prev => ({
      ...prev,
      [teamId]: !prev[teamId]
    }));
  };

  const handleCreateChannel = async (e) => {
    e.preventDefault();
    if (!newChannelName.trim()) return;

    const result = await createChannel(newChannelName, isPrivate);
    if (result.success) {
      setNewChannelName('');
      setIsPrivate(false);
      setShowCreateChannel(false);
    }
  };

  return (
    <div className="w-64 bg-gray-800 text-white flex flex-col h-full">
      {/* Team Selector */}
      <div className="p-4 border-b border-gray-700">
        <select
          value={currentTeam?.id || ''}
          onChange={(e) => selectTeam(Number(e.target.value))}
          className="w-full bg-gray-700 text-white rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-primary-500"
        >
          {teams.map((team) => (
            <option key={team.id} value={team.id}>
              {team.name}
            </option>
          ))}
        </select>
      </div>

      {/* Channels List */}
      <div className="flex-1 overflow-y-auto">
        <div className="p-4">
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-xs font-semibold text-gray-400 uppercase tracking-wider">
              Channels
            </h3>
            {isAdmin && (
              <button
                onClick={() => setShowCreateChannel(!showCreateChannel)}
                className="p-1 hover:bg-gray-700 rounded"
                title="Create Channel"
              >
                <Plus className="h-4 w-4" />
              </button>
            )}
          </div>

          {/* Create Channel Form */}
          {showCreateChannel && (
            <form onSubmit={handleCreateChannel} className="mb-3 p-2 bg-gray-700 rounded-lg">
              <input
                type="text"
                value={newChannelName}
                onChange={(e) => setNewChannelName(e.target.value)}
                placeholder="Channel name"
                className="w-full bg-gray-600 text-white text-sm rounded px-2 py-1 mb-2 focus:outline-none focus:ring-2 focus:ring-primary-500"
                autoFocus
              />
              <label className="flex items-center text-xs mb-2">
                <input
                  type="checkbox"
                  checked={isPrivate}
                  onChange={(e) => setIsPrivate(e.target.checked)}
                  className="mr-2"
                />
                Private channel
              </label>
              <div className="flex gap-2">
                <button
                  type="submit"
                  className="flex-1 bg-primary-600 hover:bg-primary-700 text-white text-xs py-1 rounded"
                >
                  Create
                </button>
                <button
                  type="button"
                  onClick={() => {
                    setShowCreateChannel(false);
                    setNewChannelName('');
                    setIsPrivate(false);
                  }}
                  className="flex-1 bg-gray-600 hover:bg-gray-500 text-white text-xs py-1 rounded"
                >
                  Cancel
                </button>
              </div>
            </form>
          )}

          {/* Channel List */}
          <div className="space-y-1">
            {channels.map((channel) => (
              <button
                key={channel.id}
                onClick={() => selectChannel(channel)}
                className={`w-full flex items-center px-2 py-2 rounded-lg text-sm transition-colors ${
                  currentChannel?.id === channel.id
                    ? 'bg-primary-600 text-white'
                    : 'text-gray-300 hover:bg-gray-700'
                }`}
              >
                {channel.is_private ? (
                  <Lock className="h-4 w-4 mr-2 flex-shrink-0" />
                ) : (
                  <Hash className="h-4 w-4 mr-2 flex-shrink-0" />
                )}
                <span className="truncate">{channel.name}</span>
              </button>
            ))}
          </div>
        </div>

        {/* Direct Messages Section (Future Enhancement) */}
        <div className="p-4 border-t border-gray-700">
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-xs font-semibold text-gray-400 uppercase tracking-wider">
              Direct Messages
            </h3>
            <button
              className="p-1 hover:bg-gray-700 rounded"
              title="New Message"
            >
              <Plus className="h-4 w-4" />
            </button>
          </div>
          <p className="text-xs text-gray-500 italic">Coming soon...</p>
        </div>
      </div>

      {/* Team Info */}
      {currentTeam && (
        <div className="p-4 border-t border-gray-700">
          <div className="flex items-center text-sm">
            <Users className="h-4 w-4 mr-2 text-gray-400" />
            <span className="text-gray-300">{currentTeam.name}</span>
          </div>
          {currentTeam.description && (
            <p className="text-xs text-gray-500 mt-1 truncate">{currentTeam.description}</p>
          )}
        </div>
      )}
    </div>
  );
};

export default Sidebar;
