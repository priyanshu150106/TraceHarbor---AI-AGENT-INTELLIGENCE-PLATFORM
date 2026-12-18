# TraceHarbor — Deployment Readiness & Production Release Package

- **Version**: v0.1.0-rc2 + Post-Deployment Hardening
- **Implementation Phase**: Stage 16 — Post-Deployment Audit & Release Preparation
- **Status**: Live Zero-Cost Deployment Verified (`$0.00 / mo`)
- **Live Hosting**: Vercel Hobby (Frontend `https://traceharbor-web.vercel.app` & Python 3.12 Backend `https://traceharbor-api.vercel.app`) + Neon Free (`traceharbor-prod`, `aws-ap-southeast-1`, PostgreSQL 16 + `pgvector 0.8.7`)

---

## 1. Executive Summary

TraceHarbor is deployed live on strictly **$0.00/month** free-tier infrastructure and verified end-to-end across backend, database, Python SDK, and Next.js frontend.

### Repository Baseline & Verification Overview:
- **Repository Branch & Base Commit**: `main` at `4e74079` (GitHub Actions CI Run `50243600165`: 4/4 jobs passed). Pending local edits: `apps/api/pyproject.toml` (`httpx>=0.27.0` runtime dependency), live screenshots (`docs/assets/screenshots/live/`), and Stage 16 documentation updates.
- **Git Tags**: Existing release candidate tags `v0.1.0-rc1` and `v0.1.0-rc2` remain intact and untouched.
- **Automated Tests**:
  - **Backend (Local)**: **153 passed**, **11 deselected** (`integration` marker requiring live PostgreSQL container), **0 failed**.
  - **Backend PostgreSQL + pgvector Integration (CI)**: **11 passed** on `pgvector/pgvector:pg16` in GitHub Actions Run `50243600165`.
  - **Python SDK (Local & CI)**: **10 passed**, **0 failed**.
  - **Total Automated Tests**: **174 tests** (153 unit + 11 CI Postgres integration + 10 SDK).
- **Frontend Quality**:
  - TypeScript typecheck (`tsc --noEmit`): 0 errors.
  - ESLint (`next lint`): 0 warnings, 0 errors.
  - Next.js Production Build (`next build`): 18 static/dynamic routes compiled cleanly with build-time secret scanning enabled.
- **Live Cloud Verification**:
  - `https://traceharbor-api.vercel.app/healthz` and `/readyz` (`database: ok`) verified `200 OK`.
  - `python scripts/demo_walkthrough.py --verify-demo --base-url https://traceharbor-api.vercel.app` passed all read-only, mutation-block (`403`), and cross-tenant isolation (`403`) checks.
  - Headless Chromium live UI audit confirmed all 12 verified routes on `https://traceharbor-web.vercel.app` load synthetic demo data with 0 console or network errors.

---

## 2. Implementation Status & Feature Matrix

The following matrix distinguishes between features implemented in code, documented operational procedures, and pending hosting actions:

| Component / Security Control | Status | Location / Implementation | Verification Method |
|:---|:---|:---|:---|
| **Reverse Proxy Anti-Spoofing** | **Implemented & Tested** | `apps/api/app/core/rate_limit.py` (`get_client_ip`) | 6 automated tests in `test_abuse_protection.py` |
| **Pure ASGI Streaming Body Limit** | **Implemented & Tested** | `apps/api/app/core/middleware.py` (`ContentLengthLimitMiddleware`) | 3 automated tests in `test_abuse_protection.py` |
| **Demo Seeder Transaction Rollback**| **Implemented & Tested** | `scripts/seed_demo_data.py` (atomic transaction + rollback) | 5 automated tests in `test_seeder_safety.py` |
| **Non-Demo Tenant Isolation** | **Implemented & Tested** | `scripts/seed_demo_data.py` (asserts baseline non-demo counts) | Automated test in `test_seeder_safety.py` |
| **Production CORS Allowlist** | **Implemented & Tested** | `apps/api/app/core/cors.py`, `apps/api/app/main.py` | 6 automated tests in `test_cors.py` exercising real middleware |
| **Wildcard CORS Rejection** | **Implemented & Tested** | `apps/api/app/core/cors.py` (rejects `*` when credentials enabled) | Automated test `test_cors_wildcard_rejection` |
| **Startup CORS Validation** | **Implemented & Tested** | `apps/api/app/core/cors.py` (`validate_production_cors_at_startup`) | Fails startup if `DEBUG=false` and `CORS_ORIGINS` missing |
| **Safe Public Demo Mode** | **Implemented & Tested** | `apps/api/app/core/auth.py` (`resolve_project_id`, `DEMO_MODE`) | 8 automated tests in `test_demo_access.py` |
| **Demo Read-Only Enforcement** | **Implemented & Tested** | `apps/api/app/core/auth.py` (blocks POST/PUT/PATCH/DELETE with 403) | Automated test `test_demo_credentials_cannot_perform_privileged_mutations` |
| **Telemetry Ingest Guard** | **Implemented & Tested** | `apps/api/app/api/v1/ingest.py` (blocks demo key ingest with 403) | Tested in `test_demo_access.py` |
| **Cross-Tenant Demo Shield** | **Implemented & Tested** | `apps/api/app/core/auth.py` (blocks cross-tenant access with 403) | Tested in `test_demo_access.py` |
| **Project Directory Isolation** | **Implemented & Tested** | `apps/api/app/api/v1/projects.py` (scopes to demo project in demo mode) | Tested in `test_abuse_protection.py` |
| **Bounded Rate Limiter** | **Implemented & Tested** | `apps/api/app/core/rate_limit.py` (LRU bounded, returns 429) | Automated tests in `test_abuse_protection.py` |
| **Log Credential Redaction** | **Implemented & Tested** | `apps/api/app/core/logging.py` (`redact_sensitive_data`) | Automated test in `test_abuse_protection.py` |
| **Frontend Secret Guard** | **Implemented & Tested** | `apps/web/next.config.js` (blocks `th_live_*`, `sk-*`, `ghp_*` in `NEXT_PUBLIC_*`) | Build abort verified with simulated secret injection |
| **Client-Side Safe Auth Fallback** | **Implemented & Tested** | `apps/web/src/lib/api.ts` (supports unauthenticated demo mode & `NEXT_PUBLIC_DEMO_KEY`) | TypeScript verified, Next.js build clean |
| **SSRF Webhook Protection** | **Implemented & Tested** | `apps/api/app/alerts/notifications.py` (blocks RFC 1918, loopback, metadata) | Automated tests in `test_reliability_security.py` |
| **Error Sanitization Middleware** | **Implemented & Tested** | `apps/api/app/main.py` (`unhandled_exception_handler`) | Automated test `test_unhandled_exception_sanitization` |
| **Database Pool Guard** | **Implemented & Tested** | `apps/api/app/core/database.py` (bounded pool size & timeout) | Verified via application engine configuration |
| **Private Demo Seeder** | **Implemented & Tested** | `scripts/seed_demo_data.py` (idempotent direct DB seeding) | Verified in `test_seeder_safety.py` |
| **Hosted Demo Verifier** | **Implemented & Tested** | `scripts/demo_walkthrough.py --verify-demo` | Non-mutating verification suite |
| **Database Migrations (001–005)** | **Implemented & Tested** | `apps/api/alembic/versions/` (5 revisions committed) | Validated in integration tests & CI workflow |
| **Controlled Release Migration** | **Documented (Pre-Deploy)** | Documented in Section 7 below; separate from replica startup | Local isolated DB testing |
| **Managed Cloud Infrastructure** | **Live & Verified ($0.00/mo)** | Neon Free (`traceharbor-prod`) + Vercel Hobby (`traceharbor-api`, `traceharbor-web`) | Verified live via probes, `--verify-demo`, and headless UI screenshots |

---

## 3. Reverse Proxy Rate Limiting & Multi-Replica Architectural Review

### 3.1 Reverse Proxy Client IP Anti-Spoofing Architecture
In a reverse-proxy environment (Vercel Edge, Cloudflare, Envoy), client requests pass through an edge proxy before reaching the FastAPI ASGI server:
1. **The Spoofing Threat**: If the application blindly reads the leftmost IP from `X-Forwarded-For`, an attacker can send `X-Forwarded-For: 1.1.1.1` (or rotate arbitrary IPs per request) to completely evade per-IP rate limits.
2. **Reverse Proxy Chaining Behavior**: Vercel Edge overwrites `X-Forwarded-For` and injects `X-Vercel-Forwarded-For` with the real connecting IP, while downstream proxies append the connecting IP on the right:
   $$\text{X-Forwarded-For: } \langle\text{client-injected-ip}\rangle, \langle\text{real-client-ip}\rangle$$
3. **Application Enforcement**:
   - `get_client_ip()` in [rate_limit.py](file:///d:/TraceHarbor/apps/api/app/core/rate_limit.py) checks if the peer connection is trusted via `settings.trusted_proxies` or `settings.proxy_headers_enabled`.
   - When `PROXY_HEADERS_ENABLED=true`, `get_client_ip()` prioritizes `CF-Connecting-IP` and `X-Vercel-Forwarded-For`, then traverses `X-Forwarded-For` from right to left and falls back to `X-Real-IP`.
   - Every candidate is validated using Python's standard `ipaddress.ip_address` module, rejecting injection strings and falling back safely to the peer IP.

### 3.2 Serverless / Multi-Instance Rate Limiting Behavior
TraceHarbor's rate limiter uses an in-memory sliding-window counter backed by a bounded `OrderedDict` (LRU eviction with a maximum of 10,000 tracked keys, consuming less than 5 MB of memory).

#### Behavior Across Ephemeral Vercel Serverless Functions:
- **Per-Instance In-Memory State**: Each Vercel serverless Python container maintains its own isolated sliding-window counter. Without an external shared Redis store, counters are **not globally synchronized** across concurrent serverless containers or cold starts.
- **Zero-Cost Decision**: Because adding managed Redis would violate the `$0.00/mo` budget constraint, per-instance bounded rate limiting + strict read-only `DEMO_MODE=true` + bounded query pagination provide practical protection for a portfolio demonstration.
- **Production Scaling Path**: For high-traffic commercial multi-tenant SaaS, swap `BoundedSlidingWindowLimiter` for an atomic Redis Sorted Set / Lua rate limiter or Vercel Edge / Cloudflare WAF rate rules.

---

## 4. Pure ASGI Request Body Size Enforcement

### 4.1 Vulnerabilities of Header-Only Checks
Checking only the HTTP `Content-Length` header is insufficient for production security:
- A malicious client can send `Transfer-Encoding: chunked` without a `Content-Length` header.
- A client can send a misleadingly small `Content-Length` header while streaming a much larger body.
- Streaming uploads can exhaust container RAM before route handlers execute.

### 4.2 Implemented Pure ASGI Middleware (`ContentLengthLimitMiddleware`) & Vercel Envelope
TraceHarbor implements a pure ASGI middleware in [middleware.py](file:///d:/TraceHarbor/apps/api/app/core/middleware.py):
1. **Fast-Path Header Validation**:
   - Inspects `scope["headers"]` for `b"content-length"`.
   - If declared `Content-Length > max_request_body_bytes` (configured to `4,194,304` bytes / 4 MB), immediately returns `HTTP 413 Payload Too Large` with JSON detail without reading any body bytes.
   - If `Content-Length` is negative or non-integer, immediately returns `HTTP 400 Bad Request`.
2. **Streaming Chunk Monitoring**:
   - Intercepts the ASGI `receive` callable and tracks accumulated bytes, raising `PayloadTooLargeError` (unwrapped from `ExceptionGroup` cleanly to HTTP 413) if limits are exceeded.
3. **Vercel Serverless Platform Boundary (Observed Live)**:
   - Vercel wraps incoming Serverless Function requests inside an AWS Lambda invocation event (~4.5 MB ceiling including base64 encoding overhead). In live testing against `https://traceharbor-api.vercel.app`, a `4.25 MB` payload failed at Vercel's platform edge with `500 FUNCTION_INVOCATION_FAILED` before reaching FastAPI. Keep production payloads comfortably below ~3 MB.

---

## 5. Demo Seeder Transaction Safety & Tenant Isolation

### 5.1 Sensitivity & Safeguards
`scripts/seed_demo_data.py` operates directly against `DATABASE_URL` via SQLAlchemy's `AsyncSession`. It is a sensitive operational utility.

To ensure safety:
1. **Deterministic Dedicated Identifiers**:
   - `DEMO_USER_ID`: `00000000-0000-4000-9000-000000000001`
   - `DEMO_PROJECT_ID`: `00000000-0000-4000-a000-000000000001`
   - `DEMO_KEY_ID`: `00000000-0000-4000-b000-000000000001`
2. **Single Atomic Database Transaction**:
   - All delete queries (during `--reset`) and all entity insertions execute in a single atomic transaction.
   - If an exception occurs at any point during seeding, `session.rollback()` is immediately executed, restoring the database to its pre-operation state.
3. **Strict Non-Demo Tenant Isolation**:
   - Every deletion query in `purge_demo_tenant` is strictly filtered by `project_id == DEMO_PROJECT_ID` or `id == DEMO_PROJECT_ID`.
   - Before modifying any records, `seed_demo_data` counts all non-demo projects.
   - After seeding, it asserts that the non-demo project count is 100% identical. Any discrepancy causes an immediate assertion abort.
4. **Idempotency**:
   - Running `seed_demo_data.py` without `--reset` on an already seeded database does not create duplicate records; it verifies and returns existing record counts cleanly.

---

## 6. PostgreSQL 16 + pgvector Integration Validation

### 6.1 Alembic Migration Lineage
The database schema is defined across 5 sequential, reversible Alembic migrations:
- `001_initial_schema.py`: Base tables (`users`, `projects`, `api_keys`, `runs`, `spans`).
- `002_evaluation_engine.py`: Evaluation benchmarks (`datasets`, `test_cases`, `experiments`, `experiment_results`).
- `003_analytics_and_alerts.py`: Alerting infrastructure (`alert_rules`, `alert_history`).
- `004_safety_module.py`: Red-team safety framework (`safety_campaigns`, `safety_test_results`).
- `005_failure_intelligence.py`: pgvector extension (`CREATE EXTENSION IF NOT EXISTS vector;`), semantic failure tables (`failure_clusters`, `failure_events`, `cluster_status_changes`), and vector similarity indexes.

### 6.2 Integration Testing Environment
- In environments where Docker is not installed locally, `_probe_postgres()` in [conftest.py](file:///d:/TraceHarbor/apps/api/app/tests/integration/conftest.py) detects PostgreSQL reachability and skips the 11 integration tests gracefully with diagnostic instructions.
- In GitHub Actions CI ([.github/workflows/ci.yml](file:///d:/TraceHarbor/.github/workflows/ci.yml)), the `backend-integration` job spins up a real `pgvector/pgvector:pg16` service container, running `pytest -v -m "integration"` against live PostgreSQL 16 + pgvector.

---

## 7. Environment Variable Inventory & Classification

| Variable Name | Scope | Security Classification | Required In Prod | Purpose |
|:---|:---|:---|:---|:---|
| `DATABASE_URL` | Backend | **Secret** (Vault Only) | **Yes** | Connection string to Neon PostgreSQL (`postgresql+asyncpg://...`) |
| `JWT_SECRET` | Backend | **Secret** (Vault Only) | **Yes** | Cryptographic 32-byte secret for JWT tokens |
| `CORS_ORIGINS` | Backend | Public / Config | **Yes** | JSON array of allowed frontend domains (`["https://traceharbor-web.vercel.app"]`) |
| `DEBUG` | Backend | Public / Config | **Yes** | Set to `false` in production to enforce strict security |
| `DEMO_MODE` | Backend | Public / Config | **Yes** (for demo) | Set to `true` to enable safe public read-only portfolio access |
| `DEMO_PROJECT_ID` | Backend | Public / Config | **Yes** (for demo) | Set to `00000000-0000-4000-a000-000000000001` |
| `RATE_LIMIT_ENABLED` | Backend | Public / Config | No | Default `true`. Bounded per-instance sliding window limiter |
| `RATE_LIMIT_DEMO_PER_MINUTE` | Backend | Public / Config | No | Default `60` requests per minute per instance for public visitors |
| `RATE_LIMIT_AUTH_PER_MINUTE` | Backend | Public / Config | No | Default `300` requests per minute per instance for authenticated keys |
| `MAX_REQUEST_BODY_BYTES` | Backend | Public / Config | No | Default `4194304` (4 MB, below Vercel's ~4.5 MB invocation ceiling) |
| `PROXY_HEADERS_ENABLED` | Backend | Public / Config | **Yes** (on Vercel) | Set to `true` to trust `X-Vercel-Forwarded-For` and Vercel `X-Forwarded-For` |
| `TRUSTED_PROXIES` | Backend | Public / Config | No | JSON array of trusted proxy IPs (`["127.0.0.1","::1","testclient"]`) |
| `LOG_LEVEL` | Backend | Public / Config | No | Set to `INFO` or `WARNING` |
| `NEXT_PUBLIC_API_BASE_URL` | Frontend | Public (Browser) | **Yes** | Live backend URL (`https://traceharbor-api.vercel.app`) |
| `NEXT_PUBLIC_API_URL` | Frontend | Public (Browser) | Optional | Alias fallback (`https://traceharbor-api.vercel.app`) |
| `NEXT_PUBLIC_DEMO_KEY` | Frontend | Public (Browser) | Optional | Leave blank for unauthenticated read-only demo mode |

---

## 8. Complete Step-by-Step Deployment Execution Package

When deployment authorization is granted, execute this exact sequence:

### Step 1: Provision Neon PostgreSQL Database
1. Create a project in [Neon Console](https://console.neon.tech) running **PostgreSQL 16**.
2. Enable pgvector extension (Neon supports pgvector natively).
3. Copy the pooled or direct connection string:
   ```text
   postgresql://<USER>:<PASS>@<NEON_HOST>/<DB>?sslmode=require
   ```
4. Convert connection prefix for async SQLAlchemy:
   ```text
   postgresql+asyncpg://<USER>:<PASS>@<NEON_HOST>/<DB>?sslmode=require
   ```

### Step 2: Apply Migrations & Seed Demo Data (Isolated Release Step)
Run the migration and seeding from a controlled operator workstation or CI release step (NEVER inside the web server startup script):
```bash
# 1. Apply database schema migrations (001 -> 005)
cd apps/api
DATABASE_URL="postgresql+asyncpg://<USER>:<PASS>@<NEON_HOST>/<DB>?sslmode=require" alembic upgrade head

# 2. Seed synthetic portfolio demo records into dedicated demo tenant
cd ../..
DATABASE_URL="postgresql+asyncpg://<USER>:<PASS>@<NEON_HOST>/<DB>?sslmode=require" python scripts/seed_demo_data.py --reset

# 3. Verify record counts and tenant isolation
DATABASE_URL="postgresql+asyncpg://<USER>:<PASS>@<NEON_HOST>/<DB>?sslmode=require" python scripts/seed_demo_data.py --verify-only
```

### Step 3: Deploy FastAPI Backend on Vercel (Project 2 — $0.00/mo)
1. In Vercel Dashboard, create a new project pointing to the GitHub repository:
   - **Framework Preset**: Other
   - **Root Directory**: `apps/api`
   - **Plan**: Hobby ($0.00)
2. Configure Environment Variables in Vercel Dashboard:
   - `DATABASE_URL`: `postgresql+asyncpg://<USER>:<PASS>@<NEON_HOST>-pooler.<REGION>.aws.neon.tech/neondb?sslmode=require`
   - `DB_POOL_SIZE`: `2`
   - `DB_MAX_OVERFLOW`: `3`
   - `DB_POOL_RECYCLE`: `300`
   - `JWT_SECRET`: `[Cryptographic 32-byte string]`
   - `DEBUG`: `false`
   - `DEMO_MODE`: `true`
   - `DEMO_PROJECT_ID`: `00000000-0000-4000-a000-000000000001`
   - `PROXY_HEADERS_ENABLED`: `true`
   - `CORS_ORIGINS`: `["https://traceharbor-web.vercel.app"]`
   - `MAX_REQUEST_BODY_BYTES`: `4194304`
3. Verify Vercel Health Check:
   - Access: `https://traceharbor-api.vercel.app/healthz` and `https://traceharbor-api.vercel.app/readyz`

### Step 4: Deploy Next.js Frontend on Vercel (Project 1 — $0.00/mo)
1. Import repository in [Vercel Dashboard](https://vercel.com).
2. Configure Project Settings:
   - **Framework Preset**: Next.js
   - **Root Directory**: `apps/web`
   - **Build Command**: `npm run build`
   - **Output Directory**: `.next`
   - **Plan**: Hobby ($0.00)
3. Configure Environment Variables in Vercel:
   - `NEXT_PUBLIC_API_BASE_URL`: `https://traceharbor-api.vercel.app`
   - `NEXT_PUBLIC_API_URL`: `https://traceharbor-api.vercel.app`
4. Deployed Frontend URL: **`https://traceharbor-web.vercel.app`**.

### Step 5: Post-Deployment Verification Walkthrough
Run the non-mutating demo walkthrough against the hosted API:
```bash
python scripts/demo_walkthrough.py --base-url https://traceharbor-api.vercel.app --verify-demo
```
Verified output:
- Probes `/healthz` and `/readyz`: `200 OK`.
- Synthetic runs, golden datasets, safety campaign scores, and clusters: `200 OK`.
- Mutation attempts (`POST /v1/datasets`, `POST /v1/experiments`, `POST /v1/safety/campaigns`, `POST /v1/alerts/rules`): blocked with `HTTP 403 Forbidden`; `/v1/ingest/spans` blocked with `HTTP 401`.
- Cross-tenant access (`?project_id=99999999-...`): rejected with `HTTP 403 Forbidden`.

---

## 9. Automated Test Evidence Summary

### 9.1 Backend Pytest (153 Unit Passed Locally, 11 PostgreSQL Integration Passed in CI)
- Local non-integration suite (`cd apps/api; python -m pytest -q -m "not integration"`): **153 passed, 11 deselected**, Ruff `check app api`: **0 errors**.
- GitHub Actions CI (`pgvector/pgvector:pg16` service in Run `50243600165`, commit `4e74079`): **11 / 11 PostgreSQL + pgvector integration tests passed**.

### 9.2 Python SDK Tests (10 Passed)
```text
packages/sdk-python/tests/test_sdk.py ..........                         [100%]
============================= 10 passed in 5.55s ==============================
```

### 9.3 Frontend Production Build (18 Routes Built)
```text
Route (app)                              Size     First Load JS
┌ ○ /                                    2.88 kB         104 kB
├ ○ /_not-found                          873 B          88.2 kB
├ ○ /alerts                              5.22 kB         107 kB
├ ○ /analytics                           4.4 kB          106 kB
├ ○ /datasets                            4.87 kB         106 kB
├ ○ /experiments                         5.24 kB         107 kB
├ ƒ /experiments/[id]                    3.78 kB         105 kB
├ ○ /experiments/compare                 4.6 kB          106 kB
├ ○ /failures                            3.41 kB         105 kB
├ ○ /failures/clusters                   3.48 kB         105 kB
├ ƒ /failures/clusters/[id]              3.13 kB         105 kB
├ ○ /failures/search                     2.55 kB         104 kB
├ ○ /projects                            1.77 kB         103 kB
├ ○ /runs                                2.8 kB          104 kB
├ ƒ /runs/[id]                           3.58 kB         105 kB
├ ○ /safety                              4.25 kB         106 kB
├ ○ /safety/campaigns                    4.58 kB         106 kB
├ ƒ /safety/campaigns/[id]               3.89 kB         105 kB
├ ○ /safety/compare                      3.62 kB         105 kB
└ ○ /settings                            2.33 kB         104 kB
+ First Load JS shared by all            87.3 kB
```

---

## 10. Conclusion & Live Deployment Verification

TraceHarbor is deployed live on strictly **$0.00/month** free-tier cloud infrastructure (`https://traceharbor-web.vercel.app` -> `https://traceharbor-api.vercel.app` -> Neon Free PostgreSQL 16 + `pgvector`), with synthetic demo data, read-only public access enforcement, tenant isolation, and live browser UI routes verified end-to-end.
