# CourseBridge AI

[![CourseBridge CI](https://github.com/Minoo-YH/coursebridge-ai/actions/workflows/ci.yml/badge.svg)](https://github.com/Minoo-YH/coursebridge-ai/actions/workflows/ci.yml)
[Live demo](https://coursebridge-ai.onrender.com) · [Source code](https://github.com/Minoo-YH/coursebridge-ai)

**A curriculum review prototype for Finnish higher education.** CourseBridge AI combines a transparent workload calculation with optional, evidence-grounded AI suggestions about course learning outcomes, materials, and assessment criteria.

This is an independent student project inspired by research on digital pedagogy and Finnish curriculum writing. It is not affiliated with the cited researchers or an educational institution, and it does not connect to Moodle, Peppi, or other institutional systems.

> **Use as decision support, not as an authority.** AI findings may be incomplete or incorrect and require educator review. The workload result is based on entered estimates and a fixed 27-hours-per-ECTS assumption.

## What it does

- Guides a user through course metadata, ECTS workload, three evidence sources, and a final review.
- Calculates expected workload as `ECTS × 27` and compares it with the sum of four user-entered hour estimates.
- Optionally asks Gemini for structured findings about assessment clarity, contradictions, learning-outcome coverage, grading transparency, and alignment.
- Validates the AI response against a Pydantic schema and keeps a finding only when its quoted evidence occurs exactly in the named source.
- Supports Finnish grading scales (`0–5` and pass/fail); it does not assign or predict student grades or exam questions.
- Returns the deterministic workload result in calculation-only mode when Gemini is not configured or unavailable.
- Provides optional MongoDB audit persistence and history. Both are disabled by default, including in the public demo.

## Screenshots

These are **local development captures**, not screenshots of the deployed Render service. The history and Docker captures also show locally configured features.

| Landing page | Four-step audit |
| --- | --- |
| ![CourseBridge editorial landing page](docs/screenshots/09-editorial-landing-page.png) | ![Course audit wizard review](docs/screenshots/10-audit-wizard-review.png) |

| Workload and evidence results | Grading criteria analysis |
| --- | --- |
| ![Audit results dashboard](docs/screenshots/11-live-ai-results-dashboard.png) | ![Grading criteria analysis](docs/screenshots/07-grading-criteria-analysis.png) |

Additional local captures: [audit history](docs/screenshots/12-audit-history-dashboard.png), [Docker container](docs/screenshots/13-docker-production-container.png), and [container health check](docs/screenshots/14-docker-health-check.png).

## Architecture

CourseBridge AI is a **modular monolith**: Flask serves the built React application and API from one deployable application. The code keeps the UI, API contracts, business rules, AI adapter, and persistence behind separate boundaries without introducing independently deployed services.

```mermaid
flowchart LR
    UI[React + TypeScript UI] --> API[Flask API]
    API --> DTO[Pydantic request validation]
    DTO --> Workload[WorkloadService]
    DTO --> Audit[AuditService]
    Audit --> Port[AIProvider protocol]
    Port --> Gemini[GeminiProvider]
    Gemini --> Google[Gemini API]
    Audit --> Schema[Pydantic structured response]
    Schema --> Evidence[Exact evidence verification]
    Evidence --> API
    API --> Result[JSON result]
    Result --> UI
    API -. optional persistence .-> Persist[AuditPersistenceService]
    Persist --> Repo[AuditRepository protocol]
    Repo -. MongoDB adapter .-> Mongo[(MongoDB)]
```

### Application boundaries

| Boundary | Responsibility |
| --- | --- |
| Application factory | `backend/__init__.py` configures Flask, provider and repository factories, rate limiting, and persistence defaults. |
| API and DTOs | `backend/api/routes.py` handles HTTP; Pydantic schemas under `backend/schemas/` validate requests, findings, and persisted records. |
| Services | `WorkloadService` calculates workload; `AuditService` coordinates structured analysis; `EvidenceService` verifies exact source quotes; history and persistence have dedicated services. |
| Provider adapter | `AIProvider` is the provider contract; `GeminiProvider` implements it with the Google GenAI SDK. Provider failures preserve the calculation-only fallback. |
| Repository and mapping | `AuditRepository` defines persistence operations. The MongoDB adapter maps MongoDB `_id` to the domain `audit_id`; an in-memory implementation supports tests. |

The public app does not persist user audits or expose history by default. When persistence is explicitly enabled, stored records contain course metadata, workload, findings, and audit metadata—not the submitted source documents.

## Technology

| Area | Technologies |
| --- | --- |
| Frontend | React, TypeScript, Vite, Tailwind CSS, Lucide icons |
| Backend | Python, Flask, Pydantic |
| AI | Google GenAI SDK, Gemini structured JSON output |
| Optional persistence | MongoDB with PyMongo |
| Production runtime | Multi-stage Docker image, Gunicorn |
| CI | GitHub Actions: backend quality, frontend checks, Docker build and smoke test |

The production Docker build compiles the React app and copies the generated assets into the Python runtime image. Flask serves the frontend and API; the Vite development server proxies `/api` requests to Flask.

## Workload and AI behavior

### Workload calculation

The workload calculation is deterministic and independent of Gemini:

```text
expected hours = ECTS × 27
planned hours  = contact teaching + assignments + independent study + assessment
difference     = planned hours − expected hours
```

A deviation within ±10% is considered balanced; a deviation above or below that range is marked overloaded or underloaded. This is a reference calculation, not a measurement of actual student effort.

### Structured analysis

When `GEMINI_API_KEY` is configured, the provider requests JSON matching the `AuditResponse` schema. Each finding includes a category, summary, named source, exact quote, and recommended action. Findings whose quotes do not occur exactly in the named source are dropped. Exact quote matching does **not** establish that a finding is semantically correct, complete, or fair.

The current provider uses the configured Gemini model (default `gemini-3.5-flash`), a 30-second SDK request timeout, one total SDK attempt, and LOW thinking. Provider errors are logged with exception type, safe HTTP status, and elapsed time—never the API key, prompt, source documents, or raw provider response. An unavailable provider returns the calculated workload with no AI findings.

## API

The API is served from the same origin as the frontend.

| Method and path | Behavior |
| --- | --- |
| `GET /` | Serves the built frontend when available. |
| `GET /health` | Returns `{"status":"ok"}`. This is a liveness check; it does not probe Gemini or MongoDB. |
| `POST /api/audit` | Validates course data, calculates workload, and performs optional AI analysis. |
| `GET /api/audits` | Lists recent saved audits only when history is enabled; disabled by default. |
| `GET /api/audits/<audit_id>` | Retrieves a saved audit only when history is enabled; disabled by default. |

### `POST /api/audit`

Request constraints: ECTS must be greater than 0 and at most 60; `hours` must contain exactly four finite values from 0 to 2,000; all three source fields are required and each is limited to 12,000 characters. The Flask request body limit is 128 KiB.

Example request (synthetic course data):

```json
{
  "course": {
    "course_name": "Foundations of Programming",
    "course_code": "ICT101",
    "academic_year": "2026-2027",
    "grading_scale": "0-5"
  },
  "ects": 5,
  "hours": [36, 48, 40, 37],
  "sources": {
    "outcomes": "Students can implement programs using functions and lists.",
    "materials": "Week 1: Variables. Week 2: Conditions. Week 3: Functions and lists.",
    "exam": "The course uses a grading scale from 0 to 5. Detailed criteria will be published later."
  }
}
```

The four `hours` entries are ordered as contact teaching, assignments/projects, independent study, and exam/assessment. For this example the expected workload is 135 hours and the planned total is 161 hours.

Example live-analysis response shape:

```json
{
  "budget": 135.0,
  "total": 161.0,
  "difference": 26.0,
  "mode": "live-ai",
  "persistence_status": "disabled",
  "audit_id": null,
  "created_at": null,
  "findings": [
    {
      "category": "Assessment clarity",
      "summary": "Detailed grading criteria are not yet available.",
      "source": "exam",
      "quote": "Detailed criteria will be published later.",
      "action": "Publish the criteria before the course begins."
    }
  ],
  "notice": "AI suggestions require teacher review; exact quotes are checked, not semantic correctness."
}
```

If Gemini is not configured, the route returns HTTP 200 with `mode: "calculation-only"` and a configuration notice. If provider analysis fails, it returns HTTP 502 with `mode: "calculation-only"` and the same deterministic workload fields; the frontend deliberately displays this fallback. Invalid requests return HTTP 400. When enabled, the audit endpoint is limited to 5 requests per minute and 30 per day.

History endpoints return HTTP 404 while history is disabled. To use them, both persistence and history must be enabled in the Flask app configuration and MongoDB must be available.

## Run locally

Prerequisites: Python 3.14 (the version used by CI and Docker), Node.js 24, and npm. MongoDB is optional unless enabling persistence/history.

### Windows Command Prompt

```cmd
git clone https://github.com/Minoo-YH/coursebridge-ai.git
cd coursebridge-ai
py -3.14 -m venv .venv
.venv\Scripts\activate
copy .env.example .env
python -m pip install -r requirements.txt
flask --app app run --port 8000
```

Open a second terminal:

```cmd
cd coursebridge-ai\frontend
npm ci
npm run dev
```

### Git Bash

```bash
git clone https://github.com/Minoo-YH/coursebridge-ai.git
cd coursebridge-ai
python -m venv .venv
source .venv/Scripts/activate
cp .env.example .env
python -m pip install -r requirements.txt
flask --app app run --port 8000
```

In a second terminal, run the frontend:

```bash
cd coursebridge-ai/frontend
npm ci
npm run dev
```

Vite prints its local URL (normally `http://localhost:5173`). Its `/api` proxy targets Flask at `http://127.0.0.1:8000`. Without a Gemini key, the workload calculation still works and the API explains that AI analysis is not configured.

### Local environment variables

Copy `.env.example` to `.env` for local development and add a Gemini key only if you want to test live AI analysis. Never commit `.env` or paste real course documents into terminal commands or issue reports.

| Variable | Purpose |
| --- | --- |
| `GEMINI_API_KEY` | Optional Gemini credential. Without it, analysis remains calculation-only. Supply it through the runtime environment in production. |
| `GEMINI_MODEL` | Optional model identifier; defaults to `gemini-3.5-flash`. |
| `MONGODB_URI` | MongoDB connection string, required only when enabling persistence. |
| `MONGODB_DATABASE` | Database name, required only when enabling persistence. |
| `DEMO_RATE_LIMIT_ENABLED` | Optional `true`/`false` process environment setting; defaults to `false`. Set it before creating the Flask app. |

`PERSISTENCE_ENABLED` and `HISTORY_ENABLED` are Flask application configuration keys, not environment variables; both default to `false`. To enable local persistence and history, start the app with an explicit factory configuration after setting the MongoDB variables:

```cmd
python -c "from backend import create_app; create_app({'PERSISTENCE_ENABLED': True, 'HISTORY_ENABLED': True}).run(host='127.0.0.1', port=8000)"
```

The app loads `.env` for local Gemini and MongoDB configuration. Production does not require or copy a local `.env`: provide runtime variables through the hosting platform. The Docker build excludes `.env`, and `.gitignore` ignores it.

## Tests and quality checks

Backend checks (from the repository root):

Install the CI-only quality tools into the active virtual environment:

```bash
python -m pip install ruff mypy pytest-cov
```

Then run:

```bash
ruff check backend
mypy backend
python -m pytest -m "not integration" --cov=backend --cov-report=term-missing
```

Frontend checks:

```bash
cd frontend
npm ci
npm run lint
npm run build
```

The integration-marked MongoDB tests require a reachable test database. The live scripts call external services and are not part of the non-integration test suite:

```bash
python -m scripts.evaluate_finnish_assessment
python -m scripts.smoke_live_audit
```

The first script sends synthetic assessment material to the configured Gemini API. The second runs a live audit and writes an audit record to MongoDB; only run it with test data and a database you intend to use.

**Verified locally for this README update:** Ruff passed; Mypy reported no issues in 25 source files; non-integration Pytest passed **172 tests** with **8 integration tests deselected** and **91% backend coverage**; frontend ESLint and production build passed.

## Docker and CI

Build and run the production image locally:

```bash
docker build -t coursebridge-ai .
docker run --rm -p 8000:8000 --env-file .env coursebridge-ai
```

The `.env` file in this command is provided to the container at runtime; it is not copied into the image. Keep the file private and use platform-managed secrets in hosted environments. Visit `http://localhost:8000/` and `http://localhost:8000/health`.

The multi-stage Dockerfile builds the frontend with Node 24, installs Python dependencies into a Python 3.14 slim runtime, runs Gunicorn as a non-root user, and includes a health check. Gunicorn is configured with one worker, four threads, and a 120-second worker timeout.

GitHub Actions runs on pushes to `main` and pull requests. Its jobs run backend Ruff, Mypy, and non-integration Pytest with coverage; frontend lint and build; then build the Docker image and smoke-test `/health` and `/`. The workflow does not deploy to Render.

The demo rate limiter uses in-memory storage and a shared `public-demo` key. When enabled, its quota is shared by clients handled by that process; it is not a per-user or distributed abuse-prevention system. Treat it as a demo control, not a substitute for authentication or production-grade rate limiting.

## Privacy, safety, and limitations

- The audit form sends the submitted course material to the configured Gemini provider when AI analysis is enabled. Do not submit personal, confidential, or otherwise restricted information.
- Public persistence and history are disabled by default. If you enable MongoDB persistence, the stored audit record contains course metadata, workload results, and findings, not the original source documents.
- The public API has no user authentication. Do not use it for sensitive or access-controlled course materials.
- Input size and field limits are enforced, but they do not make an AI result authoritative.
- Exact quotation matching filters unsupported quotes; it cannot detect every hallucination, validate educational quality, or guarantee that the model found all relevant issues.
- Workload estimates are entered by the user and compared with a fixed 27-hour-per-ECTS reference; actual workload varies by course and learner.
- The in-memory demo rate limiter is not shared across separate application instances and is not suitable as a tenant-level quota.
- The app has no Moodle/Peppi integration, institutional authentication, or automated curriculum synchronization.

## Design and accessibility

The interface uses a restrained editorial style: warm paper (`#f7f6f2`), white surfaces, forest green (`#486452`), sage (`#dfe7dc`), and stone neutrals. Typography prefers Inter with system sans-serif fallbacks and uses Georgia for display headings. Tailwind utility classes provide responsive layouts, and Lucide supplies icons.

The workflow is split into four steps—course, workload, evidence, and review—so users can inspect what will be sent before starting an analysis. The results view separates workload figures from evidence-linked findings. The CSS includes visible keyboard focus and reduced-motion handling; this is not a claim of formal accessibility certification.

## Roadmap

- Evaluate the usefulness and error patterns of findings with educators using synthetic or properly authorized materials.
- Benchmark Finnish grading-scale and assessment analysis, including false positives and missed evidence.
- Revisit the fixed workload reference and support transparent course-specific assumptions.
- Add production-grade authentication, per-user quotas, and distributed rate-limit storage before broader public use.
- Consider institutional integrations only with appropriate authorization, privacy review, and security controls.

## Research inspiration

These papers inform the problem space; CourseBridge AI is an independent prototype and does not reproduce or claim affiliation with their systems.

- Macias, Kharlashkin, Huovinen, and Hämäläinen (2024), [“Empowering Teachers with Usability-Oriented LLM-Based Tools for Digital Pedagogy”](https://aclanthology.org/2024.nlp4dh-1.53/), *Proceedings of the 4th International Conference on Natural Language Processing for Digital Humanities*.
- Huovinen and Hämäläinen (2025), [“LLM-Assisted, Iterative Curriculum Writing: A Human-Centered AI Approach in Finnish Higher Education”](https://aclanthology.org/2025.bea-1.76/), *Proceedings of the 20th Workshop on Innovative Use of NLP for Building Educational Applications*.
