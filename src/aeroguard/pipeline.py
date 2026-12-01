"""End-to-end ingestion pipeline: frame -> analysis -> index -> rules -> context."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from aeroguard.config import Settings, settings
from aeroguard.context import ContextManager
from aeroguard.models import AnalysisResult, FrameInput, PipelineResult
from aeroguard.parsing import extract_detections
from aeroguard.rules import RuleEngine
from aeroguard.storage import Storage
from aeroguard.vision.vlm import VLMAnalyzer


class DroneSecurityPipeline:
    def __init__(
        self,
        database_path: str | Path | None = None,
        config: Settings = settings,
        storage: Storage | None = None,
        vlm_analyzer: VLMAnalyzer | None = None,
    ):
        self.config = config
        self.storage = storage or Storage(database_path or config.database_path)
        self.rule_engine = RuleEngine(self.storage, config)
        self.context = ContextManager(self.storage)
        self.vlm = vlm_analyzer

    def analyze_frame(self, frame: FrameInput) -> AnalysisResult:
        if frame.image_path and self.config.vlm_enabled:
            analyzer = self.vlm or VLMAnalyzer()
            return analyzer.analyze(frame)
        detections = extract_detections(frame.description, frame.telemetry.location)
        return AnalysisResult(
            frame_id=frame.frame_id,
            description=frame.description,
            detections=detections,
            provider="simulated-description-parser",
        )

    def process_frame(self, frame: FrameInput) -> PipelineResult:
        analysis = self.analyze_frame(frame)
        # Persist the exact VLM/parser description used for indexing.
        persisted_frame = frame.model_copy(update={"description": analysis.description})
        self.storage.insert_frame(persisted_frame, analysis.detections, analysis.provider)
        event_dicts = [
            {
                "entity_type": detection.entity_type,
                "label": detection.label,
                "entity_key": detection.entity_key,
                "activity": detection.activity,
                "confidence": detection.confidence,
                "attributes": detection.attributes,
            }
            for detection in analysis.detections
        ]
        alerts = self.rule_engine.evaluate(persisted_frame, event_dicts)
        self.context.update(
            persisted_frame,
            event_dicts,
            [alert.model_dump(mode="json") for alert in alerts],
        )
        return PipelineResult(frame=persisted_frame, analysis=analysis, alerts=alerts)

    def process_many(self, frames: list[FrameInput]) -> list[PipelineResult]:
        results: list[PipelineResult] = []
        for frame in sorted(frames, key=lambda item: (item.telemetry.captured_at, item.sequence)):
            results.append(self.process_frame(frame))
        return results
