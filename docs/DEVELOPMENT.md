# TraceHarbor — Local Development & Setup Guide

This guide describes how to configure, run, and test TraceHarbor on a local workstation.

---

## 1. Prerequisites

Ensure your system has the following tools installed:

| Tool | Minimum Version | Recommended Version | Purpose |
| :--- | :--- | :--- | :--- |
| **Python** | 3.11 | 3.11 or 3.12 | Backend API, SDK, and evaluation engine |
| **Node.js** | 20.x LTS | 20.14+ | Next.js dashboard and TypeScript compiler |
| **Docker Engine** | 24.x | Latest Docker Desktop | PostgreSQL 16 with pgvector and Redis |
| **Git** | 2.30+ | Latest | Version control |

---

## 2. Quick Start: Local In-Memory Mode (Zero Docker Needed)

TraceHarbor is designed to be fully testable and runnable locally even if Docker is not currently running.

### 1. Clone & Set Up Backend Environment
```bash
git clone https://github.com/priyanshu150106/TraceHarbor---AI-AGENT-INTELLIGENCE-PLATFORM.git
cd TraceHarbor

# Create and activate Python virtual environment
python -m venv .venv
# On Windows:
.venv\Scripts\activate
# On Linux/macOS:
source .venv/bin/activate

# Install backend API dependencies in editable mode
pip install -e "apps/api[test,dev]"

# Install Python SDK in editable mode
pip install -e "packages/sdk-python[dev]"
```

### 2. Configure Environment Variables
Copy the development environment template:
```bash
cp apps/api/.env.example apps/api/.env
```
Default configuration values:
- `DEBUG=true` (enables developer fallback for local testing)
- `EMBEDDING_PROVIDER=fake` (runs deterministic local vector embeddings without third-party API keys)
- `LOG_LEVEL=info`

### 3. Run Backend API Server
```bash
cd apps/api
uvicorn app.main:app --reload --port 8000
```
API endpoints will be live at `http://127.0.0.1:8000`:
- Interactive Swagger UI: `http://127.0.0.1:8000/docs`
- Health check: `http://127.0.0.1:8000/health`
- Liveness probe: `http://127.0.0.1:8000/healthz`
- Readiness probe: `http://127.0.0.1:8000/readyz`

### 4. Run Frontend Dashboard
In a separate terminal:
```bash
cd apps/web
npm install
npm run dev
```
Dashboard will be live at `http://localhost:3000`.

---

## 3. Production Infrastructure Mode (Docker Compose)

To run the complete production-grade architecture (PostgreSQL 16 with `pgvector` and Redis 7):

```bash
# Start all 4 containerized services
docker compose up --build -d

# Verify container health
docker compose ps

# View backend logs
docker compose logs -f api
```

The stack exposes:
- **Web UI**: `http://localhost:3000`
- **FastAPI Backend**: `http://localhost:8000`
- **PostgreSQL (pgvector)**: Bound to `127.0.0.1:5432`
- **Redis**: Bound to `127.0.0.1:6379`

---

## 4. Database Migrations (Alembic)

When running against real PostgreSQL, migrations manage schema changes idempotently.

```bash
cd apps/api

# Apply all pending migrations to head
alembic upgrade head

# Check current migration status
alembic current

# Create a new corrective migration
alembic revision -m "add_new_feature_table"
```

Migration history:
- `001_initial_schema`: Base tables (`users`, `projects`, `api_keys`, `runs`, `spans`)
- `002_evaluation_engine`: Golden datasets, test cases, experiments, evaluator results
- `003_analytics_and_alerts`: Alert rules and incident history
- `004_safety_module`: Adversarial safety campaigns and red-team test results
- `005_failure_intelligence`: Initializes `pgvector` (`vector` extension), normalized failure events, persistent vector clusters, and triage audit log

> **Neon PostgreSQL URL Compatibility**: `normalize_async_database_url` in `apps/api/app/core/database.py` (used by runtime SQLAlchemy, `alembic/env.py`, and `scripts/seed_demo_data.py`) automatically translates `postgres://` / `postgresql://` to `postgresql+asyncpg://`, maps `sslmode=require` into `connect_args["ssl"]`, strips libpq-only `channel_binding` flags, and disables `asyncpg` prepared statement caching (`statement_cache_size=0`) on Neon `-pooler` endpoints.

---

## 5. Automated Verification & Testing Commands

### Backend Quality Checks
```bash
# Linting & import sorting
cd apps/api
ruff check app api

# Fast in-memory unit & API tests (153 tests)
pytest -v -m "not integration"

# PostgreSQL 16 & pgvector integration tests (11 tests, requires Docker/PostgreSQL)
pytest -v -m "integration"
```

### Python SDK Quality Checks
```bash
pytest packages/sdk-python/tests -v
```

### Frontend Quality Checks
```bash
cd apps/web

# TypeScript typechecking
npm run typecheck

# Next.js ESLint linting
npm run lint

# Production bundle compilation
npm run build
```

### End-to-End & Public Demo Verification Scripts
```bash
# Runs the full 9-subsystem lifecycle walkthrough in-process
python scripts/demo_walkthrough.py --in-memory

# Or verify a running / live read-only demo backend without mutating state
python scripts/demo_walkthrough.py --verify-demo --base-url http://127.0.0.1:8000
```
