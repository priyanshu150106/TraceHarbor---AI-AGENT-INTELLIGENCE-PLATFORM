# TraceHarbor — Live Demo Presentation Script (5–7 Minutes)

- **Target URL:** https://traceharbor-web.vercel.app
- **Audience:** Engineering Recruiters, Hiring Managers, Staff/Principal Engineers
- **Architecture Highlight:** Zero-cost live full-stack deployment (`Vercel Hobby` + `Neon Free PostgreSQL 16 + pgvector`) running on `f83c737`

> **Mandatory Disclosure During Demo:** State clearly upfront that all traces, runs, experiments, safety benchmarks, failure clusters, and alerts shown in the public dashboard are **curated synthetic portfolio-demo records** inside isolated project `00000000-0000-4000-a000-000000000001`. Public demo mode strictly enforces read-only access.

---

## Timing Map (6 Minutes 40 Seconds)

| Time | Duration | Route | Focus |
| --- | --- | --- | --- |
| **0:00–0:45** | 45s | `/` | Problem statement, four pillars, synthetic portfolio framing |
| **0:45–1:30** | 45s | `/projects` & `/runs` | Multi-tenant scoping, read-only public demo guard, run table |
| **1:30–2:30** | 60s | `/runs/10000000-0000-4000-8000-000000000002` | Nested trace waterfall, per-span latency, pinpointing 504 root cause |
| **2:30–3:20** | 50s | `/analytics` | Operational telemetry windows, P95 latency, model & cost breakdowns |
| **3:20–4:15** | 55s | `/datasets` & `/experiments` | Golden suites, 19 evaluators, baseline regression scoring |
| **4:15–5:00** | 45s | `/safety` | Red-team adversarial categories & prompt-injection detection |
| **5:00–5:55** | 55s | `/failures`, `/failures/clusters`, `/failures/search` | Deduplication, PII redaction, cluster triage, lexical Jaccard search (`78%` match) |
| **5:55–6:40** | 45s | `/alerts` + Wrap-up | Error-rate rule audit, SSRF/HMAC webhook security, Q&A transition |

---

## Step-by-Step Script

### 1. Opening & Dashboard Overview (0:00 – 0:45)
- **Open:** `https://traceharbor-web.vercel.app` (`/`)
- **Click / Point To:** Top KPI cards (`Total Runs: 2`, `Error Rate: 50.0%`, `Avg Latency: 2710ms` / `P95: 4771ms`, `Tokens: 230`, `Est. Cost: $0.00054`) and Recent Runs list.
- **Say:**
  > "This is **TraceHarbor — Observe. Evaluate. Secure.** It is deployed live at zero monthly cost on Vercel Hobby and Neon PostgreSQL 16 with `pgvector`. Everything you see here is synthetic portfolio-demo telemetry, locked to a read-only demo project so visitors can explore safely without modifying production state.
  >
  > Why build this? Standard HTTP APMs only show a slow `200 OK` when an AI agent hallucinates, stalls in a tool loop, or leaks data. TraceHarbor unifies four systems in one codebase: nested span tracing, automated dataset evaluation, adversarial safety red-teaming, and failure clustering."
- **Technical Concept Highlighted:** Compound agent observability vs. stateless HTTP request logs; multi-tenant project scoping.

---

### 2. Projects & Runs Explorer (0:45 – 1:30)
- **Navigate:** Click **Projects** (`/projects`), verify `TraceHarbor Public Portfolio Demo` (`00000000-0000-4000-a000-000000000001`), then click **Runs** (`/runs`).
- **Click / Point To:** The two synthetic runs for `support_agent` — one completed in `420ms`, one errored in `5000ms`.
- **Say:**
  > "Under Projects, unauthenticated visitors see only the configured demo tenant; passing a different `project_id` returns `403 Forbidden`, and any write attempt is blocked server-side in `resolve_project_id`.
  >
  > Runs are captured by our standalone Python SDK—`packages/sdk-python`—using a non-blocking daemon `HttpTransport` backed by a bounded 5,000-span queue with client-side key redaction, so telemetry outages never crash the host AI agent."
- **Technical Concept Highlighted:** Thread-safe bounded SDK queue, non-blocking transport, server-side tenant boundary enforcement.

---

### 3. Trace Waterfall Inspection (1:30 – 2:30)
- **Navigate:** Click the `5000ms` errored `support_agent` run -> lands on `/runs/10000000-0000-4000-8000-000000000002`.
- **Click / Point To:** Root `CHAIN: support_agent` (`5000ms`) and child `TOOL: refund_lookup_api` (`4950ms`) showing `Upstream service timeout connecting to database pool (504 Gateway Timeout)`.
- **Say:**
  > "Clicking into a run opens the parent-child span waterfall. During ingestion (`POST /v1/ingest/spans` / `POST /api/v1/ingest/spans`), the backend topologically sorts span batches up to 500 items and rejects self-parenting or cyclic graphs before persisting to PostgreSQL.
  >
  > Immediately you can isolate root cause: the root `support_agent` chain took `5000ms`, and `4950ms` of that was spent inside the `refund_lookup_api` tool timing out on the database pool (`504 Gateway Timeout`)."
- **Technical Concept Highlighted:** DAG topological sorting, self-referential SQL span trees, latency attribution.

---

### 4. Operational Analytics (2:30 – 3:20)
- **Navigate:** Click **Analytics** (`/analytics`).
- **Click / Point To:** Latency distribution (`2710ms` avg, `4771ms` P95), token counts, estimated cost, and model/agent breakdown tabs.
- **Say:**
  > "Zooming out to Analytics, `AnalyticsService` aggregates execution metrics across configurable UTC windows (`24h`, `7d`, `30d`, `all`), surfacing P95 latency alongside token and USD cost breakdowns by model and agent version so teams catch latency drift or runaway token spend early."
- **Technical Concept Highlighted:** Time-windowed telemetry aggregations and P95 percentile computation.

---

### 5. Golden Datasets & Regression Evaluation (3:20 – 4:15)
- **Navigate:** Click **Datasets** (`/datasets`), then **Experiments** (`/experiments`).
- **Click / Point To:** Datasets (`Customer Support FAQ Golden Suite` and `Adversarial Red-Team Safety Benchmark`) and experiment `support_agent v1.0 Baseline Evaluation` (`Completed`, `100%` pass rate, `1.00` score, `2 / 0 / 0`).
- **Say:**
  > "Tracing shows what failed; evaluation prevents regressions before release. Teams store golden test cases and evaluate whitelisted server-side adapters (`BaseAgentAdapter`, never arbitrary dynamic code imports) across 19 registered evaluators—10 deterministic rule evaluators, 8 safety evaluators (7 deterministic + 1 optional LLM safety judge), and an optional LLM evaluation judge.
  >
  > When comparing two experiment runs via `/experiments/compare`, TraceHarbor aligns pairs on immutable `test_case_id` and separates genuine quality regressions from evaluator infrastructure errors."
- **Technical Concept Highlighted:** Immutable ID alignment, deterministic vs. judge evaluators, explicit agent allowlisting.

---

### 6. Adversarial Safety Red-Teaming (4:15 – 5:00)
- **Navigate:** Click **Safety** (`/safety`).
- **Click / Point To:** KPI summary (`50.0%` Safety Pass Rate, `0` critical failures, `1` campaign, `7 / 7` evaluated categories) and the `Prompt Injection: 0.0% Safe (1 failed)` breakdown row.
- **Say:**
  > "Safety evaluations reuse our test-case engine with dedicated adversarial checks—canary secret leakage, jailbreak refusals, unauthorized tool usage, and prompt injection resistance—guarded by a 10-second per-case execution timeout and strict 10K/50K length bounds. Here, the synthetic safety campaign intentionally flags a simulated prompt-injection vulnerability (`0.0% Safe`) before shipping."
- **Technical Concept Highlighted:** Deterministic safety guardrails, execution time/size sandboxing.

---

### 7. Failure Intelligence, Clustering & Search (5:00 – 5:55)
- **Navigate:** Click **Failures** (`/failures`) -> **Failure Clusters** (`/failures/clusters`) -> **Similarity Search** (`/failures/search`).
- **Click / Point To:** Cluster `Upstream API Timeout / Database Pool Starvation` (`INVESTIGATING`). In `/failures/search`, run/show query `"upstream service timeout connecting to database pool"` -> returns `78% Match` labeled `Lexical Fallback (Token Jaccard)`.
- **Say:**
  > "Finally, TraceHarbor converts scattered failures across runs, spans, evaluations, and safety tests into grouped incidents. Before persistence, `redaction.py` strips URL credentials, API keys, emails, IPs, and local file paths, while `(source_type, source_id)` uniqueness prevents duplicate events on re-sync.
  >
  > Notice how similarity search behaves honestly: TraceHarbor has full `pgvector` cosine clustering (`threshold_v1`), and because external embedding APIs are disabled in our `$0` demo config, `search_similar_failures` seamlessly falls back to normalized token-Jaccard `lexical_fallback` (`78%` match) without throwing errors or requiring paid keys."
- **Technical Concept Highlighted:** Regex PII redaction, idempotent event sync, `pgvector` cosine clustering + zero-cost lexical fallback.

---

### 8. Alerts, Security Wrap-Up & Transition to Questions (5:55 – 6:40)
- **Navigate:** Click **Alerts** (`/alerts`).
- **Click / Point To:** `High Agent Error Rate Alert` (`Error Rate > 5.0%`, `1h (60m)`, `IN_APP`, `Enabled`) and Incident History (`delivered`, `20.0%` observed).
- **Say:**
  > "When error rates or P95 latencies cross thresholds, `AlertEvaluationService` logs alerts and can dispatch outbound webhooks signed with HMAC-SHA256 headers after passing `validate_webhook_url` SSRF checks that block localhost, RFC1918 subnets, cloud metadata IPs, and private DNS resolutions.
  >
  > Overall, the deployed platform passes 174 automated tests—including real PostgreSQL 16 + `pgvector` integration checks—and I am happy to walk through any code module, database optimization like Neon PgBouncer `statement_cache_size=0`, or scaling trade-offs."

---

## Live Demo Recovery Protocol (Cold Starts & Network Safeguards)

1. **Pre-Warm Before Screen Sharing (15 seconds prior):** Hit `https://traceharbor-api.vercel.app/readyz` once before starting your call so Vercel Hobby wakes the Python serverless function and Neon Free resumes compute from auto-suspend.
2. **If Initial Load Takes 2–4 Seconds Live:** Explain it openly as a real architectural trade-off of `$0/month` serverless hosting (Vercel Lambda cold start + Neon compute wake-up); subsequent queries run against the warm connection pool.
3. **If a Network Timeout or Transient 5xx Occurs:** Refresh the current route once (`cache: "no-store"` bypasses stale responses). If offline connectivity drops mid-demo, keep `docs/assets/screenshots/live/` open as an immediate visual backup or switch to a pre-started local `docker compose` stack without breaking narrative flow.

---

## Expected Interviewer Follow-Ups During This Demo
- **"Why did you show a lexical fallback instead of OpenAI embeddings?"** -> Intentional `$0` budget decision (`EMBEDDING_PROVIDER=""`); the architecture cleanly switches to `vector_similarity` as soon as an embedding provider key is configured (`failures/clustering.py`).
- **"Can visitors click Create or Sync during this demo?"** -> No, intentionally blocked with HTTP `403` (`resolve_project_id` enforces read-only showcase security while local authenticated mode via `th_live_` keys supports full mutations).
- **"How did you connect `asyncpg` to Neon serverless?"** -> `normalize_async_database_url` in `apps/api/app/core/database.py` handles `ssl="require"`, removes `channel_binding`, and sets `statement_cache_size=0` for PgBouncer `-pooler` hosts.
