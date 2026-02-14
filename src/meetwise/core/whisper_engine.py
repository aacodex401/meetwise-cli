"""Whisper integration for audio transcription."""

import subprocess
import tempfile
from pathlib import Path
from typing import Optional

# Whisper.cpp paths (Windows)
WHISPER_CLI = Path(r"C:\tools\whisper.cpp\Release\whisper-cli.exe")
WHISPER_MODELS = Path(r"C:\tools\whisper.cpp\models")

MODEL_MAP = {
    "tiny": "ggml-tiny.bin",
    "base": "ggml-base.bin",
    "small": "ggml-small.bin",
    "medium": "ggml-medium.bin",
    "large": "ggml-large-v3.bin",
}


def get_model_path(model: str) -> Path:
    """Get the path to a Whisper model."""
    model_file = MODEL_MAP.get(model, f"ggml-{model}.bin")
    model_path = WHISPER_MODELS / model_file
    
    if not model_path.exists():
        raise FileNotFoundError(f"Model not found: {model_path}")
    
    return model_path


def transcribe_audio(
    audio_path: Path,
    model: str = "medium",
    language: str = "en",
) -> str:
    """
    Transcribe audio using whisper.cpp CLI.
    
    Args:
        audio_path: Path to audio file (mp3, wav, m4a, etc.)
        model: Whisper model size (tiny/base/small/medium/large)
        language: Language code (en, pt, etc.)
    
    Returns:
        Transcribed text
    """
    if not WHISPER_CLI.exists():
        raise FileNotFoundError(f"Whisper CLI not found: {WHISPER_CLI}")
    
    model_path = get_model_path(model)
    
    # Create temp file for output
    with tempfile.TemporaryDirectory() as tmpdir:
        output_base = Path(tmpdir) / "transcript"
        
        # Build command
        cmd = [
            str(WHISPER_CLI),
            "-m", str(model_path),
            "-f", str(audio_path),
            "-l", language,
            "--output-txt",
            "--output-file", str(output_base),
            "--no-prints",  # Suppress progress
        ]
        
        # Run whisper
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=3600,  # 1 hour timeout
        )
        
        if result.returncode != 0:
            raise RuntimeError(f"Whisper failed: {result.stderr}")
        
        # Read output
        output_file = Path(f"{output_base}.txt")
        if not output_file.exists():
            raise RuntimeError("Whisper did not produce output")
        
        return output_file.read_text(encoding="utf-8").strip()


def check_whisper_available() -> bool:
    """Check if whisper.cpp is available."""
    return WHISPER_CLI.exists()
