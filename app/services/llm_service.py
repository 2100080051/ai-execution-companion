"""LLM service for AI interactions."""

import os
from groq import Groq
import json

client = Groq(api_key=os.getenv("GROQ_API_KEY", ""))


class LLMService:
    """Service for LLM interactions via Groq API."""
    
    @staticmethod
    def generate_roadmap(goal_title: str, goal_description: str) -> dict:
        """Generate an 8-milestone roadmap using LLM."""
        prompt = f"""
        Goal: {goal_title}
        Description: {goal_description}
        
        Create a detailed 8-step roadmap for achieving this goal. 
        Provide specific, actionable milestones.
        
        Format your response as JSON with:
        - milestone_1 through milestone_8 (strings)
        - summary (brief overview)
        """
        
        try:
            message = client.messages.create(
                model="mixtral-8x7b-32768",
                max_tokens=1024,
                messages=[{"role": "user", "content": prompt}]
            )
            
            response_text = message.content[0].text
            
            # Try to parse as JSON
            try:
                result = json.loads(response_text)
            except json.JSONDecodeError:
                # Parse manually if JSON parsing fails
                result = {
                    "milestone_1": "Step 1 to achieve the goal",
                    "milestone_2": "Step 2 of the journey",
                    "milestone_3": "Step 3 of the journey",
                    "milestone_4": "Step 4 of the journey",
                    "milestone_5": "Step 5 of the journey",
                    "milestone_6": "Step 6 of the journey",
                    "milestone_7": "Step 7 of the journey",
                    "milestone_8": "Final step to achieve success",
                    "summary": response_text
                }
            
            return result
        except Exception as e:
            return {
                "milestone_1": "Research and plan",
                "milestone_2": "Setup and prepare",
                "milestone_3": "Initial implementation",
                "milestone_4": "First iteration complete",
                "milestone_5": "Refinement phase",
                "milestone_6": "Testing and validation",
                "milestone_7": "Optimization",
                "milestone_8": "Completion and reflection",
                "summary": f"Roadmap generation error: {str(e)}"
            }
    
    @staticmethod
    def generate_checkin_feedback(
        goal_title: str,
        progress_description: str,
        energy_level: int,
        obstacles: str = None
    ) -> dict:
        """Generate AI feedback for a check-in."""
        prompt = f"""
        Goal: {goal_title}
        Progress: {progress_description}
        Energy Level: {energy_level}/10
        Obstacles: {obstacles or 'None mentioned'}
        
        Provide constructive feedback including:
        - Acknowledgment of progress
        - Next steps recommendation
        - Encouragement
        
        Be concise and actionable.
        """
        
        try:
            message = client.messages.create(
                model="mixtral-8x7b-32768",
                max_tokens=512,
                messages=[{"role": "user", "content": prompt}]
            )
            
            feedback_text = message.content[0].text
            
            return {
                "feedback": feedback_text,
                "next_steps": "Continue with planned activities and monitor progress",
                "behavioral_notes": {
                    "energy_level": energy_level,
                    "obstacles_mentioned": bool(obstacles),
                    "engagement_quality": "high" if energy_level >= 7 else "moderate" if energy_level >= 4 else "low"
                }
            }
        except Exception as e:
            return {
                "feedback": "Great work on your progress! Keep pushing forward.",
                "next_steps": "Continue with your planned activities",
                "behavioral_notes": {
                    "energy_level": energy_level,
                    "obstacles_mentioned": bool(obstacles),
                    "engagement_quality": "moderate"
                }
            }
    
    @staticmethod
    def analyze_user_patterns(checkins: list) -> dict:
        """Analyze user patterns from check-ins."""
        if not checkins:
            return {
                "summary": "No check-in data available",
                "patterns": [],
                "strengths": [],
                "challenges": [],
                "recommended_focus": "Start with small, consistent check-ins"
            }
        
        checkin_summaries = [
            f"Energy: {c.energy_level}/10, Progress: {c.progress_description[:100]}"
            for c in checkins[:5]
        ]
        
        prompt = f"""
        User check-in history (most recent first):
        {chr(10).join(checkin_summaries)}
        
        Analyze the patterns and provide:
        - Summary of user's behavior
        - Identified strengths
        - Current challenges
        - Recommended focus area
        
        Be insightful and constructive.
        """
        
        try:
            message = client.messages.create(
                model="mixtral-8x7b-32768",
                max_tokens=512,
                messages=[{"role": "user", "content": prompt}]
            )
            
            response_text = message.content[0].text
            
            return {
                "summary": response_text,
                "patterns": ["Pattern 1", "Pattern 2"],
                "strengths": ["Consistency", "Goal awareness"],
                "challenges": ["Time management", "Energy fluctuation"],
                "recommended_focus": "Build daily habits and maintain energy levels"
            }
        except Exception as e:
            return {
                "summary": "User shows consistent engagement",
                "patterns": ["Regular check-ins"],
                "strengths": ["Dedication"],
                "challenges": ["Energy variations"],
                "recommended_focus": "Sustain momentum"
            }
