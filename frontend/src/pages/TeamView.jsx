import React, { useEffect } from 'react';
import { useParams } from 'react-router-dom';
import { useTeam } from '../context/TeamContext';
import Navbar from '../components/Navbar';
import Sidebar from '../components/Sidebar';
import ChatBox from '../components/ChatBox';

const TeamView = () => {
  const { teamId } = useParams();
  const { selectTeam, currentTeam } = useTeam();

  useEffect(() => {
    if (teamId) {
      selectTeam(Number(teamId));
    }
  }, [teamId]);

  return (
    <div className="h-screen flex flex-col">
      <Navbar />
      <div className="flex-1 flex overflow-hidden">
        <Sidebar />
        <ChatBox />
      </div>
    </div>
  );
};

export default TeamView;
