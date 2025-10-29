# API Testing Guide

## Testing with Swagger UI

Access the interactive API documentation at: http://localhost:8000/api/docs

## Manual API Testing with cURL

### 1. Authentication

#### Register a new user
```bash
curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "test123",
    "name": "Test User",
    "role": "Member"
  }'
```

#### Login
```bash
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "test123"
  }'
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "email": "test@example.com",
    "name": "Test User",
    "role": "Member"
  }
}
```

**Save the access_token for subsequent requests!**

### 2. Teams

#### Create a team
```bash
curl -X POST "http://localhost:8000/api/teams/" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "My Team",
    "description": "A great team"
  }'
```

#### Get all teams
```bash
curl -X GET "http://localhost:8000/api/teams/" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

#### Add team member
```bash
curl -X POST "http://localhost:8000/api/teams/1/members" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{
    "user_email": "member@example.com",
    "role": "Member"
  }'
```

### 3. Channels

#### Create a channel
```bash
curl -X POST "http://localhost:8000/api/teams/1/channels/" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "general",
    "is_private": false
  }'
```

#### Get team channels
```bash
curl -X GET "http://localhost:8000/api/teams/1/channels/" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

### 4. Messages

#### Send a message
```bash
curl -X POST "http://localhost:8000/api/teams/1/channels/1/messages/" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "Hello, team!"
  }'
```

#### Get messages
```bash
curl -X GET "http://localhost:8000/api/teams/1/channels/1/messages/?limit=50" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

### 5. Tasks

#### Create a task
```bash
curl -X POST "http://localhost:8000/api/teams/1/tasks/" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Complete project",
    "description": "Finish the team collaboration app",
    "status": "To Do",
    "priority": "High",
    "assigned_to_user_id": 2,
    "deadline": "2024-12-31T23:59:59"
  }'
```

#### Get all tasks
```bash
curl -X GET "http://localhost:8000/api/teams/1/tasks/" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

#### Update task status
```bash
curl -X PATCH "http://localhost:8000/api/teams/1/tasks/1" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{
    "status": "In Progress"
  }'
```

### 6. File Upload

#### Upload a file
```bash
curl -X POST "http://localhost:8000/api/files/upload" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -F "file=@/path/to/your/file.png"
```

### 7. User Profile

#### Get current user profile
```bash
curl -X GET "http://localhost:8000/api/users/me" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

#### Update profile
```bash
curl -X PATCH "http://localhost:8000/api/users/me" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Updated Name"
  }'
```

#### Change password
```bash
curl -X POST "http://localhost:8000/api/users/me/password" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{
    "current_password": "test123",
    "new_password": "newpassword123"
  }'
```

## Testing with Postman

1. **Import Collection**
   - Create a new collection in Postman
   - Add environment variable `base_url` = `http://localhost:8000`
   - Add environment variable `token` for storing JWT

2. **Setup Authorization**
   - In collection settings, set Authorization type to "Bearer Token"
   - Use `{{token}}` as the token value

3. **Test Flow**
   - Register/Login → Save token to environment
   - Create team → Save team_id
   - Create channel → Save channel_id
   - Send messages
   - Create tasks

## Common Response Codes

- `200 OK` - Successful GET/PATCH request
- `201 Created` - Successful POST request
- `204 No Content` - Successful DELETE request
- `400 Bad Request` - Invalid input data
- `401 Unauthorized` - Missing or invalid token
- `403 Forbidden` - Insufficient permissions
- `404 Not Found` - Resource not found
- `422 Unprocessable Entity` - Validation error

## WebSocket Testing

### Using JavaScript Console

```javascript
// Connect to WebSocket
const token = "YOUR_JWT_TOKEN";
const ws = new WebSocket(`ws://localhost:8000/api/teams/1/channels/1/messages/ws?token=${token}`);

ws.onopen = () => {
  console.log('Connected to WebSocket');
  
  // Send typing indicator
  ws.send(JSON.stringify({
    type: 'typing_start',
    channel_id: 1,
    user_id: 1,
    user_name: 'Test User'
  }));
};

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Received:', data);
};

ws.onerror = (error) => {
  console.error('WebSocket error:', error);
};

ws.onclose = () => {
  console.log('Disconnected from WebSocket');
};
```

## Sample Test Data

Use the sample data creation script:

```bash
cd backend
venv\Scripts\activate
python create_sample_data.py
```

This creates:
- 4 test users (admin, john, jane, bob)
- 2 teams (Engineering, Marketing)
- 6 channels
- Sample messages
- 6 sample tasks

## Tips for Testing

1. **Use Swagger UI** for quick testing - it's interactive and auto-generates requests
2. **Save tokens** - Store JWT tokens for reuse across requests
3. **Test permissions** - Try accessing resources as different user roles
4. **Test edge cases** - Empty strings, null values, invalid IDs
5. **Test real-time** - Open multiple browser tabs to test WebSocket features
6. **Check database** - Verify data is correctly stored in MySQL

## Troubleshooting

### 401 Unauthorized
- Check if token is included in Authorization header
- Verify token hasn't expired (default: 24 hours)
- Re-login to get a fresh token

### 403 Forbidden
- Check user role (Admin vs Member)
- Verify user is a member of the team/channel

### 422 Validation Error
- Check request body format
- Ensure all required fields are included
- Verify data types match schema

### WebSocket Connection Failed
- Ensure backend is running
- Check token is valid
- Verify channel/team IDs exist
- Check browser console for errors
