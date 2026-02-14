"""Transcribe command - Audio to text using Whisper."""

import typer
from rich.console import Console
from pathlib import Path
from typing import Optional

console = Console()


def transcribe(
    audio_file: Path = typer.Argument(..., help="Path to audio/video file"),
    output: Optional[Path] = typer.Option(None, "-o", "--output", help="Output transcript path"),
    model: str = typer.Option("medium", "-m", "--model", help="Whisper model (tiny/base/small/medium/large)"),
):
    """
    [bold cyan]Transcribe[/bold cyan] meeting audio using Whisper.
    
    Example: meetwise transcribe meeting.mp3 -o transcript.txt
    """
    from meetwise.core.whisper_engine import transcribe_audio
    
    if not audio_file.exists():
        console.print(f"[red]❌ File not found: {audio_file}[/red]")
        raise typer.Exit(1)
    
    console.print(f"[bold blue]🎙️ Transcribing {audio_file.name}...[/bold blue]")
    console.print(f"[dim]Using model: {model}[/dim]")
    
    with console.status("[bold green]Processing audio..."):
        transcript = transcribe_audio(audio_file, model=model)
    
    if output:
        output.write_text(transcript)
        console.print(f"[green]✅ Transcript saved to {output}[/green]")
    else:
        console.print("\n[bold]Transcript:[/bold]")
        console.print(transcript)
    
    return transcript
