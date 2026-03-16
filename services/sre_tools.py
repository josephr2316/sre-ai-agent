from __future__ import annotations

import random
from datetime import datetime, timedelta
from typing import Any, Dict, List


def get_server_metrics(server_name: str) -> Dict[str, Any]:
    now = datetime.utcnow()
    return {
        "server_name": server_name,
        "timestamp": now.isoformat() + "Z",
        "cpu_usage_percent": round(random.uniform(10, 98), 2),
        "memory_usage_percent": round(random.uniform(20, 95), 2),
        "disk_usage_percent": round(random.uniform(30, 99), 2),
        "load_average": [round(random.uniform(0.1, 8.0), 2) for _ in range(3)],
    }


def check_service_health(service_name: str) -> Dict[str, Any]:
    status = random.choices(
        ["healthy", "degraded", "unhealthy"],
        weights=[0.6, 0.25, 0.15],
        k=1,
    )[0]
    latency_ms = round(random.uniform(15, 800), 1)
    error_rate = round(random.uniform(0.0, 5.0), 2)
    return {
        "service_name": service_name,
        "status": status,
        "latency_ms_p95": latency_ms,
        "error_rate_percent": error_rate,
        "dependencies_ok": random.choice([True, False]),
    }


def get_recent_alerts() -> List[Dict[str, Any]]:
    base_time = datetime.utcnow()
    severities = ["critical", "high", "medium", "low"]
    alerts: List[Dict[str, Any]] = []
    for i in range(3):
        alerts.append(
            {
                "id": f"alert-{i+1}",
                "severity": random.choice(severities),
                "source": random.choice(["prometheus", "grafana", "uptime-checker"]),
                "title": random.choice(
                    [
                        "High CPU usage on web-01",
                        "Error rate spike in auth-service",
                        "Increased latency in payments-api",
                    ]
                ),
                "created_at": (base_time - timedelta(minutes=5 * i)).isoformat() + "Z",
            }
        )
    return alerts


def get_log_snippet(server_name: str) -> Dict[str, Any]:
    now = datetime.utcnow()
    log_lines = [
        f"{now.isoformat()}Z {server_name} nginx[2345]: 502 Bad Gateway upstream error",
        f"{now.isoformat()}Z {server_name} systemd[1]: Failed to start web.service",
        f"{now.isoformat()}Z {server_name} kernel: CPU soft lockup detected",
    ]
    return {
        "server_name": server_name,
        "from": (now - timedelta(minutes=5)).isoformat() + "Z",
        "to": now.isoformat() + "Z",
        "lines": log_lines,
    }

