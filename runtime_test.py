from __future__ import annotations

"""
Minimal runtime test for the SRE AI Incident Response Agent.

Run with:
    python runtime_test.py

Requirements:
- A valid GEMINI_API_KEY set in dot.env or your environment.
"""

from models import IncidentAnalysisRequest
from services.incident_agent import analyze_incident


def main() -> None:
    request = IncidentAnalysisRequest(
        raw_alert="High CPU usage detected on web-01 (95% for 15 minutes).",
        context="web-01 serves user-facing traffic; last deploy 20 minutes ago.",
    )

    report = analyze_incident(request)
    print("IncidentReport Pydantic model:")
    print(report)
    print("\nIncidentReport as JSON:")
    print(report.model_dump_json(indent=2))


if __name__ == "__main__":
    main()

