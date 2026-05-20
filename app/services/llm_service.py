"""LLM service for AI interactions - supports multiple providers."""

import os
from groq import Groq
import requests
import json

# Initialize Groq client (lazy-loaded to avoid initialization issues)
_groq_client = None

def get_groq_client():
    """Get or create Groq client."""
    global _groq_client
    if _groq_client is None:
        try:
            _groq_client = Groq(api_key=os.getenv("GROQ_API_KEY", ""))
        except TypeError:
            # Handle version compatibility issues with proxies parameter
            _groq_client = Groq(api_key=os.getenv("GROQ_API_KEY", ""))
    return _groq_client

# NVIDIA/Mistral configuration
NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY", "")
NVIDIA_MODEL = os.getenv("NVIDIA_MODEL", "mistralai/mistral-large-3-675b-instruct-2512")


class LLMService:
    """Service for LLM interactions via Groq API and NVIDIA/Mistral API."""
    
    @staticmethod
    def generate_roadmap(goal_title: str, goal_description: str) -> dict:
        """Generate an 8-milestone roadmap using LLM (Groq by default)."""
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
            # Try Groq first
            message = get_groq_client().chat.completions.create(
                model="llama-3.3-70b-versatile",
                max_tokens=1024,
                messages=[{"role": "user", "content": prompt}]
            )
            
            response_text = message.choices[0].message.content
            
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
            # Fallback roadmap
            return {
                "milestone_1": "Research and plan",
                "milestone_2": "Setup and prepare",
                "milestone_3": "Initial implementation",
                "milestone_4": "First iteration complete",
                "milestone_5": "Refinement phase",
                "milestone_6": "Testing and validation",
                "milestone_7": "Optimization",
                "milestone_8": "Completion and reflection",
                "summary": f"Roadmap (LLM error: {str(e)[:50]})"
            }
    
    @staticmethod
    def generate_roadmap_nvidia(goal_title: str, goal_description: str) -> dict:
        """Generate roadmap using NVIDIA/Mistral API (alternative)."""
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
            headers = {
                "Authorization": f"Bearer {NVIDIA_API_KEY}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": NVIDIA_MODEL,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.7,
                "max_tokens": 1024
            }
            
            response = requests.post(
                "https://integrate.api.nvidia.com/v1/chat/completions",
                headers=headers,
                json=payload,
                timeout=60
            )
            
            if response.status_code == 200:
                data = response.json()
                response_text = data['choices'][0]['message']['content']
                
                try:
                    result = json.loads(response_text)
                except json.JSONDecodeError:
                    result = {
                        "milestone_1": "Research and plan",
                        "milestone_2": "Setup and prepare",
                        "milestone_3": "Initial implementation",
                        "milestone_4": "First iteration complete",
                        "milestone_5": "Refinement phase",
                        "milestone_6": "Testing and validation",
                        "milestone_7": "Optimization",
                        "milestone_8": "Completion and reflection",
                        "summary": response_text
                    }
                
                return result
            else:
                return {
                    "milestone_1": "Research and plan",
                    "milestone_2": "Setup and prepare",
                    "milestone_3": "Initial implementation",
                    "milestone_4": "First iteration complete",
                    "milestone_5": "Refinement phase",
                    "milestone_6": "Testing and validation",
                    "milestone_7": "Optimization",
                    "milestone_8": "Completion and reflection",
                    "summary": f"NVIDIA API error: {response.status_code}"
                }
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
                "summary": f"Roadmap generation error: {str(e)[:50]}"
            }
    
    @staticmethod
    def generate_checkin_feedback(
        goal_title: str,
        progress_description: str,
        energy_level: int,
        obstacles: str = None
    ) -> dict:
        """Generate AI feedback for a check-in using Groq."""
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
            message = get_groq_client().chat.completions.create(
                model="llama-3.3-70b-versatile",
                max_tokens=512,
                messages=[{"role": "user", "content": prompt}]
            )
            
            feedback_text = message.choices[0].message.content
            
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
        """Analyze user patterns from check-ins using Groq."""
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
            message = get_groq_client().chat.completions.create(
                model="llama-3.3-70b-versatile",
                max_tokens=512,
                messages=[{"role": "user", "content": prompt}]
            )
            
            response_text = message.choices[0].message.content
            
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

