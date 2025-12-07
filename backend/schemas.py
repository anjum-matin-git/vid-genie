"""
Pydantic schemas for request/response validation.
"""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, computed_field

# ============ Auth Schemas ============

class UserCreate(BaseModel):
    """Schema for user registration."""
    email: EmailStr
    username: str
    password: str


class UserLogin(BaseModel):
    """Schema for user login."""
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    """Schema for user response."""
    id: int
    email: str
    username: str
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class Token(BaseModel):
    """Schema for JWT token response."""
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# ============ Video Schemas ============

class VideoCreate(BaseModel):
    """Schema for creating a video."""
    prompt: str
    duration: int = 30  # 10, 20, or 30


class VideoResponse(BaseModel):
    """Schema for video response."""
    id: int
    prompt: str
    duration: int
    title: Optional[str] = None
    script: Optional[str] = None
    video_path: Optional[str] = None
    audio_path: Optional[str] = None
    subtitle_path: Optional[str] = None
    thumbnail_path: Optional[str] = None
    content_type: Optional[str] = None
    voice_tone: Optional[str] = None
    visual_style: Optional[str] = None
    status: str
    progress_message: Optional[str] = "Starting..."  # Add this field
    error_message: Optional[str] = None
    created_at: datetime
    completed_at: Optional[datetime] = None
    processing_time: Optional[float] = None
    
    class Config:
        from_attributes = True

    @computed_field
    @property
    def video_url(self) -> Optional[str]:
        """Generate URL for video file."""
        if not self.video_path:
            return None
        
        # Normalize path separators
        path = self.video_path.replace("\\", "/")
        
        # Handle absolute or relative paths containing 'output/'
        # The static mount point is '/static' which maps to the 'output' directory
        if "/output/" in path:
            # Extract part after /output/
            part = path.split("/output/")[-1]
            return f"/api/static/{part}"
        elif path.startswith("output/"):
            return f"/api/static/{path[7:]}"
            
        return None

    @computed_field
    @property
    def thumbnail_url(self) -> Optional[str]:
        """Generate URL for thumbnail file."""
        if not self.thumbnail_path:
            return None
            
        path = self.thumbnail_path.replace("\\", "/")
        
        if "/output/" in path:
            part = path.split("/output/")[-1]
            return f"/api/static/{part}"
        elif path.startswith("output/"):
            return f"/api/static/{path[7:]}"
            
        return None


class VideoListResponse(BaseModel):
    """Schema for list of videos."""
    videos: List[VideoResponse]
    total: int


# ============ Generation Schemas ============

class GenerationStatus(BaseModel):
    """Schema for generation status."""
    video_id: int
    status: str
    progress: int  # 0-100
    current_step: str
    error: Optional[str] = None
