# TraceHarbor — Recruiter & Interview Project Pitch

- **Baseline Reference:** Commit `a1af804` (`main`) | Consistent with [INTERVIEW_GUIDE.md](INTERVIEW_GUIDE.md).
- **Important Framing:** TraceHarbor is an independent personal engineering portfolio project; public live metrics are synthetic demonstration data.

---

## 1. One-Line Description
TraceHarbor is a full-stack observability, regression evaluation, adversarial safety, and failure-intelligence platform for compound AI agents built with FastAPI, Next.js 14, PostgreSQL 16 + `pgvector`, and a non-blocking Python SDK.

---

## 2. 30-Second Elevator Pitch
> "I built **TraceHarbor** to solve why standard HTTP monitoring fails on AI agents—a `200 OK` response hides nested tool timeouts, prompt regressions, and security leaks. My platform instruments agent call trees via a non-blocking Python SDK, benchmarks candidate agents across 19 evaluation and safety scorers, clusters PII-redacted failures with PostgreSQL 16 + `pgvector`, and runs live with 174 passing CI tests at zero monthly cost on Vercel Hobby and Neon Free."

---

## 3. 60-Second Technical Pitch
> "Multi-step AI agents weave together chain prompts, tool APIs, and LLM calls, making conventional request logs inadequate for debugging latency or silent quality drift. I engineered **TraceHarbor** across four integrated subsystems sharing PostgreSQL 16 and `pgvector`:
> 1. A non-blocking Python SDK (`packages/sdk-python`) using `contextvars` nesting, client-side PII redaction, bounded 5,000-span backpressure queueing, and topological DAG ingestion (`POST /v1/ingest/spans`) that rejects span cycles.
> 2. An evaluation engine running allowlisted `BaseAgentAdapter` classes across 19 registered evaluators and aligning baseline vs. candidate regressions on immutable `test_case_id`.
> 3. An adversarial safety suite scoring prompt injection, jailbreak refusal, canary secret leakage, and unauthorized tool usage inside 10-second timeouts.
> 4. An idempotent failure-clustering pipeline with regex secret/PII scrubbing, `threshold_v1` similarity clustering, deterministic lexical fallback search, and SSRF-safe HMAC webhooks—using SHA-256 hashed API key authentication (`hash_api_key`) paired with `resolve_project_id` tenant scoping and read-only demo enforcement.

---

## 4. Three Strongest Engineering Accomplishments
1. **End-to-End Multi-Subsystem Architecture Under CI:** Designed and shipped a cohesive monorepo (`FastAPI` + `PostgreSQL 16/pgvector` + `Next.js 14` + `Python SDK`) verified by **174 automated tests** (153 unit/security, 11 real PostgreSQL integration, 10 SDK tests) across 54 backend handlers and 19 Next.js page routes.
2. **Production-Minded Serverless & Database Engineering at `$0/month`:** Solved Neon PgBouncer prepared-statement and SSL driver incompatibilities (`normalize_async_database_url` setting `statement_cache_size=0`), added streaming `413` body guards, and deployed the live showcase on Vercel Hobby + Neon Free.
3. **Defense-in-Depth Access & Abuse Controls:** Separated SHA-256 credential authentication (`hash_api_key`) from tenant isolation (`resolve_project_id` + explicit `project_id` DB predicates + read-only `DEMO_MODE`), compiled regex PII redaction prior to failure persistence, and added SSRF private-IP/DNS validation on outbound HMAC-signed webhooks.

*(Hosted live on currently free-tier Vercel Hobby + Neon Free + GitHub Free plans, subject to provider quotas, cold starts, and platform terms.)*

---

## 5. Three Difficult Engineering Problems Solved
1. **Asyncpg + Neon PgBouncer Pooling Breakage:** Neon `-pooler` endpoints reject prepared-statement caching across pooled backend connections and pass query kwargs (`sslmode`, `channel_binding`) unsupported by `asyncpg`. Solved cleanly in `database.py` by transforming driver prefixes, binding `ssl="require"`, and setting `statement_cache_size=0` automatically for `-pooler` hosts.
2. **Non-Blocking SDK Telemetry & Cycle-Safe Ingestion:** Ensured instrumented host agents never block or crash during backend outages by pairing bounded `queue.Queue(maxsize=5000)` backpressure and exponential backoff with server-side topological sorting (`_sort_spans_topologically`) that detects circular parent-child references before database writes.
3. **Zero-Cost Semantic Failure Search Without Breaking Tests:** Kept failure search operational both when `EMBEDDING_PROVIDER` is configured (`Vector(64)` cosine similarity) and when omitted at `$0/month` (`lexical_fallback` via normalized token Jaccard), while deduplicating ingestion cleanly on `(source_type, source_id)`.

---

## 6. Five Implementation Details Worth Discussing in Interviews
1. **`_sort_spans_topologically` (`apps/api/app/api/v1/ingest.py`):** Prevents foreign-key violations and rejects self-parenting or cyclic span graphs in `POST /v1/ingest/spans`.
2. **`resolve_project_id` & `SAFE_READ_POST_PATHS` (`apps/api/app/core/auth.py`):** Permits read-only failure similarity search (`POST /api/v1/failures/search`) in public demo mode while rejecting all mutations and cross-tenant `project_id` queries with `403`.
3. **`compare_experiments` (`apps/api/app/evaluation/comparison.py`):** Matches baseline/candidate outcomes on immutable `test_case_id` and separates execution `error` status from true `regression` deltas.
4. **`validate_webhook_url` (`apps/api/app/alerts/notifications.py`):** Checks URL schemes, credentials, RFC1918/loopback/link-local CIDRs, `169.254.169.254`, and DNS lookups prior to dispatching HMAC-SHA256 payloads.
5. **Streaming `ContentLengthLimitMiddleware` & Right-to-Left Proxy Parsing (`middleware.py`, `rate_limit.py`):** Wraps ASGI `receive` to enforce 4 MB limits even on chunked transfers without `Content-Length`, and parses `X-Vercel-Forwarded-For` / rightmost `X-Forwarded-For` safely.

---

## 7. Five Honest Limitations & Future Improvements
1. **In-Memory Background Tasks vs. Durable Queue:** `BackgroundTaskManager` tracks `asyncio` tasks in process memory (`OrderedDict`); serverless function termination drops unawaited work. *Next:* PostgreSQL transactional outbox / persistent worker queue.
2. **Per-Instance Rate Limiting vs. Global Shared State:** `BoundedSlidingWindowLimiter` runs inside each warm lambda container. *Next:* Redis/Upstash atomic sliding-window backend.
3. **Python-Side Cosine Scoring & Unset Embeddings:** With `EMBEDDING_PROVIDER=""`, live search uses `lexical_fallback`, and embedded similarity currently loads up to `500` project candidates in Python. *Next:* Async embedding generation + native SQL `pgvector` `<=>` HNSW queries.
4. **Vercel Platform Payload Envelope & Cold Starts:** Edge ~4.5 MB invocation limits and Neon compute auto-suspend latency occur on free serverless infrastructure. *Next:* Always-on container deployment via existing `apps/api/Dockerfile` when scale justifies paid compute.
5. **In-Python Latency Percentiles:** `AnalyticsService` computes `p95_duration_ms` in Python (`calculate_percentile`). *Next:* Move into PostgreSQL `percentile_cont` and pre-aggregated rollup tables.
