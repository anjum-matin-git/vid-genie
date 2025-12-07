"""
Fal.ai Client - High-Fidelity Video Generation.

Uses a hybrid pipeline for maximum quality and prompt adherence:
1. Text-to-Image (FLUX.1): Generates the perfect initial frame (uncensored, high detail).
2. Image-to-Video (Minimax/Kling): Animates the frame into a high-quality video.
"""

import os
import asyncio
import fal_client
from dataclasses import dataclass
from typing import Optional, List
from pathlib import Path

from utils import get_logger

logger = get_logger("fal_client")

@dataclass
class FalVideo:
    """Result of Fal video generation."""
    path: str
    prompt: str
    success: bool
    duration: float = 0.0
    error: Optional[str] = None


class FalClient:
    """
    Client for Fal.ai models (FLUX + Minimax/Kling/Hunyuan).
    This pipeline allows for specific entities (celebrities, specific objects) 
    that standard safety filters often block.
    """
    
    def __init__(self, api_key: str = None, output_dir: str = "output/videos/clips"):
        self.api_key = api_key or os.environ.get("FAL_KEY")
        # Fallback to hardcoded key if not in env (from user chat)
        if not self.api_key:
             self.api_key = "c369e5b1-0b55-4ff0-8c61-8deee27e10ae:75eb41ac751ead6f14f3464e7cf55c54"
             os.environ["FAL_KEY"] = self.api_key
             
        self.output_dir = output_dir
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        
        logger.info("FalClient initialized (FLUX + Minimax)")

    async def generate(
        self,
        prompt: str,
        output_name: str = None
    ) -> FalVideo:
        """
        Generate a video clip using the hybrid pipeline.
        """
        if not output_name:
            import time
            output_name = f"fal_{int(time.time())}"
            
        output_path = os.path.join(self.output_dir, f"{output_name}.mp4")
        
        try:
            print(f"   🎨 Generating initial frame with FLUX.1 [dev]...")
            
            # Step 1: Generate Image with FLUX
            # FLUX is excellent for prompt adherence and specific entities
            image_result = await asyncio.to_thread(
                fal_client.subscribe,
                "fal-ai/flux/dev",
                arguments={
                    "prompt": prompt + ", cinematic, photorealistic, 8k, highly detailed",
                    # Fix: Fal uses 'portrait_16_9' for vertical 9:16 aspect ratio
                    "image_size": "landscape_16_9" if "wide" in prompt else "portrait_16_9",
                    "num_inference_steps": 30,
                    "guidance_scale": 3.5,
                }
            )
            
            if not image_result or 'images' not in image_result:
                raise Exception("FLUX failed to generate image")
                
            image_url = image_result['images'][0]['url']
            print(f"      ✅ Image generated. Animating with Minimax...")

            # Step 2: Animate with Minimax (Hailuo)
            # Minimax is currently SOTA for movement and stability
            video_result = await asyncio.to_thread(
                fal_client.subscribe,
                "fal-ai/minimax-video",
                arguments={
                    "prompt": prompt,
                    "image_url": image_url
                }
            )
            
            if not video_result or 'video' not in video_result:
                raise Exception("Minimax failed to animate video")
                
            video_url = video_result['video']['url']
            
            # Download video
            import httpx
            async with httpx.AsyncClient() as client:
                resp = await client.get(video_url, timeout=120.0)
                with open(output_path, "wb") as f:
                    f.write(resp.content)
            
            print(f"      ✅ Video saved: {output_path}")
            
            return FalVideo(
                path=output_path,
                prompt=prompt,
                success=True,
                duration=6.0 # Minimax usually generates 6s
            )

        except Exception as e:
            logger.error(f"Fal generation failed: {e}")
            print(f"      ❌ Fal Error: {e}")
            return FalVideo(path=output_path, prompt=prompt, success=False, error=str(e))

    async def generate_batch(
        self,
        prompts: List[str]
    ) -> List[FalVideo]:
        """Generate multiple videos in parallel."""
        # Fal handles concurrency well, but let's limit to 2 at a time to be safe/polite
        semaphore = asyncio.Semaphore(2)
        
        async def _gen_with_sem(p, i):
            async with semaphore:
                print(f"\n   🎬 Scene {i+1}/{len(prompts)} (Fal.ai)")
                return await self.generate(p, f"scene_{i+1}")

        tasks = [_gen_with_sem(p, i) for i, p in enumerate(prompts)]
        return await asyncio.gather(*tasks)

def get_fal_client(api_key: str = None) -> FalClient:
    return FalClient(api_key=api_key)
