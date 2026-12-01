# AEROGUARD - Feature Specification

## Value proposition

AEROGUARD helps a property owner review a docked drone's daily surveillance coverage by turning timestamped video-frame observations and telemetry into searchable records, explainable alerts and a concise activity summary. It is designed to reduce manual review effort and help an operator find the frames relevant to a security or safety event.

## Primary users

- Property owner / facility manager: reviews daily activity, repeated vehicle appearances and alerts.
- Security operator: verifies alert evidence and decides whether an on-site response is warranted.
- System administrator: configures zones, time windows, altitude thresholds and retention settings.

## Key requirements

1. **Understand and index each frame.** For every frame, retain its timestamp, source frame ID, zone, available telemetry, description, detections, attributes and confidence. Make frames searchable by time, zone and object.
2. **Detect rule-defined events with evidence.** Evaluate after-hours person presence, possible loitering, repeated vehicle appearances and configured telemetry thresholds. Each alert must include a reason, severity, timestamp, recommendation and supporting frame IDs.
3. **Maintain context across the session.** Summarize activity across frames, preserve a bounded rolling context and allow follow-up questions grounded in indexed events and alerts.
4. **Review visual evidence.** Present a frame gallery and selected-frame preview linked to each indexed record. The bundled synthetic stills are illustrative UI assets only; live image analysis uses the separate VLM input path.

## Non-functional requirements

- Deterministic simulation mode must run without paid APIs or downloaded ML weights.
- Frame ingestion and rule evaluation must be separable from the user interface.
- Database writes must be transactional and records must have stable frame/session identifiers.
- Alerts must be explainable and must not be emitted as claims of confirmed identity or criminal intent.
- Model-dependent paths must be optional and must record which provider generated the frame description.

## Out of scope for this prototype

Live drone control, live RTSP telemetry ingestion, face recognition, license-plate OCR, emergency dispatch, automated enforcement and production-grade security hardening.
