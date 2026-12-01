# AEROGUARD — Feature Specification

## Value proposition

AEROGUARD helps a property owner review a docked drone's daily surveillance coverage by converting timestamped video-frame observations and telemetry into searchable records, explainable alerts and a concise activity summary. The goal is to reduce the manual effort of reviewing many frames and help a security operator locate evidence relevant to a safety/security event.

## Primary users

- **Property owner / facility manager:** reviews daily activity, repeated vehicle appearances and alerts.
- **Security operator:** checks the source frames and decides whether an on-site response is appropriate.
- **System administrator:** configures the monitored zones, time windows, telemetry thresholds and retention behavior.

## Three key requirements

1. **Frame understanding and indexing.** Store each frame with a stable ID, timestamp, zone, available telemetry, description and typed object/activity detections. Support retrieval by text/object, zone and time.
2. **Explainable event and alert generation.** Evaluate configurable rules for after-hours person presence, possible loitering, repeated vehicle appearance and telemetry thresholds. Each alert includes severity, reason, time, recommendation and evidence frame IDs.
3. **Contextual security analysis.** Maintain bounded recent context, persist snapshots, generate a one-sentence session summary and answer follow-up questions from the indexed event history.

## Supporting user-interface requirement

The dashboard includes a soft, responsive visual evidence gallery and selected-frame preview. The 12 bundled synthetic stills are presentation-only assets mapped to the simulated sample records. They are not drone footage and are not VLM inputs. Real images are analyzed through a separate `image_path` field by the optional VLM adapter.

## Non-functional requirements

- The deterministic simulation must run without paid APIs or downloaded model weights.
- Ingestion, analysis, storage, rule evaluation and user interface must be separable.
- Database writes must be transactional and records must use stable frame/session identifiers.
- Alerts must be explainable and must not assert confirmed identity or criminal intent.
- Model-dependent results must record their provider/provenance.
- The dashboard should remain usable at desktop and mobile widths, with reduced-motion preferences respected.

## Out of scope

Live drone control, real-time RTSP ingestion, face recognition, license-plate OCR, emergency dispatch, automated enforcement and production-grade security hardening.
