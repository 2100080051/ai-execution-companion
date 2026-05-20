"""Memory service for behavioral analysis and user patterns."""

from sqlalchemy.orm import Session
from app.models import MemorySummary, CheckIn
from app.services.llm_service import LLMService


class MemoryService:
    """Service for user memory and behavioral analysis."""
    
    @staticmethod
    def analyze_user_patterns(db: Session, user_id: int) -> MemorySummary:
        """Analyze user patterns from recent check-ins and update memory."""
        # Get recent check-ins
        recent_checkins = db.query(CheckIn).filter(
            CheckIn.user_id == user_id
        ).order_by(CheckIn.created_at.desc()).limit(10).all()
        
        if not recent_checkins:
            return None
        
        # Call LLM to analyze patterns
        analysis = LLMService.analyze_user_patterns(recent_checkins)
        
        # Get or create memory summary
        memory = db.query(MemorySummary).filter(
            MemorySummary.user_id == user_id
        ).first()
        
        if not memory:
            memory = MemorySummary(user_id=user_id)
        
        # Update memory with analysis
        memory.summary = analysis.get("summary")
        memory.patterns = analysis.get("patterns")
        memory.strengths = analysis.get("strengths")
        memory.challenges = analysis.get("challenges")
        memory.recommended_focus = analysis.get("recommended_focus")
        
        db.add(memory)
        db.commit()
        db.refresh(memory)
        
        return memory
    
    @staticmethod
    def get_user_memory(db: Session, user_id: int) -> MemorySummary:
        """Get user's memory summary."""
        return db.query(MemorySummary).filter(
            MemorySummary.user_id == user_id
        ).first()
    
    @staticmethod
    def update_memory_summary(db: Session, user_id: int, summary_data: dict) -> MemorySummary:
        """Update memory summary."""
        memory = db.query(MemorySummary).filter(
            MemorySummary.user_id == user_id
        ).first()
        
        if not memory:
            memory = MemorySummary(user_id=user_id)
        
        for key, value in summary_data.items():
            if hasattr(memory, key):
                setattr(memory, key, value)
        
        db.add(memory)
        db.commit()
        db.refresh(memory)
        
        return memory
