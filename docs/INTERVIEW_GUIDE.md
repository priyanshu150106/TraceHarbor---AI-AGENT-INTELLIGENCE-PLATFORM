# TraceHarbor — Technical Interview Preparation Guide

> **Verified Release Baseline:** Commit `f83c737` on `main` | Live UI: `https://traceharbor-web.vercel.app` | Live API: `https://traceharbor-api.vercel.app` | Database: Neon Free PostgreSQL 16 + `pgvector 0.8.7` | CI: 174 passing tests (`153` backend unit/security + `11` PostgreSQL integration + `10` SDK tests) + 19 Next.js app page routes (`20` compiled routes including `/_not-found`) | Cost: `$0.00 / ₹0.00` per month.
>
> **Note on Demo Metrics:** All telemetry, benchmark scores, safety cases, failure clusters, and alert deliveries displayed on the live showcase are synthetic portfolio-demo records scoped to `DEMO_PROJECT_ID=00000000-0000-4000-a000-000000000001`.

---

## A. Project Explanations (Timed Pitches)

### 30-Second Pitch
> "TraceHarbor is an observability, evaluation, safety, and failure-intelligence platform for AI agents. Unlike traditional APMs that only see a slow HTTP 200, TraceHarbor captures parent-child agent trace trees via a non-blocking Python SDK, runs deterministic and LLM-judge regression suites, red-teams agents against prompt injection and secret leaks, and groups deduplicated failures using `pgvector` similarity or lexical fallback. I deployed it end-to-end at zero monthly cost on Vercel Hobby and Neon PostgreSQL 16."

### 60-Second Pitch
> "Modern AI agents run multi-step reasoning loops, retrieval calls, and external tools where conventional logs miss why an answer failed or cost too much. I built TraceHarbor—using FastAPI, SQLAlchemy async, Next.js 14, PostgreSQL 16 with `pgvector`, and a standalone Python SDK—to solve four problems in one workflow: trace ingestion with waterfall inspection, experiment comparison across golden datasets, adversarial safety red-teaming, and failure clustering.
>
> Key engineering highlights include a bounded background SDK queue (`5,000` spans max) with client-side PII redaction so agent apps never block; topological cycle checking on span DAG ingestion; strict tenant isolation with a read-only public demo guard; SSRF-protected HMAC webhook alerts; and `asyncpg` Neon PgBouncer pool normalization (`statement_cache_size=0`). It passes 174 automated CI checks including PostgreSQL 16 integration tests and runs live at `$0/month`."

### 2-Minute Explanation
> "When a tool-using LLM agent returns a broken answer or hangs for five seconds, standard web observability tells you an endpoint returned `200 OK`, not which reasoning step, retrieval query, or tool API caused it—or whether yesterday's prompt tweak quietly broke ten edge cases.
>
> I designed TraceHarbor around four connected subsystems sharing a PostgreSQL 16 + `pgvector` data model:
> 1. **SDK & Trace Ingestion:** Agents wrap execution with `@client.trace` and `with client.span(...)`. `TraceHarborClient` redacts sensitive keys (`redact_sensitive_data`) and truncates payloads (`10,000` chars default) before handing spans to a daemon `HttpTransport` thread backed by a bounded `5,000`-item queue. On the FastAPI backend (`POST /v1/ingest/spans` and `POST /api/v1/ingest/spans`), payloads pass a 4 MB streaming byte guard, sliding-window rate limiting, SHA-256 API key resolution, and topological DAG sorting (`MAX_BATCH_SIZE=500`) that rejects self-parenting and cycles before insert.
> 2. **Automated Evaluation & Regression Comparison:** Golden test datasets benchmark explicit whitelisted server-side `BaseAgentAdapter` implementations across 19 registered evaluators (10 deterministic rule evaluators, 8 safety evaluators, and 1 optional LLM judge). `compare_experiments` pairs baseline vs. candidate rows by immutable `test_case_id` and separates genuine regressions from infrastructure/judge errors.
> 3. **Adversarial Safety Red-Teaming:** Dedicated safety evaluators check canary secret leakage, jailbreak refusals, unauthorized tool invocation, and prompt-injection patterns under a 10-second per-case execution timeout.
> 4. **Failure Intelligence & Alerting:** Failed runs, spans, evaluations, and safety tests are normalized, PII-redacted via compiled regexes, deduplicated via `(source_type, source_id)` and SHA-256 `content_hash`, clustered with greedy cosine similarity (`threshold_v1`), and searchable via `pgvector` vectors or token-Jaccard `lexical_fallback` when embeddings are disabled to keep production cost at zero. Alerts guard outbound webhooks with SSRF private-IP/DNS validation and HMAC-SHA256 signatures."

### 5-Minute Explanation
1. **Context & Motivation (0:45):** Explain the gap between stateless HTTP APM and stateful compound AI systems (token cost, nested LLM/tool spans, stochastic regressions, untrusted prompt injection surface).
2. **Core Ingestion & Data Model (1:15):** Walk through `packages/sdk-python/src/traceharbor/client.py` + `transport.py` -> `apps/api/app/api/v1/ingest.py` (`_sort_spans_topologically`) -> PostgreSQL `runs` & self-referential `spans` tables + `AnalyticsService` windows (`24h`/`7d`/`30d`).
3. **Evaluation & Safety Isolation (1:15):** Explain `agent_registry` (explicit adapter allowlist instead of arbitrary dynamic imports), `evaluator_registry` (19 evaluators), `compare_experiments` immutable `test_case_id` matching, and `safety/runner.py` timeouts/truncation.
4. **Failure Intelligence & Alerting (1:00):** Explain `failures/sync.py` -> `redaction.py` -> `normalizer.py` `(source_type, source_id)` idempotency -> `clustering.py` cosine vs. token-Jaccard fallback -> `alerts/notifications.py` SSRF & HMAC.
5. **Security & Zero-Cost Serverless Engineering (0:45):** Walk through `auth.py` (SHA-256 key hashes, `th_live_` vs. read-only `th_demo_`, demo scoping), `database.py` (`normalize_async_database_url` stripping `channel_binding` & adding `statement_cache_size=0` for Neon `-pooler`), and honest serverless trade-offs (4.5 MB Vercel ceiling, per-instance rate limits, non-durable `asyncio` background tasks).

---

## B. Architecture Questions (Grounded in Code)

### 1. Why FastAPI?
- Native `async`/`await` execution fits I/O-bound database queries (`asyncpg`), outbound `httpx` webhook calls, and optional async LLM judge calls without blocking worker threads.
- Pydantic v2 request/response schemas (`apps/api/app/schemas/*.py`) give strict type validation, boundary enforcement (`ge=0`, `max_length`), flexible union formats (`IngestBatchRequest` accepting `{"runs", "spans"}` or a raw list of spans), and automatic OpenAPI docs.
- Starlette ASGI middleware hooks cleanly support pure streaming body byte-counting (`ContentLengthLimitMiddleware`) and correlation ID propagation.

### 2. Why Next.js?
- Next.js 14 App Router organizes complex multi-page views cleanly across 19 application page routes (`20` including `/_not-found` — `/runs/[id]` waterfall, `/experiments/compare`, `/safety`, `/failures/clusters`, `/failures/search`, `/alerts`), with fast static asset bundling on Vercel Hobby.
- Clean client-side boundary (`apps/web/src/lib/api.ts`) ensures zero database credentials or backend secrets are ever bundled into `/_next/static/**/*.js`.

### 3. Why PostgreSQL?
- TraceHarbor manages tightly relational entities (`Project` -> `Run` -> nested `Span`, `Dataset` -> `TestCase`, `Experiment` -> `ExperimentResult`, `FailureEvent` -> `FailureCluster` -> `ClusterStatusChange`) alongside flexible JSON metadata (`JSONType` using PostgreSQL `JSONB` in prod and `JSON` in SQLite unit tests).
- ACID transactions, unique composite constraints like `(source_type, source_id)`, and `pgvector` let one database serve transactional telemetry, analytics, and vector search at `$0/month` without synchronizing Postgres and a separate vector DB.

### 4. Why `pgvector`?
- Eliminates operational overhead and extra hosting cost of a dedicated vector store (Pinecone/Qdrant) for failure similarity search and clustering.
- `FailureEvent` stores normalized vectors directly alongside `project_id`, severity, and trace linkage via `pgvector.sqlalchemy.Vector`, keeping multi-tenant isolation enforced in the same ACID SQL query.

### 5. Why SQLAlchemy?
- SQLAlchemy 2.0 Async with `asyncpg` provides typed ORM models (`apps/api/app/models/`), dialect-portable column types (`JSONType`), clean Alembic schema migrations (`001` through `005`), and easy test dependency overrides (`get_db` swapped to async in-memory SQLite in unit tests while CI still tests real PostgreSQL 16 + `pgvector`).

### 6. Why build a Python SDK instead of telling users to `POST` JSON manually?
- Agents should not couple telemetry lifecycle, exception capture, PII redaction, batching, retry backoff, or bounded queue protection directly into business prompts.
- `TraceHarborClient` uses `contextvars` so nested `@client.trace` functions and `client.span` blocks automatically maintain parent-child `span_id` linkage across call stacks without threading IDs manually through every helper signature.

### 7. How are spans ingested?
1. Client SDK accumulates spans in a thread-safe bounded `queue.Queue(maxsize=5000)` and flushes batches asynchronously on `batch_size=50`, `flush_interval=2.0s`, or `atexit.register(shutdown)` (`__init__.py`).
2. `POST /v1/ingest/spans` (and `/api/v1/ingest/spans`) authenticates a live key (`th_live_`), rejecting demo keys or unauthenticated callers (`403`/`401`), enforces `MAX_BATCH_SIZE = 500`, normalizes spans into parent-before-child topological order (`_sort_spans_topologically`), verifies external parent spans exist in the DB, and persists runs and spans inside a database transaction.

### 8. How is nested trace data represented?
- Normalized relationally using self-referential parent pointers (`Span.parent_span_id` -> `spans.id`) and `Run.id` (`Span.run_id`).
- Keeping rows flat in PostgreSQL avoids deeply nested document mutation limits and supports direct per-span filtering (`span_type`, `status`, `model`) and cost sums, while the API returns spans ordered chronologically so the React trace waterfall reconstructs the indentation tree cleanly.

### 9. How does tenant isolation work?
- Every protected route injects `project_id = Depends(resolve_project_id)` (`apps/api/app/core/auth.py`).
- Live keys resolve strictly to `api_key.project_id`; supplying a mismatched `project_id` query parameter immediately fails with `403 Forbidden`.
- Resource-level lookups (`/runs/{run_id}`, `/failures/{event_id}`, `/failures/clusters/{cluster_id}`, `/tasks/{task_id}`) compare `record.project_id != project_id` and return `404` so callers cannot enumerate cross-tenant UUIDs.
- Unauthenticated public demo access requires `DEMO_MODE=true`, resolves strictly to `DEMO_PROJECT_ID`, rejects mutations with `403`, and forbids querying any other project ID.

### 10. How are experiments executed?
- `POST /api/v1/experiments` validates `agent_name` against `agent_registry` (an explicit server-side registry of `BaseAgentAdapter` classes so untrusted names or arbitrary imports are impossible).
- In persistent mode or sync execution, `evaluation/runner.py` iterates test cases in the dataset (`max_dataset_cases = 500`), runs the adapter, collects candidate outputs/telemetry, executes explicit + criteria-inferred evaluators from `evaluator_registry`, and records per-case results and aggregate `pass_rate`.

### 11. How are evaluation results stored?
- `Experiment` captures header metadata (`dataset_id`, `agent_name`, `agent_version`, `status`, `pass_rate`, `summary_scores`).
- Each test case execution writes an `ExperimentResult` row linking `experiment_id` and immutable `test_case_id`, storing `passed` boolean, structured `status` (`passed`, `failed`, `error`), `scores` JSON map, and per-evaluator `details` explanations.

### 12. How are regressions identified?
- `compare_experiments` (`apps/api/app/evaluation/comparison.py`, exposed via `GET /api/v1/experiments/compare`) aligns baseline and candidate `ExperimentResult` rows by immutable `test_case_id` rather than positional array index.
- Transitions from `passed -> failed` classify as `regression`, `failed -> passed` as `improvement`, identical outcomes as `unchanged`, missing baseline/candidate pairs as `missing`, and execution crashes/timeouts separately as `error` so transient judge/timeout errors aren't miscounted as quality regressions.

### 13. How are failures deduplicated?
- **Source Idempotency:** `FailureEvent` applies a unique identity on `(source_type, source_id)` so repeatedly scanning via `POST /api/v1/failures/sync` skips already-ingested failed runs, spans, experiments, and safety results.
- **Content Hashing:** `normalizer.py` passes raw error messages through `redaction.py` first (`redact_text` + normalization) and hashes the sanitized text into SHA-256 `content_hash`, allowing duplicate normalized messages across occurrences to be recognized identically and skip redundant embeddings.

### 14. How does semantic clustering work?
- `FailureEvent.embedding` uses `pgvector.sqlalchemy.Vector(64)` (`EMBEDDING_DIMENSIONS=64` default). `apps/api/app/failures/clustering.py` (`ALGORITHM_VERSION = "threshold_v1"`) loads up to `clustering_max_candidates = 1000` normalized project events, compares embeddings in Python using `cosine_similarity`, attaches events when `similarity >= 0.85`, or mints a new cluster once `min_cluster_size >= 2` matches form. Note: native PostgreSQL `<=>` SQL distance queries are deferred to the scaling roadmap.
- `compute_cluster_metadata` aggregates dominant category, severity counts, affected agents/models, timestamps, representative traces, and auto-generates cluster titles (`generate_cluster_title`).

### 15. What happens when embeddings are disabled?
- By design in `EMBEDDING_PROVIDER=""` (`$0` demo configuration), `get_embedding_provider()` returns `None`.
- `search_similar_failures` (`apps/api/app/failures/clustering.py`) smoothly branches into its deterministic `lexical_fallback` path: tokenizes normalized error text, computes Jaccard similarity (`lexical_similarity`) with a relaxed threshold (`max(0.1, threshold - 0.4)`), returns ranked matches (`method="lexical_fallback"`), and surfaces `"Lexical Fallback (Token Jaccard)"` honestly in the `/failures/search` UI.

### 16. How does webhook security work?
- `validate_webhook_url` (`apps/api/app/alerts/notifications.py`) blocks non-HTTP(S) schemes, URL credentials (`user:pass@host`), `localhost`, RFC1918 private IPs, loopback (`127.0.0.0/8`, `::1`), link-local / cloud metadata (`169.254.169.254`), and resolves target hostnames via DNS before opening a connection to prevent SSRF toward internal network services.
- Every outbound delivery wraps the JSON payload in an HMAC-SHA256 signature (`X-TraceHarbor-Signature: sha256=...`) when `webhook_secret` is configured, executes inside a strict `5.0s` `httpx.AsyncClient` timeout, and masks internal connection exceptions in stored `alert_history` errors.

---

## C. Computer Science & Backend Concepts Applied

1. **REST APIs:** Resource-oriented endpoints (`projects`, `runs`, `datasets`, `experiments`, `safety`, `failures`, `alerts`, `tasks`) mounted versioned at `/v1` and `/api/v1`, returning consistent status codes (`200`, `400`, `401`, `403`, `404`, `413`, `429`) and paginated envelopes (`page`, `page_size`, `total`, `total_pages`).
2. **Authentication & Authorization:** Distinguishes *authentication* (SHA-256 `hash_api_key` matching an active `ApiKey` record) from *authorization* (live read/write vs. `th_demo_` read-only vs. project tenant boundary enforcement).
3. **Async Programming:** FastAPI async route handlers share a cooperative event loop with non-blocking `asyncpg` I/O and `httpx.AsyncClient` network dispatches, avoiding thread-per-connection overhead.
4. **Database Transactions:** Ingestion, failure clustering updates (`db.commit()` atomically updating clusters + `FailureEvent.cluster_id` FKs), and demo seeding run inside ACID SQLAlchemy async session scopes with automatic `rollback()` on exception.
5. **Connection Pooling:** SQLAlchemy async engine (`database.py`) reuses connections safely across requests via configurable `DB_POOL_SIZE` (`2` in serverless), `DB_MAX_OVERFLOW` (`3`), `DB_POOL_RECYCLE=300`, and `pool_pre_ping=True`.
6. **Indexing:** Composite PostgreSQL indexes isolate multi-tenant reads by `project_id`, timestamps, and `(source_type, source_id)` uniqueness, alongside `pgvector` support on `FailureEvent.embedding` (migrations `001`–`005`).
7. **Vector Similarity:** Maps normalized error descriptions into dense vectors (`Vector` column) to capture semantic equivalence across phrasing differences rather than exact substring matches.
8. **Cosine Distance / Similarity:** Normalized dot product `a · b / (||a|| ||b||)` implemented cleanly in `cosine_similarity` measures directional angle between error embeddings independent of text length.
9. **Caching:** Frontend disables stale Next.js fetch caching (`cache: "no-store"`) for live operational correctness, while `FailureEvent.content_hash` deduplicates identical error strings to avoid repeating embedding computations.
10. **Idempotency:** Failure sync uses `(source_type, source_id)` constraints (`failures/sync.py`), and `scripts/seed_demo_data.py` checks/upserts synthetic demo records safely without duplicating rows on repeat runs.
11. **Retry Logic:** SDK `HttpTransport` implements bounded exponential retry (`max_retries=3`, `backoff_factor=0.5`), and `BackgroundTaskManager` tracks retries cleanly (`retries=3` limit) on async backend tasks.
12. **Rate Limiting:** `BoundedSlidingWindowLimiter` maintains per-key monotonic timestamps pruned over a 60-second window inside a `10,000`-entry LRU `OrderedDict`, emitting HTTP `429` + `Retry-After` headers.
13. **Background Task Limitations:** `BackgroundTaskManager` keeps `asyncio.Task` objects in process RAM; works cleanly in local persistent Uvicorn, whereas serverless Vercel invocations can freeze/terminate loops once HTTP responses finish (documented honestly + blocked in public demo).
14. **Exception Handling:** Global FastAPI handlers (`main.py`) unwrap `ExceptionGroup` `PayloadTooLargeError` exceptions into clean `413` JSON responses and replace unexpected 500 stack traces with correlation-ID-tagged opaque error messages.
15. **Structured Logging:** `structlog` binds `request_id` (`CorrelationIdMiddleware`) onto every log line while keeping secrets/database credentials and raw API keys out of log payloads.
16. **Multi-Tenancy:** Shared-database, shared-schema multi-tenancy enforced via mandatory `project_id` scoping resolved server-side from verified API credentials (never trusting arbitrary client tenant headers/params).
17. **CI/CD:** GitHub Actions workflow runs backend `ruff` linting + unit/security tests, real PostgreSQL 16 + `pgvector` Alembic integration tests (all 11 tests), standalone SDK pytest checks, and Next.js TypeScript + ESLint + production build checks on every push.

---

## D. Difficult Interviewer Questions (Implemented vs. Limitations vs. Future)

Every answer below separates **(1) Currently Implemented**, **(2) Implemented with Limitations**, and **(3) Proposed Future Improvement**.

### 1. Why build TraceHarbor instead of using LangSmith, Langfuse, or Helicone?
- **Currently Implemented:** Unified single-stack portfolio platform combining tracing (`Run`/`Span` waterfalls), 19 evaluation/safety scorers, vector/lexical failure clustering, and SSRF-safe webhook alerts on open PostgreSQL 16 + `pgvector`.
- **Implemented with Limitations:** Targets one Python SDK protocol (`TraceHarborClient` -> `POST /v1/ingest/spans`) rather than offering broad multi-language OTLP collectors or prompt playgrounds.
- **Proposed Future Improvement:** Add an OTLP/HTTP ingestion bridge while keeping zero external database lock-in.

### 2. How is TraceHarbor different from conventional application logging (ELK / CloudWatch / Datadog)?
- **Currently Implemented:** Persists parent-child execution trees (`Span.parent_span_id`), per-span token/cost metrics, regression comparisons aligned on immutable `test_case_id`, and redacted failure clusters.
- **Implemented with Limitations:** Analytics latencies (`p95_duration_ms`) load matching run durations into Python (`calculate_percentile`) rather than SQL window aggregates.
- **Proposed Future Improvement:** Move percentile calculations into native SQL `percentile_cont` and materialized rollups.

### 3. How would you handle 1,000,000 spans per day (~12 spans/sec average, burstier at peak)?
- **Currently Implemented:** Synchronous `POST /v1/ingest/spans` and `POST /api/v1/ingest/spans` persist batches up to `MAX_BATCH_SIZE = 500` inside an `asyncpg` transaction (`DB_POOL_SIZE=2` in Vercel serverless).
- **Implemented with Limitations:** Every request writes directly to Neon/Postgres inside the HTTP handler (`max_request_body_bytes=4MB`), with no decoupled queue buffer or range-partitioned span tables yet.
- **Proposed Future Improvement:** Place Kafka/SQS/Redis Streams in front of worker pools writing daily/monthly partitioned `spans` tables, plus read replicas for dashboard analytics.

### 4. What happens if an ingestion request is duplicated (network retry)?
- **Currently Implemented:** `ingest.py` looks up existing `Run.id` and `Span.id` primary keys sent by the SDK and updates mutable fields rather than inserting duplicate rows; downstream failure sync deduplicates strictly via `(source_type, source_id)` unique constraints.
- **Implemented with Limitations:** Partial retries mid-batch without an explicit `Idempotency-Key` header can re-apply non-empty fields on existing records.
- **Proposed Future Improvement:** Enforce explicit `Idempotency-Key` caching and `ON CONFLICT DO NOTHING` semantics for immutable telemetry attributes.

### 5. How would you scale the ingestion system independently from the dashboard?
- **Currently Implemented:** `ingest.py`, `analytics.py`, and other 9 routers share one FastAPI application mounted at `/v1` and `/api/v1`.
- **Implemented with Limitations:** Ingestion spikes share DB connection pools (`DB_POOL_SIZE=2`, `DB_MAX_OVERFLOW=3`) and Vercel compute with dashboard queries.
- **Proposed Future Improvement:** Deploy `ingest_router` as an isolated container service writing to primary Postgres while routing dashboard queries to a read replica.

### 6. What would happen if an experiment/sync worker crashes mid-run?
- **Currently Implemented:** Experiments persist individual `ExperimentResult` rows cleanly; `BackgroundTaskManager` tracks `asyncio.Task` retries (`retries=3`) in process RAM (`MAX_RETAINED_TASKS=500`).
- **Implemented with Limitations:** `BackgroundTaskManager` is strictly in-memory (`OrderedDict`); in Vercel serverless functions, freezing/recycling after an HTTP response can terminate unfinished background loops cleanly, and there is no cross-instance distributed queue.
- **Proposed Future Improvement:** Move background execution to a persistent PostgreSQL job outbox table or Celery/Temporal workers resuming per immutable `test_case_id`.

### 7. How would you handle zero-downtime database schema migrations?
- **Currently Implemented:** Sequential Alembic migrations `001`–`005` run as a pre-deploy administrative step against PostgreSQL 16 (validated in CI).
- **Implemented with Limitations:** Additive-only discipline is manual rather than automated with multi-phase online lock checks.
- **Proposed Future Improvement:** Standardize expand-and-contract rollouts using `CREATE INDEX CONCURRENTLY`, dual-read/write transitions, and staged cleanup releases.

### 8. Why did PgBouncer / Neon break default `asyncpg`, and how did you fix it?
- **Currently Implemented:** `normalize_async_database_url` (`apps/api/app/core/database.py`) converts `postgres://`/`postgresql://` -> `postgresql+asyncpg://`, moves `sslmode=require` into `connect_args["ssl"]`, strips `channel_binding`, and sets `statement_cache_size=0` whenever `-pooler` appears in the host.
- **Implemented with Limitations:** Pool sizes are tuned conservatively per lambda (`DB_POOL_SIZE=2`, `DB_MAX_OVERFLOW=3`), and Alembic uses Neon's direct non-pooled endpoint for schema locking.
- **Proposed Future Improvement:** Monitor Neon CU-hours and migrate high-concurrency workloads to dedicated PgBouncer + persistent container instances.

### 9. How do you mitigate SSRF and Prompt Injection risks inside the platform itself?
- **Currently Implemented:** `validate_webhook_url` (`alerts/notifications.py`) blocks non-HTTP(S), URL credentials, `localhost`, private/loopback/link-local CIDRs, `169.254.169.254`, and DNS-resolved private hosts; `agent_registry` runs only explicit whitelisted `BaseAgentAdapter` classes (`10s` timeout, `10K`/`50K` length caps in `safety/runner.py`).
- **Implemented with Limitations:** Reduces risk rather than eliminating TOCTOU DNS rebinding or HTTP redirect hops (`follow_redirects` defaults) completely, and cannot host arbitrary user-uploaded Python code.
- **Proposed Future Improvement:** Disable outbound redirects (`follow_redirects=False`), pin resolved IPs at socket connect, and isolate untrusted customer agents in Firecracker/gVisor sandboxes.

### 10. Vector similarity vs. keyword search—why support both?
- **Currently Implemented:** Schema stores `pgvector.sqlalchemy.Vector(64)` embeddings, `search_similar_failures` computes Python cosine similarity across up to `500` embedded candidates (`vector_similarity`), and falls back cleanly to token-Jaccard `lexical_fallback` (`78%` match on live demo timeout search) when `EMBEDDING_PROVIDER=""`.
- **Implemented with Limitations:** Live `$0` demo runs purely on `lexical_fallback`, and `vector_similarity` currently scores candidate rows in Python rather than executing native SQL `<=>` ANN index queries.
- **Proposed Future Improvement:** Populate `text-embedding-3-small` or local HuggingFace vectors asynchronously and combine native `pgvector` HNSW SQL cosine search (`<=>`) with Postgres `tsvector` BM25 via RRF.

### 11. How do you prevent bad/false clustering?
- **Currently Implemented:** `redaction.py` strips PII/IPs/paths/URLs before similarity comparison; `threshold_v1` enforces `0.85` cosine threshold, `clustering_max_candidates = 1000`, and `min_cluster_size >= 2` within single `project_id` boundaries.
- **Implemented with Limitations:** Greedy sequential assignment is order-sensitive on initial centroids and lacks automated cluster splitting if drift occurs.
- **Proposed Future Improvement:** Compute intra-cluster cohesion metrics and add split/merge triage controls linked to `ClusterStatusChange`.

### 12. Where could a multi-tenant isolation bug sneak in, and how did you test against it?
- **Currently Implemented:** `resolve_project_id` (`auth.py`) enforces `403` on query-param `project_id` mismatches and detail routes verify `record.project_id != project_id` -> `404`; verified by security tests under `apps/api/app/tests/` (part of the 153 passing unit/security tests).
- **Implemented with Limitations:** Enforced via FastAPI dependencies and SQL `WHERE` filters rather than PostgreSQL Row-Level Security (RLS) policies; relies on every new query preserving explicit `project_id` predicates.
- **Proposed Future Improvement:** Add PostgreSQL RLS session variables set per transaction (`SET LOCAL app.current_project_id = ...`) as defense-in-depth.

### 13. What are the real trade-offs of hosting FastAPI serverless on Vercel Hobby?
- **Currently Implemented:** Zero-cost live portfolio deployment behind Vercel edge TLS (`apps/api/api/index.py`) serving Neon PostgreSQL 16 + `pgvector`.
- **Implemented with Limitations:** Cold starts + Neon compute wake-up delays, Vercel `4.5 MB` platform body limit preceding FastAPI `413` middleware near `4.25 MB`, non-durable `asyncio` tasks, and per-instance rate limits.
- **Proposed Future Improvement:** Deploy the existing `apps/api/Dockerfile` on always-on container infrastructure once real multi-tenant SLA traffic justifies paid hosting.

### 14. Can attackers bypass your rate limiter right now?
- **Currently Implemented:** `BoundedSlidingWindowLimiter` tracks per-IP (`60` rpm demo) / per-key (`300` rpm auth) sliding windows inside a `10,000`-key LRU `OrderedDict`, using right-to-left `X-Forwarded-For` + `X-Vercel-Forwarded-For` validation in `get_client_ip`.
- **Implemented with Limitations:** Because counters are stored per warm serverless instance without external Redis state, distributed traffic or parallel lambda cold starts can bypass single-instance counts; proxy IP accuracy also relies on `PROXY_HEADERS_ENABLED` / trusted Vercel headers.
- **Proposed Future Improvement:** Back `RateLimitMiddleware` with shared Redis/Upstash atomic counters plus edge WAF rate rules.

### 15. What is your biggest architectural regret / what would you refactor first?
- **Currently Implemented:** In-memory `BackgroundTaskManager` kept zero-dependency Docker startup fast (`0` broker setup).
- **Implemented with Limitations:** Couples async jobs (`sync`, `clustering`, `experiments`, `safety`) to process lifetime, making serverless execution non-durable across HTTP responses.
- **Proposed Future Improvement:** Introduce a thin `TaskQueue` abstraction backed by a PostgreSQL outbox table so local development stays zero-dependency while cloud execution becomes durable.

---

## E. Source-Code Walkthrough Guide (15 Essential Files)

If asked to share screen and walk through the codebase in an interview, open these files in order:

1. `apps/api/app/main.py` — Lifespan startup safety checks, global exception handlers (`ExceptionGroup` 413 unwrap), middleware order, and `/v1` + `/api/v1` mounts.
2. `apps/api/app/core/config.py` — Pydantic `Settings`, strict pool/body/rate/eval bounds (`max_request_body_bytes`, `clustering_similarity_threshold`).
3. `apps/api/app/core/database.py` — `normalize_async_database_url` (Neon `-pooler` `statement_cache_size=0` & SSL fix) and async session dependency.
4. `apps/api/app/core/auth.py` — SHA-256 `hash_api_key`, `th_live_` vs. `th_demo_`, `SAFE_READ_POST_PATHS`, and `resolve_project_id` multi-tenant boundary.
5. `apps/api/app/core/middleware.py` & `rate_limit.py` — Streaming `receive` 413 byte guard + LRU `BoundedSlidingWindowLimiter` + right-to-left IP parsing.
6. `packages/sdk-python/src/traceharbor/__init__.py`, `client.py`, `truncation.py` & `transport.py` — Non-blocking `@trace`/`span`, `contextvars`, `redact_sensitive_data`/`truncate_value`, `atexit` shutdown, bounded queue (`5,000`), retry backoff.
7. `apps/api/app/api/v1/ingest.py` — Mounted at `/v1/ingest/spans` and `/api/v1/ingest/spans`, `MAX_BATCH_SIZE=500`, `_sort_spans_topologically` cycle detection, atomic persistence.
8. `apps/api/app/models/failure.py` & `run.py` — Core SQLAlchemy schema, `pgvector` `Vector` column, `JSONType`, composite constraints.
9. `apps/api/app/evaluation/registry.py` & `runner.py` — 19 evaluators (`EvaluatorRegistry`), `BaseAgentAdapter` allowlist, per-case score persistence.
10. `apps/api/app/evaluation/comparison.py` — `compare_experiments` aligning baseline vs. candidate by immutable `test_case_id` and separating `error` status.
11. `apps/api/app/safety/runner.py` & `evaluators.py` — `execute_agent_safely` (`10s` timeout, `10K`/`50K` length guards) and 8 threat evaluators.
12. `apps/api/app/failures/redaction.py` & `normalizer.py` — Regex PII/credential stripping (`_COMPILED_PATTERNS`) and `(source_type, source_id)` + SHA-256 dedup.
13. `apps/api/app/failures/clustering.py` — `threshold_v1` cosine clustering, `compute_cluster_metadata`, and `search_similar_failures` (`vector_similarity` vs. `lexical_fallback`).
14. `apps/api/app/alerts/notifications.py` — `validate_webhook_url` SSRF/private-IP/DNS block + HMAC-SHA256 `X-TraceHarbor-Signature`.
15. `apps/web/src/lib/api.ts` — Frontend API client verifying demo-safe public URLs, `no-store` fetches, and optional `localStorage` key injection.
