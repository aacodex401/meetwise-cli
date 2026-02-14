"""End-to-end meeting intelligence pipeline."""

from pathlib import Path

from meetwise.core.whisper_engine import transcribe_audio
from meetwise.core.extractor import extract_insights
from meetwise.core.models import MeetingIntelligence, MeetingMetadata


def run_pipeline(
    audio_path: Path,
    model: str = "medium",
    llm_model: str = "gemma3:12b",
    language: str = "en",
) -> MeetingIntelligence:
    """
    Run the full meeting intelligence pipeline.
    
    Args:
        audio_path: Path to audio/video file
        model: Whisper model size
        llm_model: Ollama model for extraction
        language: Audio language
    
    Returns:
        MeetingIntelligence with all extracted insights
    """
    # Step 1: Transcribe
    transcript = transcribe_audio(audio_path, model=model, language=language)
    
    # Step 2: Extract insights
    result = extract_insights(transcript, model=llm_model)
    
    # Update metadata
    result.metadata = MeetingMetadata(
        source_file=str(audio_path),
        whisper_model=model,
        llm_model=llm_model,
    )
    result.raw_transcript = transcript
    
    return result
