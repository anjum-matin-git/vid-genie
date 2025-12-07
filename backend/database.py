"""
Database models and connection.
Uses SQLite for simplicity.
"""

import os
from datetime import datetime
from typing import Optional
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Float, ForeignKey, Text, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship

# Database URL
DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///./video_creator.db")

# Create engine
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {})

# Session
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class
Base = declarative_base()


class User(Base):
    """User model."""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    username = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    videos = relationship("Video", back_populates="user")


class Video(Base):
    """Generated video model."""
    __tablename__ = "videos"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Input
    prompt = Column(Text, nullable=False)
    duration = Column(Integer, default=30)  # 10, 20, or 30 seconds
    
    # Generated content
    title = Column(String(255))
    script = Column(Text)
    
    # Files
    video_path = Column(String(500))
    audio_path = Column(String(500))
    subtitle_path = Column(String(500))
    thumbnail_path = Column(String(500))
    
    # Strategy
    content_type = Column(String(50))  # video or images
    voice_tone = Column(String(50))
    visual_style = Column(String(50))
    
    # Status
    status = Column(String(50), default="pending")  # pending, processing, completed, failed
    progress_message = Column(String(255), default="Initializing agent...")  # REAL-TIME status message
    error_message = Column(Text)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime)
    processing_time = Column(Float)  # seconds
    
    # Relationships
    user = relationship("User", back_populates="videos")


def init_db():
    """Initialize database tables."""
    Base.metadata.create_all(bind=engine)


def get_db():
    """Get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

