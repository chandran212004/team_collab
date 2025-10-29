from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from ..utils.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    name = Column(String(255), nullable=False)
    role = Column(String(50), default="Member", nullable=False)  # Admin or Member
    profile_pic_url = Column(String(500), nullable=True)
    is_online = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships - commented out temporarily to fix registration
    # created_teams = relationship("Team", back_populates="creator")
    # team_memberships = relationship("TeamMember", back_populates="user")
    # messages = relationship("Message", back_populates="user")
    # created_tasks = relationship("Task", foreign_keys="Task.created_by_user_id", back_populates="creator")
    # assigned_tasks = relationship("Task", foreign_keys="Task.assigned_to_user_id", back_populates="assignee")
    # notifications = relationship("Notification", back_populates="user")  # TODO: Create Notification model
