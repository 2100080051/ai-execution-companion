"""Goals management routes."""

from typing import List, Optional
from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.database import get_db
from app.models import Goal, User
from app.routes.auth import get_current_user

router = APIRouter(prefix="/api/goals", tags=["goals"])


# Pydantic schemas
class GoalCreate(BaseModel):
    """Goal creation schema."""
    title: str
    description: Optional[str] = None
    goal_type: Optional[str] = None
    
    class Config:
        example = {
            "title": "Learn FastAPI",
            "description": "Master FastAPI framework for backend development",
            "goal_type": "learning"
        }


class GoalUpdate(BaseModel):
    """Goal update schema."""
    title: Optional[str] = None
    description: Optional[str] = None
    goal_type: Optional[str] = None
    status: Optional[str] = None
    
    class Config:
        example = {
            "title": "Learn FastAPI",
            "status": "in_progress"
        }


class GoalResponse(BaseModel):
    """Goal response schema."""
    id: int
    title: str
    description: Optional[str]
    goal_type: Optional[str]
    status: str
    created_at: str
    updated_at: str
    
    class Config:
        from_attributes = True


@router.get("/", response_model=List[GoalResponse])
def list_goals(
    authorization: str = None,
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
):
    """Get all goals for current user."""
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authorization header"
        )
    
    user = get_current_user(authorization, db)
    
    goals = db.query(Goal).filter(
        Goal.user_id == user.id
    ).offset(skip).limit(limit).all()
    
    return goals


@router.post("/", response_model=GoalResponse, status_code=status.HTTP_201_CREATED)
def create_goal(
    goal_data: GoalCreate,
    authorization: str = None,
    db: Session = Depends(get_db)
):
    """Create a new goal for current user."""
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authorization header"
        )
    
    user = get_current_user(authorization, db)
    
    new_goal = Goal(
        user_id=user.id,
        title=goal_data.title,
        description=goal_data.description,
        goal_type=goal_data.goal_type,
        status="active"
    )
    
    db.add(new_goal)
    db.commit()
    db.refresh(new_goal)
    
    return new_goal


@router.get("/{goal_id}", response_model=GoalResponse)
def get_goal(
    goal_id: int,
    authorization: str = None,
    db: Session = Depends(get_db)
):
    """Get specific goal by ID (user isolation enforced)."""
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authorization header"
        )
    
    user = get_current_user(authorization, db)
    
    goal = db.query(Goal).filter(
        Goal.id == goal_id,
        Goal.user_id == user.id
    ).first()
    
    if not goal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Goal not found"
        )
    
    return goal


@router.put("/{goal_id}", response_model=GoalResponse)
def update_goal(
    goal_id: int,
    goal_update: GoalUpdate,
    authorization: str = None,
    db: Session = Depends(get_db)
):
    """Update specific goal (user isolation enforced)."""
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authorization header"
        )
    
    user = get_current_user(authorization, db)
    
    goal = db.query(Goal).filter(
        Goal.id == goal_id,
        Goal.user_id == user.id
    ).first()
    
    if not goal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Goal not found"
        )
    
    # Update fields if provided
    if goal_update.title is not None:
        goal.title = goal_update.title
    if goal_update.description is not None:
        goal.description = goal_update.description
    if goal_update.goal_type is not None:
        goal.goal_type = goal_update.goal_type
    if goal_update.status is not None:
        goal.status = goal_update.status
    
    db.commit()
    db.refresh(goal)
    
    return goal


@router.delete("/{goal_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_goal(
    goal_id: int,
    authorization: str = None,
    db: Session = Depends(get_db)
):
    """Delete specific goal (user isolation enforced)."""
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authorization header"
        )
    
    user = get_current_user(authorization, db)
    
    goal = db.query(Goal).filter(
        Goal.id == goal_id,
        Goal.user_id == user.id
    ).first()
    
    if not goal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Goal not found"
        )
    
    db.delete(goal)
    db.commit()
