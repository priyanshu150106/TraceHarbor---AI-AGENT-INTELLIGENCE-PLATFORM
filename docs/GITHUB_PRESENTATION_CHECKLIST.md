# TraceHarbor — GitHub Repository Presentation Checklist

Manual checklist to polish the public GitHub repository appearance before sharing with recruiters and engineering interviewers. **Do not automate account settings changes or upload assets without reviewing each item below.**

---

## Repository & Live Targets
- **Repository:** https://github.com/priyanshu150106/TraceHarbor---AI-AGENT-INTELLIGENCE-PLATFORM
- **Live Application:** https://traceharbor-web.vercel.app
- **Backend Health:** https://traceharbor-api.vercel.app/healthz
- **Backend Readiness:** https://traceharbor-api.vercel.app/readyz
- **Default Branch:** `main`

---

## 1. Upload the GitHub Social Preview Image
1. Open the repository on GitHub, click **Settings** -> **General**, and scroll to **Social preview**.
2. Click **Edit** -> **Upload an image...** and upload a **`1280 × 640` PNG** (do not upload an SVG directly; keep the `.svg` as editable source):
   - **Recommended Primary Asset:** [`docs/assets/branding/traceharbor-social-preview.png`](assets/branding/traceharbor-social-preview.png) (source: [`traceharbor-social-preview.svg`](assets/branding/traceharbor-social-preview.svg)) — verified clean margins and typography with zero text clipping.
   - **Alternate Artwork Option:** [`docs/assets/branding/traceharbor-social-preview-alternate.png`](assets/branding/traceharbor-social-preview-alternate.png) (source: [`traceharbor-social-preview-alternate.svg`](assets/branding/traceharbor-social-preview-alternate.svg)) — independently authored variant featuring an isometric lockup and cluster trend chart *(note: `POSTGRESQL + PGVECTOR`, `TRACE FLOW`, and `SAFETY + FAILURE INTELLIGENCE` labels touch/overflow pill/card edges slightly in this variant)*.
3. Save the change and reopen the repository root to verify how the card renders.

---

## 2. Configure Repository Description & Website URL (About Panel)
Click the gear icon next to **About** on the right sidebar of the repository page:

- **Description:**
  `Full-stack AI agent observability, evaluation, safety red-teaming, and failure-intelligence platform built with FastAPI, Next.js 14, PostgreSQL 16 + pgvector, and a Python SDK.`
- **Website:**
  `https://traceharbor-web.vercel.app`
- **Recommended Topics (focused, accurate set):**
  `ai-agents` · `ai-agent-observability` · `llm-evaluation` · `red-teaming` · `fastapi` · `python` · `nextjs` · `typescript` · `postgresql` · `pgvector`

*(All topics correspond directly to implemented repository capabilities; avoid bloated unrelated tags.)*

---

## 3. Verify Above-the-Fold README Presentation
Open the repository root in an incognito browser tab and confirm the first screen quickly shows:
- [ ] Project title & tagline: **TraceHarbor — Observe. Evaluate. Secure.**
- [ ] Problem/solution explanation without an excessive badge wall hiding the overview.
- [ ] Clickable live frontend (`traceharbor-web.vercel.app`) and backend health/readiness links (`/healthz`, `/readyz`).
- [ ] Explicit statement that live metrics and records are curated **synthetic portfolio-demo data** (`DEMO_PROJECT_ID=00000000-0000-4000-a000-000000000001`).
- [ ] Accurate Next.js route-count wording (`19` application page routes, `20` compiled manifest entries including `/_not-found`, with Next.js reporting `18/18` static pages generated).
- [ ] Clear identification as a **personal software engineering portfolio project**.

---

## 4. Verify Links, Diagrams & Screenshots
- [ ] Open the live frontend link and check `/`, `/runs/10000000-0000-4000-8000-000000000002`, `/safety`, and `/failures/search`.
- [ ] Confirm `/healthz` and `/readyz` respond with HTTP 200 and live Neon database readiness.
- [ ] Confirm the Mermaid architecture diagram and [`docs/assets/traceharbor-architecture.png`](assets/traceharbor-architecture.png) render cleanly on GitHub.
- [ ] Confirm all **12** live screenshots (`docs/assets/screenshots/live/01–12`) load properly and remain explicitly labeled as synthetic demo data.

---

## 5. Verify Documentation Navigation & Hygiene
Click every link under **License & Documentation** in `README.md` directly from GitHub:
- [`docs/PORTFOLIO_OVERVIEW.md`](PORTFOLIO_OVERVIEW.md)
- [`docs/ARCHITECTURE_DEEP_DIVE.md`](ARCHITECTURE_DEEP_DIVE.md)
- [`docs/INTERVIEW_GUIDE.md`](INTERVIEW_GUIDE.md)
- [`docs/DEMO_PRESENTATION_SCRIPT.md`](DEMO_PRESENTATION_SCRIPT.md)
- [`docs/VIDEO_DEMO_PACKAGE.md`](VIDEO_DEMO_PACKAGE.md)
- [`docs/RESUME_PROJECT_ENTRY.md`](RESUME_PROJECT_ENTRY.md)
- [`docs/RECRUITER_PROJECT_PITCH.md`](RECRUITER_PROJECT_PITCH.md)
- [`docs/PUBLIC_LAUNCH_PACKAGE.md`](PUBLIC_LAUNCH_PACKAGE.md)
- [`docs/TECHNICAL_ROADMAP.md`](TECHNICAL_ROADMAP.md)
- [`docs/DEVELOPMENT.md`](DEVELOPMENT.md), [`docs/DEPLOYMENT_READINESS.md`](DEPLOYMENT_READINESS.md), [`docs/DEPLOYMENT_RUNBOOK.md`](DEPLOYMENT_RUNBOOK.md), [`docs/API_ACCESS_AUDIT.md`](API_ACCESS_AUDIT.md)

---

## 6. Important Cost & Availability Note
- TraceHarbor's live deployment currently uses **Vercel Hobby**, **Neon Free**, and **GitHub Free** (`$0.00 / ₹0.00` monthly budget). Free-tier quotas, cold-start sleep windows, and provider terms can change over time—never describe the service as permanently free or backed by commercial uptime SLAs.
- Verify zero secrets, API tokens, database connection strings, or local user paths appear in tracked Markdown or branding files.
