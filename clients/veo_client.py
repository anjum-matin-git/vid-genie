"""
Video Generator Client - Google Veo integration for video content.
"""

import os
import asyncio
import time
from typing import Optional, List
from pathlib import Path
from dataclasses import dataclass

from utils import get_logger

logger = get_logger("veo_client")

# Rate limit delay between Veo generations (reduced for speed)
RATE_LIMIT_DELAY = 5


@dataclass
class GeneratedVideo:
    """Result of video generation."""
    path: str
    prompt: str
    success: bool
    duration: float = 0.0
    error: Optional[str] = None


class VeoClient:
    """
    Generates videos using Google Veo.
    Handles rate limiting automatically.
    """
    
    def __init__(self, api_key: str = None, output_dir: str = "output/videos/clips"):
        self.api_key = api_key or os.environ.get("GOOGLE_API_KEY")
        if not self.api_key:
            raise ValueError("GOOGLE_API_KEY required")
        
        self.output_dir = output_dir
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        
        # Initialize Google GenAI
        from google import genai
        self.client = genai.Client(api_key=self.api_key)
        
        logger.info("VeoClient initialized with Veo")
    
    async def generate(
        self,
        prompt: str,
        aspect_ratio: str = "9:16",
        output_name: str = None
    ) -> GeneratedVideo:
        """
        Generate a single video clip.
        """
        if not output_name:
            output_name = f"veo_{int(time.time())}"
        
        output_path = os.path.join(self.output_dir, f"{output_name}.mp4")
        
        try:
            from google.genai import types
            
            print(f"   🎬 Veo: {prompt[:60]}...")
            print("      ⏳ Starting generation...")
            
            config = types.GenerateVideosConfig(aspect_ratio=aspect_ratio)
            
            # Models:
            # - veo-3.1-generate-preview (Best Quality)
            # - veo-3.1-fast-generate-preview (Fastest)
            model_name = "veo-3.1-fast-generate-preview" 
            print(f"      🚀 Using Model: {model_name}")
            
            operation = self.client.models.generate_videos(
                model=model_name,
                prompt=prompt,
                config=config,
            )
            
            # Wait for completion
            start_time = time.time()
            while not operation.done:
                elapsed = int(time.time() - start_time)
                print(f"      ⏳ Generating... ({elapsed}s)    ", end="\r")
                await asyncio.sleep(5)
                operation = self.client.operations.get(operation)
            
            print()  # New line
            
            if operation.result and operation.result.generated_videos:
                video = operation.result.generated_videos[0]
                
                print("      📥 Downloading...")
                self.client.files.download(file=video.video)
                video.video.save(output_path)
                
                duration = time.time() - start_time
                logger.info(f"Generated: {output_path} ({duration:.1f}s)")
                print(f"      ✅ Saved: {output_path}")
                
                return GeneratedVideo(
                    path=output_path,
                    prompt=prompt,
                    success=True,
                    duration=duration
                )
            else:
                raise Exception("No video in response")
                
        except Exception as e:
            logger.error(f"Veo failed: {e}")
            print(f"      ❌ Error: {e}")
            
            return GeneratedVideo(
                path=output_path,
                prompt=prompt,
                success=False,
                error=str(e)
            )
    
    async def generate_batch(
        self,
        prompts: List[str],
        with_rate_limit: bool = True
    ) -> List[GeneratedVideo]:
        """
        Generate multiple video clips with rate limiting.
        """
        results = []
        
        for i, prompt in enumerate(prompts):
            print(f"\n   🎬 Scene {i+1}/{len(prompts)}")
            
            result = await self.generate(
                prompt=prompt,
                output_name=f"scene_{i+1}"
            )
            results.append(result)
            
            # Rate limit delay (skip after last)
            if with_rate_limit and i < len(prompts) - 1:
                print(f"\n   ⏰ Rate limit: waiting {RATE_LIMIT_DELAY}s...")
                await asyncio.sleep(RATE_LIMIT_DELAY)
        
        successful = sum(1 for r in results if r.success)
        print(f"\n   📊 Generated {successful}/{len(prompts)} clips")
        
        return results


def get_veo_client(api_key: str = None) -> VeoClient:
    """Factory function."""
    return VeoClient(api_key=api_key)
