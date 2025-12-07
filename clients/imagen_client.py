"""
Imagen Client - Google Imagen 3 integration for image-based content.
"""

import os
from typing import Optional, List
from pathlib import Path
from dataclasses import dataclass

from utils import get_logger

logger = get_logger("imagen_client")


@dataclass
class GeneratedImage:
    """Result of image generation."""
    path: str
    prompt: str
    success: bool
    error: Optional[str] = None


class ImagenClient:
    """
    Generates images using Google Imagen 3.
    Falls back to gradients if Imagen fails.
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
        
        logger.info("ImagenClient initialized with Imagen 3")
    
    async def generate(
        self,
        prompt: str,
        style: str = "cinematic",
        output_name: str = None
    ) -> GeneratedImage:
        """
        Generate a single image.
        """
        if not output_name:
            import time
            output_name = f"image_{int(time.time())}"
        
        output_path = os.path.join(self.output_dir, f"{output_name}.png")
        
        try:
            from google.genai import types
            
            # Enhance prompt for better results
            enhanced_prompt = (
                f"{prompt}. Style: {style}, high quality, "
                f"vertical 9:16 aspect ratio, vibrant colors, professional"
            )
            
            print(f"      🎨 Imagen: {prompt[:50]}...")
            
            response = self.client.models.generate_images(
                model="imagen-3.0-generate-002",
                prompt=enhanced_prompt,
                config=types.GenerateImagesConfig(
                    number_of_images=1,
                    aspect_ratio="9:16",
                    safety_filter_level="BLOCK_MEDIUM_AND_ABOVE",
                )
            )
            
            if response.generated_images:
                image = response.generated_images[0]
                image.image.save(output_path)
                logger.info(f"Generated: {output_path}")
                
                return GeneratedImage(
                    path=output_path,
                    prompt=prompt,
                    success=True
                )
            else:
                raise Exception("No image in response")
                
        except Exception as e:
            logger.error(f"Imagen failed: {e}")
            print(f"      ⚠️ Imagen failed, using fallback")
            
            # Create fallback
            await self._create_fallback(output_path, style)
            
            return GeneratedImage(
                path=output_path,
                prompt=prompt,
                success=True,
                error=str(e)
            )
    
    async def generate_batch(
        self,
        prompts: List[str],
        style: str = "cinematic"
    ) -> List[GeneratedImage]:
        """Generate multiple images."""
        results = []
        
        for i, prompt in enumerate(prompts):
            result = await self.generate(
                prompt=prompt,
                style=style,
                output_name=f"image_{i+1}"
            )
            results.append(result)
            
            if result.success:
                print(f"      ✅ Image {i+1}/{len(prompts)} complete")
            else:
                print(f"      ⚠️ Image {i+1}/{len(prompts)} fallback")
        
        return results
    
    async def _create_fallback(self, path: str, style: str):
        """Create gradient fallback image."""
        try:
            from PIL import Image, ImageDraw
            
            colors = {
                "tech": [(20, 30, 80), (60, 100, 200)],
                "nature": [(30, 80, 30), (100, 180, 100)],
                "cinematic": [(30, 30, 30), (80, 60, 100)],
                "abstract": [(100, 50, 150), (200, 100, 50)],
                "documentary": [(40, 40, 50), (100, 100, 120)],
                "dynamic": [(150, 50, 50), (50, 50, 150)],
            }
            
            c1, c2 = colors.get(style, colors["cinematic"])
            img = Image.new("RGB", (1080, 1920))
            draw = ImageDraw.Draw(img)
            
            for y in range(1920):
                r = int(c1[0] + (c2[0] - c1[0]) * y / 1920)
                g = int(c1[1] + (c2[1] - c1[1]) * y / 1920)
                b = int(c1[2] + (c2[2] - c1[2]) * y / 1920)
                draw.line([(0, y), (1080, y)], fill=(r, g, b))
            
            img.save(path)
            
        except ImportError:
            import subprocess
            subprocess.run([
                "ffmpeg", "-y", "-f", "lavfi",
                "-i", "color=c=0x1a1a2e:s=1080x1920:d=1",
                "-frames:v", "1", path
            ], capture_output=True)


def get_imagen_client(api_key: str = None) -> ImagenClient:
    """Factory function."""
    return ImagenClient(api_key=api_key)
