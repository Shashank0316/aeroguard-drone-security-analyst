"""Explainable security and safety rules evaluated on each ingested frame."""

from __future__ import annotations

import uuid
from datetime import datetime, timedelta
from typing import Any

from aeroguard.config import Settings, settings
from aeroguard.models import Alert, FrameInput
from aeroguard.storage import Storage


def _zone_key(zone: str) -> str:
    return " ".join(zone.lower().split())


def _in_after_hours(hour: int, start: int, end: int) -> bool:
    if start == end:
        return True
    if start > end:
        return hour >= start or hour < end
    return start <= hour < end


class RuleEngine:
    def __init__(self, storage: Storage, config: Settings = settings):
        self.storage = storage
        self.config = config

    def _make_alert(
        self,
        frame: FrameInput,
        rule_id: str,
        severity: str,
        title: str,
        message: str,
        recommendation: str,
        evidence: list[str] | None = None,
        metadata: dict[str, Any] | None = None,
        fingerprint: str | None = None,
    ) -> Alert | None:
        alert = Alert(
            alert_id=str(uuid.uuid4()), session_id=frame.session_id, frame_id=frame.frame_id,
            rule_id=rule_id, severity=severity, title=title, message=message,
            recommendation=recommendation, triggered_at=frame.telemetry.captured_at,
            evidence_frame_ids=evidence or [frame.frame_id], metadata=metadata or {},
        )
        key = fingerprint or f"{rule_id}:{frame.frame_id}"
        return alert if self.storage.insert_alert(alert, key) else None

    def evaluate(self, frame: FrameInput, detections: list[dict[str, Any]]) -> list[Alert]:
        alerts: list[Alert] = []
        timestamp = frame.telemetry.captured_at
        zone = frame.telemetry.location
        restricted = any(_zone_key(zone) == _zone_key(item) for item in self.config.restricted_zones)
        after_hours = _in_after_hours(
            timestamp.hour, self.config.after_hours_start, self.config.after_hours_end
        )

        for event in detections:
            if event["entity_type"] == "person" and restricted and after_hours:
                alert = self._make_alert(
                    frame,
                    "after_hours_person_presence",
                    "high",
                    "Person detected in restricted zone after hours",
                    f"A person-like object was observed at {zone} at {timestamp:%H:%M}.",
                    "Ask an on-site operator to verify the camera evidence and follow the property's response procedure.",
                    metadata={"entity_key": event["entity_key"], "zone": zone, "rule": "after-hours presence"},
                    fingerprint=f"after_hours:{frame.session_id}:{event['entity_key']}:{_zone_key(zone)}:{timestamp.date().isoformat()}",
                )
                if alert:
                    alerts.append(alert)

            if event["entity_type"] == "person" and restricted:
                fingerprint = (
                    f"loiter:{frame.session_id}:{event['entity_key']}:{_zone_key(zone)}:{timestamp.date().isoformat()}"
                )
                if not self.storage.alert_exists(fingerprint):
                    first_seen_text = self.storage.first_event_time(
                        session_id=frame.session_id,
                        entity_type="person",
                        entity_key=event["entity_key"],
                        zone=zone,
                        activities=("stationary", "observed"),
                        end_at=timestamp.isoformat(),
                    )
                    if first_seen_text:
                        first_seen = datetime.fromisoformat(first_seen_text)
                        dwell_minutes = max(0.0, (timestamp - first_seen).total_seconds() / 60.0)
                    else:
                        dwell_minutes = 0.0
                    if dwell_minutes >= self.config.loitering_threshold_minutes:
                        history = self.storage.list_events(
                            session_id=frame.session_id,
                            entity_type="person",
                            entity_key=event["entity_key"],
                            zone=zone,
                            end_at=timestamp.isoformat(),
                            limit=5000,
                        )
                        stationary_history = [
                            item for item in history if item["activity"] in {"stationary", "observed"}
                        ]
                        evidence = [item["frame_id"] for item in stationary_history if item["frame_id"]]
                        alert = self._make_alert(
                            frame,
                            "person_loitering",
                            "high",
                            "Possible loitering detected",
                            f"The same appearance group has been observed around {zone} for approximately {dwell_minutes:.0f} minutes.",
                            "Review the linked frames and request an on-site check; appearance grouping is not person identification.",
                            evidence=evidence[-10:],
                            metadata={"entity_key": event["entity_key"], "zone": zone, "dwell_minutes": round(dwell_minutes, 1)},
                            fingerprint=fingerprint,
                        )
                        if alert:
                            alerts.append(alert)

            if event["entity_type"] == "vehicle":
                window_start = (timestamp - timedelta(hours=self.config.repeated_vehicle_window_hours)).isoformat()
                fingerprint = f"repeat_vehicle:{frame.session_id}:{event['entity_key']}:{timestamp.date().isoformat()}"
                if not self.storage.alert_exists(fingerprint):
                    sighting_count = self.storage.count_entity_events(
                        session_id=frame.session_id,
                        entity_type="vehicle",
                        entity_key=event["entity_key"],
                        start_at=window_start,
                        end_at=timestamp.isoformat(),
                    )
                    if sighting_count >= self.config.repeated_vehicle_threshold:
                        history = self.storage.list_events(
                            session_id=frame.session_id,
                            entity_type="vehicle",
                            entity_key=event["entity_key"],
                            start_at=window_start,
                            end_at=timestamp.isoformat(),
                            limit=5000,
                        )
                        distinct_frames = list(dict.fromkeys(item["frame_id"] for item in history))
                        label = event["label"]
                        alert = self._make_alert(
                            frame,
                            "repeated_vehicle_sightings",
                            "medium",
                            "Repeated vehicle appearance detected",
                            f"A similar-looking {label} has appeared {len(distinct_frames)} times within "
                            f"{self.config.repeated_vehicle_window_hours} hours.",
                            "Compare the indexed frames or plate evidence manually before treating sightings as the same vehicle.",
                            evidence=distinct_frames[-10:],
                            metadata={"entity_key": event["entity_key"], "sighting_count": len(distinct_frames)},
                            fingerprint=fingerprint,
                        )
                        if alert:
                            alerts.append(alert)

        altitude = frame.telemetry.altitude_m
        if altitude is not None and altitude > self.config.max_demo_altitude_m:
            alert = self._make_alert(
                frame,
                "telemetry_altitude_threshold",
                "medium",
                "Telemetry altitude threshold exceeded",
                f"Reported drone altitude {altitude:.1f} m exceeds the configured prototype threshold of {self.config.max_demo_altitude_m:.1f} m.",
                "Ask the operator to verify telemetry and compare it with the approved mission and local airspace limits.",
                metadata={"altitude_m": altitude, "configured_threshold_m": self.config.max_demo_altitude_m},
            )
            if alert:
                alerts.append(alert)
        return alerts
