import React, { createContext, useContext, useState, useEffect } from 'react';
import { teamsAPI, channelsAPI } from '../services/api';
import toast from 'react-hot-toast';

const TeamContext = createContext(null);

export const useTeam = () => {
  const context = useContext(TeamContext);
  if (!context) {
    throw new Error('useTeam must be used within a TeamProvider');
  }
  return context;
};

export const TeamProvider = ({ children }) => {
  const [teams, setTeams] = useState([]);
  const [currentTeam, setCurrentTeam] = useState(null);
  const [currentChannel, setCurrentChannel] = useState(null);
  const [channels, setChannels] = useState([]);
  const [teamMembers, setTeamMembers] = useState([]);
  const [loading, setLoading] = useState(false);

  // Fetch all teams
  const fetchTeams = async () => {
    try {
      setLoading(true);
      const response = await teamsAPI.getAll();
      setTeams(response.data);
      
      // Set first team as current if none selected
      if (!currentTeam && response.data.length > 0) {
        await selectTeam(response.data[0].id);
      }
    } catch (error) {
      toast.error('Failed to fetch teams');
      console.error('Error fetching teams:', error);
    } finally {
      setLoading(false);
    }
  };

  // Select a team
  const selectTeam = async (teamId) => {
    try {
      setLoading(true);
      const [teamResponse, channelsResponse, membersResponse] = await Promise.all([
        teamsAPI.getById(teamId),
        channelsAPI.getAll(teamId),
        teamsAPI.getMembers(teamId),
      ]);

      setCurrentTeam(teamResponse.data);
      setChannels(channelsResponse.data);
      setTeamMembers(membersResponse.data);

      // Select first channel if available
      if (channelsResponse.data.length > 0) {
        setCurrentChannel(channelsResponse.data[0]);
      }
    } catch (error) {
      toast.error('Failed to load team');
      console.error('Error selecting team:', error);
    } finally {
      setLoading(false);
    }
  };

  // Create a new team
  const createTeam = async (name, description) => {
    try {
      const response = await teamsAPI.create({ name, description });
      setTeams([...teams, response.data]);
      
      // Create default general channel
      await channelsAPI.create(response.data.id, { name: 'general', is_private: false });
      
      toast.success('Team created successfully');
      await selectTeam(response.data.id);
      return { success: true, team: response.data };
    } catch (error) {
      toast.error('Failed to create team');
      console.error('Error creating team:', error);
      return { success: false };
    }
  };

  // Select a channel
  const selectChannel = (channel) => {
    setCurrentChannel(channel);
  };

  // Create a new channel
  const createChannel = async (name, isPrivate = false) => {
    if (!currentTeam) return { success: false };

    try {
      const response = await channelsAPI.create(currentTeam.id, {
        name,
        is_private: isPrivate,
      });
      
      setChannels([...channels, response.data]);
      toast.success('Channel created successfully');
      return { success: true, channel: response.data };
    } catch (error) {
      toast.error('Failed to create channel');
      console.error('Error creating channel:', error);
      return { success: false };
    }
  };

  // Delete a channel
  const deleteChannel = async (channelId) => {
    if (!currentTeam) return { success: false };

    try {
      await channelsAPI.delete(currentTeam.id, channelId);
      setChannels(channels.filter((ch) => ch.id !== channelId));
      
      // Select another channel if current was deleted
      if (currentChannel?.id === channelId) {
        const remainingChannels = channels.filter((ch) => ch.id !== channelId);
        setCurrentChannel(remainingChannels[0] || null);
      }
      
      toast.success('Channel deleted successfully');
      return { success: true };
    } catch (error) {
      toast.error('Failed to delete channel');
      console.error('Error deleting channel:', error);
      return { success: false };
    }
  };

  // Add team member
  const addTeamMember = async (userEmail, role = 'Member') => {
    if (!currentTeam) return { success: false };

    try {
      const response = await teamsAPI.addMember(currentTeam.id, {
        user_email: userEmail,
        role,
      });
      
      setTeamMembers([...teamMembers, response.data]);
      toast.success('Member added successfully');
      return { success: true };
    } catch (error) {
      const message = error.response?.data?.detail || 'Failed to add member';
      toast.error(message);
      console.error('Error adding member:', error);
      return { success: false };
    }
  };

  // Remove team member
  const removeTeamMember = async (userId) => {
    if (!currentTeam) return { success: false };

    try {
      await teamsAPI.removeMember(currentTeam.id, userId);
      setTeamMembers(teamMembers.filter((m) => m.user_id !== userId));
      toast.success('Member removed successfully');
      return { success: true };
    } catch (error) {
      toast.error('Failed to remove member');
      console.error('Error removing member:', error);
      return { success: false };
    }
  };

  const value = {
    teams,
    currentTeam,
    currentChannel,
    channels,
    teamMembers,
    loading,
    fetchTeams,
    selectTeam,
    createTeam,
    selectChannel,
    createChannel,
    deleteChannel,
    addTeamMember,
    removeTeamMember,
  };

  return <TeamContext.Provider value={value}>{children}</TeamContext.Provider>;
};
