"""Check-in management routes."""

from typing import List, Optional
from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.database import get_db
from app.models import CheckIn, Goal
from app.routes.auth import get_current_user
from app.services.checkin_service import CheckInService

router = APIRouter(prefix="/api/checkins", tags=["checkins"])


# Pydantic schemas
class CheckInCreate(BaseModel):
    """Check-in creation schema."""
    goal_id: int
    progress_description: str
    energy_level: int
    obstacles: Optional[str] = None
    
    class Config:
        example = {
            "goal_id": 1,
            "progress_description": "Completed first 3 chapters of FastAPI docs",
            "energy_level": 8,
            "obstacles": "Time constraints due to work"
        }


class CheckInResponse(BaseModel):
    """Check-in response schema."""
    id: int
    goal_id: int
    progress_description: str
    energy_level: int
    obstacles: Optional[str]
    ai_feedback: Optional[str]
    next_steps: Optional[str]
    created_at: str
    
    class Config:
        from_attributes = True


class CheckInAnalytics(BaseModel):
    """Check-in analytics schema."""
    total_checkins: int
    average_energy: float
    recent_obstacles: List[str]
    progress_trend: str


@router.post("/", response_model=CheckInResponse, status_code=status.HTTP_201_CREATED)
def create_checkin(
    checkin_data: CheckInCreate,
    authorization: str = None,
    db: Session = Depends(get_db)
):
    """Create a new check-in and generate AI feedback."""
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authorization header"
        )
    
    user = get_current_user(authorization, db)
    
    # Verify goal belongs to user
    goal = db.query(Goal).filter(
        Goal.id == checkin_data.goal_id,
        Goal.user_id == user.id
    ).first()
    
    if not goal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Goal not found"
        )
    
    # Create check-in with AI feedback
    checkin = CheckInService.create_checkin(
        db,
        user.id,
        checkin_data.goal_id,
        checkin_data.progress_description,
        checkin_data.energy_level,
        checkin_data.obstacles
    )
    
    if not checkin:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to create check-in"
        )
    
    return checkin


@router.get("/goal/{goal_id}", response_model=List[CheckInResponse])
def get_goal_checkins(
    goal_id: int,
    authorization: str = None,
    db: Session = Depends(get_db),
    limit: int = 50
):
    """Get all check-ins for a specific goal."""
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authorization header"
        )
    
    user = get_current_user(authorization, db)
    
    # Verify goal belongs to user
    goal = db.query(Goal).filter(
        Goal.id == goal_id,
        Goal.user_id == user.id
    ).first()
    
    if not goal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Goal not found"
        )
    
    checkins = CheckInService.get_checkins_for_goal(db, goal_id, user.id, limit)
    
    return checkins


@router.get("/", response_model=List[CheckInResponse])
def list_checkins(
    authorization: str = None,
    db: Session = Depends(get_db),
    limit: int = 100
):
    """Get all check-ins for current user."""
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authorization header"
        )
    
    user = get_current_user(authorization, db)
    
    checkins = CheckInService.get_user_checkins(db, user.id, limit)
    
    return checkins


@router.get("/analytics/summary", response_model=CheckInAnalytics)
def get_analytics(
    authorization: str = None,
    db: Session = Depends(get_db)
):
    """Get check-in analytics for current user."""
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authorization header"
        )
    
    user = get_current_user(authorization, db)
    
    analytics = CheckInService.get_checkin_analytics(db, user.id)
    
    return CheckInAnalytics(**analytics)


@router.get("/{checkin_id}", response_model=CheckInResponse)
def get_checkin(
    checkin_id: int,
    authorization: str = None,
    db: Session = Depends(get_db)
):
    """Get specific check-in (user isolation enforced)."""
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authorization header"
        )
    
    user = get_current_user(authorization, db)
    
    checkin = db.query(CheckIn).filter(
        CheckIn.id == checkin_id,
        CheckIn.user_id == user.id
    ).first()
    
    if not checkin:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Check-in not found"
        )
    
    return checkin
