"""Deterministic sample surveillance session used by tests and demonstrations."""

from __future__ import annotations

from datetime import datetime

from aeroguard.models import FrameInput, Telemetry

SESSION_ID = "aeroguard-demo-2026-12-01"


def _frame(
    sequence: int,
    captured_at: str,
    zone: str,
    description: str,
    altitude_m: float = 28.0,
    state: str = "flying",
) -> FrameInput:
    return FrameInput(
        frame_id=f"ag-demo-{sequence:03d}",
        session_id=SESSION_ID,
        sequence=sequence,
        description=description,
        display_image_path=f"assets/demo_frames/ag-demo-{sequence:03d}.jpg",
        telemetry=Telemetry(
            captured_at=datetime.fromisoformat(captured_at),
            location=zone,
            latitude=17.7300 + sequence * 0.0001,
            longitude=83.3100 + sequence * 0.0001,
            altitude_m=altitude_m,
            speed_mps=2.4,
            drone_state=state,
        ),
    )


def build_demo_frames() -> list[FrameInput]:
    return [
        _frame(1, "2026-12-01T09:00:00+05:30", "Main Gate", "A blue Ford F150 enters through the main gate and drives toward the garage."),
        _frame(2, "2026-12-01T09:05:00+05:30", "Garage", "A blue Ford F150 is parked beside the garage."),
        _frame(3, "2026-12-01T12:00:00+05:30", "Garage", "A blue Ford F150 is spotted again beside the garage."),
        _frame(4, "2026-12-01T12:10:00+05:30", "Loading Bay", "A white delivery van enters the loading bay."),
        _frame(5, "2026-12-01T22:45:00+05:30", "Main Gate", "A person wearing a dark jacket walks along the main gate fence."),
        _frame(6, "2026-12-01T23:58:00+05:30", "Main Gate", "A person wearing a dark jacket stands near the main gate without moving."),
        _frame(7, "2026-12-02T00:03:00+05:30", "Main Gate", "A person wearing a dark jacket remains near the main gate, facing the property."),
        _frame(8, "2026-12-02T00:12:00+05:30", "Main Gate", "A person wearing a dark jacket is still standing near the main gate."),
        _frame(9, "2026-12-02T00:25:00+05:30", "Perimeter", "A dog moves along the outer perimeter fence."),
        _frame(10, "2026-12-02T01:10:00+05:30", "Warehouse", "A person wearing a blue vest walks toward the warehouse door.", altitude_m=132.0),
        _frame(11, "2026-12-02T14:30:00+05:30", "Main Gate", "A red sedan enters the property and turns toward the parking area."),
        _frame(12, "2026-12-02T15:05:00+05:30", "Yard", "A person carries a small box across the yard."),
    ]
