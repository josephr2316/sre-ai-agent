from __future__ import annotations

from typing import List

from google import genai
from google.genai import types

from config import get_gemini_api_key


def build_genai_client() -> genai.Client:
    """Return a configured Google GenAI client."""
    api_key = get_gemini_api_key()
    return genai.Client(api_key=api_key)


def build_tools_config() -> types.GenerateContentConfig:
    """Return a GenerateContentConfig with our SRE tools declared."""
    tool = types.Tool(
        function_declarations=[
            {
                "name": "get_server_metrics",
                "description": "Fetch CPU, memory, disk, and load metrics for a given server.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "server_name": {
                            "type": "string",
                            "description": "Hostname or identifier of the server.",
                        }
                    },
                    "required": ["server_name"],
                },
            },
            {
                "name": "check_service_health",
                "description": "Check health status and latency for a service.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "service_name": {
                            "type": "string",
                            "description": "Logical name of the service.",
                        }
                    },
                    "required": ["service_name"],
                },
            },
            {
                "name": "get_recent_alerts",
                "description": "Return a summary of recent infrastructure alerts.",
                "parameters": {"type": "object", "properties": {}},
            },
            {
                "name": "get_log_snippet",
                "description": "Return a short recent log excerpt for a server.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "server_name": {
                            "type": "string",
                            "description": "Hostname or identifier of the server.",
                        }
                    },
                    "required": ["server_name"],
                },
            },
        ]
    )
    return types.GenerateContentConfig(tools=[tool])

