import React, { useState, useEffect } from 'react';
import { useTeam } from '../context/TeamContext';
import { tasksAPI } from '../services/api';
import TaskCard from './TaskCard';
import { Plus } from 'lucide-react';
import toast from 'react-hot-toast';

const TaskBoard = ({ onCreateTask, onTaskClick, refreshKey }) => {
  const { currentTeam } = useTeam();
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(false);
  const [filter, setFilter] = useState({ status: null, assigned_to: null });

  useEffect(() => {
    if (currentTeam) {
      fetchTasks();
    }
  }, [currentTeam?.id, filter, refreshKey]);

  const fetchTasks = async () => {
    if (!currentTeam) return;

    try {
      setLoading(true);
      const params = {};
      if (filter.status) params.status = filter.status;
      if (filter.assigned_to) params.assigned_to = filter.assigned_to;

      const response = await tasksAPI.getAll(currentTeam.id, params);
      setTasks(response.data);
    } catch (error) {
      console.error('Error fetching tasks:', error);
      toast.error('Failed to fetch tasks');
    } finally {
      setLoading(false);
    }
  };

  const getTasksByStatus = (status) => {
    return tasks.filter((task) => task.status === status);
  };

  const columns = [
    { title: 'To Do', status: 'To Do', color: 'bg-gray-100' },
    { title: 'In Progress', status: 'In Progress', color: 'bg-blue-100' },
    { title: 'Done', status: 'Done', color: 'bg-green-100' },
  ];

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
      </div>
    );
  }

  return (
    <div className="h-full flex flex-col">
      {/* Board Header */}
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-2xl font-bold text-gray-900">Task Board</h2>
        <button onClick={onCreateTask} className="btn btn-primary flex items-center gap-2">
          <Plus className="h-5 w-5" />
          New Task
        </button>
      </div>

      {/* Kanban Board */}
      <div className="flex-1 grid grid-cols-1 md:grid-cols-3 gap-6 overflow-auto">
        {columns.map((column) => {
          const columnTasks = getTasksByStatus(column.status);

          return (
            <div key={column.status} className="flex flex-col min-h-0">
              {/* Column Header */}
              <div className={`${column.color} rounded-t-lg px-4 py-3 border-b-2 border-gray-300`}>
                <div className="flex items-center justify-between">
                  <h3 className="font-semibold text-gray-900">{column.title}</h3>
                  <span className="bg-white px-2 py-1 rounded-full text-xs font-medium text-gray-700">
                    {columnTasks.length}
                  </span>
                </div>
              </div>

              {/* Column Content */}
              <div className="flex-1 bg-gray-50 rounded-b-lg p-4 space-y-3 overflow-y-auto">
                {columnTasks.length === 0 ? (
                  <div className="text-center py-8 text-gray-500 text-sm">
                    No tasks in this column
                  </div>
                ) : (
                  columnTasks.map((task) => (
                    <TaskCard key={task.id} task={task} onClick={() => onTaskClick(task)} />
                  ))
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

export default TaskBoard;
