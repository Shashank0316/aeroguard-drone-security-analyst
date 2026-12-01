"""Sample a local video and analyze selected frames with the configured VLM.

Example:
  python scripts/process_video.py samples/property.mp4 --zone 'Main Gate' \
      --start-time '2026-12-01T22:00:00+05:30' --interval-seconds 2

Requires the [video,vlm] extras and a reachable OpenAI-compatible VLM endpoint.
"""

from __future__ import annotations

import argparse
from dataclasses import replace
from datetime import datetime, timedelta
from pathlib import Path

import cv2

from aeroguard.config import settings
from aeroguard.models import FrameInput, Telemetry
from aeroguard.pipeline import DroneSecurityPipeline


def main() -> int:
    parser = argparse.ArgumentParser(description="Sample a video and index frames with AEROGUARD VLM")
    parser.add_argument("video", type=Path)
    parser.add_argument("--zone", default="Main Gate")
    parser.add_argument("--start-time", default=datetime.now().astimezone().isoformat())
    parser.add_argument("--interval-seconds", type=float, default=2.0)
    parser.add_argument("--altitude-m", type=float, default=25.0)
    parser.add_argument("--session-id", default=None)
    parser.add_argument("--output-dir", type=Path, default=Path("data/extracted_frames"))
    parser.add_argument("--max-frames", type=int, default=100)
    args = parser.parse_args()

    if not args.video.is_file():
        parser.error(f"Video file not found: {args.video}")
    if args.interval_seconds <= 0:
        parser.error("--interval-seconds must be greater than zero")
    try:
        start_time = datetime.fromisoformat(args.start_time)
    except ValueError:
        parser.error("--start-time must be an ISO-8601 timestamp with timezone")
    if start_time.tzinfo is None:
        parser.error("--start-time must include a timezone offset")

    capture = cv2.VideoCapture(str(args.video))
    if not capture.isOpened():
        parser.error("OpenCV could not open the supplied video")
    fps = capture.get(cv2.CAP_PROP_FPS) or 25.0
    sample_every = max(1, round(fps * args.interval_seconds))
    session_id = args.session_id or f"video-{args.video.stem}-{start_time.strftime('%Y%m%d%H%M%S')}"
    args.output_dir.mkdir(parents=True, exist_ok=True)
    config = replace(settings, vlm_enabled=True)
    pipeline = DroneSecurityPipeline(config=config)

    frame_index = 0
    sequence = 0
    all_alerts = 0
    try:
        while sequence < args.max_frames:
            ok, image = capture.read()
            if not ok:
                break
            if frame_index % sample_every == 0:
                timestamp = start_time + timedelta(seconds=frame_index / fps)
                image_path = args.output_dir / f"{session_id}_{sequence + 1:05d}.jpg"
                if not cv2.imwrite(str(image_path), image):
                    raise RuntimeError(f"Could not write sampled frame: {image_path}")
                frame = FrameInput(
                    frame_id=f"{session_id}-{sequence + 1:05d}",
                    session_id=session_id,
                    sequence=sequence,
                    description="Image frame awaiting VLM analysis.",
                    image_path=str(image_path),
                    telemetry=Telemetry(
                        captured_at=timestamp,
                        location=args.zone,
                        altitude_m=args.altitude_m,
                        drone_state="flying",
                    ),
                )
                result = pipeline.process_frame(frame)
                sequence += 1
                all_alerts += len(result.alerts)
                print(
                    f"[{timestamp.isoformat()}] {image_path.name}: "
                    f"{result.analysis.description} | detections={len(result.analysis.detections)} "
                    f"alerts={len(result.alerts)}"
                )
            frame_index += 1
    finally:
        capture.release()

    print(
        f"Completed: sampled {sequence} frame(s), generated {all_alerts} new alert(s), "
        f"session_id={session_id}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
