"""
Viral Researcher - Finds trending content and viral angles for any topic.

Uses Gemini's knowledge to:
- Identify trending aspects of a topic
- Find viral hooks and angles
- Suggest content strategies based on what works
- Analyze competitor approaches
"""

import os
from typing import List, Optional
from dataclasses import dataclass

import google.generativeai as genai

from utils import get_logger

logger = get_logger("viral_researcher")


@dataclass
class ViralAngle:
    """A viral angle for content."""
    hook: str
    angle: str
    why_viral: str
    target_emotion: str


@dataclass
class ViralResearch:
    """Research results for viral content."""
    topic: str
    trending_aspects: List[str]
    viral_angles: List[ViralAngle]
    best_hook: str
    recommended_style: str
    target_audience: str
    content_warnings: List[str]
    competitor_insights: str


class ViralResearcher:
    """
    Researches viral potential and finds the best angles for any topic.
    Uses AI to analyze what makes content go viral.
    """
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.environ.get("GOOGLE_API_KEY")
        if not self.api_key:
            raise ValueError("GOOGLE_API_KEY required")
        
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('gemini-2.0-flash')
        
        logger.info("ViralResearcher initialized")
    
    async def research(self, topic: str) -> ViralResearch:
        """
        Research viral potential for a topic.
        
        Args:
            topic: The content topic
            
        Returns:
            ViralResearch with trending aspects and viral angles
        """
        print(f"   🔍 Researching viral potential for: {topic}")
        
        prompt = f"""You are a viral content expert who studies what makes YouTube Shorts go viral.

Analyze this topic and provide viral content strategy:

TOPIC: "{topic}"

Respond in this EXACT JSON format:
{{
    "trending_aspects": ["aspect1", "aspect2", "aspect3"],
    "viral_angles": [
        {{
            "hook": "The opening hook sentence",
            "angle": "The unique angle/perspective",
            "why_viral": "Why this will go viral",
            "target_emotion": "curiosity/shock/inspiration/humor/fear"
        }},
        {{
            "hook": "Another hook option",
            "angle": "Another angle",
            "why_viral": "Why this works",
            "target_emotion": "emotion"
        }},
        {{
            "hook": "Third hook option",
            "angle": "Third angle",
            "why_viral": "Why this works",
            "target_emotion": "emotion"
        }}
    ],
    "best_hook": "The single best opening hook for maximum virality",
    "recommended_style": "energetic/dramatic/educational/mysterious/funny",
    "target_audience": "Who will share this content",
    "content_warnings": ["Any topics to avoid or handle carefully"],
    "competitor_insights": "What successful creators do with this topic"
}}

Focus on:
1. What's CURRENTLY trending about this topic
2. Emotional triggers that make people share
3. Controversy or surprising facts
4. Pattern interrupts that stop scrolling
5. Relatable pain points or desires

Be specific and actionable. Output ONLY valid JSON."""

        try:
            response = self.model.generate_content(prompt)
            response_text = response.text.strip()
            
            # Clean up response
            if response_text.startswith("```"):
                response_text = response_text.split("```")[1]
                if response_text.startswith("json"):
                    response_text = response_text[4:]
            response_text = response_text.strip()
            
            import json
            data = json.loads(response_text)
            
            # Parse viral angles
            angles = []
            for angle_data in data.get("viral_angles", []):
                angles.append(ViralAngle(
                    hook=angle_data.get("hook", ""),
                    angle=angle_data.get("angle", ""),
                    why_viral=angle_data.get("why_viral", ""),
                    target_emotion=angle_data.get("target_emotion", "curiosity")
                ))
            
            research = ViralResearch(
                topic=topic,
                trending_aspects=data.get("trending_aspects", []),
                viral_angles=angles,
                best_hook=data.get("best_hook", ""),
                recommended_style=data.get("recommended_style", "energetic"),
                target_audience=data.get("target_audience", "general"),
                content_warnings=data.get("content_warnings", []),
                competitor_insights=data.get("competitor_insights", "")
            )
            
            logger.info(f"Researched {len(angles)} viral angles for: {topic}")
            return research
            
        except Exception as e:
            logger.error(f"Viral research failed: {e}")
            # Return defaults
            return ViralResearch(
                topic=topic,
                trending_aspects=[],
                viral_angles=[ViralAngle(
                    hook="You won't believe this!",
                    angle="Surprising facts",
                    why_viral="Curiosity gap",
                    target_emotion="curiosity"
                )],
                best_hook="You won't believe this!",
                recommended_style="energetic",
                target_audience="general audience",
                content_warnings=[],
                competitor_insights=""
            )
    
    def format_research(self, research: ViralResearch) -> str:
        """Format research for display."""
        output = f"""
🔥 VIRAL RESEARCH: "{research.topic}"
{'='*50}

📈 TRENDING ASPECTS:
{chr(10).join(f'   • {a}' for a in research.trending_aspects)}

🪝 VIRAL ANGLES:
"""
        for i, angle in enumerate(research.viral_angles, 1):
            output += f"""
   {i}. "{angle.hook}"
      Angle: {angle.angle}
      Why viral: {angle.why_viral}
      Emotion: {angle.target_emotion}
"""
        
        output += f"""
⭐ BEST HOOK: "{research.best_hook}"

🎨 RECOMMENDED STYLE: {research.recommended_style}
🎯 TARGET AUDIENCE: {research.target_audience}

💡 COMPETITOR INSIGHTS:
   {research.competitor_insights}
"""
        
        if research.content_warnings:
            output += f"""
⚠️ CONTENT WARNINGS:
{chr(10).join(f'   • {w}' for w in research.content_warnings)}
"""
        
        return output


def get_viral_researcher() -> ViralResearcher:
    """Factory function."""
    return ViralResearcher()

