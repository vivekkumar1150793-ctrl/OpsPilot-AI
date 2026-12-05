
import json
import sqlite3
import uuid

from pathlib import Path
from contextlib import contextmanager
from datetime import datetime, timezone


BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "investigations.db"

DB_PATH.parent.mkdir(
    parents=True,
    exist_ok=True
)


def utc_now():
    return datetime.now(timezone.utc).isoformat()


@contextmanager
def connection():

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    conn.execute("PRAGMA foreign_keys = ON")

    try:

        yield conn
        conn.commit()

    except Exception:

        conn.rollback()
        raise

    finally:

        conn.close()


def initialize_store():

    with connection() as conn:

        conn.executescript("""

            CREATE TABLE IF NOT EXISTS investigations (

                investigation_id TEXT PRIMARY KEY,
                incident_id TEXT NOT NULL,
                status TEXT NOT NULL,
                started_at TEXT NOT NULL,
                completed_at TEXT,
                result_json TEXT,
                error TEXT,
                approval_status TEXT NOT NULL
                    DEFAULT 'Pending',
                reviewed_by TEXT,
                review_notes TEXT,
                reviewed_at TEXT
            );

            CREATE TABLE IF NOT EXISTS audit_events (

                event_id INTEGER PRIMARY KEY
                    AUTOINCREMENT,

                investigation_id TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                event_type TEXT NOT NULL,
                event_json TEXT NOT NULL,

                FOREIGN KEY (investigation_id)
                    REFERENCES investigations(
                        investigation_id
                    )
            );

        """)


def start_investigation(incident_id):

    investigation_id = (
        "INV-" + uuid.uuid4().hex[:12].upper()
    )

    with connection() as conn:

        conn.execute("""
            INSERT INTO investigations (
                investigation_id,
                incident_id,
                status,
                started_at
            )
            VALUES (?, ?, ?, ?)
        """, (
            investigation_id,
            incident_id,
            "Running",
            utc_now()
        ))

    return investigation_id


def append_event(conn, investigation_id, event):

    conn.execute("""
        INSERT INTO audit_events (
            investigation_id,
            timestamp,
            event_type,
            event_json
        )
        VALUES (?, ?, ?, ?)
    """, (
        investigation_id,
        event.get("timestamp", utc_now()),
        event.get("type", "unknown"),
        json.dumps(event, default=str)
    ))


def record_event(investigation_id, event):

    with connection() as conn:

        append_event(
            conn,
            investigation_id,
            event
        )


def complete_investigation(
    investigation_id,
    result
):

    with connection() as conn:

        conn.execute("""
            UPDATE investigations
            SET
                status = 'Completed',
                completed_at = ?,
                result_json = ?
            WHERE investigation_id = ?
        """, (
            utc_now(),
            json.dumps(result, default=str),
            investigation_id
        ))

        append_event(
            conn,
            investigation_id,
            {
                "type": "report_saved",
                "timestamp": utc_now()
            }
        )


def fail_investigation(
    investigation_id,
    error
):

    with connection() as conn:

        conn.execute("""
            UPDATE investigations
            SET
                status = 'Failed',
                completed_at = ?,
                error = ?,
                approval_status = 'Not Applicable'
            WHERE investigation_id = ?
        """, (
            utc_now(),
            str(error),
            investigation_id
        ))

        append_event(
            conn,
            investigation_id,
            {
                "type": "investigation_failed",
                "timestamp": utc_now(),
                "error": str(error)
            }
        )


def get_investigation(investigation_id):

    with connection() as conn:

        row = conn.execute("""
            SELECT *
            FROM investigations
            WHERE investigation_id = ?
        """, (
            investigation_id,
        )).fetchone()

    if not row:
        return None

    record = dict(row)

    record["result"] = (
        json.loads(record["result_json"])
        if record["result_json"]
        else None
    )

    return record


def list_investigations(incident_id=None):

    query = """
        SELECT
            investigation_id,
            incident_id,
            status,
            started_at,
            completed_at,
            approval_status,
            reviewed_by
        FROM investigations
    """

    parameters = ()

    if incident_id:

        query += " WHERE incident_id = ?"
        parameters = (incident_id,)

    query += " ORDER BY started_at DESC"

    with connection() as conn:

        rows = conn.execute(
            query,
            parameters
        ).fetchall()

    return [dict(row) for row in rows]


def get_audit_events(investigation_id):

    with connection() as conn:

        rows = conn.execute("""
            SELECT
                event_id,
                timestamp,
                event_type,
                event_json
            FROM audit_events
            WHERE investigation_id = ?
            ORDER BY event_id
        """, (
            investigation_id,
        )).fetchall()

    events = []

    for row in rows:

        event = dict(row)

        event["details"] = json.loads(
            event.pop("event_json")
        )

        events.append(event)

    return events


def review_investigation(
    investigation_id,
    decision,
    reviewer,
    notes
):

    if decision not in (
        "Approved",
        "Rejected"
    ):

        raise ValueError(
            "Invalid approval decision."
        )

    reviewer = reviewer.strip()
    notes = notes.strip()

    if not reviewer:

        raise ValueError(
            "Reviewer name is required."
        )

    if not notes:

        raise ValueError(
            "Review notes are required."
        )

    reviewed_at = utc_now()

    with connection() as conn:

        cursor = conn.execute("""
            UPDATE investigations
            SET
                approval_status = ?,
                reviewed_by = ?,
                review_notes = ?,
                reviewed_at = ?
            WHERE investigation_id = ?
                AND status = 'Completed'
                AND approval_status = 'Pending'
        """, (
            decision,
            reviewer,
            notes,
            reviewed_at,
            investigation_id
        ))

        if cursor.rowcount != 1:

            raise ValueError(
                "Investigation is not eligible "
                "for review or is already reviewed."
            )

        append_event(
            conn,
            investigation_id,
            {
                "type": "human_review",
                "timestamp": reviewed_at,
                "decision": decision,
                "reviewer": reviewer,
                "notes": notes,
                "remediation_executed": False
            }
        )


if __name__ == "__main__":

    initialize_store()

    print("Investigation store initialized.")
    print(f"Database location: {DB_PATH}")
