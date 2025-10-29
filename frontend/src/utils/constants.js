export const TASK_STATUS = {
  TODO: 'To Do',
  IN_PROGRESS: 'In Progress',
  DONE: 'Done',
};

export const TASK_PRIORITY = {
  LOW: 'Low',
  MEDIUM: 'Medium',
  HIGH: 'High',
};

export const USER_ROLES = {
  ADMIN: 'Admin',
  MEMBER: 'Member',
};

export const NOTIFICATION_TYPES = {
  MESSAGE: 'message',
  TASK_ASSIGNED: 'task_assigned',
  MENTION: 'mention',
  TASK_UPDATE: 'task_update',
};

export const FILE_TYPES = {
  IMAGE: ['jpg', 'jpeg', 'png', 'gif', 'webp'],
  DOCUMENT: ['pdf', 'doc', 'docx', 'xls', 'xlsx', 'ppt', 'pptx', 'txt'],
  ARCHIVE: ['zip', 'rar', '7z'],
  CODE: ['py', 'js', 'json', 'html', 'css'],
  AUDIO: ['mp3', 'wav'],
  VIDEO: ['mp4', 'webm', 'ogg'],
};

export const MAX_FILE_SIZE = 10 * 1024 * 1024; // 10MB

export const PRIORITY_COLORS = {
  [TASK_PRIORITY.LOW]: 'text-blue-600 bg-blue-100',
  [TASK_PRIORITY.MEDIUM]: 'text-yellow-600 bg-yellow-100',
  [TASK_PRIORITY.HIGH]: 'text-red-600 bg-red-100',
};

export const STATUS_COLORS = {
  [TASK_STATUS.TODO]: 'text-gray-600 bg-gray-100',
  [TASK_STATUS.IN_PROGRESS]: 'text-blue-600 bg-blue-100',
  [TASK_STATUS.DONE]: 'text-green-600 bg-green-100',
};
