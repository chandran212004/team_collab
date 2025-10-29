# System Architecture

## 🏗️ High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        CLIENT LAYER                          │
├─────────────────────────────────────────────────────────────┤
│  Web Browser (Chrome, Firefox, Safari, Edge)                │
│  ┌──────────────────────────────────────────────────────┐   │
│  │         React Application (Port 3000)                │   │
│  │  ┌────────────┐  ┌────────────┐  ┌────────────┐    │   │
│  │  │   Pages    │  │ Components │  │  Context   │    │   │
│  │  │  - Login   │  │  - Navbar  │  │  - Auth    │    │   │
│  │  │  - Dashboard│  │  - Sidebar │  │  - Team    │    │   │
│  │  │  - TeamView│  │  - ChatBox │  │            │    │   │
│  │  │  - Tasks   │  │  - TaskBoard│  │            │    │   │
│  │  └────────────┘  └────────────┘  └────────────┘    │   │
│  │                                                      │   │
│  │  ┌────────────────────────────────────────────┐    │   │
│  │  │           Services Layer                   │    │   │
│  │  │  - API Service (Axios)                     │    │   │
│  │  │  - Socket Service (Socket.IO Client)       │    │   │
│  │  └────────────────────────────────────────────┘    │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                            │
                            │ HTTP/HTTPS + WebSocket
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                      APPLICATION LAYER                       │
├─────────────────────────────────────────────────────────────┤
│         FastAPI Backend (Port 8000)                          │
│  ┌──────────────────────────────────────────────────────┐   │
│  │                  API Routes                          │   │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌────────┐ │   │
│  │  │   Auth   │ │  Teams   │ │ Channels │ │ Tasks  │ │   │
│  │  │ /register│ │ /teams   │ │/channels │ │ /tasks │ │   │
│  │  │  /login  │ │ /members │ │          │ │        │ │   │
│  │  └──────────┘ └──────────┘ └──────────┘ └────────┘ │   │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────┐            │   │
│  │  │ Messages │ │  Files   │ │  Users   │            │   │
│  │  │/messages │ │ /upload  │ │   /me    │            │   │
│  │  │   /ws    │ │/download │ │/password │            │   │
│  │  └──────────┘ └──────────┘ └──────────┘            │   │
│  └──────────────────────────────────────────────────────┘   │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐   │
│  │              Middleware & Utils                      │   │
│  │  - JWT Authentication                                │   │
│  │  - CORS Handler                                      │   │
│  │  - Error Handler                                     │   │
│  │  - Password Hashing (bcrypt)                         │   │
│  │  - File Validation                                   │   │
│  └──────────────────────────────────────────────────────┘   │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐   │
│  │              WebSocket Manager                       │   │
│  │  - Connection Management                             │   │
│  │  - Room Management                                   │   │
│  │  - Message Broadcasting                              │   │
│  │  - Typing Indicators                                 │   │
│  │  - Presence Tracking                                 │   │
│  └──────────────────────────────────────────────────────┘   │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐   │
│  │              ORM Layer (SQLAlchemy)                  │   │
│  │  - User Model                                        │   │
│  │  - Team Model                                        │   │
│  │  - Channel Model                                     │   │
│  │  - Message Model                                     │   │
│  │  - Task Model                                        │   │
│  │  - Notification Model                                │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                            │
                            │ SQL Queries
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                       DATA LAYER                             │
├─────────────────────────────────────────────────────────────┤
│                  MySQL Database                              │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Tables:                                             │   │
│  │  - users                                             │   │
│  │  - teams                                             │   │
│  │  - channels                                          │   │
│  │  - team_members                                      │   │
│  │  - messages                                          │   │
│  │  - tasks                                             │   │
│  │  - notifications                                     │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                            │
                            │ File System
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                     STORAGE LAYER                            │
├─────────────────────────────────────────────────────────────┤
│                  File Storage                                │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  /uploads/                                           │   │
│  │    /chat/                                            │   │
│  │      /2024/10/13/                                    │   │
│  │        - uuid-file1.jpg                              │   │
│  │        - uuid-file2.pdf                              │   │
│  │    /profile_pics/                                    │   │
│  │      - user_1_avatar.jpg                             │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

## 🔄 Data Flow Diagrams

### 1. User Authentication Flow

```
User                    Frontend                Backend                 Database
 │                         │                       │                       │
 │  Enter credentials      │                       │                       │
 ├────────────────────────>│                       │                       │
 │                         │  POST /api/auth/login │                       │
 │                         ├──────────────────────>│                       │
 │                         │                       │  Query user           │
 │                         │                       ├──────────────────────>│
 │                         │                       │  User data            │
 │                         │                       │<──────────────────────┤
 │                         │                       │                       │
 │                         │                       │  Verify password      │
 │                         │                       │  (bcrypt)             │
 │                         │                       │                       │
 │                         │                       │  Generate JWT         │
 │                         │                       │                       │
 │                         │  JWT Token + User     │                       │
 │                         │<──────────────────────┤                       │
 │                         │                       │                       │
 │                         │  Store in localStorage│                       │
 │                         │  Connect WebSocket    │                       │
 │                         │                       │                       │
 │  Redirect to Dashboard  │                       │                       │
 │<────────────────────────┤                       │                       │
```

### 2. Real-Time Messaging Flow

```
User A                  Frontend A              Backend              Frontend B              User B
  │                        │                       │                      │                     │
  │  Type message          │                       │                      │                     │
  ├───────────────────────>│                       │                      │                     │
  │                        │  Emit typing_start    │                      │                     │
  │                        ├──────────────────────>│                      │                     │
  │                        │                       │  Broadcast typing    │                     │
  │                        │                       ├─────────────────────>│                     │
  │                        │                       │                      │  Show "A is typing" │
  │                        │                       │                      ├────────────────────>│
  │                        │                       │                      │                     │
  │  Send message          │                       │                      │                     │
  ├───────────────────────>│                       │                      │                     │
  │                        │  POST /messages       │                      │                     │
  │                        ├──────────────────────>│                      │                     │
  │                        │                       │  Save to DB          │                     │
  │                        │                       │  Broadcast message   │                     │
  │                        │                       ├─────────────────────>│                     │
  │                        │  Message saved        │                      │  Display message    │
  │                        │<──────────────────────┤                      ├────────────────────>│
  │  Display message       │                       │                      │                     │
  │<───────────────────────┤                       │                      │                     │
```

### 3. Task Management Flow

```
User                Frontend              Backend              Database
 │                     │                     │                     │
 │  Create task        │                     │                     │
 ├────────────────────>│                     │                     │
 │                     │  POST /tasks        │                     │
 │                     ├────────────────────>│                     │
 │                     │                     │  Validate data      │
 │                     │                     │  Insert task        │
 │                     │                     ├────────────────────>│
 │                     │                     │  Task created       │
 │                     │                     │<────────────────────┤
 │                     │  Task data          │                     │
 │                     │<────────────────────┤                     │
 │                     │                     │                     │
 │                     │  Update UI          │                     │
 │                     │  (Add to kanban)    │                     │
 │                     │                     │                     │
 │  Drag to "In Prog"  │                     │                     │
 ├────────────────────>│                     │                     │
 │                     │  PATCH /tasks/{id}  │                     │
 │                     ├────────────────────>│                     │
 │                     │                     │  Update status      │
 │                     │                     ├────────────────────>│
 │                     │  Updated task       │                     │
 │                     │<────────────────────┤                     │
 │  Show in new column │                     │                     │
 │<────────────────────┤                     │                     │
```

## 🗄️ Database Schema

```
┌─────────────────────┐
│       users         │
├─────────────────────┤
│ PK  id              │
│     email           │
│     password_hash   │
│     name            │
│     role            │
│     profile_pic_url │
│     is_online       │
│     created_at      │
└─────────────────────┘
         │ 1
         │ creates
         │
         │ *
┌─────────────────────┐         ┌─────────────────────┐
│       teams         │    1    │     channels        │
├─────────────────────┤────────<├─────────────────────┤
│ PK  id              │    *    │ PK  id              │
│     name            │         │ FK  team_id         │
│     description     │         │     name            │
│ FK  created_by_id   │         │     is_private      │
│     created_at      │         │     created_at      │
└─────────────────────┘         └─────────────────────┘
         │ *                             │ 1
         │                               │
         │ *                             │ *
┌─────────────────────┐         ┌─────────────────────┐
│   team_members      │         │      messages       │
├─────────────────────┤         ├─────────────────────┤
│ PK  id              │         │ PK  id              │
│ FK  team_id         │         │ FK  channel_id      │
│ FK  user_id         │         │ FK  user_id         │
│     role            │         │     content         │
│     joined_at       │         │     file_url        │
└─────────────────────┘         │     file_name       │
                                │     created_at      │
┌─────────────────────┐         └─────────────────────┘
│       tasks         │
├─────────────────────┤
│ PK  id              │         ┌─────────────────────┐
│ FK  team_id         │         │   notifications     │
│     title           │         ├─────────────────────┤
│     description     │         │ PK  id              │
│ FK  assigned_to_id  │         │ FK  user_id         │
│ FK  created_by_id   │         │     type            │
│     status          │         │     content         │
│     priority        │         │     is_read         │
│     deadline        │         │     created_at      │
│     created_at      │         └─────────────────────┘
│     updated_at      │
└─────────────────────┘

Legend:
PK = Primary Key
FK = Foreign Key
1  = One
*  = Many
```

## 🔐 Security Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Security Layers                           │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  Layer 1: Transport Security                                │
│  ┌────────────────────────────────────────────────────┐     │
│  │  - HTTPS/TLS (Production)                          │     │
│  │  - Secure WebSocket (WSS)                          │     │
│  │  - CORS Configuration                              │     │
│  └────────────────────────────────────────────────────┘     │
│                                                              │
│  Layer 2: Authentication                                    │
│  ┌────────────────────────────────────────────────────┐     │
│  │  - JWT Token (HS256)                               │     │
│  │  - Token Expiration (24 hours)                     │     │
│  │  - Bearer Token in Headers                         │     │
│  └────────────────────────────────────────────────────┘     │
│                                                              │
│  Layer 3: Authorization                                     │
│  ┌────────────────────────────────────────────────────┐     │
│  │  - Role-Based Access Control (Admin/Member)        │     │
│  │  - Team Membership Verification                    │     │
│  │  - Channel Access Control                          │     │
│  │  - Resource Ownership Checks                       │     │
│  └────────────────────────────────────────────────────┘     │
│                                                              │
│  Layer 4: Data Protection                                   │
│  ┌────────────────────────────────────────────────────┐     │
│  │  - Password Hashing (bcrypt)                       │     │
│  │  - SQL Injection Prevention (ORM)                  │     │
│  │  - XSS Prevention (React escaping)                 │     │
│  │  - Input Validation (Pydantic)                     │     │
│  └────────────────────────────────────────────────────┘     │
│                                                              │
│  Layer 5: File Security                                     │
│  ┌────────────────────────────────────────────────────┐     │
│  │  - File Type Validation                            │     │
│  │  - File Size Limits (10MB)                         │     │
│  │  - Secure File Storage                             │     │
│  │  - Path Traversal Prevention                       │     │
│  └────────────────────────────────────────────────────┘     │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

## 🌐 API Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      API Structure                           │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  /api/auth/                                                 │
│    POST   /register        - Create new user               │
│    POST   /login           - Authenticate user             │
│                                                              │
│  /api/teams/                                                │
│    POST   /                - Create team                    │
│    GET    /                - List user's teams              │
│    GET    /{team_id}       - Get team details              │
│    POST   /{team_id}/members        - Add member           │
│    GET    /{team_id}/members        - List members         │
│    DELETE /{team_id}/members/{id}   - Remove member        │
│                                                              │
│  /api/teams/{team_id}/channels/                            │
│    POST   /                - Create channel                 │
│    GET    /                - List channels                  │
│    GET    /{channel_id}    - Get channel                    │
│    DELETE /{channel_id}    - Delete channel                 │
│                                                              │
│  /api/teams/{team_id}/channels/{channel_id}/messages/      │
│    POST   /                - Send message                   │
│    GET    /                - Get messages                   │
│    WS     /ws              - WebSocket connection           │
│                                                              │
│  /api/teams/{team_id}/tasks/                               │
│    POST   /                - Create task                    │
│    GET    /                - List tasks                     │
│    GET    /{task_id}       - Get task                       │
│    PATCH  /{task_id}       - Update task                    │
│    DELETE /{task_id}       - Delete task                    │
│                                                              │
│  /api/files/                                                │
│    POST   /upload          - Upload file                    │
│    GET    /download/{path} - Download file                  │
│    GET    /preview/{path}  - Preview file                   │
│                                                              │
│  /api/users/                                                │
│    GET    /me              - Get profile                    │
│    PATCH  /me              - Update profile                 │
│    POST   /me/password     - Change password                │
│    POST   /me/avatar       - Upload avatar                  │
│    GET    /me/notifications - Get notifications             │
│    PATCH  /me/notifications/{id}/read - Mark as read        │
│    GET    /search          - Search users                   │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

## 🔌 WebSocket Events

```
Client Events (Emit):
  - typing_start      → User started typing
  - typing_stop       → User stopped typing
  - join_channel      → Join channel room
  - leave_channel     → Leave channel room

Server Events (Listen):
  - new_message       → New message received
  - typing_users      → List of typing users
  - user_status       → User online/offline
  - task_update       → Task status changed
  - notification      → New notification
```

## 📦 Component Hierarchy

```
App
├── AuthProvider
│   └── TeamProvider
│       ├── Router
│       │   ├── PublicRoute
│       │   │   ├── Login
│       │   │   └── Signup
│       │   └── ProtectedRoute
│       │       ├── Dashboard
│       │       │   ├── Navbar
│       │       │   └── TeamCards
│       │       ├── TeamView
│       │       │   ├── Navbar
│       │       │   ├── Sidebar
│       │       │   │   └── ChannelList
│       │       │   └── ChatBox
│       │       │       ├── MessageList
│       │       │       ├── TypingIndicator
│       │       │       └── MessageInput
│       │       ├── TasksPage
│       │       │   ├── Navbar
│       │       │   └── TaskBoard
│       │       │       └── TaskCard[]
│       │       └── ProfilePage
│       │           ├── Navbar
│       │           └── ProfileForm
│       └── Toaster (Notifications)
```

## 🚀 Deployment Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Production Setup                          │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌────────────────────────────────────────────────────┐     │
│  │              Load Balancer / CDN                   │     │
│  │              (CloudFlare / Nginx)                  │     │
│  └────────────────────────────────────────────────────┘     │
│                       │                                      │
│          ┌────────────┴────────────┐                        │
│          │                         │                        │
│  ┌───────▼──────┐         ┌───────▼──────┐                 │
│  │   Frontend   │         │   Backend    │                 │
│  │   (Static)   │         │   (FastAPI)  │                 │
│  │              │         │              │                 │
│  │  Netlify/    │         │  Gunicorn +  │                 │
│  │  Vercel/     │         │  Uvicorn     │                 │
│  │  S3+CloudFr  │         │              │                 │
│  └──────────────┘         └───────┬──────┘                 │
│                                   │                         │
│                          ┌────────▼────────┐                │
│                          │  MySQL Database │                │
│                          │  (RDS / Cloud)  │                │
│                          └─────────────────┘                │
│                                   │                         │
│                          ┌────────▼────────┐                │
│                          │  File Storage   │                │
│                          │  (S3 / Azure)   │                │
│                          └─────────────────┘                │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

## 📊 Performance Considerations

### Caching Strategy
```
┌─────────────────────────────────────────┐
│  Browser Cache                          │
│  - Static assets (1 year)               │
│  - API responses (short-lived)          │
└─────────────────────────────────────────┘
                │
┌─────────────────────────────────────────┐
│  CDN Cache                              │
│  - Images, CSS, JS                      │
│  - Geographically distributed           │
└─────────────────────────────────────────┘
                │
┌─────────────────────────────────────────┐
│  Application Cache (Redis - Optional)   │
│  - User sessions                        │
│  - Frequently accessed data             │
│  - Real-time presence data              │
└─────────────────────────────────────────┘
                │
┌─────────────────────────────────────────┐
│  Database Query Cache                   │
│  - MySQL query cache                    │
│  - Connection pooling                   │
└─────────────────────────────────────────┘
```

## 🔄 State Management Flow

```
User Action
    │
    ▼
Component Event Handler
    │
    ├──> Local State (useState)
    │    - UI state
    │    - Form inputs
    │
    ├──> Context API
    │    - AuthContext (user, token)
    │    - TeamContext (teams, channels)
    │
    └──> API Call / WebSocket
         │
         ▼
    Backend Processing
         │
         ▼
    Database Update
         │
         ▼
    Response / Broadcast
         │
         ▼
    Update Context/State
         │
         ▼
    Re-render Components
```

---

This architecture provides a scalable, secure, and maintainable foundation for the Team Collaboration App.
