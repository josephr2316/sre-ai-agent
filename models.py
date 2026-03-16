from typing import List

from pydantic import BaseModel, Field

from constants import Severity


class IncidentReport(BaseModel):
    incident_type: str = Field(..., description="High-level type/category of the incident.")
    severity: Severity = Field(..., description="Impact severity of the incident.")
    affected_service: str = Field(..., description="Primary affected service or component.")
    probable_cause: str = Field(..., description="Likely root cause in concise form.")
    recommended_actions: List[str] = Field(
        default_factory=list, description="Ordered list of concrete remediation steps."
    )
    confidence_score: float = Field(
        ..., ge=0.0, le=1.0, description="Model confidence in this analysis (0–1)."
    )


class IncidentAnalysisRequest(BaseModel):
    raw_alert: str
    context: str | None = Field(
        default=None,
        description="Optional additional context such as runbooks, recent deployments, or topology notes.",
    )

