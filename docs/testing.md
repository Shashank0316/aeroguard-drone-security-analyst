# AEROGUARD - QA and Validation

## Automated test coverage

The test suite covers:

| Test | Expected behavior |
|---|---|
| `test_demo_pipeline_processes_all_frames_and_creates_events` | All 12 sample frames are persisted and detections/events are written. |
| `test_vehicle_sightings_are_grouped_and_searchable` | Three blue Ford F150 sightings share one appearance key and can be found by the word `truck`. |
| `test_alert_rules_cover_after_hours_loitering_repeat_vehicle_and_altitude` | Each of the four rule types produces an alert; the loitering alert spans midnight and includes evidence frames. |
| `test_search_by_zone_and_time` | The frame index returns only garage frames in the requested time window. |
| `test_context_summary_and_one_sentence_video_summary` | Session summary, counts, one-sentence summary and persisted context snapshot are generated. |
| `test_analyst_answers_object_and_alert_followups` | The analyst answers vehicle, alert and summary questions from indexed evidence. |
| Parser tests | Vehicle attributes and normalized appearance groups are stable; person attire is marked as an appearance group rather than identity. |
| VLM adapter contract | A mocked VLM response follows the same typed analysis path and stores the model-provided description/provider in SQLite. |
| Context bound | A 50-frame session retains only the latest 40 observations in rolling context. |

## Demonstration scenario

The sample session contains 12 simulated frames from December 1-2, 2026:

- Three blue Ford F150 appearances across the main gate and garage.
- A white delivery van at the loading bay and a red sedan at the gate.
- After-hours person observations at the main gate.
- Stationary person observations at 23:58, 00:03 and 00:12, crossing midnight and exceeding the 10-minute dwell threshold.
- A drone telemetry sample above the configurable prototype altitude threshold.
- A dog moving along the property perimeter.

## Expected default run

`python -m aeroguard.cli demo` should process 12 frames, write 12 event records and create 6 alerts: repeated vehicle appearance, after-hours person presence on two local dates plus a warehouse event, possible loitering, and telemetry altitude threshold. Exact alert timestamps follow the sample data and the configured timezone.

## Validation performed for this deliverable

- Ran the full pytest suite against temporary SQLite databases.
- Ran the complete CLI demo against a separate validation database.
- Queried the sample index for `truck` and confirmed vehicle frame records are returned.
- Queried the analyst for vehicle sightings and confirmed it returned 5 vehicle observations across 5 frames: 3 blue Ford F150, 1 white van and 1 red sedan.

The automated tests validate data flow, indexing and deterministic rule logic. They do **not** validate real-world detection precision/recall, VLM quality, latency, flight safety or false-alarm rates. Those require a labelled video dataset and a representative hardware deployment.

## Suggested manual acceptance checklist

1. Run the sample session from a clean database.
2. Confirm frame 1-3 show the blue Ford F150 in search results.
3. Query "What vehicles were seen today?" and inspect counts.
4. Query "Were there any after-hours alerts?" and inspect timestamps and reasons.
5. Open the loitering alert and confirm its evidence contains frames 6-8.
6. Search "Main Gate" and confirm indexed timestamps are ordered.
7. Run the dashboard and show the session summary, alerts, frame table and analyst Q&A.
8. For an actual image demonstration, configure the VLM endpoint and run the local video sampling script with a permitted clip.


## Scalability smoke test

Run `python scripts/benchmark_pipeline.py --sizes 100,500,1000`. The script uses isolated temporary SQLite databases, generated vehicle observations, the same ingestion/context/rule pipeline, a full-text `truck` search and SQL aggregate summary. One measured run on the development container produced:

| Frames | Ingestion throughput | Search result count | Search latency | Summary latency |
|---:|---:|---:|---:|---:|
| 100 | 221.9 frames/s | 100 | 2.01 ms | 0.93 ms |
| 500 | 222.9 frames/s | 500 | 64.66 ms | 1.77 ms |
| 1,000 | 211.5 frames/s | 1,000 | 53.70 ms | 1.76 ms |

These are single-run measurements from the current container and are sensitive to CPU, disk and filesystem caching. They exclude VLM inference and do not claim production throughput. The purpose is to show the repeatable measurement path and confirm that a 1,000-frame deterministic workload can be ingested and queried without changing the data model.
