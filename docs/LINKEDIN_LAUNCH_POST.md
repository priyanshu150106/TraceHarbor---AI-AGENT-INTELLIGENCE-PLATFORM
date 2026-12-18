# TraceHarbor — LinkedIn Launch Posts

Three authentic launch post drafts for TraceHarbor. Every version explicitly identifies TraceHarbor as a personal project, links the live Vercel deployment and GitHub repository, accurately describes the `$0` hosting stack, and avoids fabricated metrics or customer claims.

---

## Version A — Professional Announcement

Over the past few weeks, I built **TraceHarbor** (*Observe. Evaluate. Secure.*), a personal software engineering project tackling a reliability gap I kept noticing with AI agents: standard HTTP monitoring tells you an endpoint returned `200 OK`, even when a multi-step agent stalled in a tool retry loop, drifted in output quality after a prompt edit, or failed a safety check.

TraceHarbor unifies four agent-engineering workflows in one codebase:
- **Nested Span Tracing:** A non-blocking Python SDK (`@trace` / `span()`) with client-side key redaction and a bounded `5,000`-span queue feeding a FastAPI ingestion pipeline (`POST /v1/ingest/spans`) that topologically validates parent-child span DAGs.
- **Automated Regression Evaluation:** Dataset benchmarking across 19 registered evaluators (deterministic rules, safety checks, and an optional LLM judge) with immutable `test_case_id` diffing to separate agent regressions from execution errors.
- **Adversarial Safety Red-Teaming:** Automated prompt-injection, jailbreak refusal, canary secret-leakage, and tool-policy evaluations with per-case timeouts.
- **Failure Intelligence & Alerts:** Idempotent failure extraction (`(source_type, source_id)`), regex PII scrubbing, similarity clustering on PostgreSQL 16 + `pgvector` (plus zero-cost lexical fallback), and SSRF-validated HMAC webhook alerts.

Everything runs live on a read-only synthetic demo dataset using currently free-tier hosting (`$0/month` on Vercel Hobby and Neon Free PostgreSQL 16, subject to provider quotas and cold starts), backed by 174 passing CI tests (including 11 real PostgreSQL + `pgvector` integration checks).

Live Demo: https://traceharbor-web.vercel.app
GitHub: https://github.com/priyanshu150106/TraceHarbor---AI-AGENT-INTELLIGENCE-PLATFORM

Feedback from backend and AI infra engineers is always welcome!

#SoftwareEngineering #BackendEngineering #AIEngineering #FastAPI #PostgreSQL #NextJS

---

## Version B — Deep Technical Focus

I just wrapped up a personal engineering project: **TraceHarbor**, a full-stack observability, evaluation, and safety platform built specifically for compound AI agents using **FastAPI**, **Next.js 14**, **PostgreSQL 16 + pgvector**, **SQLAlchemy 2.0 Async**, and a standalone **Python SDK**.

Some of the concrete engineering problems I enjoyed solving along the way:
1. **Zero-impact SDK transport (`packages/sdk-python`):** Capturing parent-child span trees automatically via `contextvars`, redacting sensitive keys client-side (`redact_sensitive_data`), bounding payloads (`10,000` chars default), and draining batches via a daemon thread + bounded `queue.Queue(maxsize=5000)` so telemetry never blocks host inference.
2. **DAG ingestion & tenant boundaries:** Validating batch sizes (`MAX_BATCH_SIZE=500`), rejecting self-parenting/cyclic span graphs via `_sort_spans_topologically`, hashing API keys with SHA-256, and enforcing read-only demo isolation (`DEMO_MODE=true`) at FastAPI dependency resolution (`resolve_project_id`).
3. **Evaluation & failure pipelines:** Aligning baseline vs. candidate `ExperimentResult` rows strictly by immutable `test_case_id`, deduplicating normalized failure events via `(source_type, source_id)` + regex PII redaction, and supporting both cosine clustering on `pgvector` `Vector(64)` columns and a token-Jaccard `lexical_fallback` when `EMBEDDING_PROVIDER` is unset.
4. **Serverless PgBouncer compatibility (`$0` stack):** Fixing `asyncpg` against Neon's `-pooler` endpoint by normalizing driver URLs, forwarding `ssl="require"`, stripping unsupported query params, and disabling prepared-statement caches (`statement_cache_size=0`), paired with streaming `413` body guards and right-to-left proxy IP parsing.

CI runs 174 tests (153 unit/security, 11 Postgres 16 integration, 10 SDK) plus full Next.js build checks across all 19 app page routes.

Explore the synthetic demo UI: https://traceharbor-web.vercel.app
Inspect the source code: https://github.com/priyanshu150106/TraceHarbor---AI-AGENT-INTELLIGENCE-PLATFORM

#Python #FastAPI #PostgreSQL #pgvector #SystemDesign #LLMOps #TypeScript

---

## Version C — Personal Project Journey

Building **TraceHarbor** as a personal portfolio project taught me far more about real-world backend trade-offs than keeping everything inside `docker compose up` ever would.

I wanted to see what it takes to build an AI agent observability, regression testing, red-teaming, and failure-clustering system cleanly—and then ship it live on a strict **`₹0 / $0` budget** (Vercel Hobby + Neon Free PostgreSQL 16 + `pgvector`).

The hardest lessons weren't the happy paths—they showed up when moving to serverless:
- **PgBouncer + `asyncpg` breakage:** Neon's pooled host immediately broke default `asyncpg` prepared statements and rejected `sslmode`/`channel_binding` kwargs until I wrote `normalize_async_database_url` to handle SSL and set `statement_cache_size=0` automatically for `-pooler` hosts.
- **Platform payload boundaries:** Testing our FastAPI `4 MB` streaming `ContentLengthLimitMiddleware` in production hit Vercel Hobby's ~4.5 MB platform invocation envelope first near ~4.25 MB, teaching me why documented operational limits matter more than idealized specs.
- **Honest `$0` engineering trade-offs:** Because external Redis and paid OpenAI embedding keys break a `$0` budget, I documented what is intentionally scoped vs. what runs in-memory—making per-instance rate limiting and non-durable serverless `asyncio` tasks explicit, and pairing `pgvector` with a deterministic token-Jaccard `lexical_fallback` so failure similarity search still works out of the box.

Today the platform runs live on curated synthetic portfolio data with 174 automated CI checks green. Next on the roadmap: a PostgreSQL outbox job queue for durable background evaluations and OTLP ingestion compatibility.

Live Demo (synthetic data): https://traceharbor-web.vercel.app
Source & Deep-Dive Docs: https://github.com/priyanshu150106/TraceHarbor---AI-AGENT-INTELLIGENCE-PLATFORM

#SoftwareDevelopment #BuildInPublic #BackendDeveloper #FastAPI #PostgreSQL #PortfolioProject

---

## Placement Recommendation (Software Engineering / AI Infra Roles)

**Recommended Version:** **Version B (Deep Technical Focus)** for backend, platform, or AI-infra software engineering roles; **Version A (Professional Announcement)** for general early-career SWE recruiter feeds.

- **Why Version B works best for technical placements:** It spotlights concrete engineering artifacts interviewers verify (`contextvars` nesting, `queue.Queue(maxsize=5000)` backpressure, `_sort_spans_topologically`, SHA-256 key authentication vs. `resolve_project_id` tenancy, `statement_cache_size=0` PgBouncer fix, and honest `lexical_fallback`) with zero marketing hype.
- **Why Version A works best for broad recruiter feeds:** It explains the observability problem, four-subsystem architecture, live links, and CI quality checks clearly in ~30 seconds.
