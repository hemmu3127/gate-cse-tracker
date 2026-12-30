import requests
import json
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict


class StudyScheduler:
    """Generate personalized study schedules using Ollama + Llama3."""
    
    def __init__(self, ollama_url: str = "http://localhost:11434/api/generate", 
                 model: str = "llama3:8b-instruct-q4_K_M"):
        self.ollama_url = ollama_url
        self.model = model
    
    def generate_weekly_schedule(self, weak_subjects: Dict[str, float], 
                                 daily_target_hours: float = 5.0) -> List[Dict]:
        """
        Generate a personalized weekly study schedule based on weak areas.
        
        Args:
            weak_subjects: Dict of {subject: accuracy_percentage}
            daily_target_hours: Target study hours per day
            
        Returns:
            List of schedule entries for the week
        """
        
        # Sort subjects by accuracy (weakest first)
        sorted_subjects = sorted(weak_subjects.items(), key=lambda x: x[1])
        weak_list = [f"{subject} ({acc:.1f}%)" for subject, acc in sorted_subjects[:5]]
        
        prompt = f"""You are a GATE CSE exam preparation expert. Generate a personalized weekly study schedule.

Weak Areas (lowest to highest accuracy): {', '.join(weak_list)}
Daily Target: {daily_target_hours} hours
Days: Monday to Sunday

Create a JSON schedule with this format ONLY (no other text):
{{
  "schedule": [
    {{"day": "Monday", "sessions": [{{"time": "09:00-11:00", "subject": "Subject", "topic": "Specific topic", "hours": 2, "priority": 1, "reason": "Weak area - needs focus"}}]}},
  ],
  "strategy": "Brief explanation of the study strategy"
}}

Key points:
- Allocate more time to weak subjects
- Balance difficulty (easy→medium→hard progression)
- Include breaks between sessions
- Prioritize subjects scoring <60%
- Total hours ≈ {daily_target_hours} per day
- Return ONLY valid JSON
"""
        
        try:
            response = requests.post(
                self.ollama_url,
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "temperature": 0.3
                },
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                response_text = result.get("response", "")
                
                # Extract JSON from response
                try:
                    # Find JSON in response
                    start = response_text.find('{')
                    end = response_text.rfind('}') + 1
                    if start != -1 and end > start:
                        json_str = response_text[start:end]
                        schedule_data = json.loads(json_str)
                        return schedule_data.get("schedule", []), schedule_data.get("strategy", "")
                except json.JSONDecodeError:
                    return [], "Failed to parse schedule"
            
            return [], f"API Error: {response.status_code}"
        
        except Exception as e:
            return [], f"Error generating schedule: {str(e)}"
    
    def generate_daily_tips(self, weak_areas: List[str], time_available: float) -> str:
        """
        Generate study tips for the day based on weak areas and available time.
        
        Args:
            weak_areas: List of weak subjects
            time_available: Hours available for study
            
        Returns:
            Study tips string
        """
        
        prompt = f"""You are a GATE CSE coaching expert. Provide concise daily study tips.

Weak Areas: {', '.join(weak_areas)}
Time Available: {time_available} hours

Generate 3-4 practical, actionable tips for today's study session. Keep it brief and motivating.
Focus on:
1. Which weak area to prioritize
2. Recommended study method
3. Quick break/refresh activity
4. Expected progress indicator"""
        
        try:
            response = requests.post(
                self.ollama_url,
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "temperature": 0.5
                },
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get("response", "No tips available")
            
            return "Failed to generate tips"
        
        except Exception as e:
            return f"Error: {str(e)}"
    
    def check_connection(self) -> tuple:
        """Check if Ollama is running and model is available."""
        try:
            response = requests.post(
                self.ollama_url,
                json={"model": self.model, "prompt": "test", "stream": False},
                timeout=5
            )
            if response.status_code == 200:
                return True, f"Connected to {self.model}"
            else:
                return False, f"Model {self.model} not found. Run: ollama pull {self.model}"
        except requests.exceptions.ConnectionError:
            return False, "Ollama is not running. Start with: ollama serve"
        except Exception as e:
            return False, f"Connection error: {str(e)}"
