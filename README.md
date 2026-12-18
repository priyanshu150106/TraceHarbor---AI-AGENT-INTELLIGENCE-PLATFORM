# TraceHarbor — Observe. Evaluate. Secure.

> *A full-lifecycle AI agent observability, regression evaluation, safety red-teaming, and failure-intelligence platform.*

[![TraceHarbor CI](https://github.com/priyanshu150106/TraceHarbor---AI-AGENT-INTELLIGENCE-PLATFORM/actions/workflows/ci.yml/badge.svg)](https://github.com/priyanshu150106/TraceHarbor---AI-AGENT-INTELLIGENCE-PLATFORM/actions/workflows/ci.yml)
[![Release Candidate](https://img.shields.io/badge/release--candidate-v0.1.0--rc2-amber.svg)](https://github.com/priyanshu150106/TraceHarbor---AI-AGENT-INTELLIGENCE-PLATFORM/releases/tag/v0.1.0-rc2)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688.svg)](https://fastapi.tiangolo.com)
[![Next.js 14](https://img.shields.io/badge/Next.js-14.2-black.svg)](https://nextjs.org/)
[![PostgreSQL 16](https://img.shields.io/badge/PostgreSQL-16%20%2B%20pgvector-336791.svg)](https://github.com/pgvector/pgvector)
[![Tests Passing](https://img.shields.io/badge/tests-174%20total-emerald.svg)](https://github.com/priyanshu150106/TraceHarbor---AI-AGENT-INTELLIGENCE-PLATFORM/actions)

### Live Public Portfolio Deployment ($0.00 / mo Free Stack)

| Service | Endpoint | Plan & Notes |
|:---|:---|:---|
| **Web Dashboard (Frontend)** | **https://traceharbor-web.vercel.app** | Next.js 14 on Vercel Hobby; displays read-only synthetic demo telemetry |
| **Backend Liveness** | **https://traceharbor-api.vercel.app/healthz** | FastAPI Serverless (Python 3.12) on Vercel Hobby |
| **Backend Readiness** | **https://traceharbor-api.vercel.app/readyz** | Verifies live Neon Free PostgreSQL 16 + `pgvector` connectivity |

> [!NOTE]
> **Synthetic Portfolio Demo Only**: The live dashboard is pre-populated with deterministic, non-customer synthetic demonstration data scoped strictly to `DEMO_PROJECT_ID` (`00000000-0000-4000-a000-000000000001`). First requests after idle periods may take ~3–6 seconds due to Neon Free auto-suspend and Vercel serverless cold starts.

---

## The Engineering Problem

Traditional Application Performance Monitoring (APM) tools are built for deterministic, request-response web services. AI agent applications fail differently:

1. **Opaque Multi-Step Execution**: Complex agent architectures (ReAct loops, planner-executor graphs, tool invocation chains) make it difficult to diagnose where execution diverged, timed out, or consumed excessive tokens.
2. **Silent Quality Regressions**: Prompt tweaks or underlying LLM model updates can silently degrade downstream agent accuracy without throwing traditional HTTP or runtime exceptions.
3. **Adversarial Safety Vulnerabilities**: Agents with external tool access are vulnerable to prompt injections, jailbreaks, system prompt extraction, and unintended PII exfiltration.
4. **Unstructured Failure Proliferation**: LLM output parsing failures and third-party API rate limits produce noisy, repetitive logs that overwhelm engineering teams without automated root-cause grouping.

TraceHarbor provides an integrated, end-to-end platform engineered specifically to capture, evaluate, protect, and cluster AI agent workloads.

---

## Key Capabilities

| Subsystem | Implemented Capability | Implementation Path |
|:---|:---|:---|
| **Telemetry Ingestion** | Asynchronous span collection, parent-child execution hierarchies, client-side PII redaction + configurable `10,000`-char payload truncation (`truncate_limit`), and token usage metrics. | `packages/sdk-python/src/traceharbor/truncation.py`<br/>`apps/api/app/api/v1/ingest.py` |
| **Agent Evaluation** | Golden dataset management, 10 deterministic evaluators (`exact_match`, regex, JSON schema, required tools, latency/cost limits), and optional `LLMJudgeEvaluator`. | `apps/api/app/evaluation/runner.py`<br/>`apps/api/app/evaluation/registry.py` |
| **Regression Analysis** | Direct baseline vs. candidate experiment comparisons aligned on immutable `test_case_id`, separating regressions from execution errors. | `apps/api/app/evaluation/comparison.py`<br/>`apps/web/src/app/experiments/compare` |
| **Safety Red-Teaming** | Adversarial benchmark campaigns testing threat categories with 7 deterministic safety evaluators + 1 optional LLM safety judge. | `apps/api/app/safety/runner.py`<br/>`apps/api/app/safety/evaluators.py` |
| **Failure Intelligence** | Automated error synchronization, regex PII/secret scrubbing, `Vector(64)` cosine clustering (`threshold_v1`) + `lexical_fallback`, and triage audit trails. | `apps/api/app/failures/sync.py`<br/>`apps/api/app/failures/clustering.py` |
| **Alerting & Webhooks** | Metric threshold triggers (`error_rate`, `p95_latency`) with cooldown suppression and SSRF-safe HMAC-signed outbound webhook delivery. | `apps/api/app/alerts/service.py`<br/>`apps/api/app/alerts/notifications.py` |
| **Tenant Isolation** | API key authentication via SHA-256 `hash_api_key`, paired with `resolve_project_id` and strict database `project_id` query filtering. | `apps/api/app/core/auth.py`<br/>`apps/api/app/models/project.py` |
| **Abuse & Rate Limiting** | Reverse proxy IP anti-spoofing (`X-Vercel-Forwarded-For`, `CF-Connecting-IP`, rightmost `X-Forwarded-For`), pure ASGI body size guard (`4 MB`), and bounded LRU rate limiter. | `apps/api/app/core/rate_limit.py`<br/>`apps/api/app/core/middleware.py` |
| **Operator Dashboard** | Responsive web console with trace waterfalls, regression scorecards, cluster triage kanbans, and latency charts. | `apps/web/src/app/` (19 application page routes; 20 compiled entries incl. `/_not-found`) |

---

## Architecture

```mermaid
flowchart LR
    subgraph Client["Agent Application"]
        Agent["AI Agent / App"] --> SDK["TraceHarbor Python SDK<br/>(Batching & Truncation)"]
    end

    subgraph API["FastAPI Application Server"]
        Auth["Auth & Tenant Isolation<br/>(SHA-256 Key Hashes)"]
        Ingest["Telemetry Ingestion<br/>(/v1/ingest/spans)"]
        Eval["Evaluation Engine<br/>(10 Evaluators + LLM)"]
        Safety["Safety Campaign Engine<br/>(7 Threat Taxonomies)"]
        Failures["Failure Intelligence<br/>(Redaction + Clustering)"]
        Alerts["Alert Engine<br/>(SSRF-Safe Webhooks)"]
    end

    subgraph Storage["Data & Vector Infrastructure"]
        Postgres[("PostgreSQL 16<br/>(Relational State)")]
        Vector[("pgvector<br/>(Failure Embeddings)")]
    end

    subgraph Web["Frontend Dashboard"]
        Next["Next.js 14 App Router<br/>(Tailwind CSS)"]
    end

    SDK -- "Batch Spans" --> Ingest
    Next -- "Manage & Inspect" --> Auth
    Auth --> Ingest & Eval & Safety & Failures & Alerts
    Ingest & Eval & Safety & Failures & Alerts --> Postgres
```

<p align="center">
  <img src="docs/assets/traceharbor-architecture.png" alt="TraceHarbor System Architecture" width="800" />
</p>

> **Architecture Diagram Source**: The complete, editable Mermaid architecture specification is maintained in [`docs/assets/traceharbor-architecture.mmd`](docs/assets/traceharbor-architecture.mmd).

### Deployed Zero-Cost Cloud Topology (Currently $0.00 / mo Free Tiers — Subject to Provider Quotas & Terms)

| Component | Hosting Provider & Plan | Configuration |
|:---|:---|:---|
| **Frontend (`apps/web`)** | **Vercel Hobby** (`$0/mo`) | Next.js 14 on Node 22 (`https://traceharbor-web.vercel.app`), zero browser-side secrets |
| **Backend (`apps/api`)** | **Vercel Hobby** (`$0/mo`) | FastAPI ASGI via [`apps/api/api/index.py`](apps/api/api/index.py) on Python 3.12 (`https://traceharbor-api.vercel.app`), `DEMO_MODE=true` |
| **Database & Vectors** | **Neon Free** (`$0/mo`) | Project `traceharbor-prod` (`aws-ap-southeast-1`), PostgreSQL 16 + `pgvector 0.8.7`, pooled endpoint (`-pooler`) for serverless traffic & direct URL for Alembic migrations (`005_failure_intelligence`) |
| **CI / Source** | **GitHub Free** (`$0/mo`) | Automated Ruff, Pytest, PostgreSQL 16 + pgvector integration, SDK, and Next.js builds |

---

## Technology Stack

| Layer | Technologies | Verification |
|:---|:---|:---|
| **Backend API** | Python 3.11+, FastAPI 0.115+, Pydantic v2, Async SQLAlchemy 2.0, Alembic (5 migrations) | Verified in `apps/api/pyproject.toml` |
| **Web Dashboard** | Next.js 14.2 (App Router), React 18, TypeScript 5, Tailwind CSS, Lucide Icons | Verified in `apps/web/package.json` |
| **Python SDK** | Python 3.11+, HTTPX, Pydantic, In-Memory Span Batching, Zero-Dependency Core | Verified in `packages/sdk-python/pyproject.toml` |
| **Storage & Search** | PostgreSQL 16, pgvector (dense vector similarity), Redis 7 (optional cache) | Verified in `docker-compose.yml` |
| **Verification & CI** | Pytest, Ruff linter, Next.js typecheck/lint/build, GitHub Actions CI | Verified in `.github/workflows/ci.yml` |

---

## Quick Start

### Option A: 60-Second In-Memory Verification (No Docker Needed)
Inspect the entire 9-subsystem platform lifecycle using the self-contained verification runner:

```bash
# Clone the repository
git clone https://github.com/priyanshu150106/TraceHarbor---AI-AGENT-INTELLIGENCE-PLATFORM.git
cd TraceHarbor

# Run the complete end-to-end verification suite in-process
python scripts/demo_walkthrough.py --in-memory
```
*Executes all 9 subsystems (health verification, telemetry ingestion, evaluation experiments, safety red-teaming, PII redaction, clustering, alerts, async tasks, and tenant boundary checks) in ~4 seconds.*

### Option B: Full Containerized Stack (Docker Compose)
For full multi-service deployment with persistent PostgreSQL 16 and pgvector:

```bash
# Start backend, database, vector store, and frontend
docker compose up -d

# Verify container health
docker compose ps
```
- **Operator Dashboard**: `http://localhost:3000`
- **FastAPI Documentation**: `http://localhost:8000/docs`
- **Health Check**: `http://localhost:8000/health`

*For complete step-by-step setup and local development details, see [`docs/DEVELOPMENT.md`](docs/DEVELOPMENT.md) and [`docs/DEMO.md`](docs/DEMO.md).*

---

## Public Demo Access

Visitors can explore the full observability, regression, safety, and failure-intelligence console at **https://traceharbor-web.vercel.app** with zero login or credentials required:

1. **Read-Only Access**: Unauthenticated requests resolve safely to the pre-seeded synthetic demo project (`00000000-0000-4000-a000-000000000001`).
2. **Write & Ingestion Protection**: Mutating endpoints (`POST /v1/datasets`, `POST /v1/experiments`, `POST /v1/safety/campaigns`, `POST /v1/alerts/rules`, task cancellation) reject unauthenticated demo visitors with `HTTP 403 Forbidden`; telemetry ingestion requires a valid live API key (`HTTP 401`).
3. **Verify Live Demo Security Locally**:
   ```bash
   python scripts/demo_walkthrough.py --verify-demo --base-url https://traceharbor-api.vercel.app
   ```

---

## Dashboard & Visual Assets (Live Synthetic Demo)

*All metrics and records displayed below are synthetic demonstration data seeded privately into `DEMO_PROJECT_ID` (`00000000-0000-4000-a000-000000000001`).*

<p align="center">
  <img src="docs/assets/screenshots/live/01-live-dashboard.png" alt="TraceHarbor Live Overview Dashboard" width="760" />
</p>

| Dashboard Subsystem | Live Deployment Screenshot | Local Baseline Reference | Route |
|:---|:---|:---|:---|
| **System Overview** | [`01-live-dashboard.png`](docs/assets/screenshots/live/01-live-dashboard.png) (Total Runs: 2, Error Rate: 50%, 2710ms avg) | [`01-dashboard-overview.png`](docs/assets/screenshots/01-dashboard-overview.png) | `/` |
| **Projects Directory** | [`02-live-projects.png`](docs/assets/screenshots/live/02-live-projects.png) (`TraceHarbor Public Portfolio Demo`) | — | `/projects` |
| **Runs & Trace Waterfall** | [`03-live-runs.png`](docs/assets/screenshots/live/03-live-runs.png) & [`04-live-trace-waterfall.png`](docs/assets/screenshots/live/04-live-trace-waterfall.png) | [`02-runs-waterfall.png`](docs/assets/screenshots/02-runs-waterfall.png) & [`02-trace-detail.png`](docs/assets/screenshots/02-trace-detail.png) | `/runs`, `/runs/[id]` |
| **Advanced Analytics** | [`05-live-analytics.png`](docs/assets/screenshots/live/05-live-analytics.png) (`1 ok • 1 err`, p95 latency, trend charts) | — | `/analytics` |
| **Datasets & Experiments** | [`06-live-datasets.png`](docs/assets/screenshots/live/06-live-datasets.png) & [`07-live-experiments.png`](docs/assets/screenshots/live/07-live-experiments.png) | [`03-experiment-regression.png`](docs/assets/screenshots/03-experiment-regression.png) | `/datasets`, `/experiments` |
| **Safety Scorecard** | [`08-live-safety.png`](docs/assets/screenshots/live/08-live-safety.png) (`50.0%` Safety Pass Rate, 7 threat categories) | [`04-safety-campaign.png`](docs/assets/screenshots/04-safety-campaign.png) | `/safety` |
| **Failure Intelligence** | [`09-live-failures.png`](docs/assets/screenshots/live/09-live-failures.png), [`10-live-failure-clusters.png`](docs/assets/screenshots/live/10-live-failure-clusters.png), [`11-live-failure-search.png`](docs/assets/screenshots/live/11-live-failure-search.png) | [`05-failure-clusters.png`](docs/assets/screenshots/05-failure-clusters.png) | `/failures`, `/failures/clusters`, `/failures/search` |
| **Alert Rules & History** | [`12-live-alerts.png`](docs/assets/screenshots/live/12-live-alerts.png) (`High Agent Error Rate Alert`, `delivered`) | [`06-alert-rules.png`](docs/assets/screenshots/06-alert-rules.png) | `/alerts` |

> Review the full screenshot catalog and capture specifications in [`docs/assets/screenshots/README.md`](docs/assets/screenshots/README.md).

---

## Test Coverage & Quality Assurance

| Test Category | Scope | Execution Context | Count & Result |
|:---|:---|:---|:---|
| **Backend Unit & Security** | FastAPI routes, evaluation algorithms, safety red-teaming, rate limits, anti-spoofing, payload guards, Neon URL normalization | Local (SQLite in-memory) & CI | **153 passed** (`11` integration deselected locally) |
| **Integration (PostgreSQL 16 + pgvector)** | Alembic migration chains (`001`–`005`), pgvector storage/extension checks, PostgreSQL tenant isolation | GitHub Actions CI (`pgvector/pgvector:pg16` container, Run `50264601549`) | **11 passed** |
| **Python SDK** | Decorators, span timing, payload truncation, batch flush logic | Local & CI | **10 passed** |
| **Frontend Production Build** | Next.js 14 TypeScript typechecking, ESLint rules, static/dynamic route compilation | Local & CI | **19 app routes built** (`18/18` static pages + dynamic/404; `20` manifest entries), 0 errors |
| **Live Public Demo Verification** | Probes, synthetic reads, HTTP 403 mutation guards, cross-tenant block, CORS, 12 headless UI routes | Live Vercel + Neon deployment | **All live checks passed** |

Run tests locally:
```bash
# Run 153 backend unit tests (excluding Postgres integration tests) and 10 SDK tests
cd apps/api && python -m ruff check app api && python -m pytest -v -m "not integration"
cd ../../packages/sdk-python && python -m pytest -v

# Verify Next.js frontend typecheck, lint, and production build
cd ../../apps/web && npm run typecheck && npm run lint && npm run build
```

---

## Security & Privacy Considerations

- **Zero-Knowledge API Keys**: API keys (`th_live_*`) are SHA-256 hashed before database storage; raw credentials are never persisted or included in browser bundles (`apps/web/next.config.js` blocks `th_live_`, `sk-`, and `ghp_` prefixes in `NEXT_PUBLIC_*` at build time).
- **Database Credential Isolation**: `DATABASE_URL` and `JWT_SECRET` exist strictly as server-side secrets in Vercel's encrypted environment store. Unhandled production exceptions (`DEBUG=false`) return sanitized JSON responses without leaking database URLs or stack traces.
- **Tenant Boundary Isolation**: Every query filters explicitly by `project_id`. Cross-tenant access attempts under public demo mode are rejected with `HTTP 403 Forbidden`.
- **Reverse Proxy Anti-Spoofing**: [`get_client_ip()`](apps/api/app/core/rate_limit.py) resolves `X-Vercel-Forwarded-For`, `CF-Connecting-IP`, and rightmost `X-Forwarded-For` from trusted proxies with strict IPv4/IPv6 validation, ignoring spoofed forwarding headers from untrusted direct peers.
- **Explicit CORS Allowlist**: Production startup validates `CORS_ORIGINS` (`https://traceharbor-web.vercel.app`) and rejects wildcards (`*`).
- **Pure ASGI Body Size Guard**: [`ContentLengthLimitMiddleware`](apps/api/app/core/middleware.py) enforces a `4 MB` (`4,194,304 bytes`) limit locally and within Vercel's invocation envelope. *(Note: payloads above Vercel's ~4.5 MB base64 invocation boundary fail at Vercel's platform edge with `500 FUNCTION_INVOCATION_FAILED` before reaching FastAPI; keep client payloads under ~3 MB).*
- **Safe Public Demo Mode**: Seeded privately via [`scripts/seed_demo_data.py`](scripts/seed_demo_data.py) using synthetic data only; anonymous visitors are strictly read-only.
- **PII & Credential Scrubbing + SSRF Guards**: Failure synchronization redacts tokens/credentials via regex; outbound webhooks validate destinations against RFC 1918 private networks, loopback hosts, and cloud metadata IPs (`169.254.169.254`).

*Transparent notice: TraceHarbor is currently pre-v1.0 (`v0.1.0-rc2` plus post-deployment fixes) and has not undergone a third-party penetration test.*

---

## Known Limitations

- **Serverless Cold Starts & Neon Auto-Suspend**: Neon Free suspends compute after ~5 minutes of inactivity, and Vercel Hobby serverless Python functions cold-start when idle, adding ~3–6 seconds latency to the first request after inactivity.
- **Vercel Platform Payload Envelope**: Because Vercel wraps serverless function requests in a ~4.5 MB invocation envelope (including base64 encoding overhead), raw request bodies exceeding ~3.3–4.25 MB can trigger Vercel's platform-level `FUNCTION_INVOCATION_FAILED` before reaching FastAPI's `413` middleware. Clients should keep single ingestion/dataset payloads well below 3 MB.
- **Per-Instance In-Memory Rate Limiting**: Without an external paid Redis service, the bounded LRU sliding-window rate limiter (`MAX_KEYS = 10,000`) runs independently per serverless function instance rather than sharing global counters across concurrent Vercel containers.
- **Non-Durable In-Process Background Tasks**: Background tasks run via in-process `asyncio` and are non-durable if a serverless invocation completes or restarts (public demo mutation/background triggers are blocked with HTTP 403).
- **Lexical Failure Similarity Fallback**: When no external embedding provider (`EMBEDDING_PROVIDER` unset) is configured, `/v1/failures/search` transparently falls back to deterministic Token Jaccard lexical similarity (`lexical_fallback`) at zero third-party API cost.

---

## Roadmap

- [x] Python SDK with `@trace` decorator, `span()` context manager, and configurable `10,000`-character truncation (`truncate_limit`).
- [x] Multi-tenant FastAPI backend with SHA-256 key authentication (`hash_api_key`) and `project_id` scoping (`resolve_project_id`).
- [x] Evaluation engine with 10 deterministic evaluators and baseline comparisons.
- [x] Adversarial safety red-teaming across 7 threat taxonomies.
- [x] Failure synchronization, PII redaction, and pgvector semantic clustering.
- [x] SSRF-safe alert webhook notifications with cooldown suppression.
- [x] Next.js 14 operator dashboard with 19 responsive application routes (20 compiled manifest entries including `/_not-found`).
- [x] Production abuse protections: rate limiter, reverse proxy IP anti-spoofing, ASGI streaming body limiter.
- [x] Private synthetic demo seeder with transaction rollback and non-demo isolation.
- [ ] OpenTelemetry (OTel) span exporter compatibility in Python SDK.
- [ ] Distributed Celery/Redis task queue worker for asynchronous evaluations.
- [ ] TypeScript / JavaScript client SDK for Node.js and browser-based agents.
- [ ] Live WebSocket streaming for real-time span waterfall updates.

---

## License & Documentation

- **License**: Released under the [MIT License](LICENSE).
- **Portfolio & Architecture Guides**:
  - [`docs/PORTFOLIO_OVERVIEW.md`](docs/PORTFOLIO_OVERVIEW.md): Concise executive summary, live showcase links, and verified capabilities.
  - [`docs/ARCHITECTURE_DEEP_DIVE.md`](docs/ARCHITECTURE_DEEP_DIVE.md): Code-grounded Mermaid data flows, database architecture, and API surface reference.
  - [`docs/RECRUITER_PROJECT_PITCH.md`](docs/RECRUITER_PROJECT_PITCH.md) & [`docs/PUBLIC_LAUNCH_PACKAGE.md`](docs/PUBLIC_LAUNCH_PACKAGE.md): Technical pitches, launch kit, and career entry summaries.
  - [`docs/VIDEO_DEMO_PACKAGE.md`](docs/VIDEO_DEMO_PACKAGE.md) & [`docs/DEMO_PRESENTATION_SCRIPT.md`](docs/DEMO_PRESENTATION_SCRIPT.md): Timed 5–7 minute walkthrough of the live synthetic deployment.
  - [`docs/INTERVIEW_GUIDE.md`](docs/INTERVIEW_GUIDE.md) & [`docs/TECHNICAL_ROADMAP.md`](docs/TECHNICAL_ROADMAP.md): Structured Q&A, CS foundations, and post-v0.1 engineering roadmap.
- **Setup & Operations**:
  - [`docs/DEVELOPMENT.md`](docs/DEVELOPMENT.md): Local setup, code standards, and testing procedures.
  - [`docs/DEPLOYMENT_READINESS.md`](docs/DEPLOYMENT_READINESS.md): Preflight audit and security verification matrix.
  - [`docs/DEPLOYMENT_RUNBOOK.md`](docs/DEPLOYMENT_RUNBOOK.md): Step-by-step zero-cost cloud deployment runbook for Vercel and Neon ($0.00/mo).
  - [`docs/API_ACCESS_AUDIT.md`](docs/API_ACCESS_AUDIT.md): API authorization & tenant-isolation audit.
- **Repository Social Preview Asset**:
  - Upload Asset (PNG, `1280×640`): [`docs/assets/branding/traceharbor-social-preview.png`](docs/assets/branding/traceharbor-social-preview.png)
  - Editable Source (SVG): [`docs/assets/branding/traceharbor-social-preview.svg`](docs/assets/branding/traceharbor-social-preview.svg)
  - Setup Checklist: Follow [`docs/GITHUB_PRESENTATION_CHECKLIST.md`](docs/GITHUB_PRESENTATION_CHECKLIST.md) to configure the social preview, description, and topics under **Repository Settings → General**.
