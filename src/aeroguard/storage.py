"""SQLite persistence and frame-by-frame searchable indexing."""

from __future__ import annotations

import json
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Any, Iterator

from aeroguard.models import Alert, Detection, FrameInput, FrameRecord


def _json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, default=str)


class Storage:
    """Small SQLite repository with indexed time, zone, entity and FTS lookups."""

    def __init__(self, database_path: str | Path):
        self.database_path = Path(database_path)
        if str(self.database_path) != ":memory:":
            self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(str(self.database_path), timeout=30)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA journal_mode = WAL")
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def _initialize(self) -> None:
        with self.connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS frames (
                    frame_id TEXT PRIMARY KEY,
                    session_id TEXT NOT NULL,
                    sequence INTEGER NOT NULL,
                    captured_at TEXT NOT NULL,
                    zone TEXT NOT NULL,
                    latitude REAL,
                    longitude REAL,
                    altitude_m REAL,
                    speed_mps REAL,
                    drone_state TEXT NOT NULL,
                    description TEXT NOT NULL,
                    image_path TEXT,
                    display_image_path TEXT,
                    provider TEXT NOT NULL,
                    UNIQUE(session_id, sequence)
                );
                CREATE INDEX IF NOT EXISTS idx_frames_time ON frames(captured_at);
                CREATE INDEX IF NOT EXISTS idx_frames_session_time ON frames(session_id, captured_at);
                CREATE INDEX IF NOT EXISTS idx_frames_zone_time ON frames(zone, captured_at);

                CREATE TABLE IF NOT EXISTS events (
                    event_id TEXT PRIMARY KEY,
                    frame_id TEXT NOT NULL REFERENCES frames(frame_id) ON DELETE CASCADE,
                    session_id TEXT NOT NULL,
                    observed_at TEXT NOT NULL,
                    entity_type TEXT NOT NULL,
                    label TEXT NOT NULL,
                    entity_key TEXT NOT NULL,
                    zone TEXT NOT NULL,
                    activity TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    attributes_json TEXT NOT NULL,
                    details TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_events_entity_time ON events(entity_key, observed_at);
                CREATE INDEX IF NOT EXISTS idx_events_type_time ON events(entity_type, observed_at);
                CREATE INDEX IF NOT EXISTS idx_events_zone_time ON events(zone, observed_at);
                CREATE INDEX IF NOT EXISTS idx_events_session_time ON events(session_id, observed_at);

                CREATE TABLE IF NOT EXISTS alerts (
                    alert_id TEXT PRIMARY KEY,
                    session_id TEXT NOT NULL,
                    frame_id TEXT NOT NULL REFERENCES frames(frame_id) ON DELETE CASCADE,
                    rule_id TEXT NOT NULL,
                    severity TEXT NOT NULL,
                    title TEXT NOT NULL,
                    message TEXT NOT NULL,
                    recommendation TEXT NOT NULL,
                    triggered_at TEXT NOT NULL,
                    evidence_json TEXT NOT NULL,
                    metadata_json TEXT NOT NULL,
                    fingerprint TEXT NOT NULL UNIQUE
                );
                CREATE INDEX IF NOT EXISTS idx_alerts_time ON alerts(triggered_at);
                CREATE INDEX IF NOT EXISTS idx_alerts_session_time ON alerts(session_id, triggered_at);

                CREATE TABLE IF NOT EXISTS context_snapshots (
                    snapshot_id TEXT PRIMARY KEY,
                    session_id TEXT NOT NULL,
                    captured_at TEXT NOT NULL,
                    summary TEXT NOT NULL,
                    context_json TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_context_session_time ON context_snapshots(session_id, captured_at);
                """
            )
            # Backward-compatible migration for databases created before the visual
            # evidence gallery was added. `image_path` remains reserved for VLM input;
            # `display_image_path` is presentation-only and must not trigger inference.
            frame_columns = {row[1] for row in conn.execute("PRAGMA table_info(frames)").fetchall()}
            if "display_image_path" not in frame_columns:
                conn.execute("ALTER TABLE frames ADD COLUMN display_image_path TEXT")
            try:
                conn.execute(
                    "CREATE VIRTUAL TABLE IF NOT EXISTS frames_fts USING "
                    "fts5(frame_id UNINDEXED, description, zone, objects)"
                )
                self.fts_enabled = True
            except sqlite3.OperationalError:
                # LIKE-based fallback remains available on SQLite builds without FTS5.
                self.fts_enabled = False

    def insert_frame(self, frame: FrameInput, detections: list[Detection], provider: str) -> None:
        captured = frame.telemetry.captured_at.isoformat()
        objects = " ".join(
            " ".join([d.entity_type, d.label, d.activity, *(str(v) for v in d.attributes.values())])
            for d in detections
        )
        with self.connect() as conn:
            conn.execute(
                """INSERT INTO frames
                (frame_id,session_id,sequence,captured_at,zone,latitude,longitude,altitude_m,
                 speed_mps,drone_state,description,image_path,display_image_path,provider)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (
                    frame.frame_id, frame.session_id, frame.sequence, captured,
                    frame.telemetry.location, frame.telemetry.latitude, frame.telemetry.longitude,
                    frame.telemetry.altitude_m, frame.telemetry.speed_mps,
                    frame.telemetry.drone_state, frame.description, frame.image_path,
                    frame.display_image_path, provider,
                ),
            )
            for detection in detections:
                conn.execute(
                    """INSERT INTO events
                    (event_id,frame_id,session_id,observed_at,entity_type,label,entity_key,zone,
                     activity,confidence,attributes_json,details)
                    VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (
                        str(uuid.uuid4()), frame.frame_id, frame.session_id, captured,
                        detection.entity_type, detection.label, detection.entity_key,
                        frame.telemetry.location, detection.activity, detection.confidence,
                        _json(detection.attributes), frame.description,
                    ),
                )
            if self.fts_enabled:
                conn.execute(
                    "INSERT INTO frames_fts(frame_id,description,zone,objects) VALUES (?,?,?,?)",
                    (frame.frame_id, frame.description, frame.telemetry.location, objects),
                )

    def insert_alert(self, alert: Alert, fingerprint: str) -> bool:
        with self.connect() as conn:
            cursor = conn.execute(
                """INSERT OR IGNORE INTO alerts
                (alert_id,session_id,frame_id,rule_id,severity,title,message,recommendation,
                 triggered_at,evidence_json,metadata_json,fingerprint)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
                (
                    alert.alert_id, alert.session_id, alert.frame_id, alert.rule_id,
                    alert.severity, alert.title, alert.message, alert.recommendation,
                    alert.triggered_at.isoformat(), _json(alert.evidence_frame_ids),
                    _json(alert.metadata), fingerprint,
                ),
            )
            return cursor.rowcount == 1

    def search_frames(
        self,
        query: str | None = None,
        object_type: str | None = None,
        zone: str | None = None,
        start_at: str | None = None,
        end_at: str | None = None,
        session_id: str | None = None,
        limit: int = 100,
    ) -> list[dict[str, Any]]:
        clauses: list[str] = []
        params: list[Any] = []
        if zone:
            clauses.append("lower(f.zone) LIKE ?")
            params.append(f"%{zone.lower()}%")
        if start_at:
            clauses.append("f.captured_at >= ?")
            params.append(start_at)
        if end_at:
            clauses.append("f.captured_at <= ?")
            params.append(end_at)
        if session_id:
            clauses.append("f.session_id = ?")
            params.append(session_id)
        if object_type:
            clauses.append(
                "EXISTS (SELECT 1 FROM events et WHERE et.frame_id=f.frame_id "
                "AND (lower(et.entity_type)=? OR lower(et.label) LIKE ? OR lower(et.attributes_json) LIKE ?))"
            )
            params.extend([object_type.lower(), f"%{object_type.lower()}%", f"%{object_type.lower()}%"])
        if query:
            terms = [term for term in query.strip().split() if term]
            if terms and self.fts_enabled:
                fts_query = " AND ".join('"' + term.replace('"', '') + '"' for term in terms)
                clauses.append(
                    "(f.frame_id IN (SELECT frame_id FROM frames_fts WHERE frames_fts MATCH ?) "
                    "OR lower(f.description) LIKE ? OR EXISTS "
                    "(SELECT 1 FROM events eq WHERE eq.frame_id=f.frame_id AND lower(eq.label) LIKE ?))"
                )
                params.extend([fts_query, f"%{query.lower()}%", f"%{query.lower()}%"])
            else:
                clauses.append(
                    "(lower(f.description) LIKE ? OR lower(f.zone) LIKE ? OR EXISTS "
                    "(SELECT 1 FROM events eq WHERE eq.frame_id=f.frame_id "
                    "AND (lower(eq.label) LIKE ? OR lower(eq.entity_type) LIKE ?)))"
                )
                params.extend([f"%{query.lower()}%", f"%{query.lower()}%", f"%{query.lower()}%", f"%{query.lower()}%"])
        where = " WHERE " + " AND ".join(clauses) if clauses else ""
        sql = f"SELECT f.* FROM frames f{where} ORDER BY f.captured_at ASC LIMIT ?"
        params.append(max(1, min(int(limit), 1000)))
        with self.connect() as conn:
            rows = conn.execute(sql, params).fetchall()
            results: list[dict[str, Any]] = []
            for row in rows:
                event_rows = conn.execute(
                    "SELECT entity_type,label,entity_key,activity,confidence,attributes_json "
                    "FROM events WHERE frame_id=? ORDER BY rowid",
                    (row["frame_id"],),
                ).fetchall()
                results.append(
                    {
                        **dict(row),
                        "detections": [
                            {
                                "entity_type": event["entity_type"],
                                "label": event["label"],
                                "entity_key": event["entity_key"],
                                "activity": event["activity"],
                                "confidence": event["confidence"],
                                "attributes": json.loads(event["attributes_json"]),
                            }
                            for event in event_rows
                        ],
                    }
                )
            return results

    def list_events(
        self,
        session_id: str | None = None,
        entity_type: str | None = None,
        entity_key: str | None = None,
        zone: str | None = None,
        start_at: str | None = None,
        end_at: str | None = None,
        limit: int = 500,
    ) -> list[dict[str, Any]]:
        clauses: list[str] = []
        params: list[Any] = []
        for column, value in (
            ("session_id", session_id), ("entity_type", entity_type), ("entity_key", entity_key)
        ):
            if value:
                clauses.append(f"{column} = ?")
                params.append(value)
        if zone:
            clauses.append("lower(zone) LIKE ?")
            params.append(f"%{zone.lower()}%")
        if start_at:
            clauses.append("observed_at >= ?")
            params.append(start_at)
        if end_at:
            clauses.append("observed_at <= ?")
            params.append(end_at)
        where = " WHERE " + " AND ".join(clauses) if clauses else ""
        params.append(max(1, min(int(limit), 5000)))
        with self.connect() as conn:
            rows = conn.execute(f"SELECT * FROM events{where} ORDER BY observed_at ASC LIMIT ?", params).fetchall()
        return [
            {
                **dict(row),
                "attributes": json.loads(row["attributes_json"]),
            }
            for row in rows
        ]

    def list_alerts(self, session_id: str | None = None, limit: int = 500) -> list[dict[str, Any]]:
        sql = "SELECT * FROM alerts"
        params: list[Any] = []
        if session_id:
            sql += " WHERE session_id=?"
            params.append(session_id)
        sql += " ORDER BY triggered_at ASC LIMIT ?"
        params.append(max(1, min(int(limit), 5000)))
        with self.connect() as conn:
            rows = conn.execute(sql, params).fetchall()
        return [
            {
                **dict(row),
                "evidence_frame_ids": json.loads(row["evidence_json"]),
                "metadata": json.loads(row["metadata_json"]),
            }
            for row in rows
        ]



    def alert_exists(self, fingerprint: str) -> bool:
        with self.connect() as conn:
            return conn.execute(
                "SELECT 1 FROM alerts WHERE fingerprint=? LIMIT 1", (fingerprint,)
            ).fetchone() is not None

    def count_entity_events(
        self,
        session_id: str,
        entity_type: str,
        entity_key: str,
        start_at: str | None = None,
        end_at: str | None = None,
        zone: str | None = None,
    ) -> int:
        clauses = ["session_id=?", "entity_type=?", "entity_key=?"]
        params: list[Any] = [session_id, entity_type, entity_key]
        if start_at:
            clauses.append("observed_at >= ?")
            params.append(start_at)
        if end_at:
            clauses.append("observed_at <= ?")
            params.append(end_at)
        if zone:
            clauses.append("lower(zone)=?")
            params.append(zone.lower())
        with self.connect() as conn:
            return int(conn.execute(
                f"SELECT count(DISTINCT frame_id) FROM events WHERE {' AND '.join(clauses)}", params
            ).fetchone()[0])

    def first_event_time(
        self,
        session_id: str,
        entity_type: str,
        entity_key: str,
        zone: str,
        activities: tuple[str, ...],
        end_at: str,
    ) -> str | None:
        placeholders = ",".join("?" for _ in activities)
        params: list[Any] = [session_id, entity_type, entity_key, zone.lower(), *activities, end_at]
        with self.connect() as conn:
            row = conn.execute(
                f"SELECT min(observed_at) FROM events WHERE session_id=? AND entity_type=? "
                f"AND entity_key=? AND lower(zone)=? AND activity IN ({placeholders}) AND observed_at<=?",
                params,
            ).fetchone()
        return row[0] if row and row[0] else None

    def session_summary_stats(self, session_id: str) -> dict[str, Any]:
        """Aggregate summary counts in SQL without loading every frame/event row."""
        with self.connect() as conn:
            frame_row = conn.execute(
                "SELECT count(*) AS count, min(captured_at) AS first_at, max(captured_at) AS last_at "
                "FROM frames WHERE session_id=?", (session_id,)
            ).fetchone()
            event_count = conn.execute(
                "SELECT count(*) FROM events WHERE session_id=?", (session_id,)
            ).fetchone()[0]
            alert_count = conn.execute(
                "SELECT count(*) FROM alerts WHERE session_id=?", (session_id,)
            ).fetchone()[0]
            object_rows = conn.execute(
                "SELECT entity_type, count(*) AS count FROM events WHERE session_id=? GROUP BY entity_type",
                (session_id,),
            ).fetchall()
            zone_rows = conn.execute(
                "SELECT zone, count(*) AS count FROM events WHERE session_id=? GROUP BY zone",
                (session_id,),
            ).fetchall()
            unique_vehicles = conn.execute(
                "SELECT count(DISTINCT entity_key) FROM events WHERE session_id=? AND entity_type='vehicle'",
                (session_id,),
            ).fetchone()[0]
        return {
            "frame_count": frame_row["count"],
            "event_count": event_count,
            "alert_count": alert_count,
            "period_start": frame_row["first_at"],
            "period_end": frame_row["last_at"],
            "objects": {row["entity_type"]: row["count"] for row in object_rows},
            "zones": {row["zone"]: row["count"] for row in zone_rows},
            "unique_vehicle_groups": unique_vehicles,
        }

    def save_context_snapshot(self, session_id: str, captured_at: datetime, summary: str, context: dict[str, Any]) -> None:
        with self.connect() as conn:
            conn.execute(
                "INSERT INTO context_snapshots(snapshot_id,session_id,captured_at,summary,context_json) VALUES (?,?,?,?,?)",
                (str(uuid.uuid4()), session_id, captured_at.isoformat(), summary, _json(context)),
            )

    def latest_context_snapshot(self, session_id: str) -> dict[str, Any] | None:
        with self.connect() as conn:
            row = conn.execute(
                "SELECT * FROM context_snapshots WHERE session_id=? ORDER BY captured_at DESC LIMIT 1",
                (session_id,),
            ).fetchone()
        if not row:
            return None
        return {**dict(row), "context": json.loads(row["context_json"])}

    def session_metrics(self, session_id: str) -> dict[str, Any]:
        with self.connect() as conn:
            frame_count = conn.execute("SELECT count(*) FROM frames WHERE session_id=?", (session_id,)).fetchone()[0]
            event_count = conn.execute("SELECT count(*) FROM events WHERE session_id=?", (session_id,)).fetchone()[0]
            alert_count = conn.execute("SELECT count(*) FROM alerts WHERE session_id=?", (session_id,)).fetchone()[0]
        return {"frame_count": frame_count, "event_count": event_count, "alert_count": alert_count}

    def clear_session(self, session_id: str) -> None:
        with self.connect() as conn:
            frame_ids = [row[0] for row in conn.execute("SELECT frame_id FROM frames WHERE session_id=?", (session_id,))]
            if self.fts_enabled and frame_ids:
                conn.executemany("DELETE FROM frames_fts WHERE frame_id=?", [(frame_id,) for frame_id in frame_ids])
            conn.execute("DELETE FROM context_snapshots WHERE session_id=?", (session_id,))
            conn.execute("DELETE FROM alerts WHERE session_id=?", (session_id,))
            conn.execute("DELETE FROM frames WHERE session_id=?", (session_id,))

    def get_frame(self, frame_id: str) -> dict[str, Any] | None:
        results = self.search_frames(session_id=None, limit=1000)
        return next((row for row in results if row["frame_id"] == frame_id), None)
