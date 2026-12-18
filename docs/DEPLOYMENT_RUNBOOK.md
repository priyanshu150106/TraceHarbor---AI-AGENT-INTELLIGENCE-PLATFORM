# TraceHarbor — Cloud Deployment Runbook

**Document Version**: 2.0.0 (Zero-Cost Edition)  
**Target Release**: v0.1.0  
**Target Hosting Stack ($0.00 / mo Budget)**:
- **Database**: Neon (PostgreSQL 16 + pgvector, Free Tier — $0.00/mo)
- **Backend API**: Vercel Project 2 (FastAPI Serverless via `@vercel/python`, Hobby Tier — $0.00/mo)
- **Frontend Dashboard**: Vercel Project 1 (Next.js 14 App Router, Hobby Tier — $0.00/mo)
- **CI / Source Repository**: GitHub Free Tier ($0.00/mo)
**Total Monthly Cost**: **$0.00 / month** (₹0.00 / month)  
**Status**: Zero-Cost Deployment Runbook  

---

## 1. Zero-Cost Target Architecture ($0.00/mo)

TraceHarbor is architected for high security, strict tenant isolation, and zero operating costs on standard cloud free tiers:

```mermaid
flowchart TD
    subgraph PublicUsers["Public Reviewers & Recruiters"]
        Browser["Web Browser (Portfolio Visitor)"]
        Tester["Operator / CI Walkthrough"]
    end

    subgraph VercelFrontend["Vercel Project 1: Frontend (Hobby Tier — $0)"]
        NextJS["Next.js 14 Dashboard (apps/web)<br/>React 18, Tailwind CSS, Lucide Icons<br/>Static + SSR Routes"]
    end

    subgraph VercelBackend["Vercel Project 2: Backend (Hobby Tier — $0)"]
        VercelPython["FastAPI Serverless Function (apps/api)<br/>Entrypoint: api/index.py<br/>Native Python 3.12 Runtime"]
        RateLimiter["Bounded LRU Sliding Window Rate Limiter<br/>(Anti-spoofing reverse proxy support)"]
        BodyGuard["Pure ASGI Body Size Guard (4.5 MB serverless limit)"]
        AuthShield["Auth Shield & Demo Scoper (DEMO_MODE=true)"]
    end

    subgraph NeonCloud["Neon Cloud: Database (Free Tier — $0)"]
        PgPooler["Neon Connection Pooler (PgBouncer)"]
        PostgresDB[("PostgreSQL 16 Database<br/>(Strict project_id scoping)")]
        PgVectorExt["pgvector Extension<br/>(Dense Failure Embeddings)"]
    end

    Browser -->|HTTPS| NextJS
    NextJS -->|REST API Requests| VercelPython
    Tester -->|Read-Only Verification| VercelPython
    VercelPython --> RateLimiter --> BodyGuard --> AuthShield
    AuthShield -->|postgresql+asyncpg| PgPooler
    PgPooler --> PostgresDB
    PostgresDB --- PgVectorExt
```

---

## 2. Strict Zero-Cost Provider Constraints

| Provider | Service | Tier | Monthly Cost | Free Quotas & Platform Boundaries |
|:---|:---|:---|:---:|:---|
| **Vercel** | Next.js Frontend (`apps/web`) | Hobby | **$0.00** | 100 GB bandwidth, free SSL, global Edge CDN. |
| **Vercel** | FastAPI Backend (`apps/api`) | Hobby | **$0.00** | Python 3.12 Serverless Function, 4.5 MB request/response ceiling, 10s default execution limit. |
| **Neon** | PostgreSQL 16 + pgvector | Free | **$0.00** | 1 project, **1 GB storage**, **100 CU-hours/mo**, auto-suspend when idle. |
| **GitHub** | Repository & Actions CI | Free | **$0.00** | 2,000 free Actions CI minutes/month. |
| **TOTAL** | **All Services** | **Free** | **$0.00 / mo** | **Strictly ₹0.00 / month ($0.00 USD).** |

---

## 3. Exact Service Configuration

| Service Tier | Provider | Service Name | Service Type | Runtime / Engine |
|:---|:---|:---|:---|:---|
| **Database** | Neon | `traceharbor-prod` | Serverless PostgreSQL | PostgreSQL 16 with pgvector |
| **Backend API** | Vercel | `traceharbor-api` | Serverless Function | Python 3.12 (FastAPI via `api/index.py`) |
| **Frontend** | Vercel | `traceharbor-web` | Web Application | Next.js 14 (Node.js 20) |

---

## 4. Platform Constraints & Operational Boundaries

1. **Payload Size Boundaries (Platform vs Application)**:
   - Vercel Serverless Functions wrap incoming requests into a base64-encoded invocation envelope capped at **~4.5 MB**. In live testing against `https://traceharbor-api.vercel.app`, a `4.25 MB` payload exceeded Vercel's platform invocation limit and failed at Vercel's edge (`500 FUNCTION_INVOCATION_FAILED`) before reaching FastAPI's `ContentLengthLimitMiddleware`.
   - TraceHarbor configures `max_request_body_bytes = 4194304` (4 MB) in `apps/api/app/core/config.py`, enforcing HTTP 413 cleanly locally and for requests under Vercel's platform envelope. **Recommendation**: Keep client/SDK telemetry batches and dataset uploads comfortably below **3 MB**.
   - All dataset and telemetry endpoints enforce strict pagination (`limit` default 50, max 100), keeping typical JSON responses well under 50 KB.
2. **Cold Starts, Auto-Suspend & Execution Duration**:
   - Neon Free auto-suspends compute after 5 minutes of inactivity, and Vercel Hobby serverless Python functions cold-start when idle, adding ~3–6 seconds latency to the first request after idle periods.
   - Background tasks run via in-process `asyncio` and do not persist across ephemeral serverless invocations; mutating/background operations remain disabled for public demo callers (`HTTP 403`).
3. **Client IP, Anti-Spoofing & Per-Instance Rate Limiting**:
   - Vercel Edge injects `X-Vercel-Forwarded-For` and overwrites `X-Forwarded-For` with the connecting client IP.
   - `get_client_ip()` resolves `X-Vercel-Forwarded-For` and rightmost `X-Forwarded-For` when `PROXY_HEADERS_ENABLED=true`, rejecting spoofed values from untrusted peers.
   - Without an external paid Redis service, the bounded LRU rate limiter (`MAX_KEYS = 10,000`) maintains counters **per serverless instance** rather than globally across concurrent containers.
4. **Failure Search Fallback**:
   - When `EMBEDDING_PROVIDER` is unset, `/v1/failures/search` automatically uses zero-cost `lexical_fallback` (Token Jaccard) rather than calling external paid embedding APIs.

---

## 5. Zero-Cost Free Tier Ledger

| Service | Plan | Monthly Cost (USD) | Monthly Cost (INR) | Free Tier Limitations & Quotas |
|:---|:---|:---:|:---:|:---|
| **Neon PostgreSQL** | Free | $0.00 | ₹0 | **1 GB storage**, **100 CU-hours/month**, auto-suspends after 5 min idle (wakes in ~1s). |
| **Vercel Backend** | Hobby | $0.00 | ₹0 | 4.5 MB payload limit, 10s execution duration, 100 GB bandwidth, serverless Python. |
| **Vercel Frontend** | Hobby | $0.00 | ₹0 | 100 GB bandwidth, global Edge caching, automatic HTTPS. |
| **TOTAL** | Free | **$0.00 / mo** | **₹0 / mo** | **100% Zero-Cost Portfolio Demonstration.** |

---

## 6. Secret-Generation Instructions

All production secrets must be generated locally using cryptographically secure random number generators. **Never share, commit, or print raw secrets in chat.**

### Generate JWT Secret:
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```
*Output*: A 43-character base64 URL-safe random string.

### Generate Database Password:
```bash
python -c "import secrets; print(secrets.token_hex(16))"
```
*Output*: A 32-character hexadecimal random string.

---

## 7. Neon Database Provisioning Sequence

1. Log into [Neon Console](https://console.neon.tech).
2. Click **Create Project**:
   - **Project Name**: `traceharbor-prod`
   - **Postgres Version**: `16`
   - **Region**: Select AWS region closest to your users and Vercel edge (e.g. `Asia Pacific (Singapore)` / `aws-ap-southeast-1`, or `US East`).
3. Neon automatically provisions the primary database and displays connection credentials.
4. Copy the connection string. Neon provides:
   - Pooled connection string (`-pooler` in hostname): Recommended for FastAPI asyncpg serverless connection pool.
   - Example format: `postgresql://th_owner:<PASSWORD>@ep-xyz-pooler.ap-southeast-1.aws.neon.tech/neondb?sslmode=require`
5. `normalize_async_database_url` in `apps/api/app/core/database.py` automatically normalizes `postgresql://` and `?sslmode=require` for SQLAlchemy + `asyncpg`, or you can prefix with `postgresql+asyncpg://`:
   ```text
   postgresql+asyncpg://th_owner:<PASSWORD>@ep-xyz-pooler.ap-southeast-1.aws.neon.tech/neondb?sslmode=require
   ```

---

## 8. pgvector Extension Initialization

Neon supports `pgvector` natively. Alembic migration `005_failure_intelligence.py` includes `CREATE EXTENSION IF NOT EXISTS vector;`.

To verify pgvector availability manually via Neon SQL Editor:
```sql
CREATE EXTENSION IF NOT EXISTS vector;
SELECT * FROM pg_extension WHERE extname = 'vector';
```

---

## 9. Controlled Database Migration Command

Execute Alembic migrations from an isolated release workstation or CI step directly against the database URL. **Do not run migrations on API container startup.**

```bash
cd apps/api

# Run all 5 sequential revisions (001 -> 005)
DATABASE_URL="postgresql+asyncpg://<USER>:<PASS>@<HOST>/<DB>?sslmode=require" alembic upgrade head

# Verify current revision
DATABASE_URL="postgresql+asyncpg://<USER>:<PASS>@<HOST>/<DB>?sslmode=require" alembic current
# Expected Output: 005_failure_intelligence (head)
```

---

## 10. Private Synthetic Demo Seeding Command

Populate the database with clean, realistic synthetic demonstration data. This utility guarantees 100% tenant isolation and atomic transaction rollback.

```bash
cd D:\TraceHarbor

# 1. Seed demo tenant (idempotent, rolls back on error)
DATABASE_URL="postgresql+asyncpg://<USER>:<PASS>@<HOST>/<DB>?sslmode=require" python scripts/seed_demo_data.py --reset

# 2. Verify record counts and non-demo isolation
DATABASE_URL="postgresql+asyncpg://<USER>:<PASS>@<HOST>/<DB>?sslmode=require" python scripts/seed_demo_data.py --verify-only
```

*Expected Verification Output*:
```text
=======================================================
 DEMO TENANT VERIFICATION REPORT
 Target Project ID : 00000000-0000-4000-a000-000000000001
=======================================================
 • Runs                  : 2 record(s)
 • Spans                 : 5 record(s)
 • Datasets              : 2 record(s)
 • Test Cases            : 4 record(s)
 • Experiments           : 1 record(s)
 • Safety Campaigns      : 1 record(s)
 • Failure Clusters      : 1 record(s)
 • Failure Events        : 1 record(s)
 • Alert Rules           : 1 record(s)
=======================================================
 [PASS] 100% of verified records belong strictly to the demo project.
 [PASS] Zero cross-tenant data leaked or modified.
```

---

## 11. Vercel Backend Deployment (Project 2 — $0.00/mo)

The backend is deployed as a serverless ASGI application via Vercel's native Python runtime (`@vercel/python`).

1. In [Vercel Dashboard](https://vercel.com), click **Add New...** -> **Project**.
2. Import the `TraceHarbor` repository.
3. Configure Project Settings:
   - **Project Name**: `traceharbor-api`
   - **Framework Preset**: `Other`
   - **Root Directory**: `apps/api`
   - **Build Command**: *(leave empty; Vercel Python builder installs dependencies from `apps/api/pyproject.toml`)*
   - **Output Directory**: *(leave default)*
4. Configure Environment Variables in Vercel for the Backend:

| Key | Value / Recommendation | Note |
|:---|:---|:---|
| `DATABASE_URL` | `postgresql://<USER>:<PASS>@<HOST>-pooler.<REGION>.aws.neon.tech/neondb?sslmode=require` | Neon pooled URL (`normalize_async_database_url` handles `asyncpg`, `ssl`, & `statement_cache_size=0`) |
| `DB_POOL_SIZE` | `2` | Optimized for serverless functions |
| `DB_MAX_OVERFLOW` | `3` | Prevents Neon connection exhaustion |
| `DB_POOL_RECYCLE` | `300` | Recycles idle connections cleanly |
| `JWT_SECRET` | `<Generated 32-byte cryptographic secret>` | Required for authentication |
| `DEBUG` | `false` | Enforces production mode |
| `DEMO_MODE` | `true` | Enables safe public demo mode |
| `DEMO_PROJECT_ID` | `00000000-0000-4000-a000-000000000001` | Fixed UUID for the demo tenant |
| `CORS_ORIGINS` | `["https://traceharbor-web.vercel.app"]` | JSON array required by `pydantic-settings` v2 for `list[str]` env vars |
| `RATE_LIMIT_ENABLED` | `true` | Enables anti-abuse rate limiter |
| `RATE_LIMIT_DEMO_PER_MINUTE` | `60` | 60 requests/minute per instance for demo visitors |
| `RATE_LIMIT_AUTH_PER_MINUTE` | `300` | 300 requests/minute per instance for authenticated keys |
| `MAX_REQUEST_BODY_BYTES` | `4194304` | 4 MB application guard (keep payloads below ~3 MB for Vercel envelope) |
| `PROXY_HEADERS_ENABLED` | `true` | Honors Vercel reverse proxy headers |
| `TRUSTED_PROXIES` | `["127.0.0.1","::1","testclient"]` | JSON array format for `pydantic-settings` v2 |
| `LOG_LEVEL` | `INFO` | Standard structured logging |

5. Deployed live URL: **`https://traceharbor-api.vercel.app`**.

---

## 12. Vercel Frontend Deployment (Project 1 — $0.00/mo)

The frontend is deployed on Vercel's Edge/Next.js hosting with zero hosting cost.

1. In [Vercel Dashboard](https://vercel.com), click **Add New...** -> **Project**.
2. Import the `TraceHarbor` repository.
3. Configure Project Settings:
   - **Project Name**: `traceharbor-web`
   - **Framework Preset**: `Next.js`
   - **Root Directory**: `apps/web`
   - **Build Command**: `npm run build`
   - **Output Directory**: `.next`
   - **Node.js Version**: `22.x` (20.x+ supported)
4. Configure Environment Variables in Vercel for the Frontend:

| Key | Value | Note |
|:---|:---|:---|
| `NEXT_PUBLIC_API_BASE_URL` | `https://traceharbor-api.vercel.app` | Assigned URL of Project 2 (no trailing slash) |
| `NEXT_PUBLIC_API_URL` | `https://traceharbor-api.vercel.app` | Secondary alias for API base URL |
| `NEXT_PUBLIC_DEMO_KEY` | *(leave empty)* | Triggers automatic unauthenticated demo access |

5. Deployed live URL: **`https://traceharbor-web.vercel.app`**.
6. If the assigned frontend URL differs from `CORS_ORIGINS`, update `CORS_ORIGINS` in the backend project settings.

---

## 13. CORS Configuration

- FastAPI backend requires explicit origin URLs in `CORS_ORIGINS`.
- Wildcards (`*`) are prohibited and rejected at startup when `DEBUG=false`.
- Ensure exact matching without trailing slash: `https://traceharbor-web.vercel.app`.
- If custom domains or preview deployments are added later, add them comma-separated:
  ```text
  CORS_ORIGINS=https://traceharbor-web.vercel.app
  ```

---

## 14. Health and Readiness Verification

Test backend probes immediately after deployment:

```bash
# 1. Liveness probe (returns 200 alive)
curl -i https://traceharbor-api.vercel.app/healthz

# 2. Readiness probe (validates database connectivity)
curl -i https://traceharbor-api.vercel.app/readyz

# 3. Platform metadata
curl -i https://traceharbor-api.vercel.app/health
```

---

## 15. Public Demo Access Validation

Verify that public unauthenticated reads succeed while mutations and cross-tenant queries are blocked:

```bash
# 1. Unauthenticated read of synthetic runs (Must return 200 OK)
curl -i https://traceharbor-api.vercel.app/v1/runs

# 2. Unauthenticated read of synthetic failure clusters (Must return 200 OK)
curl -i https://traceharbor-api.vercel.app/v1/failures/clusters

# 3. Attempt mutation without key (Must return 403 Forbidden)
curl -i -X POST https://traceharbor-api.vercel.app/v1/datasets \
  -H "Content-Type: application/json" \
  -d '{"name": "Unauthorized Dataset"}'

# 4. Attempt telemetry ingestion without live key (Must return 401/403)
curl -i -X POST https://traceharbor-api.vercel.app/v1/ingest/spans \
  -H "Content-Type: application/json" \
  -d '{"runs": [], "spans": []}'
```

---

## 16. Live Walkthrough Verification

Execute the non-mutating demo verification suite against the live deployment:

```bash
python scripts/demo_walkthrough.py --base-url https://traceharbor-api.vercel.app --verify-demo
```

*Verified Result*: All 4 verification stages passed against `https://traceharbor-api.vercel.app`, confirming `/healthz`, `/readyz`, synthetic demo reads, HTTP 403 write blocking, and cross-tenant rejection.

---

## 17. Rollback Procedure

If unexpected errors occur during deployment:

1. **Frontend Rollback (`traceharbor-web`)**:
   - In Vercel Dashboard -> **Deployments**, select a prior working deployment -> **Instant Rollback**.
2. **Backend Rollback (`traceharbor-api`)**:
   - In Vercel Dashboard -> **Deployments**, select the prior working Python deployment -> **Instant Rollback**.
3. **Database Schema Rollback (Alembic via Direct Connection)**:
   - Run against the Neon **direct** (non-pooled) URL:
     ```bash
     cd apps/api
     $env:DATABASE_URL="<DIRECT_NEON_URL>"
     python -m alembic downgrade -1
     ```
4. **Data Re-Seed (Clean Demo DB Only)**:
   - Only use `--reset` on the isolated demo project:
     ```bash
     $env:DATABASE_URL="<DIRECT_NEON_URL>"
     python scripts/seed_demo_data.py --reset
     ```

---

## 18. Post-Deployment Security Verification (Completed)

- [x] `DEBUG=false` confirmed on `traceharbor-api`.
- [x] `DEMO_MODE=true` confirmed on `traceharbor-api`.
- [x] `DEMO_PROJECT_ID` set to `00000000-0000-4000-a000-000000000001`.
- [x] `PROXY_HEADERS_ENABLED=true` set on `traceharbor-api`.
- [x] `CORS_ORIGINS` strictly set to `["https://traceharbor-web.vercel.app"]` (no wildcard `*`).
- [x] `NEXT_PUBLIC_*` contains zero secret tokens (`th_live_*`, `sk-*`, database credentials).
- [x] Mutation endpoints (`POST`, `PUT`, `PATCH`, `DELETE`) return `HTTP 403` to unauthenticated callers; `/v1/ingest/spans` returns `HTTP 401`.
- [x] Rate limiting active (`X-RateLimit-Limit`, `X-RateLimit-Remaining` headers verified on live responses; per-instance on serverless).
- [x] Application payload guard (`4 MB`) verified locally; Vercel ~4.5 MB invocation envelope documented.
- [x] Database credentials stored only as Vercel encrypted secrets and never logged or committed.

