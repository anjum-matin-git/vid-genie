"""
Subtitle Generator - OpenAI Whisper API transcription.
Delivers pixel-perfect word-level timestamps for viral subtitles.
"""

import os
import asyncio
from typing import Optional
from pathlib import Path
from dataclasses import dataclass

from utils import get_logger

logger = get_logger("subtitle_generator")


@dataclass
class Subtitles:
    """Generated subtitles result."""
    path: str
    format: str
    segment_count: int
    success: bool
    error: Optional[str] = None


class SubtitleGenerator:
    """
    Generates subtitles using OpenAI Whisper API (timestamp_granularities=['word']).
    Styled for viral YouTube Shorts (yellow, bold, word-by-word).
    """
    
    def __init__(self, api_key: str = None, output_dir: str = "output/subtitles"):
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY required")
            
        self.output_dir = output_dir
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        
        from openai import OpenAI
        self.client = OpenAI(api_key=self.api_key)
        
        logger.info("SubtitleGenerator initialized (OpenAI Whisper)")
    
    async def generate(
        self,
        audio_path: str,
        output_name: str = None
    ) -> Subtitles:
        """
        Generate subtitles from audio using OpenAI Whisper.
        """
        if not output_name:
            import time
            output_name = f"subs_{int(time.time())}"
        
        output_path = os.path.join(self.output_dir, f"{output_name}.ass")
        
        try:
            print(f"   📝 Transcribing with OpenAI Whisper...")
            
            with open(audio_path, "rb") as audio_file:
                # OpenAI Whisper API call
                # timestamp_granularities=['word'] is the magic key for viral subs
                response = await asyncio.to_thread(
                    self.client.audio.transcriptions.create,
                    file=audio_file,
                    model="whisper-1",
                    response_format="verbose_json",
                    timestamp_granularities=["word"]
                )
            
            words = response.words
            
            # Write ASS file
            self._write_ass(words, output_path)
            
            logger.info(f"Generated subtitles: {output_path} ({len(words)} words)")
            print(f"   ✅ Subtitles: {output_path}")
            
            return Subtitles(
                path=output_path,
                format="ass",
                segment_count=len(words),
                success=True
            )
            
        except Exception as e:
            error_msg = str(e)
            # Provide user-friendly error messages
            if "quota" in error_msg.lower() or "insufficient_quota" in error_msg.lower():
                error_msg = "OpenAI API quota exceeded. Please check your billing and plan limits."
            elif "rate_limit" in error_msg.lower():
                error_msg = "OpenAI API rate limit exceeded. Please try again in a moment."
            
            logger.error(f"Subtitle generation failed: {error_msg}")
            print(f"   ❌ Subtitle error: {error_msg}")
            
            return Subtitles(
                path=output_path,
                format="ass",
                segment_count=0,
                success=False,
                error=error_msg
            )

    def _write_ass(self, words: list, output_path: str):
        """Write ASS subtitle file with viral styling."""
        
        # Viral YouTube Shorts style (Impact Font, Yellow, Huge)
        header = """[Script Info]
Title: Generated Subtitles
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Impact,115,&H00FFFF,&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,5,2,2,20,20,380,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
        
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(header)
            
            for word_obj in words:
                # Whisper returns objects, use dot notation
                # raw_start = word_obj["start"] -> WRONG
                # raw_start = word_obj.start    -> CORRECT
                
                try:
                    raw_start = word_obj.start
                    raw_end = word_obj.end
                    text = word_obj.word.strip()
                except AttributeError:
                    # Fallback for dictionary access if response format varies
                    raw_start = word_obj.get("start", 0)
                    raw_end = word_obj.get("end", 0)
                    text = word_obj.get("word", "").strip()
                
                if not text: continue
                
                # Uppercase for impact
                text = text.upper()
                
                start = self._to_ass_time(raw_start)
                end = self._to_ass_time(raw_end)
                
                f.write(f"Dialogue: 0,{start},{end},Default,,0,0,0,,{text}\n")
    
    def _to_ass_time(self, seconds: float) -> str:
        """Convert seconds to ASS time format."""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = seconds % 60
        return f"{hours}:{minutes:02d}:{secs:05.2f}"


def get_subtitle_generator() -> SubtitleGenerator:
    """Factory function."""
    return SubtitleGenerator()
