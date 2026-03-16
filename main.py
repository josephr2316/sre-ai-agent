from __future__ import annotations

from typing import Optional

import json

import typer
from rich.console import Console
from rich.panel import Panel

from models import IncidentAnalysisRequest
from services.incident_agent import analyze_incident

app = typer.Typer(help="SRE AI Incident Response Agent CLI")
console = Console()


@app.command("analyze")
def analyze(
    alert: str = typer.Argument(..., help="Raw alert text or summary."),
    context: Optional[str] = typer.Option(
        None,
        "--context",
        "-c",
        help="Optional extra context: runbooks, recent deploys, topology notes.",
    ),
) -> None:
    """Analyze an alert and print a structured incident report."""
    req = IncidentAnalysisRequest(raw_alert=alert, context=context)
    console.print(Panel.fit("Running AI incident analysis...", style="bold cyan"))

    report = analyze_incident(req)

    console.print(Panel.fit("Incident Report (Pydantic model)", style="bold green"))
    console.print(report)

    console.print(Panel.fit("Incident Report (JSON)", style="bold magenta"))
    console.print(
        json.dumps(
            report.model_dump(mode="json"),
            indent=2,
        )
    )


def cli() -> None:
    app()


if __name__ == "__main__":
    cli()

