"""
Video Assembler - Combines clips, audio, and subtitles.
"""

import os
import subprocess
import json
from typing import List, Optional
from pathlib import Path
from dataclasses import dataclass

from utils import get_logger

logger = get_logger("video_assembler")


@dataclass
class AssembledVideo:
    """Final assembled video result."""
    path: str
    duration: float
    success: bool
    error: Optional[str] = None


class VideoAssembler:
    """
    Assembles final video from clips, audio, and subtitles.
    Handles concatenation, looping, overlay, and audio mixing.
    """
    
    def __init__(self, output_dir: str = "output/videos"):
        self.output_dir = os.path.abspath(output_dir)
        self.temp_dir = os.path.join(self.output_dir, "temp")
        
        # Create directories
        os.makedirs(self.output_dir, exist_ok=True)
        os.makedirs(self.temp_dir, exist_ok=True)
        
        self.resolution = (1080, 1920)  # 9:16 vertical
        
        logger.info(f"VideoAssembler initialized: {self.output_dir}")
    
    async def assemble(
        self,
        clip_paths: List[str],
        audio_path: str,
        subtitle_path: str = None,
        output_name: str = None
    ) -> AssembledVideo:
        """
        Assemble final video from components.
        
        Args:
            clip_paths: List of video clip paths
            audio_path: Path to audio file
            subtitle_path: Path to subtitle file (optional)
            output_name: Output filename (without extension)
            
        Returns:
            AssembledVideo with final path
        """
        if not output_name:
            import time
            output_name = f"video_{int(time.time())}"
        
        output_path = os.path.join(self.output_dir, f"{output_name}.mp4")
        
        try:
            print("   🎬 Assembling video...")
            
            # Get audio duration
            audio_duration = self._get_duration(audio_path)
            print(f"      Audio duration: {audio_duration:.1f}s")
            
            # Concatenate clips
            concat_path = os.path.join(self.temp_dir, "concat.mp4")
            await self._concatenate_clips(clip_paths, concat_path)
            
            video_duration = self._get_duration(concat_path)
            print(f"      Video duration: {video_duration:.1f}s")
            
            # INTELLIGENT ASSEMBLY LOGIC
            # We prioritize natural flow.
            # 1. If video is longer than audio, we trim the end (natural cut).
            # 2. If video is slightly shorter (e.g. < 2s), we slow down the last clip or loop just the end.
            # 3. If video is significantly shorter, we must loop or extend, but this shouldn't happen with our new planning logic.
            
            final_video_source = concat_path
            
            if video_duration < audio_duration - 0.5:
                # Short video fallback: Loop specifically to fill time
                # This is a safety net, but our agent should have generated enough clips.
                print(f"      ⚠️ Video shorter than audio ({video_duration:.1f}s < {audio_duration:.1f}s). Extending...")
                looped_path = os.path.join(self.temp_dir, "extended.mp4")
                # Stream loop -1 ensures it repeats as long as needed by the audio input in the next step
                await self._loop_video(concat_path, looped_path, audio_duration + 5) 
                final_video_source = looped_path
            
            # Add audio and subtitles + Fade Out Audio
            await self._finalize(final_video_source, audio_path, subtitle_path, output_path)
            
            final_duration = self._get_duration(output_path)
            
            logger.info(f"Assembled: {output_path} ({final_duration:.1f}s)")
            print(f"   ✅ Final video: {output_path}")
            
            return AssembledVideo(
                path=output_path,
                duration=final_duration,
                success=True
            )
            
        except Exception as e:
            logger.error(f"Assembly failed: {e}")
            print(f"   ❌ Assembly error: {e}")
            
            return AssembledVideo(
                path=output_path,
                duration=0.0,
                success=False,
                error=str(e)
            )
    
    async def _concatenate_clips(self, clip_paths: List[str], output_path: str):
        """Concatenate video clips."""
        # Ensure temp dir exists
        os.makedirs(self.temp_dir, exist_ok=True)
        
        list_file = os.path.join(self.temp_dir, "clips.txt")
        
        with open(list_file, "w") as f:
            for path in clip_paths:
                abs_path = os.path.abspath(path)
                if os.path.exists(abs_path):
                    f.write(f"file '{abs_path}'\n")
                else:
                    logger.warning(f"Clip not found: {abs_path}")
        
        cmd = [
            "ffmpeg", "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", list_file,
            "-c:v", "libx264",
            "-c:a", "aac",
            output_path
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            logger.error(f"FFmpeg concat error: {result.stderr}")
    
    async def _loop_video(self, input_path: str, output_path: str, target_duration: float):
        """Loop video to target duration."""
        cmd = [
            "ffmpeg", "-y",
            "-stream_loop", "-1",
            "-i", input_path,
            "-t", str(target_duration),
            "-c:v", "libx264",
            "-c:a", "aac",
            output_path
        ]
        
        subprocess.run(cmd, capture_output=True)
    
    async def _finalize(
        self,
        video_path: str,
        audio_path: str,
        subtitle_path: str,
        output_path: str
    ):
        """Add audio and subtitles to video with audio fade out."""
        
        # Get exact audio duration for fade out calculation
        audio_duration = self._get_duration(audio_path)
        fade_out_start = max(0, audio_duration - 2) # Start fading 2 seconds before end
        
        # Audio filter: Fade out over last 2 seconds
        af_filter = f"afade=t=out:st={fade_out_start}:d=2"
        
        if subtitle_path and os.path.exists(subtitle_path):
            # With subtitles
            subtitle_abs = os.path.abspath(subtitle_path).replace("\\", "/").replace(":", "\\:")
            
            cmd = [
                "ffmpeg", "-y",
                "-i", video_path,
                "-i", audio_path,
                "-filter_complex",
                f"[0:v]ass='{subtitle_abs}'[v];[1:a]{af_filter}[a]",
                "-map", "[v]",
                "-map", "[a]",
                "-c:v", "libx264",
                "-c:a", "aac",
                "-shortest",  # Cut to the shortest stream (audio)
                output_path
            ]
        else:
            # Without subtitles
            cmd = [
                "ffmpeg", "-y",
                "-i", video_path,
                "-i", audio_path,
                "-af", af_filter,
                "-c:v", "libx264",
                "-c:a", "aac",
                "-shortest",
                output_path
            ]
        
        subprocess.run(cmd, capture_output=True)
    
    def _get_duration(self, path: str) -> float:
        """Get media duration."""
        try:
            cmd = [
                "ffprobe", "-v", "quiet",
                "-print_format", "json",
                "-show_format",
                path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            data = json.loads(result.stdout)
            return float(data["format"]["duration"])
            
        except:
            return 0.0


def get_video_assembler() -> VideoAssembler:
    """Factory function."""
    return VideoAssembler()
