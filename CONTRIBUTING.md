# Contributing to Team Collaboration App

Thank you for your interest in contributing! This guide will help you get started with development.

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- Node.js 16+
- MySQL 8.0+
- Git
- Code editor (VS Code recommended)

### Development Setup

1. **Fork and Clone**
```bash
git clone https://github.com/yourusername/team-collab.git
cd team-collab
```

2. **Setup Backend**
```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

3. **Setup Frontend**
```bash
cd frontend
npm install
```

4. **Create Feature Branch**
```bash
git checkout -b feature/your-feature-name
```

## 📝 Code Style Guidelines

### Python (Backend)

- Follow PEP 8 style guide
- Use type hints where possible
- Write docstrings for functions and classes
- Keep functions small and focused

**Example:**
```python
from typing import List, Optional
from pydantic import BaseModel

class UserCreate(BaseModel):
    """Schema for creating a new user."""
    email: str
    password: str
    name: str
    role: Optional[str] = "Member"

def create_user(user_data: UserCreate, db: Session) -> User:
    """
    Create a new user in the database.
    
    Args:
        user_data: User creation data
        db: Database session
        
    Returns:
        Created user object
    """
    # Implementation
    pass
```

### JavaScript/React (Frontend)

- Use functional components with hooks
- Follow Airbnb JavaScript style guide
- Use meaningful variable names
- Keep components small and reusable

**Example:**
```javascript
import React, { useState, useEffect } from 'react';

/**
 * TaskCard component displays a single task
 * @param {Object} task - Task object
 * @param {Function} onClick - Click handler
 */
const TaskCard = ({ task, onClick }) => {
  const [isHovered, setIsHovered] = useState(false);

  return (
    <div 
      onClick={onClick}
      onMouseEnter={() => setIsHovered(true)}
      onMouseLeave={() => setIsHovered(false)}
      className="task-card"
    >
      <h3>{task.title}</h3>
      <p>{task.description}</p>
    </div>
  );
};

export default TaskCard;
```

## 🏗️ Project Architecture

### Backend Structure
```
backend/app/
├── models/          # SQLAlchemy models
├── routes/          # API endpoints
├── utils/           # Helper functions
│   ├── auth.py      # JWT authentication
│   ├── database.py  # Database connection
│   └── security.py  # Password hashing
└── main.py          # FastAPI app
```

### Frontend Structure
```
frontend/src/
├── components/      # Reusable components
├── pages/           # Page components
├── context/         # React context providers
├── services/        # API and socket services
├── utils/           # Utility functions
└── App.jsx          # Main app component
```

## 🔧 Adding New Features

### Adding a New API Endpoint

1. **Create/Update Model** (if needed)
```python
# backend/app/models/your_model.py
from sqlalchemy import Column, Integer, String
from ..utils.database import Base

class YourModel(Base):
    __tablename__ = "your_table"
    
    id = Column(Integer, primary_key=True)
    name = Column(String(255))
```

2. **Create Route**
```python
# backend/app/routes/your_route.py
from fastapi import APIRouter, Depends
from ..utils.auth import get_current_user

router = APIRouter(prefix="/api/your-resource", tags=["your-resource"])

@router.get("/")
def get_resources(current_user = Depends(get_current_user)):
    # Implementation
    pass
```

3. **Register Route**
```python
# backend/app/main.py
from .routes import your_route

app.include_router(your_route.router)
```

### Adding a New React Component

1. **Create Component**
```javascript
// frontend/src/components/YourComponent.jsx
import React from 'react';

const YourComponent = ({ prop1, prop2 }) => {
  return (
    <div className="your-component">
      {/* Component content */}
    </div>
  );
};

export default YourComponent;
```

2. **Add Styles** (if needed)
```css
/* frontend/src/index.css */
.your-component {
  @apply bg-white rounded-lg shadow-md p-4;
}
```

3. **Use Component**
```javascript
import YourComponent from '../components/YourComponent';

function ParentComponent() {
  return <YourComponent prop1="value" prop2={data} />;
}
```

### Adding a New Page

1. **Create Page Component**
```javascript
// frontend/src/pages/YourPage.jsx
import React from 'react';
import Navbar from '../components/Navbar';

const YourPage = () => {
  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      <div className="max-w-7xl mx-auto px-4 py-8">
        {/* Page content */}
      </div>
    </div>
  );
};

export default YourPage;
```

2. **Add Route**
```javascript
// frontend/src/App.jsx
import YourPage from './pages/YourPage';

<Route
  path="/your-page"
  element={
    <ProtectedRoute>
      <YourPage />
    </ProtectedRoute>
  }
/>
```

## 🧪 Testing

### Backend Testing

```python
# tests/test_auth.py
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_register_user():
    response = client.post("/api/auth/register", json={
        "email": "test@example.com",
        "password": "test123",
        "name": "Test User"
    })
    assert response.status_code == 200
    assert "access_token" in response.json()
```

### Frontend Testing

```javascript
// src/components/__tests__/TaskCard.test.jsx
import { render, screen, fireEvent } from '@testing-library/react';
import TaskCard from '../TaskCard';

test('renders task card with title', () => {
  const task = { id: 1, title: 'Test Task' };
  render(<TaskCard task={task} />);
  expect(screen.getByText('Test Task')).toBeInTheDocument();
});

test('calls onClick when clicked', () => {
  const handleClick = jest.fn();
  const task = { id: 1, title: 'Test Task' };
  render(<TaskCard task={task} onClick={handleClick} />);
  
  fireEvent.click(screen.getByText('Test Task'));
  expect(handleClick).toHaveBeenCalledTimes(1);
});
```

## 📚 Common Development Tasks

### Adding a Database Migration

```bash
# Create migration
alembic revision --autogenerate -m "Add new column"

# Review migration file
# Edit if needed

# Apply migration
alembic upgrade head
```

### Adding a New Dependency

**Backend:**
```bash
pip install package-name
pip freeze > requirements.txt
```

**Frontend:**
```bash
npm install package-name
# package.json is automatically updated
```

### Debugging

**Backend:**
```python
# Add print statements or use debugger
import pdb; pdb.set_trace()

# Or use logging
import logging
logging.info(f"Debug info: {variable}")
```

**Frontend:**
```javascript
// Use console.log
console.log('Debug:', data);

// Use React DevTools
// Install React DevTools browser extension
```

## 🐛 Bug Reports

When reporting bugs, include:

1. **Description**: Clear description of the issue
2. **Steps to Reproduce**: Detailed steps
3. **Expected Behavior**: What should happen
4. **Actual Behavior**: What actually happens
5. **Environment**: OS, browser, versions
6. **Screenshots**: If applicable
7. **Logs**: Error messages or stack traces

**Example:**
```markdown
## Bug: Unable to upload files larger than 5MB

**Steps to Reproduce:**
1. Login to the app
2. Go to a channel
3. Try to upload a 6MB image
4. Error appears

**Expected:** File should upload successfully
**Actual:** Error message "File too large"
**Environment:** Windows 10, Chrome 120, Backend v1.0.0
**Error Log:** [Paste error here]
```

## ✨ Feature Requests

When requesting features, include:

1. **Use Case**: Why is this needed?
2. **Description**: What should it do?
3. **Mockups**: UI mockups if applicable
4. **Alternatives**: Other solutions considered

## 🔍 Code Review Process

1. **Self Review**: Review your own code first
2. **Tests**: Ensure all tests pass
3. **Documentation**: Update docs if needed
4. **Pull Request**: Create PR with clear description
5. **Address Feedback**: Respond to review comments

### Pull Request Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] Unit tests added/updated
- [ ] Manual testing completed
- [ ] All tests passing

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] No console errors
```

## 🎯 Areas for Contribution

### High Priority
- [ ] Direct messaging (1-on-1 chat)
- [ ] Message reactions
- [ ] User mentions (@username)
- [ ] File preview in chat
- [ ] Advanced search

### Medium Priority
- [ ] Message threading
- [ ] Custom emojis
- [ ] Dark mode
- [ ] Export chat history
- [ ] Integration APIs

### Nice to Have
- [ ] Video/voice calls
- [ ] Screen sharing
- [ ] Mobile app
- [ ] Desktop app (Electron)
- [ ] Analytics dashboard

## 📖 Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [React Documentation](https://react.dev/)
- [Tailwind CSS](https://tailwindcss.com/)
- [SQLAlchemy](https://www.sqlalchemy.org/)
- [Socket.IO](https://socket.io/)

## 💬 Communication

- **Issues**: For bug reports and feature requests
- **Discussions**: For questions and ideas
- **Pull Requests**: For code contributions

## 📜 License

By contributing, you agree that your contributions will be licensed under the same license as the project.

## 🙏 Thank You!

Your contributions make this project better for everyone. Thank you for taking the time to contribute!

---

**Questions?** Feel free to open an issue for clarification.
