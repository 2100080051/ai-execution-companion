"""Roadmap service for generating and managing execution plans."""

from sqlalchemy.orm import Session
from app.models import Goal, Roadmap
from app.services.llm_service import LLMService


class RoadmapService:
    """Service for roadmap generation and management."""
    
    @staticmethod
    def generate_roadmap(db: Session, goal_id: int, goal_title: str, goal_description: str) -> Roadmap:
        """Generate a roadmap using LLM and save to database."""
        # Call LLM to generate milestones
        milestones = LLMService.generate_roadmap(goal_title, goal_description)
        
        # Create roadmap entry
        roadmap = Roadmap(
            goal_id=goal_id,
            milestone_1=milestones.get("milestone_1"),
            milestone_2=milestones.get("milestone_2"),
            milestone_3=milestones.get("milestone_3"),
            milestone_4=milestones.get("milestone_4"),
            milestone_5=milestones.get("milestone_5"),
            milestone_6=milestones.get("milestone_6"),
            milestone_7=milestones.get("milestone_7"),
            milestone_8=milestones.get("milestone_8"),
            roadmap_summary=milestones.get("summary")
        )
        
        db.add(roadmap)
        db.commit()
        db.refresh(roadmap)
        
        return roadmap
    
    @staticmethod
    def get_roadmap_by_goal(db: Session, goal_id: int) -> Roadmap:
        """Get roadmap for specific goal."""
        return db.query(Roadmap).filter(Roadmap.goal_id == goal_id).first()
    
    @staticmethod
    def update_roadmap(db: Session, roadmap_id: int, roadmap_data: dict) -> Roadmap:
        """Update roadmap."""
        roadmap = db.query(Roadmap).filter(Roadmap.id == roadmap_id).first()
        
        if roadmap:
            for key, value in roadmap_data.items():
                if hasattr(roadmap, key):
                    setattr(roadmap, key, value)
            
            db.commit()
            db.refresh(roadmap)
        
        return roadmap
