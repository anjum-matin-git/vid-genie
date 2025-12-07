"""
Voice Selector - Picks the best OpenAI TTS voice based on content strategy.

Maps voice tones to OpenAI's high-quality voices (Alloy, Echo, Fable, Onyx, Nova, Shimmer).
"""

import os
from typing import Optional
from dataclasses import dataclass

from utils import get_logger
from .topic_analyzer import VoiceTone

logger = get_logger("voice_selector")


@dataclass
class VoiceConfig:
    """Configuration for an OpenAI voice."""
    name: str          # Internal name
    voice_id: str      # OpenAI voice slug (alloy, echo, etc.)
    description: str
    model: str = "tts-1-hd" # High definition model


# OpenAI Voice Library
VOICE_LIBRARY = {
    VoiceTone.ENERGETIC: VoiceConfig(
        name="Onyx",
        voice_id="onyx",
        description="Deep, energetic, authoritative male",
    ),
    VoiceTone.PROFESSIONAL: VoiceConfig(
        name="Echo",
        voice_id="echo",
        description="Warm, professional, balanced male",
    ),
    VoiceTone.DRAMATIC: VoiceConfig(
        name="Onyx",
        voice_id="onyx", # Onyx is great for drama too
        description="Deep, resonant male",
    ),
    VoiceTone.FRIENDLY: VoiceConfig(
        name="Nova",
        voice_id="nova",
        description="Energetic, friendly female",
    ),
    VoiceTone.AUTHORITATIVE: VoiceConfig(
        name="Fable",
        voice_id="fable",
        description="British-ish, authoritative, news-like",
    ),
    VoiceTone.STORYTELLER: VoiceConfig(
        name="Shimmer",
        voice_id="shimmer",
        description="Clear, narrative female voice",
    ),
}


class VoiceSelector:
    """
    Selects the optimal OpenAI voice based on content strategy.
    """
    
    def __init__(self):
        logger.info("VoiceSelector initialized with OpenAI TTS library")
    
    def select_voice(
        self,
        voice_tone: VoiceTone,
        use_alternative: bool = False
    ) -> VoiceConfig:
        """
        Select the best voice for the given tone.
        """
        # Default to Onyx (Energetic) if tone not found
        voice = VOICE_LIBRARY.get(voice_tone, VOICE_LIBRARY[VoiceTone.ENERGETIC])
        logger.info(f"Selected voice: {voice.name} ({voice.voice_id}) for {voice_tone.value}")
        return voice
    
    def list_available_voices(self) -> str:
        """List all available voices."""
        output = "🎙️ Available OpenAI Voices:\n"
        for tone, voice in VOICE_LIBRARY.items():
            output += f"  • {tone.value}: {voice.name} ({voice.voice_id})\n"
        return output


def get_voice_selector() -> VoiceSelector:
    """Factory function."""
    return VoiceSelector()
