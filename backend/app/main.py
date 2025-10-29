from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
import os
from dotenv import load_dotenv
import socketio

from .utils.database import Base, engine, get_db
from .routes import auth, teams, channels, messages, tasks, users, files

# Load environment variables
load_dotenv()

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title="Team Collaboration API",
    description="Backend API for Team Collaboration Application",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json"
)

# Configure CORS
origins = [
    "http://localhost:3000",  # React frontend
    "http://localhost:8000",  # Local development
    "https://yourdomain.com",  # Production domain
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Socket.IO server and ASGI wrapper
sio = socketio.AsyncServer(
    async_mode='asgi',
    cors_allowed_origins='*',
    allow_engineio_origins='*'
)
socket_app = socketio.ASGIApp(sio, app)

# Mount static files for uploaded content
os.makedirs("uploads", exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# Include API routers (each router already has its own /api/... prefix)
app.include_router(auth.router)
app.include_router(teams.router)
app.include_router(channels.router)
app.include_router(messages.router)
app.include_router(tasks.router)
app.include_router(users.router)
app.include_router(files.router)

# Health check endpoint
@app.get("/api/health")
async def health_check():
    return {"status": "ok", "message": "Service is running"}

# Basic Socket.IO events
@sio.event
async def connect(sid, environ, auth=None):
    print(f"Socket connected: {sid}")

@sio.event
async def disconnect(sid):
    print(f"Socket disconnected: {sid}")

@sio.event
async def join_channel(sid, data):
    channel_id = str(data.get("channel_id"))
    if channel_id:
        await sio.save_session(sid, {"channel_id": channel_id})
        await sio.enter_room(sid, channel_id)

@sio.event
async def leave_channel(sid, data):
    channel_id = str(data.get("channel_id"))
    if channel_id:
        await sio.leave_room(sid, channel_id)

@sio.event
async def typing(sid, data):
    channel_id = str(data.get("channel_id"))
    if channel_id:
        await sio.emit("user_typing", data, room=channel_id, skip_sid=sid)

@sio.event
async def send_message(sid, data):
    channel_id = str(data.get("channel_id"))
    if channel_id:
        await sio.emit("new_message", data, room=channel_id, skip_sid=sid)

# Run the application
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
