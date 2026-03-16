from __future__ import annotations

import json
from typing import Any, Dict, List

from constants import GEMINI_MODEL_NAME
from models import IncidentAnalysisRequest, IncidentReport
from prompts import INCIDENT_REPORT_JSON_INSTRUCTIONS, INCIDENT_SYSTEM_PROMPT
from services.genai import build_genai_client, build_tools_config
from services import sre_tools


def _execute_tool_call(name: str, args: Dict[str, Any]) -> Dict[str, Any]:
    if name == "get_server_metrics":
        return sre_tools.get_server_metrics(**args)
    if name == "check_service_health":
        return sre_tools.check_service_health(**args)
    if name == "get_recent_alerts":
        return {"alerts": sre_tools.get_recent_alerts()}
    if name == "get_log_snippet":
        return sre_tools.get_log_snippet(**args)
    raise ValueError(f"Unknown tool '{name}' requested by model.")


def _extract_tool_calls(response: Any) -> List[Dict[str, Any]]:
    calls: List[Dict[str, Any]] = []
    for candidate in response.candidates or []:
        for part in candidate.content.parts:
            if getattr(part, "function_call", None):
                fn = part.function_call
                calls.append({"name": fn.name, "args": dict(fn.args or {})})
    return calls


def analyze_incident(request: IncidentAnalysisRequest) -> IncidentReport:
    client = build_genai_client()

    initial_prompt = (
        INCIDENT_SYSTEM_PROMPT
        + "\n\nAlert to analyze:\n"
        f"{request.raw_alert}\n\n"
        "Additional context (may be empty):\n"
        f"{request.context or 'N/A'}\n"
    )

    # First call: let the model decide which tools to call.
    tools_config = build_tools_config()
    response = client.models.generate_content(
        model=GEMINI_MODEL_NAME,
        contents=initial_prompt,
        config=tools_config,
    )

    tool_calls = _extract_tool_calls(response)
    tool_results: List[Dict[str, Any]] = []

    for call in tool_calls:
        result_payload = _execute_tool_call(call["name"], call["args"])
        tool_results.append({"name": call["name"], "result": result_payload})

    # Second call: give the model the alert and tool results and ask for final JSON.
    enriched_prompt = (
        INCIDENT_SYSTEM_PROMPT
        + "\n\nAlert to analyze:\n"
        f"{request.raw_alert}\n\n"
        "Additional context (may be empty):\n"
        f"{request.context or 'N/A'}\n\n"
        "Tool outputs (JSON):\n"
        f"{json.dumps(tool_results, indent=2)}\n\n"
        + INCIDENT_REPORT_JSON_INSTRUCTIONS
    )

    final_response = client.models.generate_content(
        model=GEMINI_MODEL_NAME,
        contents=enriched_prompt,
    )
    raw_text = final_response.text or "{}"

    try:
        payload = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"Model returned invalid JSON: {exc}\nContent: {raw_text}") from exc

    return IncidentReport.model_validate(payload)

