# Team Collaboration App

A complete team collaboration platform similar to Slack/Microsoft Teams with real-time chat, task management, file sharing, and team collaboration features.

## 🚀 Features

### Core Features
- **User Authentication**: JWT-based authentication with role-based access control (Admin/Member)
- **Teams & Channels**: Create teams, manage channels (public/private), add/remove members
- **Real-Time Chat**: WebSocket-based real-time messaging with typing indicators and online status
- **Task Management**: Create, assign, and track tasks with kanban board view
- **File Sharing**: Upload and share files (images, documents, PDFs) in chat
- **Notifications**: Real-time notifications for messages, mentions, and task assignments
- **User Profiles**: Manage profile, upload avatar, change password

### Technical Features
- **Backend**: FastAPI (Python) with SQLAlchemy ORM
- **Frontend**: React with Tailwind CSS
- **Database**: MySQL
- **Real-Time**: WebSocket for live updates
- **Authentication**: JWT tokens with secure password hashing
- **File Storage**: Local file storage with support for multiple file types

## 📁 Project Structure

```
team_collab/
├── backend/
│   ├── app/
│   │   ├── models/          # Database models
│   │   ├── routes/          # API endpoints
│   │   ├── utils/           # Utilities (auth, database, security)
│   │   └── main.py          # FastAPI app
│   ├── requirements.txt
│   └── .env
└── frontend/
    ├── src/
    │   ├── components/      # React components
    │   ├── pages/           # Page components
    │   ├── context/         # Context providers
    │   ├── services/        # API and socket services
    │   └── utils/           # Utility functions
    ├── package.json
    └── .env
```

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.8+
- Node.js 16+
- MySQL 8.0+

### Backend Setup

1. **Navigate to backend directory**
   ```bash
   cd backend
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   # source venv/bin/activate  # Linux/Mac
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Setup MySQL Database**
   - Create a new MySQL database named `team_collab_app`
   - Update the `.env` file with your database credentials:
   ```env
   DATABASE_URL=mysql+pymysql://root:your_password@localhost:3306/team_collab_app
   SECRET_KEY=your-super-secret-jwt-key-change-this-in-production
   ALGORITHM=HS256
   ACCESS_TOKEN_EXPIRE_MINUTES=1440
   UPLOAD_DIR=./uploads
   ```

5. **Run the backend server**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

   The API will be available at `http://localhost:8000`
   API documentation at `http://localhost:8000/api/docs`

### Frontend Setup

1. **Navigate to frontend directory**
   ```bash
   cd frontend
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Update environment variables**
   - Check the `.env` file:
   ```env
   VITE_API_URL=http://localhost:8000
   VITE_SOCKET_URL=http://localhost:8000
   ```

4. **Run the development server**
   ```bash
   npm run dev
   ```

   The app will be available at `http://localhost:3000`

## 📚 API Documentation

### Authentication Endpoints
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user

### Teams Endpoints
- `POST /api/teams/` - Create team
- `GET /api/teams/` - Get user's teams
- `GET /api/teams/{team_id}` - Get team details
- `POST /api/teams/{team_id}/members` - Add team member
- `GET /api/teams/{team_id}/members` - Get team members
- `DELETE /api/teams/{team_id}/members/{user_id}` - Remove member

### Channels Endpoints
- `POST /api/teams/{team_id}/channels/` - Create channel
- `GET /api/teams/{team_id}/channels/` - Get team channels
- `DELETE /api/teams/{team_id}/channels/{channel_id}` - Delete channel

### Messages Endpoints
- `POST /api/teams/{team_id}/channels/{channel_id}/messages/` - Send message
- `GET /api/teams/{team_id}/channels/{channel_id}/messages/` - Get messages

### Tasks Endpoints
- `POST /api/teams/{team_id}/tasks/` - Create task
- `GET /api/teams/{team_id}/tasks/` - Get team tasks
- `PATCH /api/teams/{team_id}/tasks/{task_id}` - Update task
- `DELETE /api/teams/{team_id}/tasks/{task_id}` - Delete task

### Files Endpoints
- `POST /api/files/upload` - Upload file
- `GET /api/files/download/{file_path}` - Download file

### Users Endpoints
- `GET /api/users/me` - Get current user profile
- `PATCH /api/users/me` - Update profile
- `POST /api/users/me/password` - Change password
- `POST /api/users/me/avatar` - Upload avatar
- `GET /api/users/me/notifications` - Get notifications

## 🎯 Usage Guide

### Getting Started

1. **Register an Account**
   - Go to `/signup`
   - Fill in your details (name, email, password)
   - Choose role (Admin or Member)

2. **Create a Team**
   - After login, click "Create Team" on dashboard
   - Enter team name and description
   - A default "general" channel will be created

3. **Add Team Members**
   - Select a team
   - Click on team settings
   - Add members by email

4. **Start Chatting**
   - Select a channel from the sidebar
   - Type your message and press Enter
   - Upload files using the attachment button

5. **Manage Tasks**
   - Go to Tasks page
   - Click "New Task" to create a task
   - Drag tasks between columns or click to edit
   - Assign tasks to team members

## 🔐 Security Features

- Password hashing with bcrypt
- JWT token-based authentication
- Protected API routes
- Role-based access control
- Secure file upload validation
- SQL injection prevention with SQLAlchemy ORM

## 🎨 UI Features

- Responsive design for mobile and desktop
- Real-time updates without page refresh
- Toast notifications for user feedback
- Loading states and error handling
- Modern, clean interface with Tailwind CSS

## 🐛 Troubleshooting

### Backend Issues

**Database connection error**
- Verify MySQL is running
- Check database credentials in `.env`
- Ensure database `team_collab_app` exists

**Import errors**
- Make sure virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt`

### Frontend Issues

**Module not found errors**
- Delete `node_modules` and `package-lock.json`
- Run `npm install` again

**API connection errors**
- Verify backend is running on port 8000
- Check CORS settings in backend
- Verify `.env` file has correct API URL

## 📝 License

This project is open source and available for educational purposes.

## 👥 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📧 Support

For issues and questions, please create an issue in the repository.

---

Built with ❤️ using FastAPI, React, and Tailwind CSS
