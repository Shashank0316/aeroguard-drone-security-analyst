# AEROGUARD — Technical Approach and Prototype Report

## Executive summary

AEROGUARD is a prototype Drone Security Analyst Agent for a docked drone monitoring a fixed property. It ingests timestamped frame observations and telemetry, extracts structured object/activity events, indexes frames and events in SQLite, evaluates explainable security/safety rules, preserves bounded temporal context and answers follow-up questions from indexed evidence.

The deterministic sample processes **12 frames**, writes **12 event records** and generates **6 alerts**. The dashboard includes a 12-image synthetic visual gallery, selected-frame preview, searchable frame index, filters by zone/type/date, analyst Q&A, context inspection and a PDF report download. The automated suite passes **18 tests**. A deterministic 100/500/1,000-frame smoke test was run and its measured values are recorded in `docs/scalability_results.json`.

The image gallery is a presentation layer only: the synthetic stills are not real drone footage and are not VLM outputs. The optional VLM adapter accepts genuine images via the separate `image_path` field. Actual external VLM inference was not run during this deterministic validation.

## Feature specification

AEROGUARD helps property owners review daily surveillance by turning timestamped observations and telemetry into searchable records, explainable alerts and a concise activity summary.

Three key requirements:
1. Index every frame with timestamp, source ID, zone, telemetry, description and structured detections; support object, zone and time search.
2. Evaluate deterministic alert rules and attach severity, explanation, recommendation and evidence frame IDs.
3. Maintain bounded context, persist snapshots, summarize the session and answer follow-up questions from indexed history.

## Architecture

See `docs/architecture.md`, `docs/architecture.mmd` and `docs/architecture.png`. Both deterministic parsing and optional real-image VLM analysis produce the same typed detection contract. SQLite stores frames, events, alerts and context snapshots. The rule engine persists explainable alerts. The context manager and evidence-grounded analyst support session-wide questions. The Streamlit dashboard is the operator/evaluator review layer.

## Implementation and alert logic

- After-hours person presence: person-like observation in a configured restricted zone from 22:00 to 05:00; high severity.
- Possible loitering: stationary observations for the same appearance group in one restricted zone span at least 10 minutes; high severity.
- Repeated vehicle appearance: an appearance-group key appears at least twice in a 24-hour window; medium severity.
- Telemetry threshold: reported altitude exceeds the configurable 120 m prototype threshold; medium severity.

Each alert includes a timestamp, reason, severity, recommendation and evidence frame IDs. The altitude threshold is only a demo setting. Appearance groups are not verified identities.

## Model and tool decisions

The optional VLM adapter is configured for an OpenAI-compatible vision endpoint with Qwen2.5-VL as its default model identifier. A generative VLM is a suitable design choice because the desired output includes a natural-language frame description and structured detections. CLIP is useful for image/text similarity and candidate ranking but would need a generation/extraction stage for narratives. A BLIP-style captioner can caption images but still requires structured event extraction. No comparative model benchmark was run.

The optional LangChain tool-calling agent exposes bounded tools for frame search, entity history, alerts and session summary. It is an analyst interface over indexed evidence, not the alert authority. The deterministic fallback remains available without a configured external model.

OpenAI ChatGPT assisted with assignment decomposition, architecture and feature planning, schema/module scaffolding, rule and QA scenario drafting, compound-question review, UI polish and documentation. Image generation created 12 synthetic presentation stills. The iterative workflow kept display images separate from actual VLM inputs, alert rules deterministic and appearance grouping cautious. The candidate should read and understand the code and validation boundaries before submitting or discussing the prototype.

## Assumptions

- Simulated frame descriptions and structured telemetry are the deterministic baseline, as explicitly permitted by the assignment.
- Sample timestamps are timezone-aware Asia/Kolkata (+05:30).
- Main Gate, Garage, Loading Bay, Warehouse, Perimeter and Yard are illustrative zones.
- Loitering uses a 10-minute stationary threshold; repeated appearance uses a 24-hour window.
- The default 120 m threshold is a configurable test value, not an aviation or regulatory limit.
- No live drone control, RTSP ingestion, face recognition, license-plate OCR, dispatch or automated enforcement is included.

## QA results

**18 pytest tests passed.** They cover parsing, the mocked VLM contract, frame ingestion, SQLite indexing/search, zone/time filters, after-hours presence, repeat appearance, midnight loitering, telemetry thresholds, bounded context, summary generation, analyst Q&A, compound intents, separation of display assets from VLM inputs and download-only PDF documentation UI.

The CLI sample returned 12 frames, 12 event rows and 6 alerts. The vehicle analyst query returned 5 vehicle observations across 5 frames: blue Ford F150 (3), white van (1), red sedan (1). The compound question returns both vehicle observations and alert details/evidence. The loitering alert fired at 00:12 on December 2, 2026, with evidence frames 006-008 and approximately 14 minutes of stationary observations.

Latest development-container benchmark:

| Frames | Throughput | Search results | Search latency | Summary latency |
|---:|---:|---:|---:|---:|
| 100 | 247.0 frames/s | 100 | 2.29 ms | 1.02 ms |
| 500 | 235.6 frames/s | 500 | 64.36 ms | 1.68 ms |
| 1,000 | 230.0 frames/s | 1,000 | 52.81 ms | 1.64 ms |

This is a single-run deterministic smoke test. It excludes VLM inference, live video transport and concurrent users. It is not a production throughput claim.

## Dashboard design and deployment

The final UI uses a dark navy/lilac visual system, rounded containers, softened borders, subtle hover lift and scroll-reveal animation with reduced-motion support. Streamlit native widgets are retained for filters, tables, charts and report download.

The private GitHub repository is deployed to Streamlit Community Cloud using branch `main`, entrypoint `dashboard.py` and Python 3.11. Keep the GitHub repository private and add `assignments@flytbase.com` as a collaborator. If the submission portal requires public link access, change the Streamlit app's sharing visibility independently while leaving the repository private. Validate the deployed link in an incognito browser. See `DEPLOY_STREAMLIT_CLOUD.md` for exact steps.

The dashboard uses a single native **Download technical report (PDF)** button. It transfers the PDF to the current viewer's device and does not create a public share URL. For the separate portal Documentation Link field, upload the downloaded PDF to Google Drive or another approved file-sharing service, set access to **Anyone with the link — Viewer**, and verify the share URL in an incognito browser before submission.

## Video and voiceover references

The required candidate-recorded screen recording(s) are intentionally not embedded yet. Add the actual viewable video URL(s) after recording with the candidate's own voiceover. The recording should show video/frame processing, context summary, agent recommendations, frame index, evidence gallery, alert response and scalability demonstration.

## Limitations and next steps

The next step for a production-grade system is to test a validated VLM plus object detector/tracker on labelled property footage; measure precision/recall, false alarms, alert latency and inference costs; add live telemetry transport and clock synchronization; and implement RBAC, encryption, audit logging, retention and privacy governance. A field pilot and human-reviewed threshold calibration would be required before operational use.


## Documentation link for the submission portal

The dashboard's **Download technical report (PDF)** button sends this PDF to the current viewer's device. It does not create a public share URL. For the separate portal Documentation Link field, upload the downloaded PDF to Google Drive or another approved file-sharing service, grant **Anyone with the link — Viewer** access, and verify the share URL in an incognito browser before submission.
