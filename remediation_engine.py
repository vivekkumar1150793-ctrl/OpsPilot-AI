
import json
import uuid

from investigation_store import (
    connection,
    initialize_store,
    append_event,
    utc_now
)


# ============================================================
# APPROVED SIMULATION SCENARIOS
# ============================================================

RECOVERY_SCENARIOS = {

    "INC-001": {
        "action": "Simulate FIX routing correction",
        "client": "CLIENT_ALPHA",
        "before": {
            "configured_target": "EXCHANGE_OLD",
            "expected_target": "EXCHANGE_SIM"
        },
        "after": {
            "configured_target": "EXCHANGE_SIM",
            "expected_target": "EXCHANGE_SIM"
        },
        "limitation": (
            "Actual configuration reload and test order "
            "execution require separate production validation."
        )
    },

    "INC-002": {
        "action": "Simulate database pool recovery",
        "client": "CLIENT_BETA",
        "before": {
            "active_connections": 50,
            "pool_capacity": 50,
            "timeout_errors": 184
        },
        "after": {
            "active_connections": 15,
            "pool_capacity": 50,
            "timeout_errors": 0
        },
        "limitation": (
            "The underlying cause of pool exhaustion "
            "remains unverified. This demonstrates "
            "temporary service recovery only."
        )
    },

    "INC-003": {
        "action": "Simulate FIX session reconnection",
        "client": "CLIENT_OMEGA",
        "before": {
            "session_status": "DISCONNECTED",
            "heartbeat_received": False
        },
        "after": {
            "session_status": "CONNECTED",
            "heartbeat_received": True
        },
        "limitation": (
            "Actual sequence reconciliation, outstanding "
            "order validation and network diagnostics "
            "remain necessary."
        )
    },

    "INC-004": {
        "action": "Simulate order latency normalization",
        "client": "CLIENT_GAMMA",
        "before": {
            "high_latency_orders": 308,
            "latency_threshold_ms": 500
        },
        "after": {
            "high_latency_orders": 0,
            "latency_threshold_ms": 500,
            "synthetic_test_latency_ms": 25
        },
        "limitation": (
            "The underlying performance bottleneck "
            "has not been conclusively identified."
        )
    },

    "INC-005": {
        "action": "Simulate account mapping recovery",
        "client": "CLIENT_DELTA",
        "before": {
            "account_mapping_available": False,
            "historical_failed_bookings": 265
        },
        "after": {
            "account_mapping_available": True,
            "synthetic_test_booking": "SUCCESS",
            "synthetic_duplicate_bookings": 0
        },
        "limitation": (
            "Historical failed bookings remain unchanged. "
            "Actual trade reconciliation and controlled "
            "reprocessing are not performed."
        )
    }
}


# ============================================================
# RECOVERY STORAGE
# ============================================================

def initialize_recovery_store():

    initialize_store()

    with connection() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS recovery_runs (

                recovery_id TEXT PRIMARY KEY,

                investigation_id TEXT NOT NULL UNIQUE,

                incident_id TEXT NOT NULL,

                executed_by TEXT NOT NULL,

                executed_at TEXT NOT NULL,

                status TEXT NOT NULL,

                result_json TEXT NOT NULL,

                FOREIGN KEY (investigation_id)
                    REFERENCES investigations(
                        investigation_id
                    )
            )
        """)


# ============================================================
# VALIDATION OF SIMULATED STATE
# ============================================================

def validate_simulated_state(incident_id, state):

    if incident_id == "INC-001":

        checks = {
            "Routing target matches expected target":
                state["configured_target"]
                == state["expected_target"]
        }

    elif incident_id == "INC-002":

        checks = {
            "Available database connection capacity":
                state["active_connections"]
                < state["pool_capacity"],

            "No simulated timeout errors":
                state["timeout_errors"] == 0
        }

    elif incident_id == "INC-003":

        checks = {
            "Session connected":
                state["session_status"] == "CONNECTED",

            "Synthetic heartbeat received":
                state["heartbeat_received"] is True
        }

    elif incident_id == "INC-004":

        checks = {
            "No simulated high-latency orders":
                state["high_latency_orders"] == 0,

            "Synthetic latency within threshold":
                state.get(
                    "synthetic_test_latency_ms",
                    float("inf")
                ) <= state["latency_threshold_ms"]
        }

    elif incident_id == "INC-005":

        checks = {
            "Account mapping available":
                state["account_mapping_available"] is True,

            "Synthetic booking successful":
                state.get("synthetic_test_booking")
                == "SUCCESS",

            "No synthetic duplicate bookings":
                state.get("synthetic_duplicate_bookings")
                == 0
        }

    else:

        raise ValueError("Unsupported incident.")

    return {

        "checks": checks,

        "passed": all(checks.values())
    }


# ============================================================
# CONTROLLED RECOVERY EXECUTION
# ============================================================

def execute_recovery(
    investigation_id,
    operator,
    confirmed=False
):

    if confirmed is not True:

        raise ValueError(
            "Explicit simulation confirmation is required."
        )

    operator = operator.strip()

    if not operator:

        raise ValueError(
            "Operator name is required."
        )

    initialize_recovery_store()

    with connection() as conn:

        # Lock the transaction before checking approval
        # and recording the recovery result.

        conn.execute("BEGIN IMMEDIATE")

        investigation = conn.execute("""
            SELECT *
            FROM investigations
            WHERE investigation_id = ?
        """, (
            investigation_id,
        )).fetchone()

        if not investigation:

            raise ValueError(
                "Investigation not found."
            )

        if investigation["status"] != "Completed":

            raise ValueError(
                "Investigation must be completed."
            )

        if investigation["approval_status"] != "Approved":

            raise ValueError(
                "Human approval is required "
                "before simulated recovery."
            )

        existing = conn.execute("""
            SELECT recovery_id
            FROM recovery_runs
            WHERE investigation_id = ?
        """, (
            investigation_id,
        )).fetchone()

        if existing:

            raise ValueError(
                "Recovery already recorded for "
                "this investigation."
            )

        incident_id = investigation["incident_id"]

        scenario = RECOVERY_SCENARIOS.get(
            incident_id
        )

        if not scenario:

            raise ValueError(
                "No predefined recovery scenario."
            )

        recovery_id = (
            "REC-" + uuid.uuid4().hex[:12].upper()
        )

        executed_at = utc_now()

        append_event(
            conn,
            investigation_id,
            {
                "type": "recovery_started",
                "timestamp": executed_at,
                "recovery_id": recovery_id,
                "operator": operator,
                "action": scenario["action"],
                "simulation_only": True
            }
        )

        before = dict(scenario["before"])
        after = dict(scenario["after"])

        validation = validate_simulated_state(
            incident_id,
            after
        )

        status = (
            "Simulation Passed"
            if validation["passed"]
            else "Simulation Failed"
        )

        result = {

            "recovery_id": recovery_id,

            "investigation_id": investigation_id,

            "incident_id": incident_id,

            "client": scenario["client"],

            "action": scenario["action"],

            "executed_by": operator,

            "executed_at": executed_at,

            "status": status,

            "before": before,

            "after": after,

            "validation": validation,

            "limitation": scenario["limitation"],

            "simulation_only": True,

            "production_changes_executed": False,

            "historical_records_modified": False
        }

        conn.execute("""
            INSERT INTO recovery_runs (
                recovery_id,
                investigation_id,
                incident_id,
                executed_by,
                executed_at,
                status,
                result_json
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            recovery_id,
            investigation_id,
            incident_id,
            operator,
            executed_at,
            status,
            json.dumps(result)
        ))

        append_event(
            conn,
            investigation_id,
            {
                "type": "recovery_completed",
                "timestamp": utc_now(),
                "result": result
            }
        )

        return result


# ============================================================
# RECOVERY HISTORY
# ============================================================

def get_recovery(investigation_id):

    initialize_recovery_store()

    with connection() as conn:

        row = conn.execute("""
            SELECT result_json
            FROM recovery_runs
            WHERE investigation_id = ?
        """, (
            investigation_id,
        )).fetchone()

    if not row:
        return None

    return json.loads(row["result_json"])


def list_recoveries():

    initialize_recovery_store()

    with connection() as conn:

        rows = conn.execute("""
            SELECT
                recovery_id,
                investigation_id,
                incident_id,
                executed_by,
                executed_at,
                status
            FROM recovery_runs
            ORDER BY executed_at DESC
        """).fetchall()

    return [dict(row) for row in rows]


if __name__ == "__main__":

    initialize_recovery_store()

    print("Recovery engine initialized.")

    print(
        f"Available recovery scenarios: "
        f"{len(RECOVERY_SCENARIOS)}"
    )

    print("Mode: Simulation only")
