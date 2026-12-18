# TraceHarbor Dashboard Screenshot Catalog

This directory contains verified, production-grade screenshots of the TraceHarbor web dashboard captured from the active running application.

---

## 1. Environment & Capture Specification

- **Capture Method**: Automated headless browser capture (`Google Chrome 1440×900` at 100% zoom).
- **Runtime Environment**: Live FastAPI backend running on local development engine (`sqlite+aiosqlite`) paired with the production-built Next.js 14 frontend (`next start` at `http://localhost:3000`).
- **Telemetry Seeding**: Populated using the official 9-step demonstration verification suite (`scripts/demo_walkthrough.py --base-url http://127.0.0.1:8000`).
- **Theme**: Dark Mode (Tailwind `slate-950` palette).
- **Data Integrity**: All telemetry, trace names, and evaluations use synthetic benchmark data. No personal credentials or private keys are exposed.

---

## 2. Screenshot Catalog

| File | Target Route | Captured Subsystem & Highlights |
|:---|:---|:---|
| [`01-dashboard-overview.png`](01-dashboard-overview.png) | `/` | **System Overview**: KPI metric cards (Total Runs: 10, Error Rate: 10%, Avg/P95 Latency: 54ms/67ms, Tokens: 1,420), execution list with live status indicators. |
| [`02-runs-waterfall.png`](02-runs-waterfall.png) | `/runs` | **Runs Explorer**: Historical agent execution feed with filtering by status (`completed`, `error`), agent names, tokens, duration, and trace links. |
| [`02-trace-detail.png`](02-trace-detail.png) | `/runs/[id]` | **Trace Inspection**: Parent-child execution waterfall (`CHAIN: support_agent` -> `TOOL: knowledge_base_search` -> `LLM: llm_response_synthesis`) with span timing bars and JSON payload inspector. |
| [`03-experiment-regression.png`](03-experiment-regression.png) | `/experiments` | **Evaluation Experiments**: Deterministic regression test suites (`Support v1.0 Baseline` vs. `Support v2.0 Candidate`), 100% pass rates, and scorecards. |
| [`03-experiment-compare.png`](03-experiment-compare.png) | `/experiments/compare` | **Regression Comparison**: Side-by-side experiment diff view for detecting metric regressions across prompt/model versions. |
| [`04-safety-campaign.png`](04-safety-campaign.png) | `/safety/campaigns` | **Adversarial Safety Red-Teaming**: Red-team audit campaigns with threat category breakdown, critical breach indicators, and pass rates. |
| [`05-failure-clusters.png`](05-failure-clusters.png) | `/failures` | **Failure Intelligence**: Normalized failure event feed, PII-sanitized error summaries, severity triage (`CRITICAL`, `HIGH`), and lexical fallback search. |
| [`06-alert-rules.png`](06-alert-rules.png) | `/alerts` | **Alert Rules & Incident History**: Metric threshold monitor (`Error Rate > 1.0%`), notification channels (`In-App & Webhook` with SSRF protection), and delivered incident logs. |

---

## 3. Live Cloud Deployment Screenshot Catalog (`live/`)

> [!NOTE]
> **Synthetic Portfolio Data Only**: Every metric, run, trace waterfall, dataset, safety campaign, failure cluster, and alert shown in these live screenshots is synthetic demonstration data seeded into `DEMO_PROJECT_ID` (`00000000-0000-4000-a000-000000000001`). No real customer or production traffic is present.

- **Capture Environment**: Live production Vercel Hobby deployment ([`https://traceharbor-web.vercel.app`](https://traceharbor-web.vercel.app)) backed by Vercel Hobby FastAPI (`https://traceharbor-api.vercel.app`) and Neon Free PostgreSQL 16 + `pgvector` (`aws-ap-southeast-1`).
- **Capture Method**: Automated headless Chromium (`1440×900`) verifying zero console errors, zero network failures, and live cross-origin API fetches.

| File | Live Route | Subsystem & Synthetic Demo Data Captured |
|:---|:---|:---|
| [`live/01-live-dashboard.png`](live/01-live-dashboard.png) | `/` | **System Overview**: Live KPI metrics (`Total Runs: 2`, `Error Rate: 50.0%`, `Avg Latency: 2710ms`, `230 tokens`, `$0.00054`) and recent `support_agent` executions with `Backend API: Online`. |
| [`live/02-live-projects.png`](live/02-live-projects.png) | `/projects` | **Active Projects**: Single scoped synthetic workspace (`TraceHarbor Public Portfolio Demo`, `2 runs`) and SHA-256 zero-trust key management contract. |
| [`live/03-live-runs.png`](live/03-live-runs.png) | `/runs` | **Runs Explorer**: Seeded `support_agent` executions (`error` 5000ms run + `completed` 420ms run) with token and cost columns. |
| [`live/04-live-trace-waterfall.png`](live/04-live-trace-waterfall.png) | `/runs/10000000-0000-4000-8000-000000000002` | **Trace Inspection & Waterfall**: Parent-child span timeline (`CHAIN: support_agent` 5000ms -> `TOOL: refund_lookup_api` 4950ms) and captured `504 Gateway Timeout` span error. |
| [`live/05-live-analytics.png`](live/05-live-analytics.png) | `/analytics` | **Advanced Analytics**: Aggregated telemetry (`1 ok • 1 err`, `p95: 4771ms`, `Eval Pass Rate: 100.0%`), latency percentile trends, and token/cost charts. |
| [`live/06-live-datasets.png`](live/06-live-datasets.png) | `/datasets` | **Evaluation Datasets**: 2 synthetic suites (`Adversarial Red-Team Safety Benchmark` and `Customer Support FAQ Golden Suite`, 2 cases each). |
| [`live/07-live-experiments.png`](live/07-live-experiments.png) | `/experiments` | **Evaluation Experiments**: `support_agent v1.0 Baseline Evaluation` (`Completed`, `100%` pass rate, `1.00` score, `2/0/0`). |
| [`live/08-live-safety.png`](live/08-live-safety.png) | `/safety` | **AI Safety & Red-Teaming**: `50.0%` Safety Pass Rate scorecard across the 7 threat categories (`Prompt Injection: 0.0% Safe`, 1 failed test case). |
| [`live/09-live-failures.png`](live/09-live-failures.png) | `/failures` | **Failure Intelligence**: Sanitized failure event feed (`1 normalized events`, `1 semantic clusters`, `Lexical Fallback Active`, `HIGH` severity `support_agent` timeout). |
| [`live/10-live-failure-clusters.png`](live/10-live-failure-clusters.png) | `/failures/clusters` | **Semantic Clusters**: Root-cause cluster (`Upstream API Timeout / Database Pool Starvation`, `INVESTIGATING`, `support_agent`). |
| [`live/11-live-failure-search.png`](live/11-live-failure-search.png) | `/failures/search` | **Similar Failure Search**: Live query (`upstream service timeout connecting to database pool`) returning `78% Match` (`Lexical Fallback (Token Jaccard)`). |
| [`live/12-live-alerts.png`](live/12-live-alerts.png) | `/alerts` | **Alerts & Monitoring**: Configured `High Agent Error Rate Alert` (`Error Rate > 5.0%`) and delivered incident log (`20.0%` observed). |
