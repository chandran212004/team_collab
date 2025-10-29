# Quick Start Guide - Team Collaboration App

## 🚀 Quick Setup (5 Minutes)

### Step 1: Setup MySQL Database

```sql
-- Open MySQL command line or MySQL Workbench
CREATE DATABASE team_collab_app;
```

### Step 2: Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Update .env file with your MySQL password
# Edit backend/.env and change the password in DATABASE_URL

# Run the server
uvicorn app.main:app --reload
```

Backend will run on: http://localhost:8000

### Step 3: Frontend Setup

```bash
# Open a new terminal
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Run the development server
npm run dev
```

Frontend will run on: http://localhost:3000

### Step 4: Test the Application

1. Open browser and go to http://localhost:3000
2. Click "Sign up" and create an account
3. Create your first team
4. Start chatting!

## 📋 Default Test Accounts

You can create test accounts with these credentials:

**Admin Account:**
- Name: Admin User
- Email: admin@test.com
- Password: admin123
- Role: Admin

**Member Account:**
- Name: Team Member
- Email: member@test.com
- Password: member123
- Role: Member

## 🎯 Key Features to Test

### 1. Team Management
- Create a new team
- Add members by email
- Create channels (public/private)

### 2. Real-Time Chat
- Send text messages
- Upload and share files
- See typing indicators
- View online/offline status

### 3. Task Management
- Create tasks with priorities
- Assign tasks to team members
- Move tasks between columns (To Do → In Progress → Done)
- Set deadlines

### 4. User Profile
- Upload profile picture
- Update name and email
- Change password

## 🔧 Troubleshooting

### Backend won't start
```bash
# Check if MySQL is running
# Verify database credentials in .env
# Make sure virtual environment is activated
```

### Frontend won't start
```bash
# Delete node_modules and reinstall
rm -rf node_modules package-lock.json
npm install
```

### Database connection error
```bash
# Verify MySQL is running
# Check DATABASE_URL in backend/.env
# Ensure database 'team_collab_app' exists
```

## 📱 API Testing

Access API documentation at:
- Swagger UI: http://localhost:8000/api/docs
- ReDoc: http://localhost:8000/api/redoc

## 🎨 Tech Stack

- **Backend**: FastAPI + SQLAlchemy + MySQL
- **Frontend**: React + Tailwind CSS + Vite
- **Real-Time**: WebSocket
- **Auth**: JWT Tokens

## 📚 Next Steps

1. Explore the codebase
2. Customize the UI colors in `tailwind.config.js`
3. Add more features
4. Deploy to production

## 💡 Tips

- Use Chrome DevTools to see WebSocket connections
- Check browser console for any errors
- Backend logs will show in the terminal
- Use the API docs to test endpoints directly

Enjoy building with Team Collab! 🎉
