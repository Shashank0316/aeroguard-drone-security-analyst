"""Evidence-grounded analyst responses; works without an external LLM."""

from __future__ import annotations

import re
from collections import Counter
from typing import Any

from aeroguard.context import ContextManager
from aeroguard.storage import Storage


class SecurityAnalyst:
    def __init__(self, storage: Storage, context: ContextManager | None = None):
        self.storage = storage
        self.context = context or ContextManager(storage)

    def answer(self, session_id: str, question: str) -> str:
        """Deterministic fallback for common follow-ups, grounded in indexed records."""
        q = question.lower()
        context = self.context.build_agent_context(session_id, question)
        summary = context["summary"]
        if any(token in q for token in ("summary", "summarize", "overall", "what happened")):
            return summary["one_sentence_summary"] + " " + self._highlight_text(summary)
        if "alert" in q or "warning" in q or "risk" in q:
            alerts = self.storage.list_alerts(session_id=session_id, limit=1000)
            if not alerts:
                return "No rule-based alerts were generated for this session."
            lines = [
                f"{a['severity'].upper()} at {a['triggered_at']}: {a['title']} - {a['message']}"
                for a in alerts
            ]
            return "Indexed alerts:\n" + "\n".join(lines)

        requested_zone = next(
            (zone for zone in ("main gate", "garage", "warehouse", "loading bay", "perimeter") if zone in q),
            None,
        )
        requested_type = None
        if any(term in q for term in ("truck", "vehicle", "car", "van", "ford", "f150", "sedan")):
            requested_type = "vehicle"
        elif any(term in q for term in ("person", "people", "human", "individual")):
            requested_type = "person"
        elif "animal" in q or "dog" in q or "bird" in q:
            requested_type = "animal"
        events = self.storage.list_events(
            session_id=session_id, entity_type=requested_type, zone=requested_zone, limit=5000
        )
        if requested_type:
            if not events:
                return f"No {requested_type} observations match the indexed session and requested filters."
            counts = Counter(item["label"] for item in events)
            frames = list(dict.fromkeys(item["frame_id"] for item in events))
            times = [item["observed_at"] for item in events]
            objects = ", ".join(f"{label} ({count})" for label, count in counts.most_common())
            return (
                f"I found {len(events)} {requested_type} observation(s) across {len(frames)} frame(s). "
                f"Observed labels: {objects}. Time range: {times[0]} to {times[-1]}."
            )
        if requested_zone:
            frames = self.storage.search_frames(session_id=session_id, zone=requested_zone, limit=1000)
            if not frames:
                return f"No indexed frames were found for {requested_zone}."
            return f"Found {len(frames)} indexed frame(s) at {requested_zone}. " + "; ".join(
                f"{item['captured_at']}: {item['description']}" for item in frames[:5]
            )
        if "how many" in q or "count" in q or "objects" in q:
            object_counts = summary["objects"]
            return (
                f"Indexed {summary['frame_count']} frame(s) and {summary['event_count']} event(s). "
                f"Object observations by type: {object_counts or 'none'}."
            )
        return (
            "I can answer from the indexed evidence about objects, vehicles, people, alerts, locations, "
            f"or the session summary. Current session: {summary['one_sentence_summary']}"
        )

    @staticmethod
    def _highlight_text(summary: dict[str, Any]) -> str:
        highlights = summary.get("important_observations") or []
        return "Key observations: " + ("; ".join(highlights) if highlights else "none recorded") + "."

    def tool_search_frames(self, session_id: str, query: str, zone: str | None = None) -> list[dict[str, Any]]:
        return self.storage.search_frames(query=query, zone=zone, session_id=session_id, limit=100)

    def tool_entity_history(self, session_id: str, entity_key: str) -> list[dict[str, Any]]:
        return self.storage.list_events(session_id=session_id, entity_key=entity_key, limit=500)

    def tool_alerts(self, session_id: str) -> list[dict[str, Any]]:
        return self.storage.list_alerts(session_id=session_id, limit=200)

    def tool_summary(self, session_id: str) -> dict[str, Any]:
        return self.context.summarize(session_id).model_dump()
