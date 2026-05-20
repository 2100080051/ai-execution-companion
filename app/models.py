"""SQLAlchemy ORM models for AI Execution Companion."""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Float, ForeignKey, JSON, Boolean, Index
from sqlalchemy.orm import relationship
from app.database import Base


class User(Base):
    """User model for authentication and profile."""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    full_name = Column(String(255), nullable=False)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    goals = relationship("Goal", back_populates="owner", cascade="all, delete-orphan")
    checkins = relationship("CheckIn", back_populates="owner", cascade="all, delete-orphan")
    memory_summaries = relationship("MemorySummary", back_populates="owner", cascade="all, delete-orphan")
    metrics = relationship("UserMetrics", back_populates="owner", uselist=False, cascade="all, delete-orphan")
    
    __table_args__ = (
        Index('idx_user_email', 'email'),
        Index('idx_user_created', 'created_at'),
    )


class Goal(Base):
    """Goal model representing user objectives."""
    __tablename__ = "goals"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    goal_type = Column(String(50), nullable=True)
    status = Column(String(50), default="active", index=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    owner = relationship("User", back_populates="goals")
    roadmaps = relationship("Roadmap", back_populates="goal", cascade="all, delete-orphan")
    checkins = relationship("CheckIn", back_populates="goal", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index('idx_goal_user', 'user_id'),
        Index('idx_goal_status', 'status'),
        Index('idx_goal_created', 'created_at'),
    )


class Roadmap(Base):
    """Roadmap model for goal execution plans."""
    __tablename__ = "roadmaps"
    
    id = Column(Integer, primary_key=True, index=True)
    goal_id = Column(Integer, ForeignKey("goals.id"), nullable=False, index=True)
    milestone_1 = Column(Text, nullable=True)
    milestone_2 = Column(Text, nullable=True)
    milestone_3 = Column(Text, nullable=True)
    milestone_4 = Column(Text, nullable=True)
    milestone_5 = Column(Text, nullable=True)
    milestone_6 = Column(Text, nullable=True)
    milestone_7 = Column(Text, nullable=True)
    milestone_8 = Column(Text, nullable=True)
    roadmap_summary = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    goal = relationship("Goal", back_populates="roadmaps")
    
    __table_args__ = (
        Index('idx_roadmap_goal', 'goal_id'),
    )


class CheckIn(Base):
    """Check-in model for progress tracking."""
    __tablename__ = "checkins"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    goal_id = Column(Integer, ForeignKey("goals.id"), nullable=False, index=True)
    progress_description = Column(Text, nullable=True)
    energy_level = Column(Integer, nullable=True)  # 1-10 scale
    obstacles = Column(Text, nullable=True)
    next_steps = Column(Text, nullable=True)
    ai_feedback = Column(Text, nullable=True)
    behavioral_notes = Column(JSON, nullable=True)  # Stores behavioral analysis
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    owner = relationship("User", back_populates="checkins")
    goal = relationship("Goal", back_populates="checkins")
    
    __table_args__ = (
        Index('idx_checkin_user', 'user_id'),
        Index('idx_checkin_goal', 'goal_id'),
        Index('idx_checkin_created', 'created_at'),
    )


class MemorySummary(Base):
    """Memory summary model for behavioral analysis and user patterns."""
    __tablename__ = "memory_summaries"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    summary = Column(Text, nullable=True)
    patterns = Column(JSON, nullable=True)  # Stores user behavior patterns
    strengths = Column(JSON, nullable=True)  # Array of identified strengths
    challenges = Column(JSON, nullable=True)  # Array of identified challenges
    recommended_focus = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    owner = relationship("User", back_populates="memory_summaries")
    
    __table_args__ = (
        Index('idx_memory_user', 'user_id'),
        Index('idx_memory_updated', 'updated_at'),
    )


class UserMetrics(Base):
    """User metrics model for dashboard analytics."""
    __tablename__ = "user_metrics"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True, unique=True)
    total_goals = Column(Integer, default=0)
    completed_goals = Column(Integer, default=0)
    total_checkins = Column(Integer, default=0)
    average_energy_level = Column(Float, default=0.0)
    consistency_score = Column(Float, default=0.0)  # 0-100
    streak_days = Column(Integer, default=0)
    last_checkin_date = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    owner = relationship("User", back_populates="metrics", uselist=False)
    
    __table_args__ = (
        Index('idx_metrics_user', 'user_id'),
    )
