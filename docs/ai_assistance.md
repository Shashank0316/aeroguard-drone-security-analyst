# AI-Assisted Development Notes

## AI assistant used

OpenAI ChatGPT was used as an AI-assisted engineering partner during this prototype. It helped translate the open-ended assignment into a feature specification, compare architecture options, draft the SQLite schema and alert-rule approach, scaffold Pydantic contracts and Python modules, propose the temporal context strategy, create QA scenarios, generate illustrative CCTV-style demo stills for the dashboard presentation layer and improve the implementation documentation.

## Human engineering decisions and adaptations

The implementation was not accepted as an opaque generated answer. The project was organized into separate ingestion, analysis, storage, rules, context, agent and interface layers. Several design decisions were made to keep the prototype reproducible and safe:

- Kept deterministic simulated-frame analysis as the default so the assignment can be run and tested without a paid API.
- Added a separate optional VLM adapter for actual image frames rather than claiming the parser is visual object detection.
- Added an optional LangChain tool-calling agent with bounded, evidence-oriented tools; deterministic Q&A remains as a fallback.
- Added SQLite indexing and temporal queries so follow-up answers can be checked against source frame IDs and timestamps.
- Added 12 synthetic presentation stills and a frame gallery. These images are stored in `assets/demo_frames/`, linked through `display_image_path`, and intentionally kept separate from `image_path`, which is reserved for actual VLM input.
- Changed the vehicle/person association language to appearance grouping rather than confirmed identity.
- Kept consequential decisions human-reviewed and made alert rules explicit and configurable.
- Added test cases for midnight rollover, duplicate-vehicle sightings, FTS search, context snapshots and alert evidence.

## Validation responsibility

The generated code, images and model suggestions must be reviewed by the candidate before submission. The deterministic implementation and tests were executed locally for this deliverable. The 12 visual stills are generated illustrative assets rather than camera captures; they support the gallery and do not count as VLM inference results. The optional external VLM and LangChain calls require a configured compatible model endpoint and should be demonstrated only after that endpoint has been tested on sample footage.

## Example of AI-assisted iteration

An initial loitering idea based on repeated person observations was refined to count only stationary observations within one zone. This avoids treating a person merely walking past a gate as loitering. A second refinement changed repeat-vehicle alert wording to "similar-looking" and retained supporting frame IDs, rather than asserting that a vehicle was definitively the same physical vehicle.
