from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, aliased
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from enum import Enum

from ..utils.database import get_db
from ..utils.auth import get_current_user
from ..models.user import User
from ..models.team import Team, TeamMember
from ..models.task import Task, TaskAssignee

# Create alias for User model to handle multiple joins
User2 = aliased(User)

router = APIRouter(prefix="/api/teams/{team_id}/tasks", tags=["tasks"])

class TaskStatus(str, Enum):
    TODO = "To Do"
    IN_PROGRESS = "In Progress"
    DONE = "Done"

class TaskPriority(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"

class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    assigned_to_user_id: Optional[int] = None
    assignee_ids: Optional[List[int]] = None
    status: TaskStatus = TaskStatus.TODO
    priority: TaskPriority = TaskPriority.MEDIUM
    deadline: Optional[datetime] = None

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    assigned_to_user_id: Optional[int] = None
    status: Optional[TaskStatus] = None
    priority: Optional[TaskPriority] = None
    deadline: Optional[datetime] = None

class TaskResponse(BaseModel):
    id: int
    team_id: int
    title: str
    description: Optional[str]
    assigned_to_user_id: Optional[int]
    assigned_to_name: Optional[str]
    created_by_user_id: int
    created_by_name: str
    status: str
    priority: str
    deadline: Optional[str]
    created_at: str
    updated_at: str
    
    class Config:
        from_attributes = True

@router.post("/", response_model=TaskResponse)
def create_task(
    team_id: int,
    task_data: TaskCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Check if user is member of the team
    membership = db.query(TeamMember).filter(
        TeamMember.team_id == team_id,
        TeamMember.user_id == current_user.id
    ).first()
    
    if not membership:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not a member of this team"
        )
    
    # Check if assigned user is a member of the team
    if task_data.assigned_to_user_id:
        assignee_membership = db.query(TeamMember).filter(
            TeamMember.team_id == team_id,
            TeamMember.user_id == task_data.assigned_to_user_id
        ).first()
    # Validate multi-assignees if provided
    if task_data.assignee_ids:
        invalid_ids = []
        for uid in task_data.assignee_ids:
            membership = db.query(TeamMember).filter(
                TeamMember.team_id == team_id,
                TeamMember.user_id == uid
            ).first()
            if not membership:
                invalid_ids.append(uid)
        if invalid_ids:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Users not in team: {invalid_ids}"
            )
        
        if not assignee_membership:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Assigned user is not a member of this team"
            )
    
    # Create new task
    new_task = Task(
        team_id=team_id,
        title=task_data.title,
        description=task_data.description,
        assigned_to_user_id=task_data.assigned_to_user_id,
        created_by_user_id=current_user.id,
        status=task_data.status.value,
        priority=task_data.priority.value,
        deadline=task_data.deadline
    )
    
    db.add(new_task)
    db.commit()
    db.refresh(new_task)

    # Create TaskAssignee rows for multi-assignees
    if task_data.assignee_ids:
        for uid in task_data.assignee_ids:
            db.add(TaskAssignee(task_id=new_task.id, user_id=uid))
        db.commit()
    
    # Get assigned user name if exists
    assigned_to_name = None
    if new_task.assigned_to_user_id:
        assigned_user = db.query(User).filter(User.id == new_task.assigned_to_user_id).first()
        assigned_to_name = assigned_user.name if assigned_user else None
    
    # Get creator name
    creator = db.query(User).filter(User.id == current_user.id).first()
    
    return {
        "id": new_task.id,
        "team_id": new_task.team_id,
        "title": new_task.title,
        "description": new_task.description,
        "assigned_to_user_id": new_task.assigned_to_user_id,
        "assigned_to_name": assigned_to_name,
        "created_by_user_id": new_task.created_by_user_id,
        "created_by_name": creator.name,
        "status": new_task.status,
        "priority": new_task.priority,
        "deadline": new_task.deadline.isoformat() if new_task.deadline else None,
        "created_at": new_task.created_at.isoformat(),
        "updated_at": new_task.updated_at.isoformat()
    }

@router.get("/", response_model=List[TaskResponse])
def get_team_tasks(
    team_id: int,
    status: Optional[TaskStatus] = None,
    assigned_to: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Check if user is member of the team
    membership = db.query(TeamMember).filter(
        TeamMember.team_id == team_id,
        TeamMember.user_id == current_user.id
    ).first()
    
    if not membership:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not a member of this team"
        )
    
    # Build query
    query = db.query(
        Task,
        User.name.label("assigned_to_name"),
        User2.name.label("created_by_name")
    ).join(
        User, Task.assigned_to_user_id == User.id, isouter=True
    ).join(
        User2, Task.created_by_user_id == User2.id
    ).filter(
        Task.team_id == team_id
    )
    
    # Apply filters
    if status:
        query = query.filter(Task.status == status.value)
    
    if assigned_to:
        query = query.filter(Task.assigned_to_user_id == assigned_to)
    
    # Get tasks with user info
    tasks = query.order_by(Task.updated_at.desc()).all()
    
    # Format response
    result = []
    for task, assigned_to_name, created_by_name in tasks:
        result.append({
            "id": task.id,
            "team_id": task.team_id,
            "title": task.title,
            "description": task.description,
            "assigned_to_user_id": task.assigned_to_user_id,
            "assigned_to_name": assigned_to_name,
            "created_by_user_id": task.created_by_user_id,
            "created_by_name": created_by_name,
            "status": task.status,
            "priority": task.priority,
            "deadline": task.deadline.isoformat() if task.deadline else None,
            "created_at": task.created_at.isoformat(),
            "updated_at": task.updated_at.isoformat()
        })
    
    return result

@router.get("/{task_id}", response_model=TaskResponse)
def get_task(
    team_id: int,
    task_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Check if user is member of the team
    membership = db.query(TeamMember).filter(
        TeamMember.team_id == team_id,
        TeamMember.user_id == current_user.id
    ).first()
    
    if not membership:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not a member of this team"
        )
    
    # Get task with user info
    task_info = db.query(
        Task,
        User.name.label("assigned_to_name"),
        User2.name.label("created_by_name")
    ).join(
        User, Task.assigned_to_user_id == User.id, isouter=True
    ).join(
        User2, Task.created_by_user_id == User2.id
    ).filter(
        Task.id == task_id,
        Task.team_id == team_id
    ).first()
    
    if not task_info:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    task, assigned_to_name, created_by_name = task_info
    
    return {
        "id": task.id,
        "team_id": task.team_id,
        "title": task.title,
        "description": task.description,
        "assigned_to_user_id": task.assigned_to_user_id,
        "assigned_to_name": assigned_to_name,
        "created_by_user_id": task.created_by_user_id,
        "created_by_name": created_by_name,
        "status": task.status,
        "priority": task.priority,
        "deadline": task.deadline.isoformat() if task.deadline else None,
        "created_at": task.created_at.isoformat(),
        "updated_at": task.updated_at.isoformat()
    }

@router.patch("/{task_id}", response_model=TaskResponse)
def update_task(
    team_id: int,
    task_id: int,
    task_update: TaskUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Check if user is member of the team
    membership = db.query(TeamMember).filter(
        TeamMember.team_id == team_id,
        TeamMember.user_id == current_user.id
    ).first()
    
    if not membership:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not a member of this team"
        )
    
    # Get task
    task = db.query(Task).filter(
        Task.id == task_id,
        Task.team_id == team_id
    ).first()
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    # Check if assigned user is a member of the team
    if task_update.assigned_to_user_id is not None:
        if task_update.assigned_to_user_id == 0:  # Allow unassigning
            task_update.assigned_to_user_id = None
        else:
            assignee_membership = db.query(TeamMember).filter(
                TeamMember.team_id == team_id,
                TeamMember.user_id == task_update.assigned_to_user_id
            ).first()
            
            if not assignee_membership:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Assigned user is not a member of this team"
                )
    
    # Update task fields
    update_data = task_update.dict(exclude_unset=True)
    
    # Convert enum values to strings
    if 'status' in update_data and update_data['status'] is not None:
        update_data['status'] = update_data['status'].value
    if 'priority' in update_data and update_data['priority'] is not None:
        update_data['priority'] = update_data['priority'].value
    
    for field, value in update_data.items():
        setattr(task, field, value)
    
    task.updated_at = datetime.utcnow()
    
    db.commit()
    db.refresh(task)
    
    # Get assigned user name if exists
    assigned_to_name = None
    if task.assigned_to_user_id:
        assigned_user = db.query(User).filter(User.id == task.assigned_to_user_id).first()
        assigned_to_name = assigned_user.name if assigned_user else None
    
    # Get creator name
    creator = db.query(User).filter(User.id == task.created_by_user_id).first()
    
    return {
        "id": task.id,
        "team_id": task.team_id,
        "title": task.title,
        "description": task.description,
        "assigned_to_user_id": task.assigned_to_user_id,
        "assigned_to_name": assigned_to_name,
        "created_by_user_id": task.created_by_user_id,
        "created_by_name": creator.name if creator else "Unknown",
        "status": task.status,
        "priority": task.priority,
        "deadline": task.deadline.isoformat() if task.deadline else None,
        "created_at": task.created_at.isoformat(),
        "updated_at": task.updated_at.isoformat()
    }

@router.delete("/{task_id}")
def delete_task(
    team_id: int,
    task_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Check if user is member of the team
    membership = db.query(TeamMember).filter(
        TeamMember.team_id == team_id,
        TeamMember.user_id == current_user.id
    ).first()
    
    if not membership:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not a member of this team"
        )
    
    # Get task
    task = db.query(Task).filter(
        Task.id == task_id,
        Task.team_id == team_id
    ).first()
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    # Only task creator or team admin can delete
    if task.created_by_user_id != current_user.id and membership.role != "Admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only task creator or team admin can delete this task"
        )
    
    db.delete(task)
    db.commit()
    
    return {"message": "Task deleted successfully"}
