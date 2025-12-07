"""
Agent Module - Autonomous Video Creation System

Pipeline Architecture with 7 Steps:
1. ViralResearcher: Find trending angles
2. TopicAnalyzer: Decide content strategy
3. ScriptWriter: Generate narration
4. VoiceoverGenerator: Create audio (ElevenLabs)
5. SubtitleGenerator: Create captions (Whisper)
6. Clients (Veo/Imagen/Fal): Create visuals
7. VideoAssembler: Combine everything (FFmpeg)
"""

from .viral_researcher import (
    ViralResearcher,
    ViralResearch,
    ViralAngle,
    get_viral_researcher,
)

from .topic_analyzer import (
    TopicAnalyzer,
    ContentStrategy,
    ContentType,
    VoiceTone,
    VisualStyle,
    get_topic_analyzer,
)

from .voice_selector import (
    VoiceSelector,
    VoiceConfig,
    get_voice_selector,
)

from .script_writer import (
    ScriptWriter,
    Script,
    get_script_writer,
)

from .voiceover_generator import (
    VoiceoverGenerator,
    Voiceover,
    get_voiceover_generator,
)

from .subtitle_generator import (
    SubtitleGenerator,
    Subtitles,
    get_subtitle_generator,
)

from .video_assembler import (
    VideoAssembler,
    AssembledVideo,
    get_video_assembler,
)

from .autonomous_agent import (
    AutonomousVideoAgent,
    AgentResult,
    get_autonomous_agent,
)


__all__ = [
    # Viral Research
    "ViralResearcher",
    "ViralResearch",
    "ViralAngle",
    "get_viral_researcher",
    
    # Topic Analysis
    "TopicAnalyzer",
    "ContentStrategy",
    "ContentType",
    "VoiceTone",
    "VisualStyle",
    "get_topic_analyzer",
    
    # Voice Selection
    "VoiceSelector",
    "VoiceConfig",
    "get_voice_selector",
    
    # Script Writing
    "ScriptWriter",
    "Script",
    "get_script_writer",
    
    # Voiceover
    "VoiceoverGenerator",
    "Voiceover",
    "get_voiceover_generator",
    
    # Subtitles
    "SubtitleGenerator",
    "Subtitles",
    "get_subtitle_generator",
    
    # Assembly
    "VideoAssembler",
    "AssembledVideo",
    "get_video_assembler",
    
    # Autonomous Agent
    "AutonomousVideoAgent",
    "AgentResult",
    "get_autonomous_agent",
]
