"""MeetWise CLI - Main application."""

import typer
from rich.console import Console
from pathlib import Path
from typing import Optional

from meetwise.commands import transcribe, analyze

app = typer.Typer(
    name="meetwise",
    help="🎙️ AI-powered meeting intelligence extractor",
    add_completion=False,
    rich_markup_mode="rich",
)
console = Console()

# Register commands
app.command()(transcribe.transcribe)
app.command()(analyze.analyze)


@app.command()
def process(
    audio_file: Path = typer.Argument(..., help="Path to audio/video file"),
    output: Optional[Path] = typer.Option(None, "-o", "--output", help="Output JSON path"),
    model: str = typer.Option("medium", "-m", "--model", help="Whisper model size"),
    format: str = typer.Option("json", "-f", "--format", help="Output format (json/markdown)"),
):
    """
    [bold green]Full pipeline:[/bold green] Transcribe + Extract insights in one command.
    
    Example: meetwise process meeting.mp3 -o insights.json
    """
    from meetwise.core.pipeline import run_pipeline
    
    console.print(f"[bold blue]🎙️ Processing {audio_file.name}...[/bold blue]")
    
    result = run_pipeline(audio_file, model=model)
    
    if output:
        output.write_text(result.model_dump_json(indent=2))
        console.print(f"[green]✅ Saved to {output}[/green]")
    else:
        from meetwise.utils.output import print_result
        print_result(result, format=format)


@app.command()
def version():
    """Show version information."""
    from meetwise import __version__
    console.print(f"[bold]meetwise[/bold] v{__version__}")


if __name__ == "__main__":
    app()
