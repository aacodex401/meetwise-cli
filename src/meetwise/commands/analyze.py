"""Analyze command - Extract insights from transcript using LLM."""

import typer
from rich.console import Console
from pathlib import Path
from typing import Optional

console = Console()


def analyze(
    transcript_file: Path = typer.Argument(..., help="Path to transcript file"),
    output: Optional[Path] = typer.Option(None, "-o", "--output", help="Output JSON path"),
    format: str = typer.Option("json", "-f", "--format", help="Output format (json/markdown)"),
):
    """
    [bold magenta]Analyze[/bold magenta] transcript and extract decisions, actions, blockers.
    
    Example: meetwise analyze transcript.txt -o insights.json
    """
    from meetwise.core.extractor import extract_insights
    from meetwise.utils.output import print_result
    
    if not transcript_file.exists():
        console.print(f"[red]❌ File not found: {transcript_file}[/red]")
        raise typer.Exit(1)
    
    console.print(f"[bold blue]🧠 Analyzing {transcript_file.name}...[/bold blue]")
    
    transcript = transcript_file.read_text(encoding="utf-8")
    
    with console.status("[bold green]Extracting insights..."):
        result = extract_insights(transcript)
    
    if output:
        output.write_text(result.model_dump_json(indent=2))
        console.print(f"[green]✅ Insights saved to {output}[/green]")
    else:
        print_result(result, format=format)
    
    return result
