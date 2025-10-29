import React, { useEffect, useState } from 'react';
import { useTeam } from '../context/TeamContext';
import { useAuth } from '../context/AuthContext';
import { tasksAPI } from '../services/api';
import Navbar from '../components/Navbar';
import TaskBoard from '../components/TaskBoard';
import { X, Calendar, User, AlertCircle } from 'lucide-react';
import toast from 'react-hot-toast';

const TasksPage = () => {
  const { currentTeam, teamMembers, teams, selectTeam } = useTeam();
  const { user } = useAuth();
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [showTaskModal, setShowTaskModal] = useState(false);
  const [selectedTask, setSelectedTask] = useState(null);
  const [formData, setFormData] = useState({
    title: '',
    description: '',
    assigned_to_user_id: null,
    assignee_ids: [],
    status: 'To Do',
    priority: 'Medium',
    deadline: '',
    team_id: null,
  });
  const [loading, setLoading] = useState(false);
  const [refreshKey, setRefreshKey] = useState(0);

  // Prevent background scroll and interactions while any modal is open
  useEffect(() => {
    const anyModalOpen = showCreateModal || showTaskModal;
    if (anyModalOpen) {
      const previousOverflow = document.body.style.overflow;
      const previousPointerEvents = document.body.style.pointerEvents;
      document.body.style.overflow = 'hidden';
      document.body.style.pointerEvents = 'none';
      return () => {
        document.body.style.overflow = previousOverflow;
        document.body.style.pointerEvents = previousPointerEvents;
      };
    }
  }, [showCreateModal, showTaskModal]);

  const stopKeyDownPropagation = (e) => {
    e.stopPropagation();
  };

  const handleCreateTask = async (e) => {
    e.preventDefault();
    const targetTeamId = formData.team_id || currentTeam?.id;
    if (!targetTeamId) return;

    try {
      setLoading(true);
      const taskData = {
        ...formData,
        assigned_to_user_id: formData.assigned_to_user_id || null,
        deadline: formData.deadline || null,
      };

      await tasksAPI.create(targetTeamId, taskData);
      toast.success('Task created successfully');
      setShowCreateModal(false);
      resetForm();
      setRefreshKey((k) => k + 1);
    } catch (error) {
      console.error('Error creating task:', error);
      toast.error('Failed to create task');
    } finally {
      setLoading(false);
    }
  };

  const handleUpdateTask = async (e) => {
    e.preventDefault();
    if (!currentTeam || !selectedTask) return;

    try {
      setLoading(true);
      const taskData = {
        ...formData,
        assigned_to_user_id: formData.assigned_to_user_id || null,
        deadline: formData.deadline || null,
      };

      await tasksAPI.update(currentTeam.id, selectedTask.id, taskData);
      toast.success('Task updated successfully');
      setShowTaskModal(false);
      setSelectedTask(null);
      resetForm();
      setRefreshKey((k) => k + 1);
    } catch (error) {
      console.error('Error updating task:', error);
      toast.error('Failed to update task');
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteTask = async () => {
    if (!currentTeam || !selectedTask) return;

    if (!window.confirm('Are you sure you want to delete this task?')) return;

    try {
      setLoading(true);
      await tasksAPI.delete(currentTeam.id, selectedTask.id);
      toast.success('Task deleted successfully');
      setShowTaskModal(false);
      setSelectedTask(null);
      resetForm();
      setRefreshKey((k) => k + 1);
    } catch (error) {
      console.error('Error deleting task:', error);
      toast.error('Failed to delete task');
    } finally {
      setLoading(false);
    }
  };

  const resetForm = () => {
    setFormData({
      title: '',
      description: '',
      assigned_to_user_id: null,
      assignee_ids: [],
      status: 'To Do',
      priority: 'Medium',
      deadline: '',
      team_id: null,
    });
  };

  const handleTaskClick = (task) => {
    setSelectedTask(task);
    setFormData({
      title: task.title,
      description: task.description || '',
      assigned_to_user_id: task.assigned_to_user_id || null,
      status: task.status,
      priority: task.priority,
      deadline: task.deadline ? task.deadline.split('T')[0] : '',
    });
    setShowTaskModal(true);
  };

  const TaskForm = ({ onSubmit, isEdit = false }) => (
    <form onSubmit={onSubmit} className="space-y-4">
      {!isEdit && (
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">Team</label>
          <select
            className="input"
            value={formData.team_id || currentTeam?.id || ''}
            onChange={async (e) => {
              const teamId = e.target.value ? Number(e.target.value) : null;
              setFormData({ ...formData, team_id: teamId, assigned_to_user_id: null, assignee_ids: [] });
              if (teamId && teamId !== currentTeam?.id) {
                await selectTeam(teamId);
              }
            }}
            required
          >
            <option value="" disabled>Select team</option>
            {teams.map((t) => (
              <option key={t.id} value={t.id}>{t.name}</option>
            ))}
          </select>
        </div>
      )}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Task Title *
        </label>
        <input
          type="text"
          autoFocus
          value={formData.title}
          onChange={(e) => setFormData({ ...formData, title: e.target.value })}
          className="input"
          placeholder="Enter task title"
          required
        />
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Description
        </label>
        <textarea
          value={formData.description}
          onChange={(e) => setFormData({ ...formData, description: e.target.value })}
          className="input"
          placeholder="Enter task description"
          rows="3"
        />
      </div>

      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Status
          </label>
          <select
            value={formData.status}
            onChange={(e) => setFormData({ ...formData, status: e.target.value })}
            className="input"
          >
            <option value="To Do">To Do</option>
            <option value="In Progress">In Progress</option>
            <option value="Done">Done</option>
          </select>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Priority
          </label>
          <select
            value={formData.priority}
            onChange={(e) => setFormData({ ...formData, priority: e.target.value })}
            className="input"
          >
            <option value="Low">Low</option>
            <option value="Medium">Medium</option>
            <option value="High">High</option>
          </select>
        </div>
      </div>

      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Assign To
          </label>
          <select
            value={formData.assigned_to_user_id || ''}
            onChange={(e) => setFormData({ ...formData, assigned_to_user_id: e.target.value ? Number(e.target.value) : null })}
            className="input"
          >
            <option value="">Unassigned</option>
            {teamMembers.map((member) => (
              <option key={member.user_id} value={member.user_id}>
                {member.user_name}
              </option>
            ))}
          </select>
        </div>

        <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Additional Assignees
            </label>
            <select
              multiple
              value={formData.assignee_ids.map(String)}
              onChange={(e) => {
                const values = Array.from(e.target.selectedOptions).map((o) => Number(o.value));
                setFormData({ ...formData, assignee_ids: values });
              }}
              className="input"
            >
              {teamMembers.map((member) => (
                <option key={member.user_id} value={member.user_id}>
                  {member.user_name}
                </option>
              ))}
            </select>
          </div>

          <div className="col-span-2">
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Deadline
          </label>
          <input
            type="date"
            value={formData.deadline}
            onChange={(e) => setFormData({ ...formData, deadline: e.target.value })}
            className="input"
          />
        </div>
      </div>

      <div className="flex gap-3 pt-4">
        <button
          type="submit"
          disabled={loading}
          className="flex-1 btn btn-primary"
        >
          {loading ? 'Saving...' : isEdit ? 'Update Task' : 'Create Task'}
        </button>
        {isEdit && (
          <button
            type="button"
            onClick={handleDeleteTask}
            disabled={loading}
            className="btn btn-danger"
          >
            Delete
          </button>
        )}
        <button
          type="button"
          onClick={() => {
            isEdit ? setShowTaskModal(false) : setShowCreateModal(false);
            resetForm();
            setSelectedTask(null);
          }}
          className="btn btn-secondary"
        >
          Cancel
        </button>
      </div>
    </form>
  );

  if (!currentTeam) {
    return (
      <div className="min-h-screen bg-gray-50">
        <Navbar />
        <div className="flex items-center justify-center h-96">
          <div className="text-center">
            <AlertCircle className="h-16 w-16 text-gray-400 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">No team selected</h3>
            <p className="text-gray-600">Please select a team from the dashboard</p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <TaskBoard
          onCreateTask={() => setShowCreateModal(true)}
          onTaskClick={handleTaskClick}
          refreshKey={refreshKey}
        />
      </div>

      {/* Create Task Modal */}
      {showCreateModal && (
        <div
          className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4 modal-overlay"
          tabIndex={-1}
          onKeyDown={stopKeyDownPropagation}
        >
          <div
            className="bg-white rounded-lg max-w-2xl w-full p-6 max-h-[90vh] overflow-y-auto"
            onKeyDown={stopKeyDownPropagation}
          >
            <div className="flex items-center justify-between mb-6">
              <h3 className="text-xl font-bold text-gray-900">Create New Task</h3>
              <button
                onClick={() => {
                  setShowCreateModal(false);
                  resetForm();
                }}
                className="p-2 hover:bg-gray-100 rounded-lg"
              >
                <X className="h-5 w-5" />
              </button>
            </div>
            <TaskForm onSubmit={handleCreateTask} />
          </div>
        </div>
      )}

      {/* Edit Task Modal */}
      {showTaskModal && selectedTask && (
        <div
          className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4 modal-overlay"
          tabIndex={-1}
          onKeyDown={stopKeyDownPropagation}
        >
          <div
            className="bg-white rounded-lg max-w-2xl w-full p-6 max-h-[90vh] overflow-y-auto"
            onKeyDown={stopKeyDownPropagation}
          >
            <div className="flex items-center justify-between mb-6">
              <h3 className="text-xl font-bold text-gray-900">Edit Task</h3>
              <button
                onClick={() => {
                  setShowTaskModal(false);
                  setSelectedTask(null);
                  resetForm();
                }}
                className="p-2 hover:bg-gray-100 rounded-lg"
              >
                <X className="h-5 w-5" />
              </button>
            </div>
            <TaskForm onSubmit={handleUpdateTask} isEdit={true} />
          </div>
        </div>
      )}
    </div>
  );
};

export default TasksPage;
