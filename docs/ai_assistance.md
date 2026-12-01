# AI-Assisted Development Notes

## Assistant and tools used

OpenAI ChatGPT was used as an AI-assisted engineering partner throughout the prototype. It supported assignment decomposition, requirements clarification, architecture comparison, SQLite indexing design, Pydantic model scaffolding, deterministic parser/rule design, temporal-context and analyst-Q&A iterations, test-case drafting, documentation, UI review and release packaging. Image generation was used to create the synthetic presentation-only CCTV-style stills in the dashboard gallery.

The work was iteratively refined against the assignment requirements and automated test feedback rather than accepted as an opaque generated answer. The candidate directed the product decisions, deployed the application and should independently read through the source, rerun the tests and be prepared to explain every subsystem and limitation before submission.

## Where AI assistance changed the implementation

- **Architecture:** separated ingestion, deterministic parsing, optional VLM analysis, SQLite storage, alert rules, context management, analyst tools and the dashboard.
- **Cross-domain indexing:** implemented a frame/event database with timestamp, zone, object and description lookup, including SQLite FTS5 where available and a LIKE fallback.
- **Temporal reasoning:** bounded the rolling context to 40 observations and persisted context snapshots so the current prompt is not the only source of history.
- **Alert logic:** used explicit rule predicates for after-hours person presence, stationary loitering, repeated vehicle appearance and telemetry thresholds.
- **Analyst Q&A:** revised the deterministic analyst to handle compound questions in separate sections, so a question about both vehicles and after-hours alerts returns both categories with supporting frame IDs.
- **Visual UI:** generated 12 synthetic display stills and mapped them to sample frame IDs. They are intentionally stored in `display_image_path`, separate from the genuine VLM input field `image_path`.
- **UI polish:** used a restrained dark/navy/lilac theme, rounded surfaces, hover feedback, and progressive scroll-reveal styling with reduced-motion support.

## Human review and engineering decisions

The candidate kept the hosted default deterministic and free of paid API dependencies. The optional VLM adapter is separate and accepts actual image paths. A generative VLM was selected as the planned model family because the pipeline needs a natural-language frame description plus structured detections. CLIP is more naturally a similarity/candidate-ranking component, and a BLIP-style captioner would still need a second stage for event-field extraction. No comparative model benchmark was conducted.

Appearance grouping is not identity verification. Similar-looking descriptions may refer to different physical objects, and the alert text avoids claiming confirmed identity. Alert rules do not dispatch responders or control a drone; all alerts require human review. The sample altitude threshold is only a configurable demonstration value.

## Validation responsibility and limits

The deterministic pipeline, sample CLI run and automated tests were executed in the development environment; the candidate also deployed the dashboard through Streamlit Community Cloud. The final UI redesign in this release has been syntax/compile checked but still needs to be verified in the deployed browser after the updated GitHub commit finishes deploying. The optional external VLM and LangChain inference routes are included in source but have not been benchmarked against a labelled real-footage dataset or a separately hosted inference endpoint. The synthetic visual assets do not count as VLM results. The final screen recording should show the actual deployed application and use the candidate's own voiceover.

## Example of AI-assisted iteration

An initial loitering approach was refined to count stationary observations within one zone over a minimum dwell period, so a person merely walking past a gate does not immediately trigger a loitering alert. Repeat-vehicle language was changed to “similar-looking” and tied to evidence frame IDs rather than asserting that multiple sightings prove one vehicle's identity. A compound analyst question was also used as a regression case after the first implementation prioritized alerts and omitted the vehicle section.
