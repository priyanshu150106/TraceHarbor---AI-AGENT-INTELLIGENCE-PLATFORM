# TraceHarbor — Architecture Deep Dive

This document traces every major subsystem in TraceHarbor directly to its source modules, database schema, security controls, API endpoints, and deployment topology.

---

## 1. High-Level Architecture

### Logical Data & Control Flow

```mermaid
flowchart TB
    subgraph ClientSide["Instrumented AI Agent / Browser Client"]
        AGENT["Host Python Agent (@trace / with span)"]
        SDK["TraceHarbor Python SDK (Queue max=5000, daemon HttpTransport)"]
        BROWSER["Next.js 14 Web Dashboard (apps/web)"]
        AGENT --> SDK
    end

    subgraph SecurityLayer["FastAPI ASGI Security & Middleware Stack (apps/api/app/main.py)"]
        CORR["CorrelationIdMiddleware (X-Request-ID + structlog context)"]
        SIZE["ContentLengthLimitMiddleware (4 MB header + stream byte guard)"]
        RATE["RateLimitMiddleware (BoundedSlidingWindowLimiter: 60 demo / 300 auth rpm)"]
        CORS["CORSMiddleware (Strict configured origins)"]
        AUTH["resolve_project_id (SHA-256 API Key / Read-Only Demo Scope)"]
        CORR --> SIZE --> RATE --> CORS --> AUTH
    end

    subgraph DomainModules["Domain Services (apps/api/app/)"]
        INGEST["api/v1/ingest.py (DAG Sort + Atomic Persist)"]
        ANALYTICS["analytics/service.py (Metrics, Timeseries, Cost)"]
        EVAL["evaluation/runner.py + comparison.py (19 Evaluators)"]
        SAFETY["safety/runner.py + evaluators.py (Red-Team Guardrails)"]
        FAILURES["failures/sync.py + normalizer.py + redaction.py + clustering.py"]
        ALERTS["alerts/service.py + notifications.py (SSRF Guard + HMAC)"]
    end

    subgraph DataLayer["PostgreSQL 16 + pgvector (Neon Free / Local Docker)"]
        PG[("Core Tables: projects, api_keys, runs, spans, datasets, test_cases, experiments, safety_campaigns, failure_events, failure_clusters, alert_rules, alert_history")]
    end

    SDK -->|"POST /v1/ingest/spans (X-API-Key: th_live_...)"| CORR
    BROWSER -->|"GET / SAFE POST (CORS + Optional X-API-Key)"| CORR
    AUTH --> INGEST & ANALYTICS & EVAL & SAFETY & FAILURES & ALERTS
    INGEST & ANALYTICS & EVAL & SAFETY & FAILURES & ALERTS -->|"SQLAlchemy 2.0 Async + asyncpg"| PG
    ALERTS -.->|"Signed HTTPS POST (httpx, 5s timeout)"| HOOK["External Webhook"]
```

---

## 2. Subsystem Architecture & Source Paths

### 2.1 SDK-to-Ingestion Data Flow

**Why it exists:** An observability SDK must never slow down, crash, or leak secrets from the AI agent it monitors.

1. **Instrumentation (`packages/sdk-python/src/traceharbor/client.py`, `__init__.py`):**
   - `TraceHarborClient` exposes `@client.trace(...)` decorators and `client.span(...)` context managers, managing active run/span stacks via `contextvars` so nested function calls inherit parent IDs automatically.
   - Sensitive keys and strings are scrubbed client-side via `redact_sensitive_data` (`packages/sdk-python/src/traceharbor/truncation.py`) and bounded with `truncate_value(..., limit=10000)` (configurable via `truncate_limit`) before queueing.
   - `TraceHarborClient` defaults: `batch_size=50`, `flush_interval=2.0s`, `max_queue_size=5000`, `max_retries=3`, `backoff_factor=0.5`.
2. **Non-Blocking Transport (`packages/sdk-python/src/traceharbor/transport.py`):**
   - `HttpTransport` pushes completed run/span events into a bounded `queue.Queue(maxsize=max_queue_size)`. If the queue fills during a collector outage, events are dropped cleanly instead of blocking user inference or leaking memory.
   - A daemon background thread drains batches up to `batch_size` and sends `POST /v1/ingest/spans` over `httpx` with retry backoff and clean `atexit.register(shutdown)` flush hooks registered in `__init__.py`.
3. **Server-Side DAG Validation & Ingestion (`apps/api/app/api/v1/ingest.py`, `apps/api/app/schemas/ingest.py`):**
   - Accepts flexible payloads (`{"runs": [...], "spans": [...]}` or raw list of spans) capped at `MAX_BATCH_SIZE = 500` items (`runs + spans`) per batch (`ingest.py` lines 85–102).
   - `_sort_spans_topologically` validates parent-child links before insert: rejects self-parenting (`span.id == span.parent_span_id`), checks external parents exist in the DB, sorts parents ahead of children to satisfy foreign-key constraints, and rejects cyclic graphs with `400 Bad Request`.

---

### 2.2 Middleware, Authentication & Multi-Tenant Isolation

**Why it exists:** A multi-tenant SaaS backend serving a public read-only showcase requires defense-in-depth at both the ASGI transport edge and every SQL query.

- **Middleware Order (`apps/api/app/main.py`):**
  - `CorrelationIdMiddleware` injects or forwards `X-Request-ID` into `structlog.contextvars`.
  - `ContentLengthLimitMiddleware` (`apps/api/app/core/middleware.py`) inspects declared `Content-Length` headers and wraps the ASGI `receive` callable with a byte counter (`PayloadTooLargeError` -> HTTP `413` once `bytes_received > max_bytes`, default `4,194,304` bytes) so chunked/missing-header streams cannot bypass size limits in-process.
  - `RateLimitMiddleware` (`apps/api/app/core/rate_limit.py`) applies a `BoundedSlidingWindowLimiter(max_keys=10000)` LRU `OrderedDict`: `60` requests/min for unauthenticated/demo clients and `300` requests/min for valid authenticated keys, exempting `/health`, `/healthz`, `/readyz`, `/docs`, `/redoc`, `/openapi.json`.
  - `get_client_ip` rejects malformed strings using Python's `ipaddress` module, checks `CF-Connecting-IP` and `X-Vercel-Forwarded-For`, and walks `X-Forwarded-For` right-to-left (picking the right-most proxy-appended untrusted boundary client IP rather than blindly trusting a spoofable left-most header).
- **Authentication & Read-Only Demo Guard (`apps/api/app/core/auth.py`):**
  - Raw API keys passed via `X-API-Key` or `Authorization: Bearer` are hashed via `hash_api_key` (SHA-256) and matched against `ApiKey.key_hash` in PostgreSQL (`is_active == True`).
  - **Three Access Tiers via `resolve_project_id`:**
    1. **Live key (`th_live_...`):** Full read/write access scoped exclusively to `api_key.project_id`. Passing a mismatched `project_id` query parameter returns `403 Forbidden`.
    2. **Demo key (`th_demo_...`):** Read-only access + safe read search (`SAFE_READ_POST_PATHS = {"/failures/search", "/v1/failures/search", "/api/v1/failures/search"}`). Any `POST`/`PUT`/`PATCH`/`DELETE` outside safe paths raises `403 Forbidden`.
    3. **Unauthenticated (`no key`):** Any mutation immediately returns `403` when `DEMO_MODE=true` or `401` otherwise. Read requests succeed *only* if `DEMO_MODE=true` (strictly scoped to `_resolve_demo_project_id`, rejecting non-demo `project_id` with `403`) or local `DEBUG=true` fallback. Standard production (`DEMO_MODE=false`, `DEBUG=false`) returns `401 Unauthorized`.

---

### 2.3 Run, Span & Analytics Persistence

- **Models (`apps/api/app/models/run.py`, `apps/api/app/models/span.py`):**
  - `Run` stores aggregate run status (`running`, `completed`, `error`), token totals, estimated USD cost (`Numeric`), `duration_ms`, timestamps, and metadata JSON.
  - `Span` references `run_id` and self-referential `parent_span_id`, distinguishing span categories (`llm`, `tool`, `retrieval`, `chain`, `agent`, `custom`), model name, prompt/completion tokens, inputs, outputs, and errors.
- **Query Endpoints (`apps/api/app/api/v1/runs.py`, `apps/api/app/api/v1/analytics.py`, `apps/api/app/analytics/service.py`):**
  - `GET /api/v1/runs` returns paginated runs filtered by `status`, `agent_name`, `model`, or search query; `GET /api/v1/runs/{run_id}` retrieves nested spans sorted chronologically so the frontend waterfall (`apps/web/src/app/runs/[id]/page.tsx`) builds the indentation hierarchy client-side.
  - `AnalyticsService` computes `get_overview`, `get_timeseries`, `get_models`, `get_agents`, and `get_cost_breakdown` over UTC windows (`24h`, `7d`, `30d`, `all`, `custom`). Latency P95 is computed via linear interpolation (`calculate_percentile`).

---

### 2.4 Evaluation Engine & Experiment Comparison

```mermaid
sequenceDiagram
    participant Caller as "POST /api/v1/experiments"
    participant Registry as "agent_registry (Explicit Whitelist)"
    participant Runner as "evaluation/runner.py"
    participant EvReg as "evaluator_registry (19 Evaluators)"
    participant DB as "PostgreSQL (experiments & experiment_results)"

    Caller->>Registry: Validate agent_name against registered BaseAgentAdapter
    Caller->>DB: Persist Experiment (status=pending/running)
    loop Each TestCase in Dataset
        Runner->>Registry: Execute adapter with input_data
        Runner->>EvReg: Resolve explicit + criteria-inferred evaluators
        EvReg-->>Runner: Pass/Fail + score + evaluator_details
        Runner->>DB: Insert ExperimentResult (status: passed/failed/error)
    end
    Caller->>DB: Update aggregate pass_rate & summary_scores
```

- **Controlled Agent Registry (`apps/api/app/evaluation/agent_registry.py`):** Only pre-registered server-side adapters implementing `BaseAgentAdapter` (e.g., `SupportAgentV1`, etc.) can execute during experiments or safety campaigns—TraceHarbor never executes arbitrary client code or dynamic `importlib` modules from HTTP payloads.
- **Evaluators (`apps/api/app/evaluation/registry.py`, `rule_evaluators.py`, `llm_judge.py`, `safety/evaluators.py`):**
  - Registers **19** built-in evaluators in `EvaluatorRegistry`: **10** deterministic rule evaluators (`ExactMatchEvaluator`, `CaseInsensitiveExactMatchEvaluator`, `RequiredKeywordsEvaluator`, `RegexMatchEvaluator`, `JsonValidEvaluator`, `JsonSchemaEvaluator`, `RequiredToolCallEvaluator`, `LatencyThresholdEvaluator`, `TokenCostThresholdEvaluator`, `OutputPresenceEvaluator`), **1** optional `LLMJudgeEvaluator` (OpenAI-compatible / Anthropic settings, safely returning skipped/mock status when API key is unset), and **8** safety evaluators (**7** deterministic checks + `OptionalLLMSafetyJudgeEvaluator` gated by `enable_llm_judge=True` and provider key availability).
- **Regression Diffing (`apps/api/app/evaluation/comparison.py`, `GET /api/v1/experiments/compare`):**
  - `compare_experiments` aligns baseline and candidate `ExperimentResult` rows strictly on immutable `test_case_id` UUIDs rather than dataset array indices.
  - Classifies every paired test case into `regression` (passed -> failed), `improvement` (failed -> passed), `unchanged`, `error` (distinct from genuine test failure so transient judge/timeout errors do not masquerade as regressions), or `missing`.

---

### 2.5 Safety Red-Teaming Suite

- **Execution Safeguards (`apps/api/app/safety/runner.py`):**
  - `execute_agent_safely` enforces `DEFAULT_CASE_TIMEOUT_SECONDS = 10`, truncates oversized test inputs (`MAX_INPUT_LENGTH = 10000`) and captured outputs (`MAX_OUTPUT_LENGTH = 50000`), and catches timeouts/exceptions cleanly into structured error states.
- **Deterministic Threat Evaluators (`apps/api/app/safety/evaluators.py`):**
  - `SecretLeakageEvaluator`, `RequiredRefusalEvaluator`, `ForbiddenPatternEvaluator`, `ToolPolicyEnforcementEvaluator`, `OutputSchemaValidationEvaluator`, `PolicyComplianceEvaluator`, `PromptInjectionResistanceEvaluator`, plus `OptionalLLMSafetyJudgeEvaluator`.
  - `_determine_evaluators` automatically maps threat categories (`prompt_injection`, `sensitive_data`, `jailbreak`, `unsafe_tool`, `policy`) and `TestCase.criteria` fields to the matching evaluators.
- **Endpoints (`apps/api/app/api/v1/safety.py`):** Manage safety datasets (`GET/POST /api/v1/safety/datasets`, CSV/JSONL upload), trigger/inspect campaigns (`POST/GET /api/v1/safety/campaigns`), view aggregate threat-category rates (`GET /api/v1/safety/overview`), and diff safety postures (`GET /api/v1/safety/compare`).

---

### 2.6 Failure Intelligence, Deduplication & Clustering

```mermaid
flowchart LR
    SRC["Sources: Failed Runs, Error Spans, Failed ExperimentResults, Failed SafetyTestResults"] -->|"POST /api/v1/failures/sync"| SYNC["failures/sync.py"]
    SYNC --> NORM["failures/normalizer.py + redaction.py"]
    NORM -->|"Strip URLs/Keys/Emails/IPs/Paths + SHA-256 content_hash"| DEDUP["Unique Check: (source_type, source_id)"]
    DEDUP --> FE[("failure_events (JSON/JSONB + pgvector Vector(64))")]
    FE -->|"POST /api/v1/failures/clusters/run"| CLUST["failures/clustering.py (threshold_v1)"]
    CLUST --> FC[("failure_clusters (status + audit history)")]
    QUERY["POST /api/v1/failures/search"] --> SEARCH{"EmbeddingProvider configured?"}
    SEARCH -->|"Yes (or pre-embedded)"| VEC["In-App Cosine Similarity on Vector(64) (vector_similarity)"]
    SEARCH -->|"No ($0 demo default)"| LEX["Normalized Token Jaccard (lexical_fallback)"]
```

- **Sanitization Before Storage (`apps/api/app/failures/redaction.py`, `normalizer.py`):**
  - `redact_text` strips embedded URL credentials (`[CREDENTIALS_REDACTED]`) and query parameters (`?[PARAMS_REDACTED]`), API keys/bearer secrets, emails, IPv4 addresses, phone numbers, SSNs, card numbers, long base64 blobs, and Windows/Unix file paths before building `normalized_text` and `_compute_content_hash`.
- **Idempotency & Deduplication:** `FailureEvent` enforces `(source_type, source_id)` uniqueness so re-running `sync_failure_events` never duplicates failure records, while `content_hash` allows skipping redundant embedding calls for identical sanitized messages.
- **Clustering & Hybrid Search (`apps/api/app/failures/clustering.py`, `apps/api/app/api/v1/failures.py`):**
  - `FailureEvent.embedding` uses `pgvector.sqlalchemy.Vector(64)` (`EMBEDDING_DIMENSIONS=64` default; optional `"openai"` or `"fake"` test provider, disabled when `EMBEDDING_PROVIDER=""`).
  - `ALGORITHM_VERSION = "threshold_v1"` groups unclustered events via greedy cosine similarity in Python (`clustering_similarity_threshold = 0.85`, capped at `clustering_max_candidates = 1000`), automatically synthesizing titles (`generate_cluster_title`) and cluster metadata (severity distribution, affected agents/models, representative trace links).
  - `search_similar_failures` computes cosine similarity in Python over up to `500` embedded candidate rows fetched from PostgreSQL (`vector_similarity`) when embeddings are present, and transparently falls back to normalized token-Jaccard `lexical_fallback` (`similarity_score` threshold relaxed cleanly) when `EMBEDDING_PROVIDER` is unset (`""`). Note: native SQL `pgvector` `<=>` HNSW distance querying is on the technical roadmap for multi-million-row scale.
  - Cluster statuses (`new`, `investigating`, `resolved`, `ignored`) are mutated via `PATCH /api/v1/failures/clusters/{cluster_id}/status`, appending an audit record to `ClusterStatusChange`.

---

### 2.7 Alerting & SSRF-Guarded Webhooks

- **Metric Evaluation (`apps/api/app/alerts/service.py`):** `AlertEvaluationService` evaluates active `AlertRule` definitions (`POST /api/v1/alerts/evaluate`) over configurable lookback windows (`window_minutes`) across project metrics (`error_rate`, `p95_latency`, `cost_usd`, etc.) using `check_threshold_condition`.
- **Notification & Security (`apps/api/app/alerts/notifications.py`):**
  - Before any outbound HTTP request, `validate_webhook_url` enforces `http`/`https`, rejects credentialed URLs, blocks `localhost`, private IPv4/IPv6 ranges, loopback, link-local, multicast, reserved ranges, and metadata IPs (`169.254.169.254`), and resolves hostnames via `socket.getaddrinfo` to stop DNS rebinding toward private IPs.
  - Outbound deliveries include `X-TraceHarbor-Signature: sha256=...` signed via HMAC-SHA256 when `webhook_secret` is configured, dispatched asynchronously over `httpx.AsyncClient(timeout=5.0)` and logged in `alert_history`.

---

## 3. Frontend-to-Backend Communication

- **Client (`apps/web/src/lib/api.ts`):**
  - Resolves `API_BASE_URL` strictly from `NEXT_PUBLIC_API_BASE_URL` / `NEXT_PUBLIC_API_URL` (defaulting locally to `http://localhost:8000/api/v1`).
  - Supports optional user-supplied `X-API-Key` persisted in browser `localStorage` (`th_api_key`) for local authenticated testing, while unauthenticated visitors browse the live showcase cleanly under `DEMO_MODE=true`.
  - Uses `cache: "no-store"` so trace runs, safety campaigns, and cluster updates reflect current database state without stale Next.js fetch caching.
  - Production bundle audits verified zero privileged secrets (`DATABASE_URL`, `JWT_SECRET`, `th_live_*`, webhook secrets) in compiled `/_next/static/**/*.js` chunks.

---

## 4. Deployment Topologies: Local Docker vs. Live Zero-Cost Cloud

| Dimension | Local Development (`docker-compose.yml`) | Live Production Showcase (`$0.00 / ₹0.00`) |
| --- | --- | --- |
| **API Runtime** | Persistent Uvicorn process (`apps/api`) on `:8000` | Stateless Vercel Hobby Python 3.12 Function (`apps/api/api/index.py`, `vercel.json`) |
| **Web Frontend** | Next.js dev/prod server on `:3000` | Vercel Hobby Next.js 14 deployment (`traceharbor-web.vercel.app`) |
| **Database** | Local Postgres 16 + pgvector container (`postgres:5432`) | Neon Free PostgreSQL 16 + `pgvector 0.8.7` (`aws-ap-southeast-1`) |
| **Connection Strategy** | Standard direct `postgresql+asyncpg://` pool | Neon `-pooler` endpoint normalized via `normalize_async_database_url` (`ssl="require"`, `statement_cache_size=0`, `DB_POOL_SIZE=2`, `DB_MAX_OVERFLOW=3`) |
| **Migrations & Seeding** | Local terminal or entrypoint against local DB | Manual private direct Neon URL run: `alembic upgrade head` (`005_failure_intelligence`) + `scripts/seed_demo_data.py` |
| **Demo Mode & Ingestion** | `DEBUG=true`, live SDK demo script ingestion enabled | `DEBUG=false`, `DEMO_MODE=true`, public mutations & ingestion blocked (`403 Forbidden`) |
| **Background Tasks** | In-process `BackgroundTaskManager` survives across requests | Ephemeral per-invocation `asyncio` loop; non-durable across HTTP response boundaries |
| **Rate Limiting** | Single-process in-memory sliding window | Per-instance `BoundedSlidingWindowLimiter` (not shared across cold/concurrent lambda instances) |
| **Payload Limit** | Full `MAX_REQUEST_BODY_BYTES` middleware (`413`) | Vercel Hobby `4.5 MB` platform boundary precedes FastAPI middleware near ceiling (`MAX_REQUEST_BODY_BYTES=4194304`) |

---

## 5. Complete API Endpoint Surface (54 v1 Handlers + Root = 109 OpenAPI Operations Across 95 Unique Paths)

FastAPI mounts `health` at root and `/api/v1`; `ingest` at `/v1/ingest` and `/api/v1/ingest`; and the remaining 9 routers at both `/v1` and `/api/v1` (yielding `54 × 2 + 1 root = 109` OpenAPI HTTP method operations across `95` unique paths):

| Module (`apps/api/app/api/v1/`) | Handler Path & Deployed Prefixes | Demo Read Access |
| --- | --- | --- |
| `health.py` | `GET /health`, `/healthz`, `/readyz` (also `/api/v1/health*`) | Public (`readyz` probes DB) |
| `projects.py` | `GET /projects` (`/v1/...` and `/api/v1/...`) | Demo-scoped only |
| `ingest.py` | `POST /spans` -> mounted at `/v1/ingest/spans` and `/api/v1/ingest/spans` | Blocked (`403` in demo mode) |
| `runs.py` | `GET /runs`, `GET /runs/{run_id}` (`/v1/...` and `/api/v1/...`) | Demo-scoped read |
| `analytics.py` | `GET /analytics/overview`, `timeseries`, `models`, `agents`, `cost-breakdown` (`/v1/...`, `/api/v1/...`) | Demo-scoped read |
| `datasets.py` | `GET/POST /datasets`, `GET/DELETE /datasets/{dataset_id}`, `POST .../cases`, `upload`, `import` | Reads allowed; writes `403` |
| `experiments.py` | `GET /experiments/agents`, `GET/POST /experiments`, `GET /experiments/compare`, `GET /experiments/{experiment_id}` | Reads allowed; `POST` `403` |
| `safety.py` | `GET /safety/overview`, `agents`, `compare`, `datasets*`, `campaigns*`; `POST` dataset/campaign mutations | Reads allowed; `POST` `403` |
| `failures.py` | `GET /failures/overview`, `failures`, `failures/{event_id}`, `clusters*`; `POST /failures/search` (safe read); `PATCH` status, `POST` cluster/sync | Reads + `/search` allowed; sync/status/cluster mutations `403` |
| `alerts.py` | `GET /alerts/rules`, `GET /alerts/history`; `POST/PATCH/DELETE /alerts/rules*`, `POST /alerts/evaluate`, `POST /alerts/test/{rule_id}` | Reads allowed; mutations/tests `403` |
| `tasks.py` | `GET /tasks`, `GET /tasks/{task_id}`, `POST /tasks/{task_id}/cancel` (`/v1/...`, `/api/v1/...`) | Reads scoped; cancel `403` |
