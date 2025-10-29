from fastapi import APIRouter, Depends, HTTPException, status, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
import json
from datetime import datetime

from ..utils.database import get_db
from ..utils.auth import get_current_user
from ..models.user import User
from ..models.team import Team, Channel, TeamMember
from ..models.message import Message

router = APIRouter(prefix="/api/teams/{team_id}/channels/{channel_id}/messages", tags=["messages"])

class MessageCreate(BaseModel):
    content: Optional[str] = None
    file_url: Optional[str] = None
    file_name: Optional[str] = None

class MessageResponse(BaseModel):
    id: int
    user_id: int
    user_name: str
    user_avatar: Optional[str]
    content: Optional[str]
    file_url: Optional[str]
    file_name: Optional[str]
    created_at: str
    
    class Config:
        from_attributes = True

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: dict = {}
        self.typing_users: dict = {}

    async def connect(self, websocket: WebSocket, channel_id: int, user: dict):
        await websocket.accept()
        if channel_id not in self.active_connections:
            self.active_connections[channel_id] = {}
        self.active_connections[channel_id][user["id"]] = {"websocket": websocket, "user": user}
        await self.broadcast_user_status(channel_id, user["id"], True)

    def disconnect(self, channel_id: int, user_id: int):
        if channel_id in self.active_connections and user_id in self.active_connections[channel_id]:
            del self.active_connections[channel_id][user_id]
            if not self.active_connections[channel_id]:
                del self.active_connections[channel_id]
        self.remove_typing_user(channel_id, user_id)

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

    async def broadcast(self, message: str, channel_id: int, exclude_user_id: int = None):
        if channel_id in self.active_connections:
            for user_id, connection in self.active_connections[channel_id].items():
                if user_id != exclude_user_id:
                    await connection["websocket"].send_text(message)

    async def broadcast_user_status(self, channel_id: int, user_id: int, is_online: bool):
        if channel_id in self.active_connections:
            status_message = {
                "type": "user_status",
                "user_id": user_id,
                "is_online": is_online
            }
            await self.broadcast(json.dumps(status_message), channel_id, user_id)

    def add_typing_user(self, channel_id: int, user_id: int, user_name: str):
        if channel_id not in self.typing_users:
            self.typing_users[channel_id] = {}
        self.typing_users[channel_id][user_id] = user_name
        return self.get_typing_users(channel_id, user_id)

    def remove_typing_user(self, channel_id: int, user_id: int):
        if channel_id in self.typing_users and user_id in self.typing_users[channel_id]:
            del self.typing_users[channel_id][user_id]
            if not self.typing_users[channel_id]:
                del self.typing_users[channel_id]
        return self.get_typing_users(channel_id, user_id)

    def get_typing_users(self, channel_id: int, exclude_user_id: int = None):
        if channel_id not in self.typing_users:
            return []
        return [
            {"id": uid, "name": name}
            for uid, name in self.typing_users[channel_id].items()
            if uid != exclude_user_id
        ]

manager = ConnectionManager()

@router.post("/", response_model=MessageResponse)
async def create_message(
    team_id: int,
    channel_id: int,
    message_data: MessageCreate,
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
    
    # Check if channel exists and is accessible
    channel = db.query(Channel).filter(
        Channel.id == channel_id,
        Channel.team_id == team_id
    ).first()
    
    if not channel:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Channel not found"
        )
    
    if channel.is_private and membership.role != "Admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access to private channel restricted to admins"
        )
    
    # Create new message
    new_message = Message(
        channel_id=channel_id,
        user_id=current_user.id,
        content=message_data.content,
        file_url=message_data.file_url,
        file_name=message_data.file_name
    )
    
    db.add(new_message)
    db.commit()
    db.refresh(new_message)
    
    # Prepare response
    message_response = {
        "id": new_message.id,
        "user_id": new_message.user_id,
        "user_name": current_user.name,
        "user_avatar": current_user.profile_pic_url,
        "content": new_message.content,
        "file_url": new_message.file_url,
        "file_name": new_message.file_name,
        "created_at": new_message.created_at.isoformat()
    }
    
    # Broadcast message to all connected clients in the channel
    await manager.broadcast(
        json.dumps({
            "type": "new_message",
            "message": message_response
        }),
        channel_id
    )
    
    return message_response

@router.get("/", response_model=List[MessageResponse])
def get_channel_messages(
    team_id: int,
    channel_id: int,
    limit: int = 50,
    before: Optional[str] = None,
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
    
    # Check if channel exists and is accessible
    channel = db.query(Channel).filter(
        Channel.id == channel_id,
        Channel.team_id == team_id
    ).first()
    
    if not channel:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Channel not found"
        )
    
    if channel.is_private and membership.role != "Admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access to private channel restricted to admins"
        )
    
    # Build query
    query = db.query(Message, User).join(User, Message.user_id == User.id).filter(
        Message.channel_id == channel_id
    )
    
    # Apply cursor-based pagination
    if before:
        try:
            before_date = datetime.fromisoformat(before.replace('Z', '+00:00'))
            query = query.filter(Message.created_at < before_date)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid before parameter"
            )
    
    # Get messages with user info
    messages = query.order_by(Message.created_at.desc()).limit(limit).all()
    
    # Format response
    result = []
    for message, user in messages:
        result.append({
            "id": message.id,
            "user_id": message.user_id,
            "user_name": user.name,
            "user_avatar": user.profile_pic_url,
            "content": message.content,
            "file_url": message.file_url,
            "file_name": message.file_name,
            "created_at": message.created_at.isoformat()
        })
    
    return result

@router.websocket("/ws")
async def websocket_endpoint(
    websocket: WebSocket,
    team_id: int,
    channel_id: int,
    token: str,
    db: Session = Depends(get_db)
):
    # Verify token and get user
    try:
        from ..utils.auth import verify_token
        user_id = verify_token(token)
        user = db.query(User).filter(User.id == user_id).first()
        
        if not user:
            await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
            return
            
        # Check if user is member of the team
        membership = db.query(TeamMember).filter(
            TeamMember.team_id == team_id,
            TeamMember.user_id == user.id
        ).first()
        
        if not membership:
            await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
            return
        
        # Check if channel exists and is accessible
        channel = db.query(Channel).filter(
            Channel.id == channel_id,
            Channel.team_id == team_id
        ).first()
        
        if not channel or (channel.is_private and membership.role != "Admin"):
            await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
            return
        
        # Update user online status
        user.is_online = True
        db.commit()
        
        # Add connection to manager
        user_info = {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "avatar": user.profile_pic_url
        }
        await manager.connect(websocket, channel_id, user_info)
        
        try:
            while True:
                data = await websocket.receive_text()
                message = json.loads(data)
                
                if message["type"] == "typing_start":
                    # User started typing
                    typing_users = manager.add_typing_user(channel_id, user.id, user.name)
                    await manager.broadcast(
                        json.dumps({
                            "type": "typing_users",
                            "users": typing_users,
                            "user_id": user.id,
                            "user_name": user.name
                        }),
                        channel_id,
                        user.id
                    )
                
                elif message["type"] == "typing_stop":
                    # User stopped typing
                    typing_users = manager.remove_typing_user(channel_id, user.id)
                    await manager.broadcast(
                        json.dumps({
                            "type": "typing_users",
                            "users": typing_users,
                            "user_id": user.id,
                            "user_name": user.name
                        }),
                        channel_id,
                        user.id
                    )
        
        except WebSocketDisconnect:
            # Handle disconnection
            manager.disconnect(channel_id, user.id)
            
            # Update user offline status if no other connections
            if not any(conn["user"]["id"] == user.id 
                      for conns in manager.active_connections.values() 
                      for conn in conns.values()):
                user.is_online = False
                db.commit()
                
            # Notify others about user going offline
            await manager.broadcast_user_status(channel_id, user.id, False)
            
    except Exception as e:
        print(f"WebSocket error: {str(e)}")
        try:
            await websocket.close()
        except:
            pass
