import React from 'react';
import { Calendar, User, AlertCircle, CheckCircle, Clock } from 'lucide-react';
import { formatDeadline } from '../utils/formatDate';
import { PRIORITY_COLORS, STATUS_COLORS } from '../utils/constants';

const TaskCard = ({ task, onClick }) => {
  const getPriorityIcon = (priority) => {
    switch (priority) {
      case 'High':
        return <AlertCircle className="h-4 w-4" />;
      case 'Medium':
        return <Clock className="h-4 w-4" />;
      case 'Low':
        return <CheckCircle className="h-4 w-4" />;
      default:
        return null;
    }
  };

  const isOverdue = task.deadline && new Date(task.deadline) < new Date() && task.status !== 'Done';

  return (
    <div
      onClick={onClick}
      className="bg-white rounded-lg border border-gray-200 p-4 hover:shadow-md transition-shadow cursor-pointer"
    >
      {/* Task Title */}
      <h4 className="font-semibold text-gray-900 mb-2 line-clamp-2">{task.title}</h4>

      {/* Task Description */}
      {task.description && (
        <p className="text-sm text-gray-600 mb-3 line-clamp-2">{task.description}</p>
      )}

      {/* Task Meta */}
      <div className="space-y-2">
        {/* Priority & Status */}
        <div className="flex items-center gap-2 flex-wrap">
          <span className={`badge ${PRIORITY_COLORS[task.priority]} flex items-center gap-1`}>
            {getPriorityIcon(task.priority)}
            {task.priority}
          </span>
          <span className={`badge ${STATUS_COLORS[task.status]}`}>
            {task.status}
          </span>
        </div>

        {/* Assignee */}
        {task.assigned_to_name && (
          <div className="flex items-center text-sm text-gray-600">
            <User className="h-4 w-4 mr-1" />
            <span>{task.assigned_to_name}</span>
          </div>
        )}

        {/* Deadline */}
        {task.deadline && (
          <div className={`flex items-center text-sm ${isOverdue ? 'text-red-600' : 'text-gray-600'}`}>
            <Calendar className="h-4 w-4 mr-1" />
            <span>{formatDeadline(task.deadline)}</span>
            {isOverdue && <span className="ml-1 font-semibold">(Overdue)</span>}
          </div>
        )}
      </div>
    </div>
  );
};

export default TaskCard;
