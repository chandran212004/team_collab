from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel, field_serializer
from typing import List, Optional
from datetime import datetime

from ..utils.database import get_db
from ..utils.auth import get_current_user
from ..models.user import User
from ..models.team import Team, Channel, TeamMember

router = APIRouter(prefix="/api/teams/{team_id}/channels", tags=["channels"])

class ChannelCreate(BaseModel):
    name: str
    is_private: bool = False

class ChannelResponse(BaseModel):
    id: int
    team_id: int
    name: str
    is_private: bool
    created_at: datetime
    
    @field_serializer('created_at')
    def serialize_created_at(self, value: datetime) -> str:
        return value.isoformat()
    
    class Config:
        from_attributes = True

@router.post("/", response_model=ChannelResponse)
def create_channel(team_id: int, channel_data: ChannelCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    # Check if user is admin of the team
    membership = db.query(TeamMember).filter(
        TeamMember.team_id == team_id,
        TeamMember.user_id == current_user.id,
        TeamMember.role == "Admin"
    ).first()
    
    if not membership:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required to create channels"
        )
    
    # Check if channel name already exists in team
    existing_channel = db.query(Channel).filter(
        Channel.team_id == team_id,
        Channel.name == channel_data.name
    ).first()
    
    if existing_channel:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Channel with this name already exists in the team"
        )
    
    # Create new channel
    new_channel = Channel(
        team_id=team_id,
        name=channel_data.name,
        is_private=channel_data.is_private
    )
    
    db.add(new_channel)
    db.commit()
    db.refresh(new_channel)
    
    return new_channel

@router.get("/", response_model=List[ChannelResponse])
def get_team_channels(team_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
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
    
    # Get all channels (both public and private if user is admin)
    if membership.role == "Admin":
        channels = db.query(Channel).filter(Channel.team_id == team_id).all()
    else:
        # Regular members only see public channels
        channels = db.query(Channel).filter(
            Channel.team_id == team_id,
            Channel.is_private == False
        ).all()
    
    return channels

@router.get("/{channel_id}", response_model=ChannelResponse)
def get_channel(team_id: int, channel_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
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
    
    # Get channel
    channel = db.query(Channel).filter(
        Channel.id == channel_id,
        Channel.team_id == team_id
    ).first()
    
    if not channel:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Channel not found"
        )
    
    # Check if channel is private and user is admin
    if channel.is_private and membership.role != "Admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access to private channel restricted to admins"
        )
    
    return channel

@router.delete("/{channel_id}")
def delete_channel(team_id: int, channel_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    # Check if user is admin of the team
    membership = db.query(TeamMember).filter(
        TeamMember.team_id == team_id,
        TeamMember.user_id == current_user.id,
        TeamMember.role == "Admin"
    ).first()
    
    if not membership:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required to delete channels"
        )
    
    # Get channel
    channel = db.query(Channel).filter(
        Channel.id == channel_id,
        Channel.team_id == team_id
    ).first()
    
    if not channel:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Channel not found"
        )
    
    # Don't allow deleting the default general channel
    if channel.name.lower() == "general":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete the general channel"
        )
    
    # Delete the channel (cascade will handle related messages)
    db.delete(channel)
    db.commit()
    
    return {"message": "Channel deleted successfully"}
