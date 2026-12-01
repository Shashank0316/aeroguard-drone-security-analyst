"""Typed data contracts shared by ingestion, analysis, storage and the agent."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class Telemetry(BaseModel):
    model_config = ConfigDict(extra="forbid")

    captured_at: datetime
    location: str = Field(min_length=1, description="Named property zone")
    latitude: float | None = None
    longitude: float | None = None
    altitude_m: float | None = Field(default=None, ge=0)
    speed_mps: float | None = Field(default=None, ge=0)
    drone_state: Literal["docked", "takeoff", "flying", "landing", "unknown"] = "unknown"

    @field_validator("location")
    @classmethod
    def clean_location(cls, value: str) -> str:
        return " ".join(value.strip().split())


class FrameInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    frame_id: str = Field(min_length=1)
    session_id: str = Field(min_length=1)
    sequence: int = Field(ge=0)
    description: str = Field(min_length=1)
    telemetry: Telemetry
    image_path: str | None = Field(
        default=None,
        description="Actual source image submitted to the optional VLM analyzer.",
    )
    display_image_path: str | None = Field(
        default=None,
        description="Presentation-only image asset for the dashboard; never sent to the VLM.",
    )


class Detection(BaseModel):
    entity_type: Literal["person", "vehicle", "animal", "drone", "other"]
    label: str
    entity_key: str = Field(description="Appearance-based grouping key, not proof of identity")
    attributes: dict[str, Any] = Field(default_factory=dict)
    activity: str = "observed"
    confidence: float = Field(default=0.65, ge=0, le=1)


class Alert(BaseModel):
    alert_id: str
    session_id: str
    frame_id: str
    rule_id: str
    severity: Literal["critical", "high", "medium", "low", "info"]
    title: str
    message: str
    recommendation: str
    triggered_at: datetime
    evidence_frame_ids: list[str] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)


class AnalysisResult(BaseModel):
    frame_id: str
    description: str
    detections: list[Detection]
    provider: str = "rules-based-simulation"
    raw_model_output: str | None = None


class FrameRecord(BaseModel):
    frame_id: str
    session_id: str
    sequence: int
    captured_at: datetime
    zone: str
    description: str
    altitude_m: float | None = None
    drone_state: str
    detections: list[dict[str, Any]] = Field(default_factory=list)


class PipelineResult(BaseModel):
    frame: FrameInput
    analysis: AnalysisResult
    alerts: list[Alert]


class SessionSummary(BaseModel):
    session_id: str
    frame_count: int
    event_count: int
    alert_count: int
    unique_vehicle_groups: int = 0
    period_start: str | None
    period_end: str | None
    objects: dict[str, int]
    zones: dict[str, int]
    important_observations: list[str]
    one_sentence_summary: str
