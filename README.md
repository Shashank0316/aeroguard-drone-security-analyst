# AEROGUARD — Intelligent Drone Security Analyst

AEROGUARD v1.2.1 is a prototype security-analyst agent for a docked drone monitoring a fixed property. It turns timestamped frame observations and drone telemetry into structured events, a searchable SQLite frame index, explainable security/safety alerts, rolling context, a one-sentence session summary and follow-up analyst answers.

> **Evaluation-mode disclosure:** The default hosted scenario is deterministic and simulated. The 12 bundled CCTV-style images are synthetic presentation assets mapped to sample frame IDs. They are not footage from a drone/property, are not passed to the VLM, and are not evidence of model recognition. Actual-image analysis is a separate optional VLM path described below.

## Project at a glance

- **12 simulated frames** across two days, with timestamps, property zones, GPS-like coordinates, altitude, speed and flight state.
- **12 indexed object/activity events** and **6 rule-based alerts** in the reproducible sample run.
- **SQLite frame/event/alert/context storage**, indexed by session/time, zone/time, entity and event type, with FTS5 full-text search where available.
- **Temporal context** with a bounded 40-observation rolling window and persisted snapshots.
- **Evidence-grounded analyst Q&A** with deterministic fallback and an optional LangChain tool-calling agent.
- **Optional VLM adapter** for genuine image inputs from a compatible vision endpoint, plus an OpenCV video-frame sampler.
- **One-sentence session/video summary** and follow-up question support (assignment bonus capabilities).
- **Visual gallery** with 12 synthetic display-only frames, searchable index and selected-frame preview.
- **Automated tests** and a deterministic 100/500/1,000-frame scalability smoke-test script.

## Documentation map

| Resource | What it contains |
|---|---|
| [Technical report (PDF)](reports/AEROGUARD_Technical_Report.pdf) | Approach, architecture, model/tool choices, assumptions, results, QA, limitations and visual evidence appendix |
| [Feature specification](docs/feature_spec.md) | Property-owner value and three core requirements |
| [Architecture and design](docs/architecture.md) | Processing path, database model, context design and safeguards |
| [Architecture diagram (PNG)](docs/architecture.png) | System components and data flow |
| [Deployment flow (PNG)](docs/deployment_flow.png) | Private repository to hosted app and submission handoff |
| [UI design notes](docs/ui_design.md) | Theme, rounded surfaces, hover feedback and scroll-reveal behavior |
| [Testing and validation](docs/testing.md) | Automated test coverage, acceptance steps and benchmark methodology |
| [AI-assisted development notes](docs/ai_assistance.md) | How ChatGPT assisted and which decisions were reviewed/adapted |
| [Visual evidence notes](docs/visual_evidence.md) | Provenance and limits of the 12 gallery images |
| [Streamlit deployment guide](DEPLOY_STREAMLIT_CLOUD.md) | Full private-repository deployment and public-app sharing flow |
| [Submission checklist](docs/submission_checklist.md) | Repository, collaborator, report, videos and portal handoff |

## 1. Requirements mapped to the FlytBase assignment

| Assignment requirement | AEROGUARD implementation |
|---|---|
| Process simulated drone telemetry and video frames | `FrameInput` and `Telemetry` Pydantic models; 12 timestamped simulated frames; optional OpenCV video sampler |
| Analyze content and identify objects/events | Deterministic description parser for the required simulation; optional Qwen2.5-VL-compatible image adapter for real image files |
| Generate real-time security/safety alerts | Deterministic rules for after-hours presence, possible loitering, repeated vehicle appearance and telemetry threshold |
| Index video frame-by-frame | SQLite `frames`, `events`, `alerts` and `context_snapshots` tables; FTS5/LIKE search; timestamp/zone/type filters |
| Feature spec and architecture | `docs/feature_spec.md`, `docs/architecture.md`, Mermaid source and architecture PNG |
| QA | Pytest suite plus reproducible demo and scalability smoke test |
| README and AI-tool workflow | This README and `docs/ai_assistance.md` |
| PDF report | `reports/AEROGUARD_Technical_Report.pdf` |
| Bonus: one-sentence video summary | `ContextManager.summarize()` |
| Bonus: follow-up questions | `SecurityAnalyst` deterministic Q&A and optional LangChain tools |

## 2. Architecture at a glance

```mermaid
flowchart TD
    A[Simulated frame descriptions + telemetry] --> B[Frame ingestion]
    C[Local video file] --> D[OpenCV frame sampler]
    D --> E[Optional VLM image analysis]
    B --> F[Deterministic description parser]
    E --> G[Typed detections]
    F --> G
    G --> H[(SQLite frame + event index)]
    H --> I[Temporal context manager]
    H --> J[Explainable rule engine]
    I --> K[Analyst / optional LangChain tools]
    J --> L[Security and safety alerts]
    H --> M[Streamlit evidence dashboard]
    L --> M
    K --> M
```

The deterministic simulation and optional VLM path converge on the same typed detection contract. The VLM is not required to run the sample, dashboard, tests or alerts. `display_image_path` is a presentation-only asset field; `image_path` is reserved for genuine images sent to the VLM adapter.

## 3. Prerequisites

- Python **3.11** recommended (the package supports Python 3.10+).
- Git.
- Windows PowerShell, macOS Terminal or Linux shell.
- Internet access for initial dependency installation.
- Optional for actual-image analysis: a compatible vision model endpoint (local Ollama or remote OpenAI-compatible API).
- Optional for LangChain mode: a compatible chat-model endpoint.

## 4. Setup

### Windows PowerShell

```powershell
# 1. Clone the private repository (after GitHub access is configured)
git clone https://github.com/Shashank0316/aeroguard-drone-security-analyst.git
cd aeroguard-drone-security-analyst

# 2. Create and activate an isolated environment
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1

# 3. Upgrade pip and install the project with all optional features
python -m pip install --upgrade pip
pip install -e ".[all]"

# 4. Create a local environment file (optional; defaults are safe for demo mode)
Copy-Item .env.example .env
```

If PowerShell blocks environment activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that terminal and activate again. Do not commit `.env` or API keys.

### macOS / Linux

```bash
git clone https://github.com/Shashank0316/aeroguard-drone-security-analyst.git
cd aeroguard-drone-security-analyst
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -e ".[all]"
cp .env.example .env
```

### Minimal deterministic setup

For the parser, SQLite pipeline, rules, context, CLI and tests without optional video/VLM/agent features:

```bash
pip install -e ".[test,dashboard]"
```

## 5. Run the prototype

Run commands from the repository root so all relative paths resolve consistently.

### A. Process the sample surveillance session

```bash
python -m aeroguard.cli demo
```

Expected default output: 12 frame records, 12 event records and 6 new alerts. The sample data includes a blue Ford F150 at the main gate/garage, a white delivery van, a red sedan, after-hours person observations, a midnight-spanning loitering scenario, a dog at the perimeter and one telemetry altitude-threshold breach.

### B. Launch the dashboard

```bash
streamlit run dashboard.py
```

Open the local address printed by Streamlit (commonly `http://localhost:8501`). This localhost URL is for local development only; evaluators need the deployed `https://...streamlit.app` URL.

In the sidebar:

1. Select **Run / reset sample session** to ingest the sample data.
2. Review the metrics and one-sentence daily intelligence summary.
3. Browse the 12-frame synthetic visual gallery; each image is explicitly labelled as illustrative.
4. Inspect alerts, severity, recommendations and evidence-frame IDs.
5. Search the frame index by object/description and filter by property zone, object type and date.
6. Select a matching frame to see its image, timestamp, zone, description and structured detections.
7. Ask the analyst questions about objects, vehicles, alerts, locations or the overall session.
8. Expand the context snapshot to inspect the persisted recent-context state.
9. Download the PDF technical report from the documentation panel.

The hosted dashboard uses the deterministic evidence-grounded analyst by default. The LangChain checkbox requires a configured chat-model endpoint and should not be enabled on Community Cloud unless that endpoint is reachable from the hosted app.

### C. Query the indexed history from the terminal

```bash
python -m aeroguard.cli search --query "truck"
python -m aeroguard.cli search --zone "Main Gate"
python -m aeroguard.cli ask "What vehicles were seen today?"
python -m aeroguard.cli ask "Were there any after-hours alerts?"
python -m aeroguard.cli summary
python -m aeroguard.cli alerts
```

### D. Run tests

```bash
pytest
```

Expected result for this release: **21 tests passed**. For coverage:

```bash
pytest --cov=aeroguard --cov-report=term-missing
```

### E. Run the scalability smoke test

```bash
python scripts/benchmark_pipeline.py --sizes 100,500,1000
```

This creates isolated temporary SQLite databases and measures deterministic ingestion, full-text lookup and SQL summary latency. It excludes VLM inference and is not a production throughput claim.

## 6. Optional actual-image VLM mode

The assignment permits simulated frames with text descriptions. That is the reproducible baseline. To analyze genuine frame images, configure the optional VLM adapter and submit `FrameInput` records with `image_path` pointing to real image files.

The included adapter uses an OpenAI-compatible vision API shape and defaults to an Ollama-compatible local endpoint with the model name `qwen2.5vl:3b`. Model availability, memory requirements and speed depend on the host machine.

Example local setup:

```bash
ollama pull qwen2.5vl:3b
```

PowerShell environment variables:

```powershell
$env:OPENAI_BASE_URL = "http://localhost:11434/v1"
$env:OPENAI_API_KEY = "ollama"
$env:VLM_MODEL = "qwen2.5vl:3b"
$env:AEROGUARD_VLM_ENABLED = "true"
```

macOS/Linux:

```bash
export OPENAI_BASE_URL="http://localhost:11434/v1"
export OPENAI_API_KEY="ollama"
export VLM_MODEL="qwen2.5vl:3b"
export AEROGUARD_VLM_ENABLED="true"
```

Then sample a permitted local video:

```bash
python scripts/process_video.py path/to/property_clip.mp4 \
  --zone "Main Gate" \
  --start-time "2026-12-01T22:00:00+05:30" \
  --interval-seconds 2 \
  --max-frames 100
```

The script samples frames, writes JPEG evidence under `data/extracted_frames/`, attaches the operator-supplied start timestamp and zone, invokes the configured VLM and sends the structured result through the same indexing/rule/context pipeline. The script does not obtain a live drone feed. The timestamp, zone and altitude supplied by the operator are assumptions unless reliable camera/telemetry metadata is provided.

**Hosted limitation:** `localhost:11434` on a developer's PC is not reachable from Streamlit Community Cloud. To run VLM inference from the hosted app, deploy a secured reachable endpoint and store credentials in Streamlit Secrets. Never put secrets in Git.

## 7. Optional LangChain analyst

The optional tool-calling agent exposes bounded tools for frame search, entity history, alert retrieval and session summary. It is an explanation/Q&A layer; deterministic rules remain responsible for alert creation.

Install the optional packages (already included in `.[all]`):

```bash
pip install -e ".[agent]"
```

Example local configuration:

```powershell
$env:AEROGUARD_LANGCHAIN_ENABLED = "true"
$env:AGENT_MODEL = "qwen2.5:3b"
$env:OPENAI_BASE_URL = "http://localhost:11434/v1"
$env:OPENAI_API_KEY = "ollama"
```

If the endpoint or LangChain packages are unavailable, the dashboard uses deterministic evidence-grounded retrieval. This fallback does not call an external LLM.

## 8. Design decisions and assumptions

1. **Simulation first:** text-described frames and timestamped telemetry are explicitly allowed by the assignment and make the demo reproducible without paid APIs or downloaded ML weights.
2. **Generative VLM:** the desired model output includes both a frame narrative and structured detections. CLIP is useful for image/text similarity or candidate ranking but does not, by itself, produce the requested natural-language event description. A BLIP-family captioner can caption images, but a separate extraction/normalization step is still needed. No CLIP-vs-BLIP-vs-Qwen benchmark is claimed.
3. **SQLite:** exact frame lookups by timestamp, object label, zone and frame ID are the primary requirement. SQLite provides a low-friction transactional index and FTS5 where compiled in; a separate vector database is unnecessary for this small prototype.
4. **Bounded context:** the working prompt/context window holds 40 recent observations by default. Durable events, alerts and snapshots remain queryable in SQLite.
5. **Appearance grouping is not identity:** normalized descriptions group similar-looking objects. They do not establish that two images show the same physical vehicle/person.
6. **Rules are explainable:** alert predicates are deterministic, configurable and include source-frame evidence. LLM output does not create alerts or operate the drone.
7. **Human review:** alerts are decision-support signals. The altitude threshold is a sample configuration, not a flight-safety or regulatory limit.

## 9. Alert rules

| Rule | Default condition | Severity | Output |
|---|---|---|---|
| After-hours person presence | Person-like observation in a configured restricted zone from 22:00 to 05:00 | High | Alert, timestamp, explanation, recommendation and evidence frame |
| Possible loitering | Stationary observations for the same appearance group in a restricted zone span at least 10 minutes | High | Dwell-based alert with supporting frame IDs |
| Repeated vehicle appearance | An appearance-group key occurs at least twice in a 24-hour window | Medium | Similar-looking vehicle alert; not identity confirmation |
| Telemetry threshold | Altitude exceeds configurable prototype threshold (120 m by default) | Medium | Telemetry anomaly alert for operator verification |

All thresholds, zones and time windows are configuration values. Production values must be established by the property owner and approved flight/operations rules.

## 10. AI-assisted development workflow

OpenAI ChatGPT assisted with problem decomposition, feature specification, architecture alternatives, schema and module scaffolding, alert-rule scenarios, test design, documentation and review of compound analyst questions. Image generation was used to create synthetic presentation-only frame stills. The candidate then reviewed the architecture boundaries and made explicit decisions to separate display images from VLM inputs, make the VLM optional, keep alert decisions deterministic, cap context and qualify appearance grouping.

See [docs/ai_assistance.md](docs/ai_assistance.md) for a detailed account of the AI-assisted workflow and human review.

## 11. Project structure

```text
AEROGUARD/
├── .streamlit/config.toml           # Dark navy/lilac rounded theme
├── assets/demo_frames/              # 12 synthetic illustrative gallery stills
├── dashboard.py                     # Polished Streamlit evidence dashboard
├── pyproject.toml                   # Installable package and optional extras
├── requirements.txt
├── .env.example
├── src/aeroguard/
│   ├── agent.py                     # Deterministic evidence-grounded analyst
│   ├── cli.py                       # Demo, search, ask, summary and alerts
│   ├── config.py                    # Environment-backed settings
│   ├── context.py                   # Bounded context + persisted snapshots
│   ├── demo_data.py                 # 12 simulated frames and telemetry
│   ├── langchain_agent.py           # Optional LangChain tool-calling agent
│   ├── models.py                    # Pydantic data contracts
│   ├── parsing.py                   # Deterministic text-description parser
│   ├── pipeline.py                  # End-to-end orchestration
│   ├── rules.py                     # Explainable alert rules
│   ├── service.py                   # Demo service entry point
│   ├── storage.py                   # SQLite + FTS5 frame/event index
│   └── vision/vlm.py                # Optional actual-image VLM adapter
├── scripts/
│   ├── process_video.py             # OpenCV local-video sampling
│   ├── benchmark_pipeline.py        # Scalability smoke test
│   └── generate_report.py           # PDF report generator
├── tests/                            # Parser, rules, storage, context, analyst and VLM tests
├── docs/                             # Feature spec, architecture, QA, AI workflow and visuals
└── reports/                          # Technical report PDF and Markdown source
```

## 12. Deployment on Streamlit Community Cloud

The recommended deployed application uses Streamlit Community Cloud and the private GitHub repository. Follow the complete, ordered guide in [DEPLOY_STREAMLIT_CLOUD.md](DEPLOY_STREAMLIT_CLOUD.md). The short version is:

1. Push the complete project to the private repository and invite `assignments@flytbase.com` as a collaborator.
2. In Streamlit Community Cloud, connect GitHub and authorize access to the private repository.
3. Choose **Create app → Deploy a public app from GitHub → Deploy now** (or the corresponding current UI wording).
4. Select repository `Shashank0316/aeroguard-drone-security-analyst`, branch `main`, entrypoint `dashboard.py`; select Python 3.11.
5. Deploy, wait for dependency installation, then use **Run / reset sample session**.
6. In Streamlit **Share / App settings → Sharing**, set the app itself to public if the evaluator portal must accept an anyone-with-the-link URL. This does **not** require changing the GitHub repository from private.
7. Open the application in an incognito/private browser window and validate the sample session, gallery, filters, Q&A and report-download button.

The deployed application URL is the **Deployed Assignment Link**. Do not submit localhost. The PDF button uses the absolute public URL `https://aeroguard-drone-security-analyst.streamlit.app/app/static/AEROGUARD_Technical_Report.pdf`; do not copy any URL containing `/~/+/`. Hosted SQLite is suitable for the reproducible demo but is not durable production storage and may reset after restart/redeployment.

## 13. Final handoff

- Code: private GitHub repository; collaborator `assignments@flytbase.com`.
- Deployed application: public Streamlit URL, verified in an unsigned/incognito session.
- Documentation: the dashboard's **Open shareable PDF report** control uses an absolute `st.link_button` URL (never a relative Markdown link) to avoid inheriting Streamlit Community Cloud's internal `/~/+/` route. The configured URL is `https://aeroguard-drone-security-analyst.streamlit.app/app/static/AEROGUARD_Technical_Report.pdf`. Static serving is enabled in `.streamlit/config.toml`; the identical report is kept at `reports/AEROGUARD_Technical_Report.pdf` and `static/AEROGUARD_Technical_Report.pdf`. Verify the exact URL in an incognito browser after deployment. If the app subdomain changes, set `AEROGUARD_PUBLIC_APP_URL` and regenerate the report. If the static route is unavailable, use a Google Drive PDF link with **Anyone with the link — Viewer** access.
- Demo video: record one or more screen recordings with your own voiceover and grant view access. The video must show processing, visual frame descriptions, context summaries, analyst recommendations, scalability test and innovative features. Add the actual video URL(s) to the PDF/email before final submission.

See [docs/submission_checklist.md](docs/submission_checklist.md) for the final step-by-step portal handoff.
