
import sqlite3
from contextlib import closing
from database import DB_PATH


def execute_read_query(query, parameters=()):
    """Execute a predefined read-only SQL query."""

    database_uri = DB_PATH.resolve().as_uri() + "?mode=ro"

    with closing(
        sqlite3.connect(database_uri, uri=True)
    ) as conn:

        conn.row_factory = sqlite3.Row

        conn.execute("PRAGMA query_only = ON")

        rows = conn.execute(
            query, parameters
        ).fetchall()

        return [dict(row) for row in rows]


def get_incident_details(incident_id):
    """Retrieve details for a specific incident."""

    return execute_read_query("""
        SELECT *
        FROM incidents
        WHERE incident_id = ?
    """, (incident_id,))


def get_order_summary():
    """Retrieve overall trading health metrics."""

    return execute_read_query("""
        SELECT
            COUNT(*) AS total_orders,

            SUM(CASE
                WHEN status = 'FILLED'
                THEN 1 ELSE 0
            END) AS filled_orders,

            SUM(CASE
                WHEN status = 'REJECTED'
                THEN 1 ELSE 0
            END) AS rejected_orders,

            SUM(CASE
                WHEN status = 'FAILED'
                THEN 1 ELSE 0
            END) AS failed_orders,

            ROUND(
                100.0 * SUM(CASE
                    WHEN status = 'REJECTED'
                    THEN 1 ELSE 0
                END) / NULLIF(COUNT(*), 0),
                2
            ) AS rejection_rate_pct,

            ROUND(
                AVG(latency_ms), 2
            ) AS average_latency_ms

        FROM orders
    """)


def get_rejection_summary():
    """Identify rejected orders by client and reason."""

    return execute_read_query("""
        SELECT
            client_id,
            reject_reason,
            COUNT(*) AS rejected_orders,
            MIN(created_at) AS first_occurrence,
            MAX(created_at) AS last_occurrence

        FROM orders

        WHERE status = 'REJECTED'

        GROUP BY client_id, reject_reason

        ORDER BY rejected_orders DESC
    """)


def get_database_failures():
    """Analyse database connection pool failures."""

    return execute_read_query("""
        SELECT
            client_id,
            reject_reason,
            COUNT(*) AS failed_orders,
            ROUND(AVG(latency_ms), 2)
                AS average_latency_ms,
            MIN(created_at) AS first_occurrence,
            MAX(created_at) AS last_occurrence

        FROM orders

        WHERE reject_reason = 'DB_POOL_TIMEOUT'

        GROUP BY client_id, reject_reason

        ORDER BY failed_orders DESC
    """)


def get_fix_sessions():
    """Retrieve FIX connectivity and session status."""

    return execute_read_query("""
        SELECT
            session_id,
            sender_comp_id,
            target_comp_id,
            status,
            last_heartbeat,
            sequence_number

        FROM fix_sessions

        ORDER BY status DESC, session_id
    """)


def get_latency_summary():
    """Analyse latency and performance by client."""

    return execute_read_query("""
        SELECT
            client_id,
            COUNT(*) AS total_filled_orders,

            ROUND(
                AVG(latency_ms), 2
            ) AS average_latency_ms,

            ROUND(
                MAX(latency_ms), 2
            ) AS maximum_latency_ms,

            SUM(CASE
                WHEN latency_ms > 500
                THEN 1 ELSE 0
            END) AS high_latency_orders,

            MIN(CASE
                WHEN latency_ms > 500
                THEN created_at
            END) AS first_latency_breach

        FROM orders

        WHERE status = 'FILLED'

        GROUP BY client_id

        ORDER BY high_latency_orders DESC
    """)


def get_booking_failures():
    """Identify failed trade bookings and impact."""

    return execute_read_query("""
        SELECT
            o.client_id,
            t.booking_status,
            COUNT(*) AS failed_bookings,

            ROUND(
                SUM(
                    t.executed_quantity
                    * t.execution_price
                ), 2
            ) AS affected_trade_notional,

            MIN(t.created_at) AS first_occurrence,
            MAX(t.created_at) AS last_occurrence

        FROM trades t

        JOIN orders o
            ON t.order_id = o.order_id

        WHERE t.booking_status = 'FAILED'

        GROUP BY o.client_id, t.booking_status

        ORDER BY failed_bookings DESC
    """)
