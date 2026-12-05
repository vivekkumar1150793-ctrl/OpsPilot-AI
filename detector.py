
from datetime import datetime, timezone
from database import get_connection


DETECTION_RULES = [
    {
        "incident_id": "INC-001",
        "service": "FIX Gateway",
        "title": "Abnormal Order Routing Rejections",
        "severity": "Critical",
        "threshold": 50,
        "query": """
            SELECT COUNT(*)
            FROM orders
            WHERE status = 'REJECTED'
            AND reject_reason = 'TARGET_COMP_ID_MISMATCH'
        """,
        "description": "Abnormal order routing rejections detected."
    },
    {
        "incident_id": "INC-002",
        "service": "Order Management",
        "title": "Database Connection Pool Timeouts",
        "severity": "High",
        "threshold": 20,
        "query": """
            SELECT COUNT(*)
            FROM orders
            WHERE reject_reason = 'DB_POOL_TIMEOUT'
        """,
        "description": "Repeated database connection timeouts detected."
    },
    {
        "incident_id": "INC-003",
        "service": "FIX Gateway",
        "title": "FIX Session Connectivity Failure",
        "severity": "Critical",
        "threshold": 1,
        "query": """
            SELECT COUNT(*)
            FROM fix_sessions
            WHERE status = 'DISCONNECTED'
        """,
        "description": "One or more FIX sessions are disconnected."
    },
    {
        "incident_id": "INC-004",
        "service": "Order Management",
        "title": "Order Processing Latency Spike",
        "severity": "High",
        "threshold": 50,
        "query": """
            SELECT COUNT(*)
            FROM orders
            WHERE latency_ms > 500
            AND status = 'FILLED'
        """,
        "description": "Abnormal order processing latency detected."
    },
    {
        "incident_id": "INC-005",
        "service": "Trade Booking",
        "title": "Trade Booking Failure",
        "severity": "High",
        "threshold": 20,
        "query": """
            SELECT COUNT(*)
            FROM trades
            WHERE booking_status = 'FAILED'
        """,
        "description": "Abnormal number of failed trade bookings detected."
    }
]


def detect_incidents():
    """Evaluate monitoring rules and create incidents."""

    conn = get_connection()
    detected = []

    timestamp = datetime.now(timezone.utc).isoformat()

    try:
        with conn:
            for rule in DETECTION_RULES:

                observed = conn.execute(
                    rule["query"]
                ).fetchone()[0]

                if observed >= rule["threshold"]:

                    description = (
                        f'{rule["description"]} '
                        f'Observed: {observed}. '
                        f'Threshold: {rule["threshold"]}.'
                    )

                    conn.execute("""
                        INSERT INTO incidents (
                            incident_id,
                            service,
                            title,
                            severity,
                            status,
                            description,
                            created_at
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                        ON CONFLICT(incident_id)
                        DO UPDATE SET
                            description = excluded.description,
                            severity = excluded.severity
                    """, (
                        rule["incident_id"],
                        rule["service"],
                        rule["title"],
                        rule["severity"],
                        "Open",
                        description,
                        timestamp
                    ))

                    detected.append({
                        "incident_id": rule["incident_id"],
                        "title": rule["title"],
                        "severity": rule["severity"],
                        "observed": observed,
                        "threshold": rule["threshold"]
                    })

    finally:
        conn.close()

    return detected


if __name__ == "__main__":

    print("\n--- OpsPilot AI Monitoring Engine ---\n")

    incidents = detect_incidents()

    for incident in incidents:

        print(
            f'[{incident["severity"]}] '
            f'{incident["incident_id"]} | '
            f'{incident["title"]}'
        )

        print(
            f'Observed: {incident["observed"]} | '
            f'Threshold: {incident["threshold"]}\n'
        )

    print(f"Total detected incidents: {len(incidents)}")
    print("Monitoring scan completed successfully.")
