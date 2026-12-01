# AEROGUARD — QA and Validation

## Automated test suite

The final release contains **18 automated pytest tests**. Run them from the project root:

```bash
pytest
```

| Test area | Verified behavior |
|---|---|
| Parser | Vehicle/person/animal descriptions are normalized into typed detections and appearance-group keys. |
| Pipeline | All 12 simulated frames are ingested and persisted; expected event rows are generated. |
| SQLite indexing | Frame IDs, timestamps, zones, detections and events are persisted and searchable. |
| Full-text retrieval | Search for `truck` / `Ford F150` returns the relevant frame records when FTS5 is available; LIKE fallback remains supported. |
| Zone and time filters | Search returns records for the requested zone/time window. |
| Rule engine | After-hours person presence, repeated vehicle appearance, possible loitering and telemetry-threshold rules fire with supporting frame IDs. |
| Midnight rollover | Stationary person observations at 23:58, 00:03 and 00:12 are treated as one dwell sequence spanning midnight. |
| Context manager | The rolling working context remains bounded to the latest 40 observations and snapshots are persisted. |
| Session summary | Counts, date coverage, important observations and one-sentence summary are generated from stored evidence. |
| Analyst Q&A | Vehicle, alert, summary and compound vehicle-plus-alert questions return evidence-grounded sections. |
| VLM adapter contract | A mocked VLM response follows the typed detection path and records provider metadata. This is a mocked contract test, not a live inference benchmark. |
| Visual asset separation | `display_image_path` is stored separately from `image_path`; bundled synthetic gallery images are not sent to the VLM. |
| Report download UI | Dashboard uses the native Streamlit PDF download button, uses the correct PDF filename/MIME type, and does not display a broken shareable-PDF route or portal-URL control. |
| PDF asset | The generated report exists in `reports/` and begins with a valid PDF signature. |

## Reproducible sample scenario

Run:

```bash
python -m aeroguard.cli demo
```

Expected default sample output:

- 12 frames ingested.
- 12 object/activity event rows stored.
- 6 rule alerts generated.
- 3 vehicle appearance groups reported.
- 5 vehicle observations across 5 frames: blue Ford F150 (3), white delivery van (1), red sedan (1).
- 6 person observations and 1 animal observation.
- After-hours alerts at the main gate and warehouse, a possible loitering alert at 00:12 on December 2, 2026, and a prototype telemetry altitude-threshold alert.

The loitering alert references `ag-demo-006`, `ag-demo-007` and `ag-demo-008`, spanning approximately 14 minutes from 23:58 to 00:12 across midnight.

## Manual acceptance tests

1. Start the dashboard with `streamlit run dashboard.py`.
2. Select **Run / reset sample session**. Confirm 12 frames, 12 events and 6 alerts.
3. Scroll through the 12-card visual gallery. Confirm each frame ID and zone correspond to the synthetic display image and the gallery provenance label is visible.
4. Search `Ford F150` in the frame index. Confirm `ag-demo-001`, `ag-demo-002` and `ag-demo-003` appear.
5. Filter to `Main Gate` and object type `person`; confirm the records at 22:45, 23:58, 00:03 and 00:12 appear.
6. Filter the date range to December 2, 2026; confirm the next-day records appear.
7. Select `ag-demo-008` in the frame preview; verify the description, timestamp, altitude and synthetic image label.
8. Ask: `What vehicles were seen today? Were there any after-hours security alerts? Explain the suspicious activity using the indexed frame evidence.` Confirm the response includes both vehicle observations and alert evidence IDs.
9. Inspect the recent context snapshot and verify it contains bounded recent observations.
10. Click **Download technical report (PDF)** in the dashboard documentation panel and confirm the PDF downloads and opens locally.
11. For actual-image analysis, configure a compatible VLM endpoint and run the video sampler with a permitted clip. Record the model name/provider and keep those results separate from the synthetic demo.

## Dynamic and emergency-style scenarios

| Scenario | Input variation | Expected behavior |
|---|---|---|
| After-hours entry | Person-like object at Main Gate at 22:45 | High-severity after-hours presence alert with source frame ID |
| Midnight loitering | Same appearance group remains stationary at the same restricted zone from 23:58 to 00:12 | High-severity possible-loitering alert spanning midnight with frames 006-008 |
| Repeated vehicle | Similar blue pickup description appears multiple times within 24 hours | Medium-severity appearance alert; language must not assert verified physical identity |
| Telemetry anomaly | Sample altitude is 132 m while configured prototype threshold is 120 m | Medium-severity telemetry alert; operator verifies mission-specific approved limit |
| Normal passage | Person walks along the fence without stationary dwell threshold | Must not be treated as loitering solely for walking past |
| Search variation | Query by vehicle label, zone, type and date | Only matching indexed records should be returned |

These are simulated inputs. They do not represent real emergency response or flight-safety validation.

## Scalability smoke test

Run:

```bash
python scripts/benchmark_pipeline.py --sizes 100,500,1000
```

Latest recorded run in the development container:

| Frames | Ingestion throughput | Search results | Search latency | Summary latency |
|---:|---:|---:|---:|---:|
| 100 | 247.0 frames/s | 100 | 2.29 ms | 1.02 ms |
| 500 | 235.6 frames/s | 500 | 64.36 ms | 1.68 ms |
| 1,000 | 230.0 frames/s | 1,000 | 52.81 ms | 1.64 ms |

The script uses isolated temporary SQLite databases, deterministic generated observations, full-text lookup and SQL aggregate summary. Values are single-run, machine/filesystem-dependent smoke-test measurements. They exclude VLM inference, image decoding, live drone transport and concurrent users. They are not production capacity claims. Raw results are in `docs/scalability_results.json`.

## Validation boundary

The 18 tests, CLI simulation and deterministic benchmark validate parsing contracts, storage/indexing, deterministic alert logic, context, Q&A, presentation-asset separation and the report-download UI/PDF asset. They do **not** validate real-world VLM precision/recall, model hallucination rate, image-model latency, flight safety, camera/telemetry synchronization or false-alarm rate. Those require a labelled real-footage dataset and representative deployment hardware.
