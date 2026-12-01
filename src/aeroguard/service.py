"""Convenience service layer used by the CLI and dashboard."""

from __future__ import annotations

from aeroguard.agent import SecurityAnalyst
from aeroguard.config import settings
from aeroguard.demo_data import SESSION_ID, build_demo_frames
from aeroguard.pipeline import DroneSecurityPipeline
from aeroguard.storage import Storage


def run_demo(reset: bool = True, database_path=None):
    pipeline = DroneSecurityPipeline(database_path=database_path)
    if reset:
        pipeline.storage.clear_session(SESSION_ID)
    results = pipeline.process_many(build_demo_frames())
    return pipeline, results


def get_analyst(database_path=None) -> tuple[Storage, SecurityAnalyst]:
    storage = Storage(database_path or settings.database_path)
    return storage, SecurityAnalyst(storage)
