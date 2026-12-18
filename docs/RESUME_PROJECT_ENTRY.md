# TraceHarbor — Resume Project Entries

Ready-to-paste portfolio entries grounded strictly in verified engineering work and deployed architecture (`f83c737`). **Zero fabricated user counts, customer benchmarks, or synthetic traffic disguised as production metrics.**

---

## Recommended Project Header

- **Project Title:** `TraceHarbor — AI Agent Observability, Evaluation & Safety Platform` *(Personal Portfolio Project)*
- **Links:** `Live Demo` (`https://traceharbor-web.vercel.app`) | `GitHub` (`https://github.com/priyanshu150106/TraceHarbor---AI-AGENT-INTELLIGENCE-PLATFORM`)
- **Compact Tech Stack:** `Python 3.12, FastAPI, SQLAlchemy (Async/asyncpg), PostgreSQL 16, pgvector, Next.js 14, TypeScript, Alembic, pytest, GitHub Actions`

---

## Version 1: Concise (2 Bullets — Ideal for 1-Page Compact Resume)

- Built **TraceHarbor**, a multi-tenant AI agent observability, regression evaluation, safety red-teaming, and failure-intelligence platform (`FastAPI`, `Next.js 14`, `PostgreSQL 16` + `pgvector`, and standalone `Python SDK`), verified by `174` automated CI checks across unit, security, SDK, and PostgreSQL integration suites.
- Engineered non-blocking SDK span batching (bounded `5,000`-item queue + PII scrubbing), topological DAG trace ingestion (`POST /v1/ingest/spans`), `19` registered evaluators (deterministic, safety, and optional LLM judge), SSRF-guarded HMAC webhook alerts, and PgBouncer-compatible serverless `asyncpg` deployment at `$0/month` on Vercel Hobby and Neon Free.

---

## Version 2: Standard (3 Bullets — Recommended General SWE / AI Infra Resume)

- Architected and deployed **TraceHarbor** (`FastAPI`, `Next.js 14`, `PostgreSQL 16` + `pgvector`), an end-to-end AI agent platform supporting nested waterfall tracing, golden dataset regression diffing, adversarial safety campaigns, and failure clustering across `54` API endpoint handlers (`109` dual-mounted OpenAPI operations) and `19` Next.js page routes.
- Built a standalone Python tracing SDK (`traceharbor`) with `contextvars` nesting, client-side PII redaction, and daemon `HttpTransport` batching backed by topological DAG cycle validation (`POST /v1/ingest/spans`), `4 MB` streaming payload caps, SHA-256 tenant isolation, and a strict read-only public demo mode.
- Implemented idempotent failure extraction (`(source_type, source_id)` + regex secret/PII scrubbing), cosine failure clustering (`threshold_v1`) with token-Jaccard fallback search, SSRF-validated HMAC webhooks, and automated CI validation (`153` unit/security, `11` Postgres 16 integration, `10` SDK tests).

---

## Version 3: Detailed (4 Bullets — Backend / Full-Stack Deep Role Focus)

- **Observability & Ingestion Pipeline:** Built a multi-tenant `FastAPI` + `PostgreSQL 16` backend and standalone `Python` tracing SDK featuring `contextvars` span hierarchies, bounded `5,000`-span backpressure queues, client-side key redaction, and topological DAG sorting (`POST /v1/ingest/spans`) to reject cycles and trace latency/token costs across `19` Next.js 14 page routes.
- **Evaluation & Adversarial Safety Engine:** Implemented `19` registered evaluators across golden dataset regression testing (paired by immutable `test_case_id`) and red-team safety campaigns covering prompt injection, secret leakage, and unauthorized tool policies inside timeout-guarded explicit agent adapters.
- **Failure Intelligence & Secure Alerting:** Built idempotent error normalization with regex PII stripping, `pgvector` cosine clustering (`threshold_v1`) paired with deterministic lexical Jaccard fallback search, and alert webhook dispatching fortified against SSRF (private CIDR / metadata / DNS checks) and signed with HMAC-SHA256.
- **Serverless Hardening & Automated Quality:** Adapted SQLAlchemy `asyncpg` pooling for Neon PgBouncer (`statement_cache_size=0`), added streaming `413` body limits and right-to-left proxy IP rate limiting, and verified full-stack reliability via GitHub Actions (`174` passing tests including `11` Postgres 16 + `pgvector` integration checks) on a `$0/month` Vercel Hobby + Neon Free stack.
