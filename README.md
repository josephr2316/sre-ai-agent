## SRE AI Incident Response Agent

An educational, production-style GenAI project that simulates an SRE incident analysis pipeline using **Gemini**, **Pydantic**, and **tool calling**.

The agent takes raw alerts/log descriptions, optionally calls simulated SRE tools (metrics, health checks, logs), and produces a **structured incident report**.

### Architecture Overview

Project layout:

- `config.py`: Environment and configuration helpers (loads `dot.env`, Gemini API key).
- `constants.py`: Shared constants and enums (e.g. severity, model name).
- `database.py`: Simple in-memory persistence layer for incident reports (swappable).
- `main.py`: CLI entrypoint (Typer-based) for running the incident analysis.
- `models.py`: Pydantic models, including the `IncidentReport` schema.
- `prompts.py`: System prompt and JSON-output instructions for the agent.
- `pyproject.toml`: Project metadata and dependencies.
- `README.md`: This file.
- `dot.env`: Local environment variables (Gemini API key).
- `services/`:
  - `genai.py`: Gemini client setup and tool definitions using the modern `google-genai` SDK.
  - `sre_tools.py`: Simulated SRE observability tools.
  - `incident_agent.py`: Agent orchestration (reasoning, tool calling, structured output).

High-level flow:

1. **Alert input**: User passes an alert/description from CLI.
2. **AI reasoning**: Gemini is prompted as an expert SRE assistant.
3. **Tool calling**: Gemini can request tools like `get_server_metrics` or `check_service_health`.
4. **Tool data returned**: Python executes the requested tools and feeds results back.
5. **Structured output**: Gemini returns a JSON payload parsed into a Pydantic `IncidentReport`.

### Structured Output Schema

`models.py` defines the main output:

- `incident_type`: High-level incident type/category.
- `severity`: One of `critical | high | medium | low`.
- `affected_service`: Primary impacted service or component.
- `probable_cause`: Short description of most likely root cause.
- `recommended_actions`: List of concrete remediation steps.
- `confidence_score`: Float in \[0, 1\] indicating model confidence.

Example JSON:

```json
{
  "incident_type": "high_cpu_usage",
  "severity": "critical",
  "affected_service": "web-01",
  "probable_cause": "resource_exhaustion",
  "recommended_actions": [
    "inspect running processes",
    "restart service",
    "scale instance"
  ],
  "confidence_score": 0.92
}
```

### Tool Calling and Simulated Observability

The following tools are defined as **Gemini tools** and implemented in `services/sre_tools.py`:

- `get_server_metrics(server_name)`
- `check_service_health(service_name)`
- `get_recent_alerts()`
- `get_log_snippet(server_name)`

These functions return realistic-looking synthetic data to emulate infrastructure observability:

- Metrics (CPU, memory, disk, load).
- Service health (status, latency, error rate).
- Recent alerts.
- Log snippets.

`services/genai.py` registers these tools with Gemini using function-declaration schemas via `google-genai`.
`services/incident_agent.py`:

- Sends the user alert + context to Gemini (`gemini-3-flash-preview`).
- Lets the model request tool calls (function calling).
- Executes the corresponding Python tools and collects their JSON outputs.
- Calls Gemini again with the alert + tool data and asks for a final **IncidentReport JSON**, then parses it with Pydantic.

### Installation

1. **Clone / place the project** in your desired directory.
2. Create and activate a virtual environment (recommended):

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
```

3. Install dependencies (editable mode for local development):

```bash
pip install -e .
```

or, if you prefer using `pip` with the project directly:

```bash
pip install .
```

4. Configure your Gemini API key.

Copy `dot.env` and set your real key:

```bash
cp dot.env dot.env.local  # optional, or just edit dot.env
```

Update:

```bash
GEMINI_API_KEY=your_real_api_key_here
```

Alternatively, export `GEMINI_API_KEY` in your shell environment.

> **Importante (seguridad)**: No subas tu API key real a GitHub. Mantén `dot.env` fuera del control de versiones.

### CLI Usage

There are two main ways to run the agent.

#### 1) Direct Python script

From the project root (without needing to install as a package):

```bash
python runtime_test.py
```

This runs a sample alert and prints the resulting `IncidentReport`.

You can also call the CLI directly:

```bash
python main.py "High CPU usage detected on web-01, 95% for 10 minutes"
```

With optional context:

```bash
python main.py "Error rate spike in auth-service after deploy" \
  --context "auth-service v2.3 deployed 10 minutes ago; uses PostgreSQL and Redis"
```

#### 2) Installed entrypoint (optional)

After `pip install -e .`, you can use the console script defined in `pyproject.toml`:

```bash
sre-incident-agent "High CPU usage detected on web-01, 95% for 10 minutes"
```

And with context:

```bash
sre-incident-agent "Error rate spike in auth-service after deploy" \
  --context "auth-service v2.3 deployed 10 minutes ago; uses PostgreSQL and Redis"
```

In all cases you will see:

- A pretty-printed `IncidentReport` Pydantic object.
- The same report as JSON (suitable for wiring into other systems).

### Extending the Project

- **Add real data sources**: Replace `services/sre_tools.py` with calls to Prometheus, logs, or APM APIs.
- **Persist incidents**: Swap `database.py` in-memory store with PostgreSQL, BigQuery, or Elasticsearch.
- **Enforce schema**: Integrate this agent behind an API (FastAPI/Flask) that returns `IncidentReport` JSON.
- **Advanced routing**: Add multiple model variants (e.g. fast vs. high-accuracy) in `services/genai.py`.

This project is designed as a clear, modular reference for:

- AI agents in SRE workflows.
- Structured output with Pydantic.
- Tool calling / function calling with an LLM.
- Clean, production-style Python architecture.

