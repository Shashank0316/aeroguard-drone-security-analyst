# AEROGUARD — Architecture and Design

## Processing path

1. A `FrameInput` combines a stable frame ID, session ID, sequence, text description, optional genuine image path, presentation-only display-image path and timestamped `Telemetry`.
2. `DroneSecurityPipeline` selects the analysis provider. Simulated descriptions use the deterministic parser. Genuine images may be sent to `VLMAnalyzer` when enabled.
3. The analyzer returns typed detections: entity type, label, appearance-group key, attributes, activity and confidence.
4. `Storage` persists the frame and its event rows transactionally in SQLite. FTS5 indexes searchable frame text when supported.
5. `RuleEngine` evaluates the new observations against recent indexed history and persists alerts with severity, explanation, recommendation, evidence frame IDs and a duplicate-suppression fingerprint.
6. `ContextManager` appends observations to a bounded 40-item working deque and persists snapshots. Session summaries are reconstructed from durable records.
7. The deterministic analyst answers from indexed facts. The optional LangChain agent exposes bounded tools for frame search, entity history, alerts and summary retrieval.
8. The Streamlit dashboard presents metrics, session summary, visual evidence, alerts, object/zone analytics, frame search, selected-frame preview, analyst Q&A and report download.

## Architecture diagram

The source diagram is available in `architecture.mmd` and its rendered PNG is `architecture.png`. The repository-to-hosted-app handoff is shown in `deployment_flow.mmd` and `deployment_flow.png`.

## Storage model

- `frames`: one row per source frame; indexed by session/time and zone/time. Stores timestamp, telemetry, description, optional VLM input path and separate display-only image path.
- `events`: one row per structured detection/activity; indexed by entity/time, type/time, zone/time and session/time.
- `alerts`: rule-generated alerts with severity, explanation, recommendation, evidence frame IDs and unique fingerprint.
- `context_snapshots`: serialized recent observations and summary after processing.
- `frames_fts`: SQLite FTS5 index over frame description, zone and detection text when the SQLite build includes FTS5.

## Context management

The in-memory working context is bounded to 40 observations by default. Durable session context remains in SQLite. At query time, the analyst assembles fresh context from summary, recent events, alerts and the latest snapshot. This reduces unbounded prompt growth and avoids treating an old prompt as the sole source of truth.

## Model strategy

The deterministic parser is a reproducible baseline, not a visual model. The optional adapter sends a genuine image plus time/zone/altitude context to an OpenAI-compatible vision endpoint and requests a structured JSON response. A generative VLM is selected because the required output combines a natural-language frame description with structured detections. CLIP is useful for image/text similarity and candidate ranking but does not independently produce a complete narrative. BLIP-style captioning can create captions, but additional event-field extraction remains necessary. No comparative model benchmark is claimed.

## Display-image boundary

The 12 bundled images under `assets/demo_frames/` are synthetic presentation assets. They are linked through `display_image_path` to make the simulated frame records visually reviewable. They are not camera footage and are not sent to the VLM. The `image_path` field is reserved for genuine input images. This separation is tested.

## Failure handling and safeguards

- Default simulation does not require a network endpoint or paid model.
- Missing VLM/agent dependencies or endpoints produce actionable errors; the deterministic analyst remains available.
- Invalid VLM JSON raises a clear error instead of silently inventing structured detections.
- Alert rules are deterministic and include evidence IDs. The LLM cannot directly create alerts, dispatch responders or control a drone.
- Appearance grouping is heuristic, not identity verification. Human review is required before operational action.
- The 120 m altitude setting is a demo threshold only and must not be treated as a legal/aviation limit.
