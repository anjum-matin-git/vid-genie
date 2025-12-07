"""
Autonomous Video Agent - Orchestrates the entire video creation pipeline.

Uses modular components:
- TopicAnalyzer: Decides content strategy & Generation Engine
- ScriptWriter: Generates narration and prompts
- VoiceSelector: Picks best voice
- VoiceoverGenerator: Creates audio
- SubtitleGenerator: Creates captions
- VideoGenerator: Creates video clips (Veo)
- ImageGenerator: Creates images (Imagen)
- FalClient: Creates high-fidelity videos (Fal.ai)
- VideoAssembler: Combines everything
"""

import os
import math
import asyncio
from datetime import datetime
from dataclasses import dataclass
from typing import Optional

from utils import get_logger

from .viral_researcher import ViralResearcher
from .topic_analyzer import TopicAnalyzer, ContentStrategy, ContentType, GenerationEngine
from .voice_selector import VoiceConfig
from .script_writer import ScriptWriter
from .voiceover_generator import VoiceoverGenerator
from .subtitle_generator import SubtitleGenerator
from clients.veo_client import VeoClient
from clients.imagen_client import ImagenClient
from clients.fal_client import FalClient
from .video_assembler import VideoAssembler

logger = get_logger("autonomous_agent")


@dataclass
class AgentResult:
    """Result from the autonomous agent."""
    success: bool
    video_path: Optional[str]
    audio_path: Optional[str]
    subtitle_path: Optional[str]
    strategy: Optional[ContentStrategy]
    voice_used: Optional[VoiceConfig]
    duration: float
    error: Optional[str] = None


class AutonomousVideoAgent:
    """
    Autonomous agent that creates viral video content.
    """
    
    def __init__(self, output_dir: str = "output/videos"):
        self.output_dir = output_dir
        
        # Initialize components
        self.researcher = ViralResearcher()
        self.analyzer = TopicAnalyzer()
        self.writer = ScriptWriter()
        self.voiceover = VoiceoverGenerator()
        self.subtitles = SubtitleGenerator()
        self.video_gen = VeoClient(output_dir=f"{output_dir}/clips")
        self.image_gen = ImagenClient(output_dir=f"{output_dir}/clips")
        self.fal_gen = FalClient(output_dir=f"{output_dir}/clips")
        self.assembler = VideoAssembler(output_dir=output_dir)
        
        logger.info("🤖 Autonomous Video Agent initialized (Parallel Architecture)")
    
    async def create(self, topic: str, duration: int = 30, update_status_callback=None) -> AgentResult:
        """
        Create a viral short video autonomously with PARALLEL execution.
        
        Args:
            topic: Video topic/prompt
            duration: Target duration in seconds (10, 20, or 30)
            update_status_callback: Optional async callback(message: str) to update progress
        """
        start_time = datetime.now()
        output_name = f"video_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        async def update_status(msg: str):
            """Helper to update status if callback provided."""
            if update_status_callback:
                try:
                    if asyncio.iscoroutinefunction(update_status_callback):
                        await update_status_callback(msg)
                    else:
                        update_status_callback(msg)
                except Exception as e:
                    logger.warning(f"Progress callback failed: {e}")
            print(msg)
        
        print("\n" + "="*60)
        print("🤖 AUTONOMOUS VIDEO AGENT (PARALLEL MODE)")
        print("="*60)
        
        strategy = None
        voice = None
        
        try:
            # Step 1: Research & Strategy (Serial)
            await update_status("🔍 Researching viral potential...")
            research = await self.researcher.research(topic)
            strategy = await self.analyzer.analyze(topic)
            if research.best_hook: strategy.hook_suggestion = research.best_hook
            
            print(strategy) # Print the strategy including selected engine
            
            # Step 2: Script Writing (Serial)
            await update_status("✍️ Crafting the perfect script...")
            script = await self.writer.write_narration(
                topic=topic,
                duration_seconds=duration,
                mood=strategy.mood,
                voice_tone=strategy.voice_tone.value,
                hook=strategy.hook_suggestion
            )
            print(f"   Script: {script.word_count} words")
            
            # Step 3: PARALLEL GENERATION (Audio + Visuals)
            await update_status("🚀 Starting parallel generation (audio + visuals)...")
            
            # Define Tasks
            async def generate_audio_track():
                await update_status("🎙️ Synthesizing professional voiceover...")
                voiceover = await self.voiceover.generate(
                    text=script.narration,
                    voice_tone=strategy.voice_tone,
                    output_name=f"{output_name}_voice"
                )
                if not voiceover.success: raise Exception(f"Voiceover failed: {voiceover.error}")
                
                await update_status("📝 Generating synchronized subtitles...")
                subs = await self.subtitles.generate(
                    audio_path=voiceover.path,
                    output_name=f"{output_name}_subs"
                )
                return voiceover, subs

            async def generate_visual_track():
                await update_status(f"🎨 Generating {strategy.content_type.value} prompts...")
                
                # Intelligent Planning based on ESTIMATED duration from script
                planned_duration = script.estimated_duration
                
                if strategy.content_type == ContentType.VIDEO:
                    # Veo 2.0 / Minimax generate high-quality clips of ~6-7 seconds.
                    # We calculate exactly how many are needed to cover the audio.
                    # Example: 20s audio / 6s clip = 3.33 -> 4 clips.
                    
                    clip_duration_estimate = 6.0 # Be conservative (Minimax is 6s, Veo is 6-8s)
                    
                    # Exact calculation needed to cover audio
                    required_scenes = math.ceil(planned_duration / clip_duration_estimate)
                    
                    # HARD CAP to prevent runaway costs
                    # 10s -> max 2
                    # 20s -> max 4
                    # 30s -> max 5
                    if duration <= 15:
                        num_prompts = min(required_scenes, 2)
                    elif duration <= 25:
                        num_prompts = min(required_scenes, 3) # Strict cap for 20s
                    else:
                        num_prompts = min(required_scenes, 5)
                        
                    print(f"   📐 Planning: {planned_duration}s audio -> {num_prompts} scenes (~{num_prompts*6}s video)")
                else:
                    num_prompts = math.ceil(planned_duration / 4) + 1
                
                prompts = await self.writer.generate_visual_prompts(
                    narration=script.narration,
                    num_prompts=num_prompts,
                    visual_style=strategy.visual_style.value,
                    content_type=strategy.content_type.value,
                    engine=strategy.generation_engine.value
                )
                
                engine_name = strategy.generation_engine.value.upper()
                await update_status(f"🎬 Generating {len(prompts)} scenes using {engine_name}...")
                
                if strategy.content_type == ContentType.VIDEO:
                    if strategy.generation_engine == GenerationEngine.FAL:
                        return await self._generate_fal_video(prompts)
                    else:
                        return await self._generate_video(prompts)
                else:
                    # Use Imagen for images (or fallback to gradient)
                    return await self._generate_images(prompts, strategy, planned_duration)

            # EXECUTE IN PARALLEL
            audio_results, clip_paths = await asyncio.gather(
                generate_audio_track(),
                generate_visual_track()
            )
            
            voiceover, subs = audio_results
            voice = self.voiceover.voice_selector.select_voice(strategy.voice_tone)
            
            if not clip_paths:
                raise Exception("No visual clips generated")

            # Step 4: Assembly (Serial)
            await update_status("🎬 Assembling final video...")
            result = await self.assembler.assemble(
                clip_paths=clip_paths,
                audio_path=voiceover.path,
                subtitle_path=subs.path if subs.success else None,
                output_name=output_name
            )
            
            if not result.success: raise Exception(f"Assembly failed: {result.error}")
            
            elapsed = (datetime.now() - start_time).total_seconds()
            
            print("\n" + "="*60)
            print(f"✅ COMPLETED in {elapsed:.1f}s")
            print("="*60)
            
            return AgentResult(
                success=True,
                video_path=result.path,
                audio_path=voiceover.path,
                subtitle_path=subs.path,
                strategy=strategy,
                voice_used=voice,
                duration=elapsed
            )
            
        except Exception as e:
            logger.error(f"Agent failed: {e}")
            import traceback
            traceback.print_exc()
            return AgentResult(False, None, None, None, strategy, voice, 0, str(e))
    
    async def _generate_video(self, prompts: list) -> list:
        """Generate video clips with Veo."""
        results = await self.video_gen.generate_batch(prompts)
        return [r.path for r in results if r.success]
        
    async def _generate_fal_video(self, prompts: list) -> list:
        """Generate video clips with Fal.ai (FLUX + Minimax)."""
        results = await self.fal_gen.generate_batch(prompts)
        return [r.path for r in results if r.success]
    
    async def _generate_images(self, prompts: list, strategy: ContentStrategy, duration: float) -> list:
        """Generate images and create slideshow."""
        results = await self.image_gen.generate_batch(prompts, strategy.visual_style.value)
        image_paths = [r.path for r in results if r.success]
        
        if not image_paths: return []
        
        # Create temporary slideshow
        clips_dir = os.path.abspath(f"{self.output_dir}/clips")
        slideshow_path = os.path.join(clips_dir, "slideshow.mp4")
        list_file = os.path.join(clips_dir, "images.txt")
        
        duration_per_image = max(3, duration / len(image_paths))
        
        with open(list_file, "w") as f:
            for path in image_paths:
                f.write(f"file '{os.path.abspath(path)}'\n")
                f.write(f"duration {duration_per_image}\n")
            if image_paths:
                f.write(f"file '{os.path.abspath(image_paths[-1])}'\n")
                f.write("duration 5\n")
                
        import subprocess
        cmd = [
            "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", list_file,
            "-vf", "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,zoompan=z='min(zoom+0.001,1.3)':d=240:s=1080x1920",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "30", slideshow_path
        ]
        subprocess.run(cmd, capture_output=True)
        
        return [slideshow_path] if os.path.exists(slideshow_path) else []


def get_autonomous_agent() -> AutonomousVideoAgent:
    """Factory function."""
    return AutonomousVideoAgent()
