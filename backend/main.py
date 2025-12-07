"""
FastAPI Backend for Video Creator Agent.

Provides REST API for:
- User authentication (signup, login)
- Video generation
- Video management
"""

import os
import sys
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, Depends, HTTPException, status, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

# Load .env file from project root
# override=True ensures .env values replace system environment variables
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path, override=True)

# Add parent to path for agent imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from .database import init_db, get_db, User, Video
from .auth import hash_password, verify_password, create_access_token, get_current_user
from .schemas import (
    UserCreate, UserLogin, UserResponse, Token,
    VideoCreate, VideoResponse, VideoListResponse
)

# Initialize FastAPI
app = FastAPI(
    title="Video Creator Agent API",
    description="AI-powered viral video generation",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files for generated videos
output_dir = Path(__file__).parent.parent / "output"
output_dir.mkdir(exist_ok=True)
app.mount("/api/static", StaticFiles(directory=str(output_dir)), name="static")

# Initialize database on startup
@app.on_event("startup")
async def startup():
    init_db()
    
    # Debug: Check if keys are loaded (helpful for debugging)
    google_key = os.environ.get("GOOGLE_API_KEY")
    if google_key:
        print("✅ Backend started. GOOGLE_API_KEY is configured.")
    else:
        print("❌ WARNING: GOOGLE_API_KEY not found in environment.")


# ============ Auth Endpoints ============

@app.post("/api/auth/signup", response_model=Token)
async def signup(user_data: UserCreate, db: Session = Depends(get_db)):
    """Register a new user."""
    # Check if email exists
    if db.query(User).filter(User.email == user_data.email).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Check if username exists
    if db.query(User).filter(User.username == user_data.username).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already taken"
        )
    
    # Create user
    user = User(
        email=user_data.email,
        username=user_data.username,
        hashed_password=hash_password(user_data.password)
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    
    # Create token
    access_token = create_access_token(data={"sub": str(user.id)})
    
    return Token(
        access_token=access_token,
        user=UserResponse.model_validate(user)
    )


@app.post("/api/auth/login", response_model=Token)
async def login(user_data: UserLogin, db: Session = Depends(get_db)):
    """Login and get access token."""
    user = db.query(User).filter(User.email == user_data.email).first()
    
    if not user or not verify_password(user_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    access_token = create_access_token(data={"sub": str(user.id)})
    
    return Token(
        access_token=access_token,
        user=UserResponse.model_validate(user)
    )


@app.get("/api/auth/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    """Get current user info."""
    return UserResponse.model_validate(current_user)


# ============ Video Endpoints ============

@app.post("/api/videos", response_model=VideoResponse)
async def create_video(
    video_data: VideoCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new video generation job."""
    # Validate duration
    if video_data.duration not in [10, 20, 30]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Duration must be 10, 20, or 30 seconds"
        )
    
    # Create video record
    video = Video(
        user_id=current_user.id,
        prompt=video_data.prompt,
        duration=video_data.duration,
        status="pending"
    )
    db.add(video)
    db.commit()
    db.refresh(video)
    
    # Start generation in background
    background_tasks.add_task(generate_video_task, video.id)
    
    return VideoResponse.model_validate(video)


@app.get("/api/videos", response_model=VideoListResponse)
async def list_videos(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all videos for current user."""
    videos = db.query(Video).filter(
        Video.user_id == current_user.id
    ).order_by(Video.created_at.desc()).all()
    
    return VideoListResponse(
        videos=[VideoResponse.model_validate(v) for v in videos],
        total=len(videos)
    )


@app.get("/api/videos/{video_id}", response_model=VideoResponse)
async def get_video(
    video_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a specific video."""
    video = db.query(Video).filter(
        Video.id == video_id,
        Video.user_id == current_user.id
    ).first()
    
    if not video:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Video not found"
        )
    
    return VideoResponse.model_validate(video)


@app.get("/api/videos/{video_id}/download")
async def download_video(
    video_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Download a video file."""
    video = db.query(Video).filter(
        Video.id == video_id,
        Video.user_id == current_user.id
    ).first()
    
    if not video:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Video not found"
        )
    
    if not video.video_path or not os.path.exists(video.video_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Video file not found"
        )
    
    return FileResponse(
        video.video_path,
        media_type="video/mp4",
        filename=f"video_{video.id}.mp4"
    )


@app.delete("/api/videos/{video_id}")
async def delete_video(
    video_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete a video."""
    video = db.query(Video).filter(
        Video.id == video_id,
        Video.user_id == current_user.id
    ).first()
    
    if not video:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Video not found"
        )
    
    # Delete files
    for path in [video.video_path, video.audio_path, video.subtitle_path]:
        if path and os.path.exists(path):
            try:
                os.remove(path)
            except OSError:
                pass # Ignore if file deletion fails
    
    db.delete(video)
    db.commit()
    
    return {"message": "Video deleted"}


# ============ Background Task ============

async def generate_video_task(video_id: int):
    """Background task to generate video."""
    from .database import SessionLocal
    
    db = SessionLocal()
    
    try:
        video = db.query(Video).filter(Video.id == video_id).first()
        if not video:
            return
        
        # Update status
        video.status = "processing"
        video.progress_message = "Initializing agent..."
        db.commit()
        
        start_time = datetime.utcnow()
        
        # Import agent
        from agent import AutonomousVideoAgent
        
        # Determine output directory
        user_output_dir = output_dir / "videos" / f"user_{video.user_id}"
        user_output_dir.mkdir(parents=True, exist_ok=True)
        
        # Progress callback to update database
        async def update_progress(message: str):
            """Update progress message in database."""
            try:
                db.refresh(video)
                video.progress_message = message
                db.commit()
            except Exception:
                db.rollback()
        
        # Generate video with progress updates
        agent = AutonomousVideoAgent(output_dir=str(user_output_dir))
        result = await agent.create(video.prompt, duration=video.duration, update_status_callback=update_progress)
        
        # Update video record
        if result.success:
            video.status = "completed"
            
            # Make paths relative to the static mount point for frontend access
            try:
                abs_video_path = Path(result.video_path).resolve()
                # Check if path is relative to output_dir
                if output_dir.resolve() in abs_video_path.parents:
                    rel_video_path = abs_video_path.relative_to(output_dir.resolve())
                    video.video_url = f"/api/static/{rel_video_path.as_posix()}"
                else:
                    # Fallback for paths outside expected structure
                    video.video_url = f"/api/static/videos/user_{video.user_id}/{Path(result.video_path).name}"
                
                video.video_path = str(abs_video_path)
            except Exception:
                # Safe fallback
                video.video_url = f"/api/static/videos/user_{video.user_id}/{Path(result.video_path).name}"
                video.video_path = result.video_path

            video.audio_path = result.audio_path
            video.subtitle_path = result.subtitle_path
            
            # Store metadata
            video.script = result.strategy.hook_suggestion if result.strategy else None
            video.content_type = result.strategy.content_type.value if result.strategy else None
            video.voice_tone = result.strategy.voice_tone.value if result.strategy else None
            video.visual_style = result.strategy.visual_style.value if result.strategy else None
        else:
            video.status = "failed"
            video.error_message = result.error
        
        video.completed_at = datetime.utcnow()
        video.processing_time = (datetime.utcnow() - start_time).total_seconds()
        
        db.commit()
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f"❌ Background Task Failed: {e}")
        
        # Refresh session in case of rollback issues
        db.rollback()
        video = db.query(Video).filter(Video.id == video_id).first()
        if video:
            video.status = "failed"
            video.error_message = str(e)
            db.commit()
    
    finally:
        db.close()


# ============ Health Check ============

@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "version": "1.0.0"}


if __name__ == "__main__":
    import uvicorn
    # log_level="warning" hides app logs, access_log=False hides the HTTP request logs
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info", access_log=False)
