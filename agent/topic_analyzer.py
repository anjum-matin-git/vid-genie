"""
Topic Analyzer - AI-powered decision maker for content strategy.

Analyzes topics and decides:
- Video vs Image-based content
- Best voice tone
- Visual style
- Content mood
- Generation Engine (Veo vs Fal.ai)
"""

import os
from typing import Optional
from dataclasses import dataclass
from enum import Enum

import google.generativeai as genai

from utils import get_logger

logger = get_logger("topic_analyzer")


class ContentType(Enum):
    """Type of content to generate."""
    VIDEO = "video"      # Dynamic, action, stories
    IMAGES = "images"    # Educational, facts, lists


class GenerationEngine(Enum):
    """The AI engine to use for visual generation."""
    VEO = "veo"          # Standard, safe, high quality (Google)
    FAL = "fal"          # Uncensored, celebrity, specific characters (FLUX + Minimax)
    IMAGEN = "imagen"    # Static images (Google)


class VoiceTone(Enum):
    """Voice tone/style for narration."""
    ENERGETIC = "energetic"
    PROFESSIONAL = "professional"
    DRAMATIC = "dramatic"
    FRIENDLY = "friendly"
    AUTHORITATIVE = "authoritative"
    STORYTELLER = "storyteller"


class VisualStyle(Enum):
    """Visual style for content."""
    CINEMATIC = "cinematic"
    TECH = "tech"
    NATURE = "nature"
    ABSTRACT = "abstract"
    DOCUMENTARY = "documentary"
    DYNAMIC = "dynamic"


@dataclass
class ContentStrategy:
    """AI-generated content strategy for a topic."""
    topic: str
    content_type: ContentType
    generation_engine: GenerationEngine
    voice_tone: VoiceTone
    visual_style: VisualStyle
    mood: str
    hook_suggestion: str
    target_audience: str
    reasoning: str
    
    def __str__(self):
        return f"""
📊 Content Strategy for: "{self.topic}"
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📹 Content Type: {self.content_type.value.upper()}
⚙️ Engine: {self.generation_engine.value.upper()}
🎙️ Voice Tone: {self.voice_tone.value}
🎨 Visual Style: {self.visual_style.value}
😊 Mood: {self.mood}
🎯 Target Audience: {self.target_audience}
🪝 Hook: {self.hook_suggestion}
💭 Reasoning: {self.reasoning}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""


class TopicAnalyzer:
    """
    AI-powered topic analyzer using Gemini.
    Decides the best content strategy and tool selection for any topic.
    """
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.environ.get("GOOGLE_API_KEY")
        if not self.api_key:
            raise ValueError("GOOGLE_API_KEY required")
        
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('gemini-2.0-flash')
        
        logger.info("TopicAnalyzer initialized")
    
    async def analyze(self, topic: str) -> ContentStrategy:
        """
        Analyze a topic and generate content strategy.
        """
        prompt = f"""You are a viral content strategist and AI tool expert.
Analyze this topic and decide the best content strategy and WHICH AI ENGINE to use.

Topic: "{topic}"

CRITICAL DECISION: Engine Selection ("veo" vs "fal")
- Use "fal" (FLUX+Minimax) IF:
  - Topic mentions specific celebrities (e.g. Tom Cruise, Elon Musk, Taylor Swift)
  - Topic mentions copyrighted characters (e.g. Iron Man, Batman, Mario)
  - Topic requires hyper-realistic specific people
  - Topic might trigger standard safety filters (e.g. slight horror, combat)
  
- Use "veo" (Google Veo) IF:
  - Topic is generic (nature, tech, business, stock footage style)
  - Topic is abstract or educational
  - Standard safe content

Respond in this EXACT JSON format:
{{
    "content_type": "video" or "images",
    "generation_engine": "veo" or "fal" or "imagen",
    "voice_tone": "energetic" or "professional" or "dramatic" or "friendly",
    "visual_style": "cinematic" or "tech" or "nature" or "abstract",
    "mood": "one word mood",
    "hook_suggestion": "A powerful first sentence",
    "target_audience": "Who this content is for",
    "reasoning": "Why you chose this engine and style"
}}

Decision Guidelines:
1. "generation_engine":
   - If content_type is "images", automatically set to "imagen".
   - If content_type is "video", choose between "veo" and "fal" based on the criteria above.
   - Bias towards "fal" for anything involving specific human identities.

2. "content_type":
   - 95% "video" for engagement.
   - Only "images" for static lists/quotes.

Respond with ONLY the JSON."""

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
            
            # Parse engine selection
            engine_str = data.get("generation_engine", "veo").lower()
            if engine_str == "fal":
                engine = GenerationEngine.FAL
            elif engine_str == "imagen":
                engine = GenerationEngine.IMAGEN
            else:
                engine = GenerationEngine.VEO
            
            strategy = ContentStrategy(
                topic=topic,
                content_type=ContentType(data.get("content_type", "video")),
                generation_engine=engine,
                voice_tone=VoiceTone(data.get("voice_tone", "energetic")),
                visual_style=VisualStyle(data.get("visual_style", "cinematic")),
                mood=data.get("mood", "exciting"),
                hook_suggestion=data.get("hook_suggestion", ""),
                target_audience=data.get("target_audience", "general audience"),
                reasoning=data.get("reasoning", "")
            )
            
            logger.info(f"Analyzed topic: {topic} → {strategy.generation_engine.value.upper()}")
            return strategy
            
        except Exception as e:
            logger.error(f"Analysis failed: {e}, using defaults")
            return ContentStrategy(
                topic=topic,
                content_type=ContentType.VIDEO,
                generation_engine=GenerationEngine.VEO,
                voice_tone=VoiceTone.ENERGETIC,
                visual_style=VisualStyle.CINEMATIC,
                mood="exciting",
                hook_suggestion="You won't believe this!",
                target_audience="general audience",
                reasoning="Default strategy"
            )


def get_topic_analyzer() -> TopicAnalyzer:
    """Factory function."""
    return TopicAnalyzer()
