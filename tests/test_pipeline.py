from aeroguard.demo_data import SESSION_ID, build_demo_frames


def test_demo_pipeline_processes_all_frames_and_creates_events(pipeline):
    results = pipeline.process_many(build_demo_frames())
    metrics = pipeline.storage.session_metrics(SESSION_ID)
    assert len(results) == 12
    assert metrics["frame_count"] == 12
    assert metrics["event_count"] >= 12
    assert metrics["alert_count"] >= 4


def test_vehicle_sightings_are_grouped_and_searchable(pipeline):
    pipeline.process_many(build_demo_frames())
    results = pipeline.storage.search_frames(query="truck", session_id=SESSION_ID)
    assert len(results) >= 2
    assert all(any(d["entity_type"] == "vehicle" for d in row["detections"]) for row in results)
    history = pipeline.storage.list_events(
        session_id=SESSION_ID, entity_type="vehicle", entity_key="vehicle_blue_ford_f150"
    )
    assert len(history) == 3


def test_alert_rules_cover_after_hours_loitering_repeat_vehicle_and_altitude(pipeline):
    pipeline.process_many(build_demo_frames())
    alerts = pipeline.storage.list_alerts(SESSION_ID)
    rule_ids = {alert["rule_id"] for alert in alerts}
    assert "after_hours_person_presence" in rule_ids
    assert "person_loitering" in rule_ids
    assert "repeated_vehicle_sightings" in rule_ids
    assert "telemetry_altitude_threshold" in rule_ids

    loiter = next(alert for alert in alerts if alert["rule_id"] == "person_loitering")
    assert loiter["triggered_at"].startswith("2026-12-02T00:12")
    assert loiter["metadata"]["dwell_minutes"] >= 10
    assert "ag-demo-006" in loiter["evidence_frame_ids"]


def test_search_by_zone_and_time(pipeline):
    pipeline.process_many(build_demo_frames())
    rows = pipeline.storage.search_frames(
        zone="garage",
        start_at="2026-12-01T09:00:00+05:30",
        end_at="2026-12-01T13:00:00+05:30",
        session_id=SESSION_ID,
    )
    assert len(rows) == 2
    assert all(row["zone"].lower() == "garage" for row in rows)


def test_pipeline_accepts_vlm_adapter_result_when_image_mode_enabled(tmp_path):
    from dataclasses import replace
    from datetime import datetime

    from aeroguard.config import settings
    from aeroguard.models import AnalysisResult, Detection, FrameInput, Telemetry
    from aeroguard.pipeline import DroneSecurityPipeline
    from aeroguard.storage import Storage

    class FakeVLM:
        def analyze(self, frame):
            return AnalysisResult(
                frame_id=frame.frame_id,
                description="A red sedan is parked beside the garage.",
                detections=[
                    Detection(
                        entity_type="vehicle",
                        label="red sedan",
                        entity_key="vehicle_red_sedan",
                        attributes={"color": "red", "model": "sedan"},
                        activity="parked",
                        confidence=0.91,
                    )
                ],
                provider="test-vlm-adapter",
            )

    config = replace(settings, database_path=tmp_path / "vlm.db", vlm_enabled=True)
    storage = Storage(config.database_path)
    pipeline = DroneSecurityPipeline(config=config, storage=storage, vlm_analyzer=FakeVLM())
    frame = FrameInput(
        frame_id="vlm-frame-1",
        session_id="vlm-session",
        sequence=0,
        description="placeholder text; image analysis should override it",
        image_path="fake-frame.jpg",
        telemetry=Telemetry(
            captured_at=datetime.fromisoformat("2026-12-01T10:00:00+05:30"),
            location="Garage",
            altitude_m=20,
            drone_state="flying",
        ),
    )
    result = pipeline.process_frame(frame)
    indexed = storage.search_frames(session_id="vlm-session", limit=10)
    assert result.analysis.provider == "test-vlm-adapter"
    assert indexed[0]["description"] == "A red sedan is parked beside the garage."
    assert indexed[0]["provider"] == "test-vlm-adapter"


def test_demo_frames_keep_display_assets_separate_from_vlm_input(pipeline):
    from aeroguard.demo_data import build_demo_frames, SESSION_ID

    pipeline.process_many(build_demo_frames())
    indexed = pipeline.storage.search_frames(
        query="Ford F150", session_id=SESSION_ID, limit=10
    )
    assert len(indexed) == 3
    assert indexed[0]["display_image_path"] == "assets/demo_frames/ag-demo-001.jpg"
    # Demo visuals are presentation-only; they must not accidentally be sent to a VLM.
    assert indexed[0]["image_path"] is None
