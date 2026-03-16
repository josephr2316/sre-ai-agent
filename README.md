# SRE AI Incident Response Agent

Educational GenAI pipeline project that simulates an SRE incident analysis system: it ingests alerts or log descriptions, uses **Gemini** (with tool calling), and returns a **structured incident report** (Pydantic).

---

## Prerequisites

- **Python 3.10 or higher**
- **Gemini API key** (Google AI Studio): `https://aistudio.google.com/apikey`
- Optional: Git (to clone this repository)

---

## Project structure

```text
sre-ai-agent/
├── config.py          # Loads dot.env and exposes get_gemini_api_key()
├── constants.py       # Severity enum, GEMINI_MODEL_NAME (gemini-3-flash-preview)
├── database.py        # In-memory persistence layer (swappable)
├── main.py            # CLI (Typer): alert input and report printing
├── models.py          # Pydantic: IncidentReport, IncidentAnalysisRequest
├── prompts.py         # System prompt and JSON output instructions
├── pyproject.toml     # Project metadata and dependencies
├── runtime_test.py    # Quick test script (one sample alert)
├── README.md          # This documentation
├── dot.env            # Environment variables (NOT committed). Created from dot.env.example
├── dot.env.example    # Template: only GEMINI_API_KEY
│
└── services/
    ├── __init__.py
    ├── genai.py       # google-genai client and tool definitions for Gemini
    ├── sre_tools.py   # Simulated tools: metrics, health, alerts, logs
    └── incident_agent.py  # Orchestration: alert → Gemini + tools → IncidentReport
```

| File / folder            | Purpose |
|--------------------------|---------|
| `config.py`              | Loads `dot.env` and returns `GEMINI_API_KEY`. |
| `constants.py`           | Global constants and Gemini model name. |
| `database.py`            | In-memory store for reports (can be replaced by a real DB). |
| `main.py`                | CLI entrypoint: receives the alert and optional `--context`. |
| `models.py`              | Output schema `IncidentReport` and input `IncidentAnalysisRequest`. |
| `prompts.py`             | System prompt text and rules so Gemini returns JSON. |
| `services/genai.py`      | Creates the `google-genai` client and tools config. |
| `services/sre_tools.py`  | Implements `get_server_metrics`, `check_service_health`, `get_recent_alerts`, `get_log_snippet`. |
| `services/incident_agent.py` | Flow: send alert → tool calls → second Gemini call → parse JSON into `IncidentReport`. |

---

## How to run the application

### 1. Clone or download the project

```bash
cd path/where/you/want/the/project
# If you use Git:
# git clone https://github.com/josephr2316/sre-ai-agent.git
# cd sre-ai-agent
```

### 2. Create and activate a virtual environment (recommended)

```bash
python -m venv .venv
```

- **Windows (PowerShell or CMD):**

  ```bash
  .venv\Scripts\activate
  ```

- **Linux / macOS:**

  ```bash
  source .venv/bin/activate
  ```

### 3. Install dependencies

From the project root (`sre-ai-agent/`):

```bash
pip install -e .
```

This installs: `google-genai`, `pydantic`, `python-dotenv`, `typer`, `rich`.

### 4. Configure the Gemini API key

The project expects a **`dot.env`** file in the project root (not committed).

- **Option A – Use the template**
  - **Windows:** `copy dot.env.example dot.env`
  - **Linux/macOS:** `cp dot.env.example dot.env`
  - Open `dot.env` and replace `your_gemini_api_key_here` with your real key.

- **Option B – Create `dot.env` manually**

  Create a file named `dot.env` in the root with a single line:

  ```text
  GEMINI_API_KEY=your_real_gemini_api_key
  ```

> **Security:** Do not commit `dot.env` to GitHub. It is already in `.gitignore`. Only commit `dot.env.example` (no real key).

### 5. Quick sanity check

**Quick test (sample alert):**

```bash
python runtime_test.py
```

You should see an `IncidentReport` printed as a Pydantic object and as JSON.

**Normal CLI usage (your alert):**

```bash
python main.py "High CPU usage detected on web-01, 95% for 10 minutes"
```

**With additional context (optional):**

```bash
python main.py "Error rate spike in auth-service after deploy" \
  --context "auth-service v2.3 deployed 10 minutes ago; uses PostgreSQL and Redis"
```

**Alternative after `pip install -e .`:** you can use the installed script (if on PATH):

```bash
sre-incident-agent "High CPU usage detected on web-01, 95% for 10 minutes"
```

---

## What the application does (flow)

1. **Input:** You provide an alert text (and optionally `--context`).
2. **First Gemini call:** The alert is sent with tools enabled; the model may request function calls (e.g. metrics for a server, logs).
3. **Tool execution:** The code runs the functions in `sre_tools.py` locally (synthetic data) and collects the results.
4. **Second Gemini call:** The alert + tool results are sent and the model is asked to return JSON with the incident report.
5. **Output:** That JSON is validated with Pydantic (`IncidentReport`) and printed to the console (object + JSON).

Default model: **`gemini-3-flash-preview`** (defined in `constants.py`).

---

## Output schema (IncidentReport)

Defined in `models.py`:

| Field                 | Type      | Description |
|-----------------------|-----------|-------------|
| `incident_type`       | string    | Incident type or category. |
| `severity`            | enum      | `critical`, `high`, `medium`, `low`. |
| `affected_service`    | string    | Affected service or component. |
| `probable_cause`      | string    | Most likely cause in one sentence. |
| `recommended_actions` | list[str] | Recommended actions in order. |
| `confidence_score`    | float     | Model confidence between 0 and 1. |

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

---

## Tools (simulated observability)

In `services/sre_tools.py`:

- `get_server_metrics(server_name)` – CPU, memory, disk, load.
- `check_service_health(service_name)` – Status, latency, error rate.
- `get_recent_alerts()` – List of recent alerts.
- `get_log_snippet(server_name)` – Recent log snippet.

These are synthetic data to simulate observability; in production they can be replaced with calls to Prometheus, log systems, etc.

---

## Common issues

| Symptom | Fix |
|--------|-----|
| `GEMINI_API_KEY is not set` | Create `dot.env` in the root with `GEMINI_API_KEY=your_key`. |
| `ModuleNotFoundError` when running | Ensure you are in the project root and have run `pip install -e .` (and activated the venv if you use one). |
| 404 or model not found | The project uses `gemini-3-flash-preview`. If your account has no access, change `GEMINI_MODEL_NAME` in `constants.py` to a model available in your region/account. |
| On Windows, "unexpected extra argument" | Do not use the `analyze` subcommand. Use: `python main.py "your alert here"`. |

---

## Minimal checklist to run

1. Python ≥ 3.10.
2. `pip install -e .` in the project root.
3. `dot.env` in the root with: `GEMINI_API_KEY=your_key`.
4. Run: `python runtime_test.py` or `python main.py "Your alert text"`.

With this, the application is documented with project structure, requirements, configuration, and execution steps so anyone can run it successfully.

