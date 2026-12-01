"""Bounded rolling context plus durable session summaries."""

from __future__ import annotations

from collections import deque
from typing import Any

from aeroguard.models import FrameInput, SessionSummary
from aeroguard.storage import Storage


class ContextManager:
    def __init__(self, storage: Storage, max_recent_observations: int = 40):
        self.storage = storage
        self.max_recent_observations = max(5, max_recent_observations)
        self._recent: dict[str, deque[dict[str, Any]]] = {}
        self._recent_alerts: dict[str, deque[dict[str, Any]]] = {}

    def update(self, frame: FrameInput, events: list[dict[str, Any]], alerts: list[dict[str, Any]]) -> None:
        queue = self._recent.get(frame.session_id)
        recent_alerts = self._recent_alerts.get(frame.session_id)
        if queue is None:
            queue = deque(maxlen=self.max_recent_observations)
            snapshot = self.storage.latest_context_snapshot(frame.session_id)
            snapshot_context = snapshot["context"] if snapshot else {}
            for item in snapshot_context.get("recent_observations", []):
                queue.append(item)
            self._recent[frame.session_id] = queue
            recent_alerts = deque(snapshot_context.get("recent_alerts", []), maxlen=10)
            self._recent_alerts[frame.session_id] = recent_alerts
        if recent_alerts is None:
            recent_alerts = deque(maxlen=10)
            self._recent_alerts[frame.session_id] = recent_alerts

        for event in events:
            queue.append(
                {
                    "time": frame.telemetry.captured_at.isoformat(),
                    "frame_id": frame.frame_id,
                    "zone": frame.telemetry.location,
                    "entity_type": event["entity_type"],
                    "label": event["label"],
                    "entity_key": event["entity_key"],
                    "activity": event["activity"],
                }
            )
        for alert in alerts:
            recent_alerts.append(alert)

        context = {
            "recent_observations": list(queue),
            "recent_alerts": list(recent_alerts),
            "last_frame_id": frame.frame_id,
        }
        rolling_summary = (
            f"Rolling context after frame {frame.frame_id}: {len(queue)} recent observation(s) "
            f"across {len({item['zone'] for item in queue})} zone(s); "
            f"{len(recent_alerts)} recent alert(s) retained."
        )
        self.storage.save_context_snapshot(
            frame.session_id, frame.telemetry.captured_at, rolling_summary, context
        )

    def summarize(self, session_id: str) -> SessionSummary:
        stats = self.storage.session_summary_stats(session_id)
        alerts = self.storage.list_alerts(session_id=session_id, limit=100)
        object_counts = stats["objects"]
        people = object_counts.get("person", 0)
        alert_phrase = f"{stats['alert_count']} security/safety alert(s)" if stats["alert_count"] else "no rule-based alerts"
        one_sentence = (
            f"Across {stats['frame_count']} indexed frames, AEROGUARD recorded {stats['event_count']} "
            f"object/activity events, including {stats['unique_vehicle_groups']} distinct vehicle appearance "
            f"group(s) and {people} person observation(s), and generated {alert_phrase}."
        )
        highlights: list[str] = []
        for item in alerts[:5]:
            highlights.append(f"{item['severity'].upper()}: {item['title']} at {item['triggered_at']}")
        for entity_type, count in sorted(object_counts.items(), key=lambda pair: pair[1], reverse=True)[:3]:
            highlights.append(f"{entity_type}: {count} observation(s)")
        return SessionSummary(
            session_id=session_id,
            frame_count=stats["frame_count"],
            event_count=stats["event_count"],
            alert_count=stats["alert_count"],
            unique_vehicle_groups=stats["unique_vehicle_groups"],
            period_start=stats["period_start"],
            period_end=stats["period_end"],
            objects=object_counts,
            zones=stats["zones"],
            important_observations=highlights[:8],
            one_sentence_summary=one_sentence,
        )

    def build_agent_context(self, session_id: str, question: str | None = None) -> dict[str, Any]:
        snapshot = self.storage.latest_context_snapshot(session_id)
        summary = self.summarize(session_id)
        recent_events = self.storage.list_events(session_id=session_id, limit=40)[-20:]
        alerts = self.storage.list_alerts(session_id=session_id, limit=40)[-20:]
        return {
            "question": question,
            "summary": summary.model_dump(),
            "recent_events": recent_events,
            "recent_alerts": alerts,
            "latest_snapshot": snapshot["context"] if snapshot else {},
        }
