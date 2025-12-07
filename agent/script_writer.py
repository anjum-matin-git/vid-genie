"""
Script Writer - AI-powered narration and prompt generation.
"""

import os
import re
from typing import List
from dataclasses import dataclass

import google.generativeai as genai

from utils import get_logger

logger = get_logger("script_writer")


@dataclass
class Script:
    """Generated script content."""
    narration: str
    word_count: int
    estimated_duration: float  # seconds


class ScriptWriter:
    """
    AI-powered script writer using Gemini.
    Generates narration and visual prompts.
    """
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.environ.get("GOOGLE_API_KEY")
        if not self.api_key:
            raise ValueError("GOOGLE_API_KEY required")
        
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('gemini-2.0-flash')
        
        logger.info("ScriptWriter initialized")
    
    async def write_narration(
        self,
        topic: str,
        duration_seconds: int = 30,
        mood: str = "exciting",
        voice_tone: str = "energetic",
        hook: str = None
    ) -> Script:
        """
        Generate narration script for voiceover.
        """
        # Strictly enforce word count based on duration
        # 10s -> ~20 words
        # 20s -> ~45 words
        # 30s -> ~70 words
        max_words = int(duration_seconds * 2.3) # Slightly tighter constraint (2.3 words/sec)
        
        system_prompt = f"""You are a viral content scriptwriter.
Write ONLY spoken narration - words to be said out loud.

CRITICAL DURATION CONSTRAINT:
- The video is EXACTLY {duration_seconds} seconds long.
- You must write LESS than {max_words} words.
- If you write more, the video will be cut off.
- Be concise, punchy, and fast-paced.

Rules:
- NO visual descriptions
- NO scene markers or [brackets]
- NO stage directions
- ONLY words to speak

Structure:
1. Hook (0-3s): Grab attention immediately.
2. Value (3-{duration_seconds-3}s): Deliver the core insight/story fast.
3. CTA/Ending (Last 3s): Punchy conclusion.

Style: {voice_tone}, {mood}
Target: {max_words} words MAX.
{f'Start with: {hook}' if hook else 'Start with a powerful hook'}"""

        prompt = f"Write narration for: {topic}"
        
        response = self.model.generate_content(
            f"{system_prompt}\n\n{prompt}",
            generation_config=genai.GenerationConfig(temperature=0.8)
        )
        
        narration = self._clean_narration(response.text)
        word_count = len(narration.split())
        
        logger.info(f"Generated narration: {word_count} words")
        
        return Script(
            narration=narration,
            word_count=word_count,
            estimated_duration=word_count / 2.5
        )
    
    async def generate_visual_prompts(
        self,
        narration: str,
        num_prompts: int = 4,
        visual_style: str = "cinematic",
        content_type: str = "video",
        engine: str = "veo"
    ) -> List[str]:
        """
        Convert narration to visual prompts with CONSISTENCY enforcement.
        
        Args:
            narration: The audio script
            num_prompts: Number of scenes
            visual_style: Style (cinematic, tech, etc.)
            content_type: video or images
            engine: 'veo', 'fal', or 'imagen' - adapts prompt style
        """
        base_prompt = f"""
        Task: Create {num_prompts} sequential visual descriptions for an AI video generator.
        
        Context (Audio): "{narration}"
        Style: {visual_style}
        
        CRITICAL INSTRUCTION FOR CONSISTENCY:
        1. First, define a 'MAIN SUBJECT' (e.g., 'a futuristic robot with blue eyes' or 'a minimalist golden bitcoin coin').
        2. Use this EXACT subject description in EVERY single scene prompt to ensure visual consistency.
        """
        
        # Specific instructions for different engines
        if engine == "fal":
            # FLUX/Midjourney style prompts
            engine_instruction = """
            PROMPT FORMAT FOR FLUX/FAL:
            - Focus on lighting, texture, and detail.
            - Use artistic keywords: '8k', 'photorealistic', 'volumetric lighting', 'cinematic composition'.
            - Mention specific character details if relevant (e.g. 'Tom Cruise wearing flight gear').
            - Keep it descriptive but clear.
            """
        elif engine == "veo":
            # Veo style prompts (motion focus)
            engine_instruction = """
            PROMPT FORMAT FOR VEO:
            - Focus on CAMERA MOVEMENT and ACTION.
            - Use terms like: 'drone shot', 'slow motion', 'tracking shot', 'zoom in'.
            - Describe how the subject moves.
            - Keep prompts concise and action-oriented.
            """
        else: # Imagen
            engine_instruction = """
            PROMPT FORMAT FOR IMAGEN:
            - Focus on composition and aesthetics.
            - High quality, 4k, detailed.
            """

        prompt = f"""{base_prompt}
        
        {engine_instruction}
        
        Output Format:
        1. [Scene description with MAIN SUBJECT]
        2. [Scene description with MAIN SUBJECT]
        ...
        """

        response = self.model.generate_content(
            prompt,
            generation_config=genai.GenerationConfig(temperature=0.7)
        )
        
        prompts = self._parse_prompts(response.text, num_prompts)
        logger.info(f"Generated {len(prompts)} consistent visual prompts for {engine}")
        
        return prompts
    
    def _clean_narration(self, text: str) -> str:
        """Clean up narration text."""
        # Remove scene markers
        text = re.sub(r'\[SCENE \d+\]', '', text)
        text = re.sub(r'(?i)^narration:\s*', '', text, flags=re.MULTILINE)
        text = re.sub(r'(?i)^visual:.*$', '', text, flags=re.MULTILINE)
        text = re.sub(r'\n{3,}', '\n\n', text)
        return text.strip()
    
    def _parse_prompts(self, text: str, num_prompts: int) -> List[str]:
        """Parse numbered prompts from text."""
        lines = text.strip().split("\n")
        prompts = []
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Extract prompt text
            if line[0].isdigit() or line.startswith("-"):
                prompt = line.lstrip("0123456789.-)*: ").strip()
                if prompt and len(prompt) > 30:
                    prompts.append(prompt[:500])
        
        # Fallback if parsing fails
        if len(prompts) < num_prompts:
            sentences = text.replace("\n", " ").split(". ")
            for s in sentences:
                if len(s.strip()) > 50 and len(prompts) < num_prompts:
                    prompts.append(s.strip()[:500])
        
        return prompts[:num_prompts]


def get_script_writer(api_key: str = None) -> ScriptWriter:
    """Factory function."""
    return ScriptWriter(api_key=api_key)
