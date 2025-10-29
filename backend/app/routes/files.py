from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Request
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
import os
import shutil
import uuid
from datetime import datetime
from typing import List

from ..utils.database import get_db
from ..utils.auth import get_current_user
from ..models.user import User

router = APIRouter(prefix="/api/files", tags=["files"])

# Configure upload directories
UPLOAD_BASE_DIR = "uploads"
UPLOAD_CHAT_DIR = os.path.join(UPLOAD_BASE_DIR, "chat")
os.makedirs(UPLOAD_CHAT_DIR, exist_ok=True)

# Allowed file types and their MIME types
ALLOWED_EXTENSIONS = {
    # Images
    '.jpg': 'image/jpeg',
    '.jpeg': 'image/jpeg',
    '.png': 'image/png',
    '.gif': 'image/gif',
    '.webp': 'image/webp',
    
    # Documents
    '.pdf': 'application/pdf',
    '.doc': 'application/msword',
    '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    '.xls': 'application/vnd.ms-excel',
    '.xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    '.ppt': 'application/vnd.ms-powerpoint',
    '.pptx': 'application/vnd.openxmlformats-officedocument.presentationml.presentation',
    '.txt': 'text/plain',
    
    # Archives
    '.zip': 'application/zip',
    '.rar': 'application/x-rar-compressed',
    '.7z': 'application/x-7z-compressed',
    
    # Code
    '.py': 'text/x-python',
    '.js': 'application/javascript',
    '.json': 'application/json',
    '.html': 'text/html',
    '.css': 'text/css',
    
    # Audio/Video
    '.mp3': 'audio/mpeg',
    '.wav': 'audio/wav',
    '.mp4': 'video/mp4',
    '.webm': 'video/webm',
    '.ogg': 'video/ogg'
}

# Maximum file size (10MB)
MAX_FILE_SIZE = 10 * 1024 * 1024

def get_file_extension(filename: str) -> str:
    return os.path.splitext(filename)[1].lower()

def is_allowed_file(filename: str) -> bool:
    return get_file_extension(filename) in ALLOWED_EXTENSIONS

def get_mime_type(filename: str) -> str:
    return ALLOWED_EXTENSIONS.get(get_file_extension(filename), 'application/octet-stream')

@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Check file extension
    if not is_allowed_file(file.filename):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File type not allowed"
        )
    
    # Check file size
    file.file.seek(0, 2)  # Move to the end of the file
    file_size = file.file.tell()
    file.file.seek(0)  # Reset file pointer
    
    if file_size > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File too large. Maximum size is {MAX_FILE_SIZE / (1024 * 1024)}MB"
        )
    
    # Generate unique filename
    file_extension = get_file_extension(file.filename)
    unique_filename = f"{uuid.uuid4()}{file_extension}"
    
    # Create date-based directory structure (YYYY/MM/DD)
    today = datetime.utcnow()
    date_path = os.path.join(
        str(today.year),
        f"{today.month:02d}",
        f"{today.day:02d}"
    )
    
    upload_dir = os.path.join(UPLOAD_CHAT_DIR, date_path)
    os.makedirs(upload_dir, exist_ok=True)
    
    file_path = os.path.join(upload_dir, unique_filename)
    
    # Save file
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Create a relative URL for the file
    file_url = f"/{file_path.replace(os.sep, '/')}"
    
    return {
        "file_url": file_url,
        "file_name": file.filename,
        "file_size": file_size,
        "mime_type": get_mime_type(file.filename)
    }

@router.get("/download/{file_path:path}")
async def download_file(file_path: str):
    # Prevent directory traversal attacks
    full_path = os.path.abspath(os.path.join(UPLOAD_BASE_DIR, file_path))
    if not full_path.startswith(os.path.abspath(UPLOAD_BASE_DIR)):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    if not os.path.exists(full_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )
    
    # Get the original filename from the URL if available
    filename = os.path.basename(file_path)
    
    return FileResponse(
        full_path,
        filename=filename,
        media_type=get_mime_type(filename)
    )

@router.get("/preview/{file_path:path}")
async def preview_file(file_path: str):
    # Similar to download but with content-disposition: inline for preview
    full_path = os.path.abspath(os.path.join(UPLOAD_BASE_DIR, file_path))
    if not full_path.startswith(os.path.abspath(UPLOAD_BASE_DIR)):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    if not os.path.exists(full_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )
    
    filename = os.path.basename(file_path)
    mime_type = get_mime_type(filename)
    
    # Only allow preview for certain file types
    previewable_types = [
        'image/jpeg', 'image/png', 'image/gif', 'image/webp',
        'application/pdf',
        'text/plain',
        'application/json',
        'text/html',
        'text/css',
        'application/javascript',
        'text/x-python'
    ]
    
    if mime_type not in previewable_types:
        return FileResponse(
            full_path,
            filename=filename,
            media_type=mime_type,
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )
    
    return FileResponse(
        full_path,
        filename=filename,
        media_type=mime_type,
        headers={"Content-Disposition": f"inline; filename={filename}"}
    )
