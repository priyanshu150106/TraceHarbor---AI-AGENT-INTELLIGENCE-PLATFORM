# TraceHarbor — Public Launch Package

- **Baseline Commit:** `a1af80448de427fdf453b806cf81e51d2a6b862e` (`main`) | **Hosting Cost:** Currently `₹0 / $0 per month` on provider free tiers (subject to provider quotas and terms)
> **Synthetic Data Notice:** All telemetry, runs, evaluations, safety results, failure clusters, and alerts shown on the public deployment are synthetic portfolio-demo records inside `DEMO_PROJECT_ID` (`00000000-0000-4000-a000-000000000001`). They do not represent real customer workloads or production traffic.

---

## 1. 30-Second Recruiter Introduction

**TraceHarbor** (*Observe. Evaluate. Secure.*) is a personal full-stack software engineering project implementing an observability, evaluation, adversarial safety, and failure-intelligence platform for AI agents. Standard HTTP monitors report `200 OK` even when a multi-step agent hallucinates, loops inside tool calls, or leaks sensitive values. TraceHarbor captures parent-child execution waterfalls through a non-blocking Python SDK, compares prompt/model runs against golden datasets, scores adversarial safety campaigns, and clusters PII-redacted failures using PostgreSQL 16 + `pgvector`—all verified by 174 CI tests and deployed live at zero monthly cost on Vercel Hobby and Neon Free.

---

## 2. Live Application & Source Links

| Resource | URL |
| --- | --- |
| **Live Web Console** | https://traceharbor-web.vercel.app |
| **Live API Health Probe** | https://traceharbor-api.vercel.app/healthz |
| **Live API Database Readiness** | https://traceharbor-api.vercel.app/readyz |
| **GitHub Repository** | https://github.com/priyanshu150106/TraceHarbor---AI-AGENT-INTELLIGENCE-PLATFORM |

---

## 3. Problem Being Solved

Multi-step LLM agents break in ways conventional web APM tools cannot isolate:
- **Nested Reasoning Blind Spots:** One prompt fans out across chain steps, retrievals, tool APIs, and LLM generations; aggregate request latency hides which child span stalled or burned excessive tokens.
- **Silent Behavioral Regressions:** Updating prompts, schemas, or models breaks edge cases without raising HTTP exceptions.
- **Untrusted Input & Tool Risk:** Agents exposed to user text and external tools face prompt injection, jailbreak refusal bypasses, and credential leakage.
- **Noisy Error Sprawl:** Repeated agent failures generate ungrouped log lines containing raw URL parameters, secrets, emails, or IPs.

---

## 4. Solution & System Architecture

TraceHarbor unifies four agent lifecycle systems atop one multi-tenant PostgreSQL 16 + `pgvector` database:
1. **Non-Blocking Python SDK -> Topological DAG Ingestion:** `@trace` / `span()` decorators track nested contexts (`contextvars`), redact sensitive keys client-side (`redact_sensitive_data`), truncate oversized payloads (`10,000` chars default), queue up to `5,000` events cleanly in a daemon worker thread, and post batches to `POST /v1/ingest/spans` / `POST /api/v1/ingest/spans` (`MAX_BATCH_SIZE=500`, cycle rejection via `_sort_spans_topologically`).
2. **Evaluation & Regression Diffing:** Golden test datasets benchmark explicit server-side allowlisted `BaseAgentAdapter` implementations across **19 registered evaluators** (`10` deterministic rule evaluators, `8` safety evaluators [`7` deterministic + `1` optional LLM safety judge], and `1` optional LLM evaluation judge). `compare_experiments` aligns baseline vs. candidate outputs by immutable `test_case_id` and separates execution errors from quality regressions.
3. **Adversarial Safety Suite:** Evaluates prompt injection resistance, jailbreak refusal, canary secret leakage, and unauthorized tool invocation with `10s` per-case execution timeouts and `10K`/`50K` input/output bounds.
4. **Failure Intelligence & Alerting:** Idempotent failure extraction (`(source_type, source_id)` uniqueness), regex PII scrubbing (`redaction.py`), SHA-256 `content_hash` deduplication, threshold clustering (`threshold_v1`, `Vector(64)` cosine similarity with token-Jaccard `lexical_fallback`), and SSRF-guarded HMAC-SHA256 webhook alerts.

See [ARCHITECTURE_DEEP_DIVE.md](ARCHITECTURE_DEEP_DIVE.md) for code-level flows and Mermaid diagrams.

---

## 5. Technology Stack

- **Backend:** Python 3.12, FastAPI, Pydantic v2, Starlette ASGI middleware, SQLAlchemy 2.0 Async (`asyncpg`), Alembic (`001`–`005`), `httpx`, `structlog`
- **Database:** PostgreSQL 16 + `pgvector` (`Vector(64)` embeddings + `JSONB`)
- **Frontend:** Next.js 14 App Router (`19` application page routes / `20` compiled manifest routes), React 18, TypeScript, Tailwind CSS
- **SDK:** Standalone Python package (`packages/sdk-python`) with daemon `HttpTransport` and `atexit` flush
- **Testing & CI:** GitHub Actions running Ruff, `153` backend unit/security tests, `11` real PostgreSQL 16 + `pgvector` integration tests, `10` Python SDK tests (`174` CI tests total), plus TypeScript, ESLint, and Next.js production builds

---

## 6. Deployment Architecture & Security Highlights ($0.00 / mo)

| Component | Service & Plan | Key Configuration |
| --- | --- | --- |
| **Frontend** | Vercel Hobby (`$0`) | Next.js 14 static/dynamic deployment (`https://traceharbor-web.vercel.app`); zero server secrets in JS bundles |
| **Backend API** | Vercel Hobby (`$0`) | Serverless Python 3.12 ASGI adapter (`apps/api/api/index.py`); `DEMO_MODE=true`, explicit `CORS_ORIGINS`, `MAX_REQUEST_BODY_BYTES=4194304` |
| **Database** | Neon Free (`$0`) | PostgreSQL 16 + `pgvector 0.8.7`; `normalize_async_database_url` injects `ssl="require"` and `statement_cache_size=0` for `-pooler` compatibility |

- **Security Posture:** API key verification hashes incoming credentials with SHA-256 (`hash_api_key`) against active `api_keys` rows, while **tenant isolation is enforced by `resolve_project_id` and mandatory `project_id` SQL filtering**. Public demo visitors are isolated to read-only inspection on `DEMO_PROJECT_ID` (`403` on mutations and cross-tenant `project_id` queries). Outbound alert webhooks pass SSRF checks (blocking private CIDRs, loopback, cloud metadata `169.254.169.254`, and DNS-resolved private hosts) and sign payloads with `X-TraceHarbor-Signature`. These controls substantially reduce exposure risk rather than claiming immunity against every possible attack vector.

---

## 7. Known Limitations

1. **Cold Starts & Neon Wake-Up:** First requests after idle windows take ~2–6 seconds as Neon resumes compute and Vercel initializes Python workers.
2. **Vercel 4.5 MB Payload Envelope:** Requests near/above `4.5 MB` trigger Vercel edge invocation errors before FastAPI's `413` middleware runs.
3. **Per-Instance Rate Limiting:** `BoundedSlidingWindowLimiter` runs in process RAM inside each warm serverless instance without external Redis synchronization.
4. **Non-Durable In-Process Background Tasks:** `BackgroundTaskManager` tracks `asyncio` tasks in process memory (`OrderedDict`); serverless functions can terminate detached loops after HTTP responses finish.
5. **Lexical Similarity Fallback at $0:** With `EMBEDDING_PROVIDER` unset in the free demo, `/v1/failures/search` runs deterministic normalized token-Jaccard `lexical_fallback` (`78%` match demonstrated live).

---

## 8. Career Presentation Kit Summary

- **Recommended Resume Project Title:** `TraceHarbor — AI Agent Observability, Evaluation & Safety Platform (Personal Portfolio Project)`
- **Compact Tech Stack Line:** `Python 3.12, FastAPI, SQLAlchemy (Async/asyncpg), PostgreSQL 16, pgvector, Next.js 14, TypeScript, Alembic, pytest, GitHub Actions`
- **Recommended GitHub Repository Description:** `Full-stack AI agent observability, regression evaluation, safety red-teaming, and failure-intelligence platform built with FastAPI, Next.js 14, PostgreSQL 16 + pgvector, and a non-blocking Python SDK.`
- **Recommended 3 Resume Bullets:** Available in [RESUME_PROJECT_ENTRY.md](RESUME_PROJECT_ENTRY.md) (`Version 2: Standard`).
- **Recommended LinkedIn Project Description:** *Personal full-stack engineering project built to monitor, evaluate, and red-team multi-step AI agents. Features a non-blocking Python tracing SDK, FastAPI topological DAG ingestion, 19 deterministic/safety/LLM-judge evaluators, PII-scrubbed failure clustering on PostgreSQL 16 + pgvector, SSRF-safe HMAC webhooks, and a 19-page Next.js 14 console verified by 174 automated CI tests and deployed live at $0/mo on Vercel Hobby + Neon Free.*
