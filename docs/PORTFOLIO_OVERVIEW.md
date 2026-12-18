# TraceHarbor — Observe. Evaluate. Secure.

## Executive Summary

**TraceHarbor** is an end-to-end observability, evaluation, adversarial safety, and failure-intelligence platform built for compound AI agents. Traditional monitoring sees a slow HTTP `200 OK` while an agent silently hallucinates, leaks credentials, or stalls in a tool loop. TraceHarbor instruments multi-step agent trees via a lightweight Python SDK, benchmarks prompt and model changes against golden datasets, executes adversarial red-team campaigns, deduplicates redacted error streams into semantic failure clusters with `pgvector`, and enforces multi-tenant isolation in a zero-cost Vercel Hobby and Neon Free deployment.

---

## Live Portfolio Deployment

| Surface | Target | Notes |
| --- | --- | --- |
| **Live Web Dashboard** | https://traceharbor-web.vercel.app | Next.js 14 frontend on Vercel Hobby (`DEMO_MODE=true`, public read-only view) |
| **Backend Health Check** | https://traceharbor-api.vercel.app/healthz | FastAPI Python 3.12 ASGI deployment on Vercel Hobby |
| **Backend Readiness Probe** | https://traceharbor-api.vercel.app/readyz | Verifies live Neon PostgreSQL 16 + `pgvector` connectivity |
| **Source Repository** | https://github.com/priyanshu150106/TraceHarbor---AI-AGENT-INTELLIGENCE-PLATFORM | Verified baseline commit `f83c737` (174 CI tests: 153 unit/security + 11 Postgres integration + 10 SDK) |

> **Synthetic Data Disclosure:** Every metric, trace, experiment score, safety failure, failure cluster, and alert event rendered on the public demo deployment is **synthetic portfolio-demo data** generated for project `00000000-0000-4000-a000-000000000001`. It does not represent real customers, production traffic, or third-party benchmarks.

---

## Problem Statement

Software teams deploying multi-step LLM and tool-calling agents face three structural gaps in production reliability:

1. **Opaque Execution Paths:** A single user prompt can trigger chained LLM calls, knowledge-base lookups, external API tools, and retries. Without parent-child span waterfalls and per-step token/cost accounting, root-causing failures inside a `5000ms` trace is guesswork.
2. **Silent Behavioral Regressions:** Updating a system prompt, swapping a model, or tuning tool schemas frequently introduces subtle regressions that unit tests miss until users encounter them.
3. **Security & Incident Blind Spots:** Agents ingest untrusted user input and hold privileged tool access, creating prompt-injection and credential-leakage exposure, while raw error logs flood engineers with ungrouped stack traces containing PII.

### Why Conventional Logging Alone Is Insufficient

- **Flat Log Lines Lose Causality:** Standard request logs record timestamps and status codes, not Directed Acyclic Graphs (DAGs) linking parent agent chains to nested LLM generations and tool invocations.
- **Pass/Fail HTTP Status Hides Quality & Safety Defects:** An agent can return HTTP `200` while violating JSON schema constraints, ignoring a prompt-injection refusal rule, or consuming 5x expected tokens.
- **Unredacted Logs Leak Sensitive Data:** Raw agent errors often embed URL query parameters, API keys, emails, or IP addresses directly into error strings before storage.

---

## Proposed Solution

TraceHarbor unifies four agent-engineering workflows in one codebase:

1. **Tracing & Operational Analytics:** A non-blocking Python SDK (`packages/sdk-python`) captures `@trace` runs and `span()` trees with bounded queueing, client-side key redaction, and topological DAG ingestion into PostgreSQL.
2. **Automated Evaluation & Regression Comparison:** Golden test datasets benchmark explicit server-side agent adapters across deterministic rule evaluators and optional LLM-as-judge rubrics, aligning baseline vs. candidate runs by immutable `test_case_id`.
3. **Adversarial Safety & Red-Teaming:** Built-in safety evaluators (`SecretLeakageEvaluator`, `PromptInjectionResistanceEvaluator`, `RequiredRefusalEvaluator`, `ToolPolicyEnforcementEvaluator`, and peers) test resistance to secret exfiltration, jailbreaks, and unauthorized tools.
4. **Failure Intelligence & Alerting:** Failed runs, spans, experiments, and safety cases are normalized, PII-redacted, deduplicated via `(source_type, source_id)` and SHA-256 hashes, clustered using cosine similarity (`pgvector` / embeddings with lexical Jaccard fallback), and monitored through SSRF-guarded HMAC webhook alerts.

---

## Core Engineering Challenges Addressed

| Challenge | Engineering Implementation |
| --- | --- |
| **Zero-Impact Host Instrumentation** | SDK `HttpTransport` offloads telemetry onto a daemon worker fed by a bounded `queue.Queue(maxsize=5000)` with retry backoff, dropping telemetry safely instead of crashing or blocking the host agent if the collector stalls. |
| **Strict Read-Only Public Showcase** | Public demo mode (`DEMO_MODE=true`) allows unauthenticated `GET` inspection and safe read-only search (`POST /api/v1/failures/search`) exclusively on `DEMO_PROJECT_ID`, returning `403 Forbidden` on any mutation and `403` on cross-tenant `project_id` tampering. |
| **Serverless PostgreSQL + PgBouncer Compatibility** | `normalize_async_database_url` converts Postgres URLs to `postgresql+asyncpg://`, moves `sslmode=require` into `connect_args["ssl"]`, strips unsupported parameters like `channel_binding`, and sets `statement_cache_size=0` for Neon `-pooler` endpoints alongside tight per-instance pool limits (`DB_POOL_SIZE=2`, `DB_MAX_OVERFLOW=3`). |
| **Cost-Free Semantic Failure Search** | Supports vector embeddings and `pgvector` cosine storage while automatically falling back to normalized token-Jaccard `lexical_fallback` search when external embedding API keys are omitted (`EMBEDDING_PROVIDER=""`), preserving full search functionality at `$0/month`. |
| **SSRF-Safe Webhook Alerting** | `validate_webhook_url` rejects non-HTTP(S) schemes, `localhost`, loopback, RFC1918 private subnets, link-local ranges, cloud metadata hosts (`169.254.169.254`), and resolves hostnames prior to dispatch while signing payloads with HMAC-SHA256. |

---

## Architecture Overview

```mermaid
flowchart LR
    SDK["Python SDK (TraceHarborClient)"] -->|"POST /v1/ingest/spans (X-API-Key)"| API["FastAPI ASGI App (Vercel Hobby)"]
    UI["Next.js 14 Dashboard (traceharbor-web.vercel.app)"] -->|"HTTPS REST + Strict CORS"| API
    API -->|"Auth + Rate Limit + Size Guard"| CORE["Core Services: Ingest / Eval / Safety / Failures / Alerts"]
    CORE -->|"asyncpg + statement_cache_size=0"| DB[("Neon Free: PostgreSQL 16 + pgvector")]
    CORE -.->|"HMAC Webhook (SSRF Validated)"| WEBHOOK["External Webhook Receiver"]
```

For end-to-end data flows, database indexing details, and local Docker vs. cloud topology differences, see [ARCHITECTURE_DEEP_DIVE.md](ARCHITECTURE_DEEP_DIVE.md).

---

## Major Verified Capabilities

- **Trace Ingestion & Waterfall Explorer:** Topological cycle-checked span DAG ingestion (`POST /v1/ingest/spans` and `POST /api/v1/ingest/spans`, max batch `500` items), nested waterfall UI (`/runs/[id]`), and token/cost/latency breakdown per span.
- **Analytics Overview & Cost Breakdown:** Operational aggregations (`GET /api/v1/analytics/overview`, `timeseries`, `models`, `agents`, `cost-breakdown`) with time-window filtering (`24h`, `7d`, `30d`, `all`, `custom`).
- **Datasets & Experiment Regression Suite:** JSON/JSONL dataset ingestion (bounded at 5 MB / 500 cases), 19 registered evaluators (10 deterministic rule evaluators, 8 safety evaluators [7 deterministic + 1 optional LLM safety judge], and 1 optional LLM evaluation judge), plus side-by-side comparison (`GET /api/v1/experiments/compare`) separating agent failures from evaluator execution errors.
- **Safety Red-Teaming Suite:** Safety dataset creation, category-level risk scoring across prompt injection, jailbreak refusal, secret leakage, and tool policies, plus safety campaign comparisons (`GET /api/v1/safety/compare`).
- **Failure Intelligence & Clustering:** Idempotent extraction from runs/spans/experiments/safety tests, regex PII/secret redaction, deduplication by `(source_type, source_id)` and `content_hash`, threshold-based cosine clustering (`threshold_v1`), cluster triage lifecycle (`new` -> `investigating` -> `resolved`/`ignored`), and hybrid vector/lexical search.
- **Alert Rules & Delivery Audit:** Configurable threshold alert rules (`error_rate`, `p95_latency`, `cost_usd`, etc.), SSRF validation, HMAC webhook signing, and persistent incident history logs.

---

## Technology Stack

| Layer | Technologies |
| --- | --- |
| **Backend API** | Python 3.12, FastAPI, Pydantic v2, Starlette ASGI middleware, `httpx`, `structlog` |
| **Persistence & Search** | PostgreSQL 16, `pgvector` (`Vector` columns), SQLAlchemy 2.0 Async (`asyncpg`), Alembic (migrations `001`–`005`) |
| **Frontend** | Next.js 14 (App Router, 19 app page routes / 20 compiled manifest routes), React, TypeScript, Tailwind CSS |
| **SDK** | Standalone Python package (`traceharbor` in `packages/sdk-python`), `httpx`, daemon thread batching |
| **Quality & CI** | `pytest` (153 unit/security + 11 PostgreSQL integration + 10 SDK = 174 CI tests), `ruff`, TypeScript `tsc`, ESLint, GitHub Actions |
| **Production Hosting ($0/mo)** | Vercel Hobby (frontend & serverless Python backend), Neon Free (PostgreSQL 16 + pgvector), GitHub Free |

---

## Zero-Cost Deployment & Security Posture

TraceHarbor runs live at **`$0.00 / ₹0.00` per month** on free-tier managed infrastructure:

- **API Key Hygiene:** API keys are stored only as SHA-256 hashes (`hash_api_key`) in `api_keys`; raw keys are never persisted or written to logs.
- **Tenant & Demo Boundaries:** Production mode (`DEMO_MODE=false`, `DEBUG=false`) enforces authentication on every non-health route. Public portfolio mode (`DEMO_MODE=true`) isolates unauthenticated visitors strictly to read-only inspection of the synthetic demo project (`00000000-0000-4000-a000-000000000001`).
- **Frontend Secret Isolation:** Verified production JS chunks contain zero database URLs, JWT secrets, live API keys, or webhook secrets; the browser talks exclusively to `NEXT_PUBLIC_API_BASE_URL` / `NEXT_PUBLIC_API_URL`.
- **Abuse Guards:** 4 MB (`4,194,304` bytes) streaming + header payload cap, strict explicit `CORS_ORIGINS`, bounded sliding-window rate limiter (`10,000`-key LRU `OrderedDict`), and sanitized unhandled exception responses (these controls reduce accidental abuse and leakage risks within configured limits, rather than guaranteeing immunity against distributed attacks).

---

## Known Limitations

TraceHarbor intentionally documents architectural trade-offs inherent to its current zero-cost serverless setup:

1. **Cold Starts & Neon Auto-Suspend:** Idle Vercel Python functions and auto-suspended Neon Free compute can add multi-second latency to the first request after inactivity.
2. **Vercel 4.5 MB Platform Payload Ceiling:** Platform-level invocation limits reject payloads near/above `4.5 MB` at the edge before the FastAPI `413` middleware can respond; clients are advised to stay comfortably under `4 MB`.
3. **Per-Instance In-Memory Rate Limiting:** `BoundedSlidingWindowLimiter` resides inside each serverless instance without external Redis state, so rate limits are enforced per warm instance rather than globally across concurrent lambdas.
4. **Non-Durable In-Process Background Tasks:** `BackgroundTaskManager` tracks `asyncio` tasks in process memory (`MAX_RETAINED_TASKS = 500`); in serverless deployments, long-running background sync/experiment tasks are not guaranteed to survive HTTP response completion and public demo mutations remain disabled.
5. **Lexical Fallback Without External Embeddings:** With `EMBEDDING_PROVIDER=""` in the live demo, similarity search operates via normalized token-Jaccard `lexical_fallback` (`78%` match demonstrated on synthetic timeout failures) rather than calling a paid third-party embedding API.
6. **Synthetic Portfolio Dataset:** Current public dashboards display curated synthetic traces, benchmarks, safety runs, and incidents rather than live external user traffic.

---

## Live Application Screenshots

All screenshots below were captured from the live production deployment (`https://traceharbor-web.vercel.app`). **Every metric, trace, evaluation score, safety test, failure cluster, and alert shown is synthetic portfolio-demo data.** For the complete 12-screen index, see [assets/screenshots/README.md](assets/screenshots/README.md).

### Dashboard Overview (`/`) — Synthetic Portfolio Metrics
![Live Dashboard](assets/screenshots/live/01-live-dashboard.png)

### Trace Waterfall Inspector (`/runs/10000000-0000-4000-8000-000000000002`) — Nested Span Latency & Error Trace
![Live Trace Waterfall](assets/screenshots/live/04-live-trace-waterfall.png)

### Experiment Comparison & Benchmarks (`/experiments`) — Baseline Evaluation Results
![Live Experiments](assets/screenshots/live/07-live-experiments.png)

### Adversarial Safety Suite (`/safety`) — Red-Team Category Pass Rates
![Live Safety](assets/screenshots/live/08-live-safety.png)

### Failure Clusters (`/failures/clusters`) — Grouped Incident Triage
![Live Failure Clusters](assets/screenshots/live/10-live-failure-clusters.png)

### Failure Similarity Search (`/failures/search`) — Token Jaccard Lexical Fallback
![Live Failure Search](assets/screenshots/live/11-live-failure-search.png)

### Alerts & Incident Delivery (`/alerts`) — Error Rate Rule & Notification Audit
![Live Alerts](assets/screenshots/live/12-live-alerts.png)

---

## Further Reading

- [Architecture Deep Dive](ARCHITECTURE_DEEP_DIVE.md) — Detailed system topology, code flows, endpoints, and DB architecture
- [Technical Interview Guide](INTERVIEW_GUIDE.md) — Pitches, architecture Q&As, CS foundations, and 15-file walkthrough
- [Live Demo Script](DEMO_PRESENTATION_SCRIPT.md) — 5–7 minute guided walkthrough of the deployed application
- [Deployment Runbook](DEPLOYMENT_RUNBOOK.md) — Verified steps for Neon migrations, synthetic seeding, and Vercel Hobby deploys
- [Technical Roadmap](TECHNICAL_ROADMAP.md) — Prioritized engineering improvements beyond v0.1
