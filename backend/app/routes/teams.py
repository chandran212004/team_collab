from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel, field_serializer
from typing import List, Optional
from datetime import datetime

from ..utils.database import get_db
from ..utils.auth import get_current_user
from ..models.user import User
from ..models.team import Team, TeamMember

router = APIRouter(prefix="/api/teams", tags=["teams"])

class TeamCreate(BaseModel):
    name: str
    description: Optional[str] = None

class TeamResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    created_by_user_id: int
    created_at: datetime
    
    @field_serializer('created_at')
    def serialize_created_at(self, value: datetime) -> str:
        return value.isoformat()
    
    class Config:
        from_attributes = True

class TeamMemberResponse(BaseModel):
    id: int
    user_id: int
    role: str
    joined_at: datetime
    user_name: str
    user_email: str
    
    @field_serializer('joined_at')
    def serialize_joined_at(self, value: datetime) -> str:
        return value.isoformat()
    
    class Config:
        from_attributes = True

class AddMemberRequest(BaseModel):
    user_email: str
    role: Optional[str] = "Member"

@router.post("/", response_model=TeamResponse)
def create_team(team_data: TeamCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    # Check if user is Admin
    if current_user.role != "Admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only Admin users can create teams"
        )
    
    # Create new team
    new_team = Team(
        name=team_data.name,
        description=team_data.description,
        created_by_user_id=current_user.id
    )
    
    db.add(new_team)
    db.commit()
    db.refresh(new_team)
    
    # Add creator as admin member
    team_member = TeamMember(
        team_id=new_team.id,
        user_id=current_user.id,
        role="Admin"
    )
    db.add(team_member)
    db.commit()
    
    return new_team

@router.get("/", response_model=List[TeamResponse])
def get_user_teams(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    # Get teams where user is a member
    team_memberships = db.query(TeamMember).filter(TeamMember.user_id == current_user.id).all()
    teams = []
    
    for membership in team_memberships:
        team = db.query(Team).filter(Team.id == membership.team_id).first()
        if team:
            teams.append(team)
    
    return teams

@router.get("/{team_id}", response_model=TeamResponse)
def get_team(team_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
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
    
    team = db.query(Team).filter(Team.id == team_id).first()
    if not team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Team not found"
        )
    
    return team

@router.post("/{team_id}/members", response_model=TeamMemberResponse)
def add_team_member(team_id: int, member_data: AddMemberRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    # Check if current user is admin of the team
    membership = db.query(TeamMember).filter(
        TeamMember.team_id == team_id,
        TeamMember.user_id == current_user.id,
        TeamMember.role == "Admin"
    ).first()
    
    if not membership:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    # Find user to add
    user_to_add = db.query(User).filter(User.email == member_data.user_email).first()
    if not user_to_add:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Check if user is already a member
    existing_membership = db.query(TeamMember).filter(
        TeamMember.team_id == team_id,
        TeamMember.user_id == user_to_add.id
    ).first()
    
    if existing_membership:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User is already a member of this team"
        )
    
    # Add new member
    new_member = TeamMember(
        team_id=team_id,
        user_id=user_to_add.id,
        role=member_data.role
    )
    
    db.add(new_member)
    db.commit()
    db.refresh(new_member)
    
    return {
        "id": new_member.id,
        "user_id": new_member.user_id,
        "role": new_member.role,
        "joined_at": new_member.joined_at.isoformat(),
        "user_name": user_to_add.name,
        "user_email": user_to_add.email
    }

@router.get("/{team_id}/members", response_model=List[TeamMemberResponse])
def get_team_members(team_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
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
    
    # Get all team members with user details
    members = db.query(TeamMember, User).join(User, TeamMember.user_id == User.id).filter(
        TeamMember.team_id == team_id
    ).all()
    
    result = []
    for member, user in members:
        result.append({
            "id": member.id,
            "user_id": member.user_id,
            "role": member.role,
            "joined_at": member.joined_at.isoformat(),
            "user_name": user.name,
            "user_email": user.email
        })
    
    return result

@router.delete("/{team_id}/members/{user_id}")
def remove_team_member(team_id: int, user_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    # Check if current user is admin of the team
    admin_membership = db.query(TeamMember).filter(
        TeamMember.team_id == team_id,
        TeamMember.user_id == current_user.id,
        TeamMember.role == "Admin"
    ).first()
    
    if not admin_membership:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    # Find member to remove
    member_to_remove = db.query(TeamMember).filter(
        TeamMember.team_id == team_id,
        TeamMember.user_id == user_id
    ).first()
    
    if not member_to_remove:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Member not found"
        )
    
    # Don't allow removing the team creator
    team = db.query(Team).filter(Team.id == team_id).first()
    if team and team.created_by_user_id == user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot remove team creator"
        )
    
    db.delete(member_to_remove)
    db.commit()
    
    return {"message": "Member removed successfully"}
