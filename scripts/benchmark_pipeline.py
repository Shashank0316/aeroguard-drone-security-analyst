"""Reproducible local scalability smoke test for the deterministic pipeline.

Example:
  python scripts/benchmark_pipeline.py --sizes 100,500,1000

This measures pipeline wall-clock throughput, indexed search latency and SQL
summary latency on the local machine. It is not a production capacity benchmark.
"""

from __future__ import annotations

import argparse
import json
import tempfile
import time
from dataclasses import replace
from datetime import datetime, timedelta
from pathlib import Path

from aeroguard.config import settings
from aeroguard.models import FrameInput, Telemetry
from aeroguard.pipeline import DroneSecurityPipeline
from aeroguard.storage import Storage


def build_frames(session_id: str, count: int) -> list[FrameInput]:
    start = datetime.fromisoformat("2026-12-01T10:00:00+05:30")
    frames: list[FrameInput] = []
    for index in range(count):
        timestamp = start + timedelta(seconds=index * 2)
        frames.append(
            FrameInput(
                frame_id=f"{session_id}-{index:06d}",
                session_id=session_id,
                sequence=index,
                description="A blue Ford F150 is observed beside the garage.",
                telemetry=Telemetry(
                    captured_at=timestamp,
                    location="Garage",
                    latitude=17.73,
                    longitude=83.31,
                    altitude_m=25.0,
                    speed_mps=0.0,
                    drone_state="flying",
                ),
            )
        )
    return frames


def run_size(size: int, root: Path) -> dict[str, float | int]:
    session_id = f"scale-{size}"
    database_path = root / f"scale-{size}.db"
    config = replace(settings, database_path=database_path)
    storage = Storage(database_path)
    pipeline = DroneSecurityPipeline(config=config, storage=storage)
    frames = build_frames(session_id, size)

    started = time.perf_counter()
    pipeline.process_many(frames)
    ingestion_seconds = time.perf_counter() - started

    search_started = time.perf_counter()
    found = storage.search_frames(query="truck", session_id=session_id, limit=1000)
    search_ms = (time.perf_counter() - search_started) * 1000

    summary_started = time.perf_counter()
    summary = pipeline.context.summarize(session_id)
    summary_ms = (time.perf_counter() - summary_started) * 1000

    return {
        "frames": size,
        "events": summary.event_count,
        "alerts": summary.alert_count,
        "ingestion_seconds": round(ingestion_seconds, 3),
        "frames_per_second": round(size / max(ingestion_seconds, 1e-9), 1),
        "truck_search_results": len(found),
        "truck_search_ms": round(search_ms, 2),
        "summary_ms": round(summary_ms, 2),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Benchmark AEROGUARD deterministic ingestion and queries")
    parser.add_argument("--sizes", default="100,500,1000", help="comma-separated frame counts")
    args = parser.parse_args()
    sizes = [int(value.strip()) for value in args.sizes.split(",") if value.strip()]
    if not sizes or any(value < 1 or value > 10000 for value in sizes):
        parser.error("sizes must be integers between 1 and 10000")

    with tempfile.TemporaryDirectory(prefix="aeroguard-scale-") as temporary:
        root = Path(temporary)
        results = [run_size(size, root) for size in sizes]
    print(json.dumps({"benchmark": "local deterministic smoke test", "results": results}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
