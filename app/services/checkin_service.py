"""Check-in service for progress tracking and feedback."""

from sqlalchemy.orm import Session
from app.models import CheckIn, Goal, UserMetrics
from app.services.llm_service import LLMService


class CheckInService:
    """Service for managing check-ins and progress tracking."""
    
    @staticmethod
    def create_checkin(
        db: Session,
        user_id: int,
        goal_id: int,
        progress_description: str,
        energy_level: int,
        obstacles: str = None
    ) -> CheckIn:
        """Create a check-in and generate AI feedback."""
        # Get goal info
        goal = db.query(Goal).filter(Goal.id == goal_id).first()
        
        if not goal:
            return None
        
        # Generate AI feedback using LLM
        feedback_data = LLMService.generate_checkin_feedback(
            goal.title,
            progress_description,
            energy_level,
            obstacles
        )
        
        # Create check-in record
        checkin = CheckIn(
            user_id=user_id,
            goal_id=goal_id,
            progress_description=progress_description,
            energy_level=energy_level,
            obstacles=obstacles,
            next_steps=feedback_data.get("next_steps"),
            ai_feedback=feedback_data.get("feedback"),
            behavioral_notes=feedback_data.get("behavioral_notes")
        )
        
        db.add(checkin)
        db.commit()
        db.refresh(checkin)
        
        # Update user metrics
        CheckInService.update_user_metrics(db, user_id)
        
        return checkin
    
    @staticmethod
    def get_checkins_for_goal(db: Session, goal_id: int, user_id: int, limit: int = 50) -> list:
        """Get check-ins for specific goal (user isolation)."""
        return db.query(CheckIn).filter(
            CheckIn.goal_id == goal_id,
            CheckIn.user_id == user_id
        ).order_by(CheckIn.created_at.desc()).limit(limit).all()
    
    @staticmethod
    def get_user_checkins(db: Session, user_id: int, limit: int = 100) -> list:
        """Get all check-ins for user."""
        return db.query(CheckIn).filter(
            CheckIn.user_id == user_id
        ).order_by(CheckIn.created_at.desc()).limit(limit).all()
    
    @staticmethod
    def update_user_metrics(db: Session, user_id: int) -> UserMetrics:
        """Update user metrics based on recent activity."""
        # Get or create metrics
        metrics = db.query(UserMetrics).filter(
            UserMetrics.user_id == user_id
        ).first()
        
        if not metrics:
            metrics = UserMetrics(user_id=user_id)
        
        # Calculate metrics
        goals = db.query(Goal).filter(Goal.user_id == user_id).all()
        checkins = db.query(CheckIn).filter(CheckIn.user_id == user_id).all()
        
        metrics.total_goals = len(goals)
        metrics.completed_goals = len([g for g in goals if g.status == "completed"])
        metrics.total_checkins = len(checkins)
        
        if checkins:
            avg_energy = sum([c.energy_level for c in checkins if c.energy_level]) / len([c for c in checkins if c.energy_level])
            metrics.average_energy_level = avg_energy
            metrics.last_checkin_date = checkins[0].created_at
        
        db.add(metrics)
        db.commit()
        db.refresh(metrics)
        
        return metrics
    
    @staticmethod
    def get_checkin_analytics(db: Session, user_id: int) -> dict:
        """Get analytics for user's check-ins."""
        checkins = CheckInService.get_user_checkins(db, user_id)
        
        if not checkins:
            return {
                "total_checkins": 0,
                "average_energy": 0,
                "recent_obstacles": [],
                "progress_trend": "no_data"
            }
        
        energy_levels = [c.energy_level for c in checkins if c.energy_level]
        obstacles = [c.obstacles for c in checkins if c.obstacles]
        
        return {
            "total_checkins": len(checkins),
            "average_energy": sum(energy_levels) / len(energy_levels) if energy_levels else 0,
            "recent_obstacles": obstacles[:5],
            "progress_trend": "positive" if len(energy_levels) > 0 else "no_data"
        }
