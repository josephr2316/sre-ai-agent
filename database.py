"""
Placeholder database module.

In a real system this would encapsulate persistence of incidents, alerts, and
historical metrics (e.g. PostgreSQL, BigQuery, or a time-series DB).
For this demo we keep the interface minimal so it can be swapped out later.
"""

from __future__ import annotations

from typing import List

from models import IncidentReport

_INCIDENT_STORE: List[IncidentReport] = []


def save_incident(report: IncidentReport) -> None:
    _INCIDENT_STORE.append(report)


def list_incidents() -> List[IncidentReport]:
    return list(_INCIDENT_STORE)

