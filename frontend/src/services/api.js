import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add JWT token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Token expired or invalid
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Auth API
export const authAPI = {
  register: (data) => api.post('/api/auth/register', data),
  login: (data) => api.post('/api/auth/login', data),
};

// Teams API
export const teamsAPI = {
  create: (data) => api.post('/api/teams/', data),
  getAll: () => api.get('/api/teams/'),
  getById: (teamId) => api.get(`/api/teams/${teamId}`),
  addMember: (teamId, data) => api.post(`/api/teams/${teamId}/members`, data),
  getMembers: (teamId) => api.get(`/api/teams/${teamId}/members`),
  removeMember: (teamId, userId) => api.delete(`/api/teams/${teamId}/members/${userId}`),
};

// Channels API
export const channelsAPI = {
  create: (teamId, data) => api.post(`/api/teams/${teamId}/channels/`, data),
  getAll: (teamId) => api.get(`/api/teams/${teamId}/channels/`),
  getById: (teamId, channelId) => api.get(`/api/teams/${teamId}/channels/${channelId}`),
  delete: (teamId, channelId) => api.delete(`/api/teams/${teamId}/channels/${channelId}`),
};

// Messages API
export const messagesAPI = {
  send: (teamId, channelId, data) => api.post(`/api/teams/${teamId}/channels/${channelId}/messages/`, data),
  getAll: (teamId, channelId, params) => api.get(`/api/teams/${teamId}/channels/${channelId}/messages/`, { params }),
};

// Tasks API
export const tasksAPI = {
  create: (teamId, data) => api.post(`/api/teams/${teamId}/tasks/`, data),
  getAll: (teamId, params) => api.get(`/api/teams/${teamId}/tasks/`, { params }),
  getById: (teamId, taskId) => api.get(`/api/teams/${teamId}/tasks/${taskId}`),
  update: (teamId, taskId, data) => api.patch(`/api/teams/${teamId}/tasks/${taskId}`, data),
  delete: (teamId, taskId) => api.delete(`/api/teams/${teamId}/tasks/${taskId}`),
};

// Users API
export const usersAPI = {
  getProfile: () => api.get('/api/users/me'),
  updateProfile: (data) => api.patch('/api/users/me', data),
  changePassword: (data) => api.post('/api/users/me/password', data),
  uploadAvatar: (formData) => api.post('/api/users/me/avatar', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  }),
  getNotifications: (params) => api.get('/api/users/me/notifications', { params }),
  markNotificationRead: (notificationId) => api.patch(`/api/users/me/notifications/${notificationId}/read`),
  markAllNotificationsRead: () => api.patch('/api/users/me/notifications/read-all'),
  searchUsers: (query) => api.get('/api/users/search', { params: { query } }),
};

// Files API
export const filesAPI = {
  upload: (formData) => api.post('/api/files/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  }),
  getDownloadUrl: (filePath) => `${API_URL}/api/files/download/${filePath}`,
  getPreviewUrl: (filePath) => `${API_URL}/api/files/preview/${filePath}`,
};

export default api;
