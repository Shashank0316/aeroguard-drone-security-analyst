# AEROGUARD - Technical Approach and Prototype Report

## Executive summary

AEROGUARD is a local-first Drone Security Analyst prototype for a docked drone monitoring a fixed property. It ingests timestamped frame descriptions and telemetry, extracts structured object/activity events, indexes frames and events in SQLite, evaluates transparent security/safety rules, preserves temporal context and answers follow-up questions from indexed evidence.

A deterministic sample session processes **12 frames**, stores **12 event records**, and creates **6 rule alerts**. The dashboard now includes **12 synthetic CCTV-style illustrative stills** mapped to the sample frame IDs, plus a searchable selected-frame preview. The automated test suite contains **14 passing tests**. The two bonus capabilities are included: a one-sentence session summary and follow-up Q&A.

## Feature specification

AEROGUARD helps a property owner review daily drone surveillance by turning observations and telemetry into searchable records, explainable alerts and a concise activity summary. Key requirements are (1) index each frame with time, zone, telemetry and detections, (2) generate rule-based alerts with evidence links, and (3) maintain context and answer follow-up questions across a session.

## Architecture

```mermaid
flowchart TD
    A[Simulated frame descriptions + telemetry] --> B[Frame ingestion]
    A2[Local video file] --> C[OpenCV frame sampler]
    C --> D[Optional VLM image analysis]
    B --> E[Deterministic description parser]
    D --> F[Typed detections]
    E --> F
    F --> G[(SQLite frame + event index)]
    G --> H[Temporal context manager]
    G --> I[Explainable rules]
    H --> J[Analyst / LangChain tools]
    I --> K[Security and safety alerts]
    J --> L[Follow-up Q&A + session summary]
    G --> M[Streamlit dashboard]
    K --> M
    L --> M
```

The deterministic parser supports the text-described simulation required by the assignment. The dashboard also includes 12 synthetic CCTV-style stills mapped to the corresponding simulated frame IDs. These are presentation assets only, not actual drone footage, and are not passed to the VLM. An optional OpenAI-compatible VLM adapter is available for actual image frames using a separate image input path. Both analysis paths produce the same typed detection contract. SQLite stores frames, events, alerts and context snapshots. The frame index has B-tree indexes by session/time, zone/time, entity and event type, plus SQLite FTS5 when supported. The context manager maintains a bounded recent deque and persists a snapshot after every frame. The optional LangChain agent exposes frame search, entity history, alerts and session summary tools.

## Implementation and rules

- **After-hours presence:** person-like observation in a configured restricted zone between 22:00 and 05:00; high severity.
- **Possible loitering:** stationary observations for the same appearance group in a restricted zone span at least 10 minutes; high severity.
- **Repeated vehicle appearance:** same appearance-group key appears at least twice in a 24-hour window; medium severity.
- **Telemetry threshold:** altitude exceeds a configurable 120 m prototype threshold; medium severity.

Each alert contains a reason, severity, recommendation, timestamp and evidence frame IDs. Every sample frame has a separate `display_image_path` stored in SQLite; the dashboard resolves it to a bundled asset and shows a thumbnail, timestamp, zone, description and detected objects. The separate `image_path` field remains reserved for real images submitted to the optional VLM adapter. Appearance-group keys are heuristic matches only, not confirmed identification. The altitude threshold is an illustrative test setting, not an aviation rule or legal limit.

The sample session contains three blue Ford F150 sightings, a white van, a red sedan, after-hours person observations at the main gate and warehouse, stationary person observations at 23:58, 00:03 and 00:12 across midnight, a dog near the perimeter, and a telemetry threshold breach.

## Model and tool decisions

The optional image adapter is configured for an OpenAI-compatible vision endpoint with Qwen2.5-VL as its default model name. A generative VLM is selected because the desired output combines a natural-language frame description and structured event fields. CLIP is useful for image/text similarity or candidate classification, but additional logic would be needed for narrative generation. A BLIP-style captioner could produce captions, but structured event extraction would remain a separate step. No comparative model benchmark was run.

LangChain is an optional tool-calling layer, not the source of alert decisions. Its tools retrieve indexed facts and the model is instructed to distinguish observations from inferences, avoid identity claims and recommend human review. A deterministic fallback remains available if the LLM endpoint is not configured.

OpenAI ChatGPT assisted with problem decomposition, architecture choices, code scaffolding, data contracts, rule and QA design, and documentation. The implementation was modularized and locally validated. One important refinement was to count only stationary observations for loitering, while repeat-vehicle alerts use cautious "similar-looking" wording and evidence links.

## Assumptions

- The default input is text descriptions simulating video frames, as permitted by the assignment; telemetry is structured and timestamped.
- Demo timestamps use Asia/Kolkata (+05:30).
- Property zones are illustrative: Main Gate, Garage, Loading Bay, Warehouse, Perimeter and Yard.
- Loitering threshold is 10 minutes; repeated sightings are grouped over 24 hours.
- Vehicle/person associations use visible attributes and are not reliable identity verification.
- The 120 m telemetry threshold is a configurable prototype value only.
- Live drone control, dispatch, face recognition and license-plate OCR are out of scope.

## QA results

**14 pytest tests passed.** Tests cover parser behavior, the mocked VLM-adapter route, stable vehicle appearance groups, frame ingestion, database indexing, truck search, zone/time queries, after-hours alerts, repeat-vehicle alerts, midnight-spanning loitering, telemetry thresholds, bounded context snapshots, summaries, analyst Q&A and compound multi-intent questions that return both vehicle sightings and alerts with evidence frame IDs.

The CLI demo processed 12 frames and generated 6 new alerts. A deterministic scalability smoke test also processed 100, 500 and 1,000 frames at approximately 222, 223 and 212 frames/second, respectively, in one run on the development container; a 1,000-frame FTS search returned 1,000 results in about 54 ms. These are machine-specific smoke-test timings, not production or VLM throughput claims. A query for "truck" returned indexed Ford F150 frame records. The analyst query "What vehicles were seen today?" returned 5 vehicle observations across 5 frames: blue Ford F150 (3), white van (1), red sedan (1). A compound vehicle-and-alert question returns both result categories, with alert evidence frame IDs. The loitering alert fired at 00:12 on December 2, 2026, with evidence frames 6-8 and a dwell interval of approximately 14 minutes.

These tests validate deterministic logic and data flow, not real-world model precision/recall, VLM quality, latency, flight safety or false-alarm rate. A labelled footage dataset and representative hardware evaluation are required for those measurements.

## Limitations and future work

The next step is to replace simulated parsing with a validated VLM plus detector/tracker ensemble on labelled site footage; add object track lifecycle management and telemetry transport; measure precision, recall, false alarms, alert latency, throughput and inference cost; and add semantic retrieval, access control, encryption, audit logging, privacy governance and retention policies before real deployment.

## Conclusion

AEROGUARD demonstrates a reproducible end-to-end path from frame observations and telemetry to searchable evidence, deterministic alerts, temporal context and analyst Q&A. The system keeps the evidence store and alert decisions explicit while making VLM and LangChain integrations optional intelligence layers.
