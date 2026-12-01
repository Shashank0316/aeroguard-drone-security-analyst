from aeroguard.agent import SecurityAnalyst
from aeroguard.context import ContextManager
from aeroguard.demo_data import SESSION_ID, build_demo_frames


def test_context_summary_and_one_sentence_video_summary(pipeline):
    pipeline.process_many(build_demo_frames())
    summary = pipeline.context.summarize(SESSION_ID)
    assert summary.frame_count == 12
    assert summary.event_count > 0
    assert summary.alert_count > 0
    assert "12 indexed frames" in summary.one_sentence_summary
    assert pipeline.storage.latest_context_snapshot(SESSION_ID) is not None


def test_analyst_answers_object_and_alert_followups(pipeline):
    pipeline.process_many(build_demo_frames())
    analyst = SecurityAnalyst(pipeline.storage, pipeline.context)
    vehicle_answer = analyst.answer(SESSION_ID, "What vehicles were seen?")
    alert_answer = analyst.answer(SESSION_ID, "Were there any security alerts?")
    summary_answer = analyst.answer(SESSION_ID, "Summarize this surveillance session")
    assert "vehicle observation" in vehicle_answer
    assert "after hours" in alert_answer.lower() or "loitering" in alert_answer.lower()
    assert "indexed frames" in summary_answer


def test_recent_context_window_is_bounded(pipeline):
    from datetime import timedelta

    base = build_demo_frames()[0]
    frames = []
    for index in range(50):
        telemetry = base.telemetry.model_copy(
            update={"captured_at": base.telemetry.captured_at + timedelta(seconds=index * 2)}
        )
        frames.append(
            base.model_copy(
                update={
                    "frame_id": f"rolling-{index:03d}",
                    "session_id": "rolling-context-test",
                    "sequence": index,
                    "telemetry": telemetry,
                }
            )
        )
    pipeline.process_many(frames)
    snapshot = pipeline.storage.latest_context_snapshot("rolling-context-test")
    assert snapshot is not None
    recent = snapshot["context"]["recent_observations"]
    assert len(recent) == 40
    assert recent[-1]["frame_id"] == "rolling-049"


def test_analyst_answers_compound_vehicle_and_alert_question(pipeline):
    pipeline.process_many(build_demo_frames())
    analyst = SecurityAnalyst(pipeline.storage, pipeline.context)
    answer = analyst.answer(
        SESSION_ID,
        "What vehicles were seen today? Were there any after-hours security alerts? "
        "Explain the suspicious activity using the indexed frame evidence.",
    )
    assert "Found 5 vehicle observation(s) across 5 frame(s)" in answer
    assert "blue Ford F150 (3)" in answer
    assert "white van (1)" in answer
    assert "red sedan (1)" in answer
    assert "Security alerts: 6 rule-based alert(s)" in answer
    assert "Possible loitering detected" in answer
    assert "ag-demo-006, ag-demo-007, ag-demo-008" in answer
    assert "not verified vehicle identities" in answer
