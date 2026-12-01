"""Evidence-grounded analyst responses; works without an external LLM."""

from __future__ import annotations

from collections import Counter
from typing import Any

from aeroguard.context import ContextManager
from aeroguard.storage import Storage


class SecurityAnalyst:
    def __init__(self, storage: Storage, context: ContextManager | None = None):
        self.storage = storage
        self.context = context or ContextManager(storage)

    def answer(self, session_id: str, question: str) -> str:
        """Answer one or more common intents from indexed evidence.

        Compound questions are deliberately handled section-by-section. For
        example, asking about vehicles *and* after-hours alerts must return both
        results rather than allowing the alert keyword to mask the vehicle part.
        """
        q = question.lower()
        context = self.context.build_agent_context(session_id, question)
        summary = context["summary"]

        requested_zone = next(
            (zone for zone in ("main gate", "garage", "warehouse", "loading bay", "perimeter", "yard") if zone in q),
            None,
        )
        requested_type = None
        if any(term in q for term in ("truck", "vehicle", "car", "van", "ford", "f150", "sedan")):
            requested_type = "vehicle"
        elif any(term in q for term in ("person", "people", "human", "individual")):
            requested_type = "person"
        elif any(term in q for term in ("animal", "dog", "bird")):
            requested_type = "animal"

        wants_alerts = any(token in q for token in ("alert", "warning", "risk", "loiter", "after-hours", "after hours"))
        wants_summary = any(token in q for token in ("summary", "summarize", "overall", "what happened"))
        sections: list[str] = []

        if requested_type:
            sections.append(self._format_entity_observations(
                session_id, requested_type, requested_zone
            ))

        if wants_alerts:
            sections.append(self._format_alerts(session_id))

        if wants_summary:
            sections.append(
                "Session summary: " + summary["one_sentence_summary"] + " " + self._highlight_text(summary)
            )

        if sections:
            answer = "\n\n".join(section for section in sections if section)
            if requested_type == "vehicle":
                answer += (
                    "\n\nNote: vehicle appearance groups are similarity-based observations, "
                    "not verified vehicle identities."
                )
            return answer

        if requested_zone:
            frames = self.storage.search_frames(
                session_id=session_id, zone=requested_zone, limit=1000
            )
            if not frames:
                return f"No indexed frames were found for {requested_zone}."
            return f"Found {len(frames)} indexed frame(s) at {requested_zone}. " + "; ".join(
                f"{item['captured_at']} [{item['frame_id']}]: {item['description']}"
                for item in frames[:8]
            )

        if "how many" in q or "count" in q or "objects" in q:
            object_counts = summary["objects"]
            return (
                f"Indexed {summary['frame_count']} frame(s) and {summary['event_count']} event(s). "
                f"Object observations by type: {object_counts or 'none'}."
            )

        if wants_summary:
            return summary["one_sentence_summary"] + " " + self._highlight_text(summary)

        return (
            "I can answer from indexed evidence about objects, vehicles, people, alerts, locations, "
            f"or the session summary. Current session: {summary['one_sentence_summary']}"
        )

    def _format_entity_observations(
        self, session_id: str, entity_type: str, zone: str | None = None
    ) -> str:
        events = self.storage.list_events(
            session_id=session_id, entity_type=entity_type, zone=zone, limit=5000
        )
        if not events:
            qualifier = f" in {zone}" if zone else ""
            return f"No {entity_type} observations were found{qualifier}."

        counts = Counter(item["label"] for item in events)
        unique_frames = list(dict.fromkeys(item["frame_id"] for item in events))
        labels = "; ".join(f"{label} ({count})" for label, count in counts.most_common())
        heading = f"Found {len(events)} {entity_type} observation(s) across {len(unique_frames)} frame(s)."
        zone_note = f" Zone filter: {zone}." if zone else ""
        evidence = "\n".join(
            f"- {item['observed_at']} | {item['zone']} | {item['label']} | frame {item['frame_id']}"
            for item in events[:20]
        )
        return f"{heading}{zone_note}\nObserved labels: {labels}.\nFrame evidence:\n{evidence}"

    def _format_alerts(self, session_id: str) -> str:
        alerts = self.storage.list_alerts(session_id=session_id, limit=1000)
        if not alerts:
            return "Security alerts: no rule-based alerts were generated for this session."

        lines = [f"Security alerts: {len(alerts)} rule-based alert(s) were generated."]
        for alert in alerts:
            evidence_ids = alert.get("evidence_frame_ids") or [alert.get("frame_id", "unknown")]
            evidence = ", ".join(evidence_ids)
            lines.append(
                f"- {alert['severity'].upper()} | {alert['triggered_at']} | "
                f"{alert['title']}: {alert['message']} | Evidence frames: {evidence}."
            )
            recommendation = alert.get("recommendation")
            if recommendation:
                lines.append(f"  Suggested human review: {recommendation}")
        return "\n".join(lines)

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
