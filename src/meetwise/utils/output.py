"""Output formatting utilities."""

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.markdown import Markdown

from meetwise.core.models import MeetingIntelligence

console = Console()


def print_result(result: MeetingIntelligence, format: str = "json") -> None:
    """Print extraction result in specified format."""
    if format == "json":
        console.print_json(result.model_dump_json(indent=2))
    elif format == "markdown":
        print_markdown(result)
    else:
        print_pretty(result)


def print_pretty(result: MeetingIntelligence) -> None:
    """Print result in pretty format with tables."""
    
    # Summary panel
    summary = result.summary
    console.print(Panel(
        f"[bold]📊 Summary[/bold]\n"
        f"Decisions: {summary.total_decisions} | "
        f"Actions: {summary.total_actions} | "
        f"Blockers: {summary.total_blockers} | "
        f"Questions: {summary.total_questions}\n"
        f"[green]High confidence: {summary.high_confidence_count}[/green] | "
        f"[yellow]Needs review: {summary.needs_review_count}[/yellow]",
        title="Meeting Intelligence"
    ))
    
    # Decisions table
    if result.decisions:
        table = Table(title="✅ Decisions", show_header=True)
        table.add_column("Decision", style="cyan")
        table.add_column("By", style="dim")
        table.add_column("Conf", justify="right")
        for d in result.decisions:
            conf_color = "green" if d.confidence >= 0.8 else "yellow" if d.confidence >= 0.6 else "red"
            table.add_row(d.decision, d.mentioned_by, f"[{conf_color}]{d.confidence:.0%}[/]")
        console.print(table)
    
    # Action items table
    if result.action_items:
        table = Table(title="📋 Action Items", show_header=True)
        table.add_column("Action", style="cyan")
        table.add_column("Owner", style="green")
        table.add_column("Due", style="dim")
        table.add_column("Priority")
        table.add_column("Conf", justify="right")
        for a in result.action_items:
            priority_color = {"high": "red", "medium": "yellow", "low": "dim"}.get(a.priority, "white")
            conf_color = "green" if a.confidence >= 0.8 else "yellow" if a.confidence >= 0.6 else "red"
            table.add_row(
                a.action, 
                a.owner, 
                a.due_date or "-",
                f"[{priority_color}]{a.priority}[/]",
                f"[{conf_color}]{a.confidence:.0%}[/]"
            )
        console.print(table)
    
    # Blockers table
    if result.blockers:
        table = Table(title="🚧 Blockers", show_header=True)
        table.add_column("Blocker", style="red")
        table.add_column("Affects", style="dim")
        table.add_column("Severity")
        table.add_column("Conf", justify="right")
        for b in result.blockers:
            sev_color = {"high": "red", "medium": "yellow", "low": "dim"}.get(b.severity, "white")
            conf_color = "green" if b.confidence >= 0.8 else "yellow" if b.confidence >= 0.6 else "red"
            table.add_row(
                b.blocker,
                b.affects or "-",
                f"[{sev_color}]{b.severity}[/]",
                f"[{conf_color}]{b.confidence:.0%}[/]"
            )
        console.print(table)
    
    # Questions table
    if result.open_questions:
        table = Table(title="❓ Open Questions", show_header=True)
        table.add_column("Question", style="magenta")
        table.add_column("For", style="dim")
        table.add_column("Answered")
        table.add_column("Conf", justify="right")
        for q in result.open_questions:
            conf_color = "green" if q.confidence >= 0.8 else "yellow" if q.confidence >= 0.6 else "red"
            table.add_row(
                q.question,
                q.directed_to,
                "✅" if q.answered else "❌",
                f"[{conf_color}]{q.confidence:.0%}[/]"
            )
        console.print(table)


def print_markdown(result: MeetingIntelligence) -> None:
    """Print result in Markdown format."""
    md = ["# Meeting Intelligence Report\n"]
    md.append(f"**Processed:** {result.metadata.processed_at}\n")
    
    if result.decisions:
        md.append("\n## ✅ Decisions\n")
        for d in result.decisions:
            md.append(f"- **{d.decision}** (by {d.mentioned_by}, {d.confidence:.0%} conf)")
            if d.context:
                md.append(f"  - Context: {d.context}")
    
    if result.action_items:
        md.append("\n## 📋 Action Items\n")
        for a in result.action_items:
            due = f" (due: {a.due_date})" if a.due_date else ""
            md.append(f"- [ ] **{a.action}** → {a.owner}{due} [{a.priority}]")
    
    if result.blockers:
        md.append("\n## 🚧 Blockers\n")
        for b in result.blockers:
            md.append(f"- **{b.blocker}** [{b.severity}]")
            if b.affects:
                md.append(f"  - Affects: {b.affects}")
    
    if result.open_questions:
        md.append("\n## ❓ Open Questions\n")
        for q in result.open_questions:
            status = "✅ Answered" if q.answered else "❓ Open"
            md.append(f"- {q.question} (for {q.directed_to}) - {status}")
    
    console.print(Markdown("\n".join(md)))
