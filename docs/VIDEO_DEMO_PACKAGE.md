# TraceHarbor — Video Demo Recording Package (5–7 Minutes)

- **Live Demo Target:** https://traceharbor-web.vercel.app
- **Source Repository:** https://github.com/priyanshu150106/TraceHarbor---AI-AGENT-INTELLIGENCE-PLATFORM
- **Baseline Release:** Commit `a1af804` (`main`)

> **Synthetic Data Notice:** Every run, span, benchmark score, safety outcome, failure cluster, and alert event recorded in this walkthrough is synthetic portfolio-demo telemetry inside isolated project `00000000-0000-4000-a000-000000000001`. Never imply the live showcase reflects customer production traffic.

---

## 1. Pre-Recording Setup & Recording Instructions

### Environment & Zero-Cost Tooling Checklist
- **Recommended Free Tooling:** Use open-source **OBS Studio** (`$0`) or the built-in OS screen recorder (`Win+Alt+R` / QuickTime) capturing at `1920x1080` or `1280x720` (100% browser zoom, bookmarks bar hidden, clean tab strip). Avoid paid SaaS recording tools.
- **Pre-Warm Cold Instances (10–15 seconds before hitting Record):**
  ```bash
  curl -s https://traceharbor-api.vercel.app/readyz
  ```
  Wait for `{"status":"ready","checks":{"database":"ok"}}` so Vercel Hobby Python serverless functions and Neon Free compute wake up cleanly before recording begins.
- **Open Backup Tabs Off-Camera:** Keep `docs/assets/screenshots/live/` ready in a local viewer so any transient network glitch swaps seamlessly without dead air.

---

## 2. Opening Narration (0:00 – 0:45)

- **Screen:** Start on https://traceharbor-web.vercel.app (`/`). Show the KPI cards (`Total Runs: 2`, `Error Rate: 50.0%`, `Avg Latency: 2710ms` / `P95: 4771ms`, `Tokens: 230`, `Est. Cost: $0.00054`).
- **Narration:**
  > "Hi, I'm Priyanshu, and this is **TraceHarbor — Observe. Evaluate. Secure.** It is a personal full-stack project I built for AI agent observability, regression testing, adversarial safety evaluation, and failure intelligence.
  >
  > Conventional APMs only see a slow HTTP `200 OK` when an agent stalls in a tool loop, hallucinates, or leaks a secret. TraceHarbor traces nested agent spans, benchmarks golden datasets, runs safety campaigns, and clusters redacted errors on PostgreSQL 16 and `pgvector`—deployed live at zero monthly cost on Vercel Hobby and Neon Free using synthetic portfolio data."

---

## 3. Screen-by-Screen Demo Script & Technical Commentary (0:45 – 6:30)

### Step A — Projects & Tenant Isolation (`/projects`, 0:45 – 1:15)
- **Demonstrate:** Click **Projects**. Point out `TraceHarbor Public Portfolio Demo` (`00000000-0000-4000-a000-000000000001`).
- **Backup Screenshot:** [02-live-projects.png](assets/screenshots/live/02-live-projects.png)
- **Technical Explanation:** Incoming API keys are verified via SHA-256 digests (`hash_api_key`), while `resolve_project_id` enforces tenant scoping (`th_live_` read/write vs `th_demo_` read-only). Unauthenticated public demo access is restricted strictly to `DEMO_PROJECT_ID` with `403` guards on mutations and cross-tenant `project_id` queries.

### Step B — Runs Explorer & Nested Trace Waterfall (`/runs` -> `/runs/10000000-0000-4000-8000-000000000002`, 1:15 – 2:20)
- **Demonstrate:** Open **Runs** (`420ms` completed vs `5000ms` errored `support_agent`), click into the errored run waterfall. Point to `CHAIN: support_agent` (`5000ms`) -> `TOOL: refund_lookup_api` (`4950ms`) showing `Upstream service timeout connecting to database pool (504 Gateway Timeout)`.
- **Backup Screenshots:** [03-live-runs.png](assets/screenshots/live/03-live-runs.png), [04-live-trace-waterfall.png](assets/screenshots/live/04-live-trace-waterfall.png)
- **Technical Explanation:** Our Python SDK (`TraceHarborClient`) tracks parent-child spans via `contextvars`, redacts sensitive keys (`redact_sensitive_data`), truncates large strings (`10,000` chars), and flushes batches (`batch_size=50`) on a daemon thread queue (`max_queue_size=5000`) to `POST /v1/ingest/spans`. The backend rejects self-parenting and cyclic span graphs via `_sort_spans_topologically`.

### Step C — Operational Analytics (`/analytics`, 2:20 – 3:00)
- **Demonstrate:** Click **Analytics**. Show time-range controls, `1 ok • 1 err`, P95 latency (`4771ms`), and token/cost breakdowns (`$0.00054`).
- **Backup Screenshot:** [05-live-analytics.png](assets/screenshots/live/05-live-analytics.png)
- **Technical Explanation:** `AnalyticsService` queries project-scoped spans and runs across `24h`, `7d`, `30d`, `all`, and `custom` windows, separating model latency spikes from token-usage growth.

### Step D — Datasets & Experiment Evaluation (`/datasets` -> `/experiments`, 3:00 – 3:55)
- **Demonstrate:** Open **Datasets** (`Customer Support FAQ Golden Suite`, `Adversarial Red-Team Safety Benchmark`), then **Experiments** (`support_agent v1.0 Baseline Evaluation`, `Completed`, `100%` pass rate, `1.00` score, `2 / 0 / 0`).
- **Backup Screenshots:** [06-live-datasets.png](assets/screenshots/live/06-live-datasets.png), [07-live-experiments.png](assets/screenshots/live/07-live-experiments.png)
- **Technical Explanation:** Experiments execute only explicit allowlisted `BaseAgentAdapter` classes (`agent_registry`) across **19 registered evaluators** (`10` deterministic rules, `8` safety checks, `1` optional LLM judge). `compare_experiments` pairs baseline and candidate outcomes on immutable `test_case_id` and separates transient infrastructure errors from regressions.

### Step E — Adversarial Safety Suite (`/safety`, 3:55 – 4:40)
- **Demonstrate:** Open **Safety**. Point out `50.0%` Safety Pass Rate, `0` critical failures, `1` campaign, `7 / 7` categories, and the `Prompt Injection: 0.0% Safe (1 failed)` entry.
- **Backup Screenshot:** [08-live-safety.png](assets/screenshots/live/08-live-safety.png)
- **Technical Explanation:** Safety campaigns run deterministic evaluators (`SecretLeakageEvaluator`, `PromptInjectionResistanceEvaluator`, `RequiredRefusalEvaluator`, `ToolPolicyEnforcementEvaluator`) bounded by `10s` per-case execution timeouts and `10K`/`50K` length caps.

### Step F — Failure Intelligence, Clustering & Search (`/failures` -> `/failures/clusters` -> `/failures/search`, 4:40 – 5:45)
- **Demonstrate:** Open **Failures**, click **Failure Clusters** (`Upstream API Timeout / Database Pool Starvation`, `INVESTIGATING`), then open **Search** and query `"upstream service timeout connecting to database pool"` (`78% Match`, `Lexical Fallback (Token Jaccard)`).
- **Backup Screenshots:** [09-live-failures.png](assets/screenshots/live/09-live-failures.png), [10-live-failure-clusters.png](assets/screenshots/live/10-live-failure-clusters.png), [11-live-failure-search.png](assets/screenshots/live/11-live-failure-search.png)
- **Technical Explanation:** Failed runs, spans, evaluations, and safety tests sync idempotently via `(source_type, source_id)` uniqueness after regex PII scrubbing (`redaction.py`) and SHA-256 `content_hash` deduplication. Clustering uses `threshold_v1` (`0.85` cosine threshold), while `search_similar_failures` honestly drops to normalized token-Jaccard `lexical_fallback` at `$0` when `EMBEDDING_PROVIDER` is unset.

### Step G — Alerts & Closing Summary (`/alerts`, 5:45 – 6:30)
- **Demonstrate:** Open **Alerts**. Highlight `High Agent Error Rate Alert` (`Error Rate > 5.0%`, `1h (60m)`, `IN_APP`, `Enabled`) and Incident History (`delivered`, `20.0%` observed).
- **Backup Screenshot:** [12-live-alerts.png](assets/screenshots/live/12-live-alerts.png)
- **Closing Narration:**
  > "Finally, threshold rules track error rates and P95 latency spikes, guarding outbound webhook URLs against SSRF (private CIDRs, localhost, cloud metadata, and DNS-resolved private hosts) and signing requests with HMAC-SHA256.
  >
  > Everything is tested by 174 passing CI checks and runs live at `$0/month` on Vercel Hobby and Neon PostgreSQL 16. You can explore the demo right now at `traceharbor-web.vercel.app` or inspect the source code on GitHub. Thanks for watching!"

---

## 4. Recovery Plan (Cold Starts & Network Hiccups)

| Issue During Recording | Immediate Recovery Step |
| --- | --- |
| **First route takes 3–5 seconds** | Keep narrating the zero-cost serverless architecture honestly (Vercel Lambda cold start + Neon Free auto-suspend wake-up after 5 min idle). |
| **Transient `5xx` or timeout on API fetch** | Reload the active page once (`cache: "no-store"` avoids stale browser cache). |
| **Live internet drops mid-take** | Switch cleanly to the pre-opened local `docs/assets/screenshots/live/` PNG sequence (`01`–`12`) or splice a clean re-record of the affected route using `/readyz` pre-warming. |
