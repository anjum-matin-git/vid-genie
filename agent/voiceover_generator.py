"""
Voiceover Generator - OpenAI TTS integration.
"""

import os
import asyncio
from typing import Optional
from pathlib import Path
from dataclasses import dataclass

from utils import get_logger
from .voice_selector import VoiceConfig, VoiceTone, VoiceSelector

logger = get_logger("voiceover_generator")


@dataclass
class Voiceover:
    """Generated voiceover result."""
    path: str
    duration: float
    voice_name: str
    success: bool
    error: Optional[str] = None


class VoiceoverGenerator:
    """
    Generates voiceovers using OpenAI TTS-1-HD.
    """
    
    def __init__(self, api_key: str = None, output_dir: str = "output/audio"):
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY required")
            
        self.output_dir = output_dir
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        
        from openai import OpenAI
        self.client = OpenAI(api_key=self.api_key)
        self.voice_selector = VoiceSelector()
        
        logger.info("VoiceoverGenerator initialized (OpenAI)")
    
    async def generate(
        self,
        text: str,
        voice_tone: VoiceTone = VoiceTone.ENERGETIC,
        output_name: str = None
    ) -> Voiceover:
        """
        Generate voiceover from text using OpenAI.
        """
        if not output_name:
            import time
            output_name = f"voice_{int(time.time())}"
        
        output_path = os.path.join(self.output_dir, f"{output_name}.mp3")
        
        # Select voice
        voice = self.voice_selector.select_voice(voice_tone)
        print(f"   🎙️ Voice: {voice.name} (OpenAI: {voice.voice_id})")
        
        try:
            response = await asyncio.to_thread(
                self.client.audio.speech.create,
                model="tts-1-hd",
                voice=voice.voice_id,
                input=text
            )
            
            # Stream to file
            response.stream_to_file(output_path)
            
            # Get duration
            duration = await self._get_duration(output_path)
            
            logger.info(f"Generated voiceover: {output_path} ({duration:.1f}s)")
            print(f"   ✅ Audio: {output_path} ({duration:.1f}s)")
            
            return Voiceover(
                path=output_path,
                duration=duration,
                voice_name=voice.name,
                success=True
            )
            
        except Exception as e:
            error_msg = str(e)
            # Provide user-friendly error messages
            if "quota" in error_msg.lower() or "insufficient_quota" in error_msg.lower():
                error_msg = "OpenAI API quota exceeded. Please check your billing and plan limits."
            elif "rate_limit" in error_msg.lower():
                error_msg = "OpenAI API rate limit exceeded. Please try again in a moment."
            
            logger.error(f"Voiceover failed: {error_msg}")
            print(f"   ❌ Voiceover error: {error_msg}")
            
            return Voiceover(
                path=output_path,
                duration=0.0,
                voice_name=voice.name,
                success=False,
                error=error_msg
            )
    
    async def _get_duration(self, audio_path: str) -> float:
        """Get audio duration using ffprobe."""
        import subprocess
        import json
        
        try:
            cmd = [
                "ffprobe", "-v", "quiet",
                "-print_format", "json",
                "-show_format",
                audio_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            data = json.loads(result.stdout)
            return float(data["format"]["duration"])
            
        except:
            # Fallback estimate if ffprobe fails
            try:
                file_size = os.path.getsize(audio_path)
                # MP3 is roughly 16KB/s at 128kbps
                return file_size / 16000
            except:
                return 30.0


def get_voiceover_generator(api_key: str = None) -> VoiceoverGenerator:
    """Factory function."""
    return VoiceoverGenerator(api_key=api_key)
