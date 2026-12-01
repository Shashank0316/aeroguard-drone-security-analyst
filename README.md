# AEROGUARD - Intelligent Drone Security Analyst

**A local-first prototype for a docked drone monitoring a fixed property.** AEROGUARD turns timestamped frame observations and drone telemetry into indexed events, explainable security/safety alerts, temporal context and evidence-grounded analyst answers.

> Assignment confidentiality: this repository is intended to remain private for the FlytBase evaluation. Do not publish the assignment PDF or this solution publicly. Add `assignments@flytbase.com` as a repository collaborator only when the private repository is ready.

## 1. What it does

- **Frame ingestion:** accepts timestamped frame descriptions, property zone, GPS, altitude, speed and drone state. A separate OpenCV script can sample real local video files.
- **Visual frame evidence:** includes 12 synthetic CCTV-style stills mapped to the 12 demonstration frame IDs. The Streamlit gallery shows each still with its timestamp, zone, description and detections, and the searchable index includes a selected-frame preview. These are clearly labelled illustrative UI assets, not real drone footage and not VLM input.
- **Frame analysis:** the reproducible default mode parses the assignment's simulated text descriptions. An optional OpenAI-compatible VLM adapter can analyze actual image frames (configured for Qwen2.5-VL by default).
- **Structured event logging:** stores object type, label, appearance-group key, attributes, activity, confidence, zone, timestamp and source frame.
- **Temporal reasoning:** groups similar-looking vehicle/person observations across frames and keeps bounded recent context plus persisted context snapshots.
- **Explainable alerts:** evaluates after-hours person presence, persistent person presence (loitering), repeated vehicle appearances and a configurable telemetry altitude threshold.
- **Cross-domain indexing:** stores every frame and event in SQLite, with timestamp/zone/entity indexes and SQLite FTS5 full-text search when available.
- **Analyst follow-ups:** answers single- and multi-part questions from indexed evidence (for example, vehicles seen plus after-hours alerts), with timestamps and evidence frame IDs. An optional LangChain tool-calling agent exposes frame search, entity history, alerts and session summary tools.
- **Bonus features:** generates a one-sentence session summary and supports follow-up questions about objects, vehicles, people, alerts and locations.

This is a prototype, not a certified security product. It does not identify people, infer criminal intent, dispatch responders, or autonomously control a drone.

## 2. Requirements mapped to the assignment

| FlytBase requirement | AEROGUARD implementation |
|---|---|
| Short feature spec | [`docs/feature_spec.md`](docs/feature_spec.md) |
| Architecture and data pipeline | [`docs/architecture.md`](docs/architecture.md), [`docs/architecture.mmd`](docs/architecture.mmd) |
| Simulated frames and telemetry | `src/aeroguard/demo_data.py` |
| VLM / frame analysis | `src/aeroguard/vision/vlm.py` plus deterministic simulation parser |
| Real-time rule alerts | `src/aeroguard/rules.py` |
| Frame-by-frame indexing | `src/aeroguard/storage.py` |
| Visual frame evidence | [`docs/visual_evidence.md`](docs/visual_evidence.md), `assets/demo_frames/` |
| Context management | `src/aeroguard/context.py` |
| LangChain agent code | `src/aeroguard/langchain_agent.py` |
| QA and tests | [`docs/testing.md`](docs/testing.md), `tests/` |
| Scalability smoke test | `scripts/benchmark_pipeline.py`, [`docs/scalability_results.json`](docs/scalability_results.json) |
| AI tool workflow | [`docs/ai_assistance.md`](docs/ai_assistance.md) |
| Private repository, video and submission checklist | [`docs/submission_checklist.md`](docs/submission_checklist.md) |
| PDF report | [`reports/AEROGUARD_Technical_Report.pdf`](reports/AEROGUARD_Technical_Report.pdf) |

## 3. Architecture at a glance

```mermaid
flowchart TD
    A[Simulated telemetry + frame descriptions] --> B[Frame ingestion]
    A2[Local video file] --> C[OpenCV frame sampler]
    C --> D[Optional VLM adapter]
    B --> E[Deterministic description parser]
    D --> F[Structured detections]
    E --> F
    F --> G[SQLite frame and event index]
    G --> H[Temporal context manager]
    G --> I[Explainable rule engine]
    H --> J[Analyst / LangChain tools]
    I --> K[Alerts with evidence]
    J --> L[Q&A and video summary]
    G --> M[Streamlit dashboard]
    K --> M
    L --> M
```

The dashboard is a presentation layer. The core pipeline, rule engine, database and deterministic analyst run independently of Streamlit and external model services.

## 4. Setup

### Recommended: all features

Python 3.10 or newer is required.

```bash
# 1. Create and activate an isolated environment
python -m venv .venv

# Windows PowerShell
.venv\Scripts\Activate.ps1

# macOS / Linux
# source .venv/bin/activate

# 2. Install the project and optional features
python -m pip install --upgrade pip
pip install -e ".[all]"

# 3. Create local configuration
# Windows PowerShell: Copy-Item .env.example .env
# macOS / Linux: cp .env.example .env
```

The application loads the project-root `.env` file through `python-dotenv`; shell environment variables can also override these values. The demo works without any API key or model download.

### Minimal deterministic mode

```bash
pip install -e ".[test]"
```

This installs only the core parser, SQLite pipeline and test dependencies. Add `.[dashboard]`, `.[vlm]`, `.[video]` or `.[agent]` when those optional capabilities are needed.

## 5. Run the prototype

### Run the reproducible sample session

```bash
python -m aeroguard.cli demo
```

The command clears and re-ingests the built-in demonstration session, then prints the frame, event and alert counts plus a one-sentence summary. The default database is `data/aeroguard.db`.

### Launch the dashboard

```bash
streamlit run dashboard.py
```

Use **Run / reset sample surveillance session** in the sidebar. The dashboard presents session metrics, alerts, a searchable frame index, a visual gallery of the sample frames, selected-frame image previews, context snapshots and analyst Q&A. The visual assets are presentation-only; real VLM input uses the separate `image_path` field.

### Query the indexed history from the terminal

```bash
python -m aeroguard.cli search --query "truck"
python -m aeroguard.cli search --zone "Main Gate"
python -m aeroguard.cli ask "What vehicles were seen today? Were there any after-hours alerts?"
python -m aeroguard.cli ask "Were there any after-hours alerts?"
python -m aeroguard.cli summary
python -m aeroguard.cli alerts
```

### Run the scalability smoke test

```bash
python scripts/benchmark_pipeline.py --sizes 100,500,1000
```

This measures deterministic ingestion throughput, indexed search latency and SQL summary latency on the local machine. It is a repeatable smoke test, not a production capacity benchmark.

### Run tests

```bash
pytest
```

For coverage output:

```bash
pytest --cov=aeroguard --cov-report=term-missing
```

## 6. Optional actual-image / VLM mode

The FlytBase task explicitly permits simulated frames with text descriptions. That mode is the deterministic baseline used by the QA suite. To analyze real images, configure an OpenAI-compatible VLM endpoint and pass frames with `image_path` set.

The included adapter defaults to a local Ollama-compatible endpoint and `qwen2.5vl:3b` model name. Exact model availability depends on the Ollama installation and the machine's resources.

Example local configuration:

```bash
# Install Ollama separately and make sure its local server is running.
ollama pull qwen2.5vl:3b

# PowerShell
$env:OPENAI_BASE_URL = "http://localhost:11434/v1"
$env:OPENAI_API_KEY = "ollama"
$env:VLM_MODEL = "qwen2.5vl:3b"

# macOS / Linux
# export OPENAI_BASE_URL=http://localhost:11434/v1
# export OPENAI_API_KEY=ollama
# export VLM_MODEL=qwen2.5vl:3b
```

`src/aeroguard/vision/vlm.py` sends the image and telemetry context to the configured model and requests structured JSON: a frame description and typed detections. Invalid or incomplete model detection output falls back to the deterministic parser where possible. The stored `provider` field distinguishes simulated parser records from model-generated records.

### Sample a local video

```bash
python scripts/process_video.py path/to/property_clip.mp4 \
  --zone "Main Gate" \
  --start-time "2026-12-01T22:00:00+05:30" \
  --interval-seconds 2 \
  --max-frames 100
```

The script samples one frame every N seconds, saves JPEG evidence under `data/extracted_frames/`, attaches timestamp and supplied zone/altitude telemetry, runs VLM analysis and sends the result through the same indexing/rule/context pipeline. The timestamp and telemetry supplied to this script are operator assumptions; they are not extracted from the video. The script does not connect to a live drone or RTSP stream.

## 7. Optional LangChain analyst

The LangChain agent is a tool-calling layer, not a replacement for deterministic alert rules. It exposes four bounded tools: frame search, entity history, security alerts and session summary. This prevents the model from inventing frame-level facts when the indexed store is available.

Install the optional dependency and configure a compatible chat model:

```bash
pip install -e ".[agent]"
ollama pull qwen2.5:3b
```

Set `AEROGUARD_LANGCHAIN_ENABLED=true`, `AGENT_MODEL=qwen2.5:3b`, `OPENAI_BASE_URL=http://localhost:11434/v1` and `OPENAI_API_KEY=ollama`. Then:

```bash
python -m aeroguard.cli ask "Summarize the suspicious activity" --langchain
```

If LangChain or the chat endpoint is unavailable, the deterministic analyst fallback remains available.

## 8. Design decisions and assumptions

1. **Simulation first:** the sample input consists of text-described frames and telemetry because the assignment explicitly allows this. This makes test outcomes reproducible and keeps the prototype runnable without a paid inference service.
2. **Generative VLM adapter:** the optional VLM is an instruction-following image model because the output needed by the pipeline is a frame narrative plus structured detections. CLIP is useful for image/text similarity and candidate ranking, but it would need additional logic to produce full event narratives. BLIP-style captioning is a reasonable alternative for captions, though structured event extraction would still be needed. No comparative benchmark between these models was run for this prototype.
3. **SQLite over a vector database:** frame and event retrieval is primarily exact by timestamp, zone, object type and descriptive terms. SQLite provides transactional persistence, B-tree indexes and FTS5 without requiring a separate service. A vector index could be added for semantic retrieval if the data volume and query requirements justify it.
4. **Appearance grouping:** a normalized key groups similar visual descriptions (e.g., blue Ford F150). It is not proof that two observations are the same physical vehicle or person. Reliable identity would require plate recognition, a validated tracker, additional evidence and appropriate governance.
5. **Rules remain deterministic:** high-impact alerts are generated by explicit, configurable predicates. The LLM is not allowed to decide alone whether a person is guilty or an event is criminal.
6. **Telemetry threshold is illustrative:** the altitude threshold is a demo configuration for testing rule execution, not an aviation or regulatory limit. Operators must configure thresholds from approved mission parameters and local requirements.
7. **Timezone-aware timestamps:** the sample session uses India Standard Time (+05:30). Production ingestion should normalize timestamps to UTC while retaining the source timezone and device clock-health metadata.
8. **No live operations:** the prototype does not command the drone, contact responders or perform enforcement actions.

## 9. Alert rules

| Rule | Default condition | Severity | Human-facing action |
|---|---|---|---|
| After-hours person presence | Person-like observation in configured restricted zone from 22:00 to 05:00 | High | Verify evidence and follow property response process |
| Possible loitering | Same appearance group has stationary observations in a restricted zone spanning at least 10 minutes | High | Review linked frames and request an on-site check |
| Repeated vehicle appearance | Same appearance-group key seen at least twice in a 24-hour window | Medium | Compare evidence / plate manually before confirming identity |
| Altitude threshold | Telemetry altitude exceeds configured prototype threshold (120 m by default) | Medium | Verify telemetry and compare with approved mission limits |

Thresholds and restricted zones are environment-configurable. The rules are intentionally transparent and return evidence frame IDs.

## 10. Project structure

```text
AEROGUARD/
├── assets/demo_frames/           # 12 synthetic visual stills mapped to sample frame IDs
├── dashboard.py                  # Streamlit operator dashboard + visual frame gallery
├── pyproject.toml                # installable package + optional extras
├── requirements.txt
├── .env.example
├── src/aeroguard/
│   ├── agent.py                  # evidence-grounded Q&A fallback
│   ├── cli.py                    # demo, search, ask, summary, alerts
│   ├── config.py                 # environment-backed settings
│   ├── context.py                # bounded context + persisted snapshots
│   ├── demo_data.py              # 12-frame, two-day simulation + visual-asset links
│   ├── langchain_agent.py        # optional tool-calling agent
│   ├── models.py                 # Pydantic data contracts
│   ├── parsing.py                # deterministic text-frame parser
│   ├── pipeline.py               # end-to-end orchestrator
│   ├── rules.py                  # explainable alert rules
│   ├── storage.py                # SQLite + FTS5 frame/event index
│   └── vision/vlm.py             # optional VLM adapter
├── scripts/process_video.py      # OpenCV sampling + VLM pipeline
├── scripts/benchmark_pipeline.py # ingestion/search scale smoke test
├── scripts/generate_report.py    # reproducible PDF report generator
├── tests/                        # parser, pipeline, index, rules, agent QA
├── docs/                          # feature spec, architecture, testing, AI workflow
└── reports/                       # technical report PDF and source Markdown
```

## 11. Limitations and next steps

- Replace description heuristics with a validated VLM + detector/tracker ensemble on a representative property dataset.
- Add object-level tracking across adjacent frames, calibrated confidence, duplicate-event suppression and track termination logic.
- Add real drone telemetry transport, camera metadata, clock synchronization and network-loss handling.
- Add semantic/vector retrieval and event clustering if exact/FTS queries become insufficient.
- Evaluate precision, recall, false-alarm rate, alert latency, throughput and VLM cost on a labelled dataset; the current test suite validates logic, not field accuracy.
- Add role-based access control, encrypted storage, audit logs, configurable retention and privacy review before any real deployment.

## 12. Reproducibility note

The built-in sample session has 12 frames spanning **December 1-2, 2026**. A clean run of `python -m aeroguard.cli demo` should index 12 frames and 12 event rows and generate 6 alerts with the default settings. The QA suite uses a temporary SQLite database so tests do not depend on or overwrite the local demo database.
