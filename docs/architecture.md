# AEROGUARD - Architecture and Design

## Processing path

1. A `FrameInput` combines a unique frame ID, session ID, sequence number, frame description, optional image path and timestamped `Telemetry`.
2. `DroneSecurityPipeline` selects the analysis provider. Simulated descriptions go through the deterministic parser; actual image frames can be sent to `VLMAnalyzer` when enabled.
3. The analyzer returns typed detections. Each detection carries an entity type, label, appearance-group key, attributes, activity and confidence.
4. `Storage` writes the frame and its event rows atomically into SQLite and adds searchable text to FTS5 when supported.
5. `RuleEngine` evaluates the new event against indexed history and writes any alert with an evidence-frame list and a unique fingerprint to suppress duplicate alerts.
6. `ContextManager` appends observations to a bounded in-memory deque and persists a context snapshot after each frame. Session summaries are reconstructed from durable records.
7. The analyst layer answers from indexed facts. The optional LangChain agent has narrowly-scoped tools for frame search, entity history, alerts and summary retrieval.
8. The Streamlit dashboard displays frame history, alerts, summary metrics and follow-up Q&A.

## Storage model

- `frames`: one row per source frame; indexed by session/time and zone/time.
- `events`: one row per structured detection/activity; indexed by entity/time, type/time, zone/time and session/time.
- `alerts`: rule-generated alerts with severity, explanation, recommendation, evidence frame IDs and unique fingerprint.
- `context_snapshots`: serialized recent observations and a summary for each processed frame.
- `frames_fts`: SQLite FTS5 index over frame description, zone and detection text (when the SQLite build includes FTS5).

## Context management

The in-memory rolling context is bounded (40 observations by default) to prevent unbounded prompt growth. Durable session context is stored in SQLite. At query time, the analyst builds a fresh context from the session summary, the last 20 events, the last 20 alerts and the latest snapshot. This avoids trusting a stale prompt-only memory as the source of truth.

## Model strategy

The core simulation parser is a reproducible baseline, not a visual model. The optional VLM adapter sends an actual image and timestamp/zone/altitude context to an OpenAI-compatible vision endpoint and asks for a strict JSON response. A generative VLM is preferred for this prototype because the pipeline needs both a natural-language frame description and structured detections. CLIP would be suitable as a complementary image/text similarity or candidate-classification stage, not as the sole narrative generator. A BLIP-family captioner could provide a caption, but a separate extraction/normalization stage would still be required. No model comparison benchmark is claimed.

## Failure handling and safeguards

- No external model is required for the default simulation mode.
- Missing VLM/agent dependencies produce actionable configuration errors; the deterministic analyst remains available.
- Unparseable VLM JSON raises a clear error instead of silently inventing structured detections. Missing detection arrays can fall back to the deterministic description parser.
- Alert rules are deterministic and write evidence links. The LLM cannot directly create alerts or execute physical actions.
- Appearance keys are heuristic grouping labels; identity confirmation requires additional evidence and human review.
