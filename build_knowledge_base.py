
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
KB_DIR = BASE_DIR / "knowledge_base"

DOCUMENTS = [

    (
        "runbooks/RB-001_FIX_Routing.md",
        """
# RB-001 - FIX Routing Configuration Recovery

Service: FIX_GATEWAY
Keywords: FIX, TargetCompID, routing, order rejection,
TARGET_COMP_ID_MISMATCH, configuration change

Symptoms:
- Abnormal order rejections.
- Expected and configured routing targets differ.
- FIX session may still be connected.

Investigation:
1. Identify affected clients and rejection codes.
2. Compare expected and configured TargetCompID.
3. Review recent configuration changes.
4. Validate exchange session connectivity.

Remediation:
1. Obtain approval from trading and production support.
2. Compare against the last known good configuration.
3. Restore the approved routing target.
4. Reload the configuration using the approved procedure.

Validation:
- Submit controlled synthetic test orders.
- Confirm correct routing and order acceptance.
- Monitor rejection rates.
- Do not blindly replay rejected orders.

Prevention:
Automated configuration validation and
post-deployment smoke testing.
"""
    ),

    (
        "runbooks/RB-002_Database_Pool.md",
        """
# RB-002 - Database Connection Pool Recovery

Service: ORDER_MANAGEMENT
Keywords: DB_POOL_TIMEOUT, database, SQL,
connection exhaustion, connection pool

Symptoms:
- Database connection timeout errors.
- Active connections reach configured limits.
- Order processing failures.

Investigation:
1. Review connection pool utilisation.
2. Check database response times.
3. Investigate long-running SQL transactions.
4. Review connection leaks and application changes.

Remediation:
1. Identify the underlying cause of exhaustion.
2. Coordinate with database and application teams.
3. Release abandoned connections where safe.
4. Restart affected components only after approval.

Validation:
- Confirm connections return to normal.
- Verify successful order processing.
- Monitor timeout and error rates.

Prevention:
Connection lifecycle monitoring, leak detection
and capacity testing.
"""
    ),

    (
        "runbooks/RB-003_FIX_Connectivity.md",
        """
# RB-003 - FIX Session Connectivity Recovery

Service: FIX_GATEWAY
Keywords: FIX_SESSION_DISCONNECTED, heartbeat,
FIX session, connectivity, sequence number

Symptoms:
- FIX session disconnected.
- Heartbeat timeout.
- Orders rejected due to unavailable session.

Investigation:
1. Identify the affected FIX session.
2. Review heartbeat and disconnect logs.
3. Check network and exchange availability.
4. Review FIX sequence number state.

Remediation:
1. Confirm exchange connectivity.
2. Coordinate recovery with trading support.
3. Reconnect the session using approved procedures.
4. Reconcile sequence numbers and outstanding orders.

Validation:
- Confirm successful FIX logon.
- Verify heartbeat exchange.
- Reconcile outstanding order states.

Prevention:
Heartbeat monitoring and tested session recovery.

Never reset sequence numbers or replay orders
without appropriate reconciliation and approval.
"""
    ),

    (
        "runbooks/RB-004_OMS_Latency.md",
        """
# RB-004 - OMS Performance Degradation

Service: ORDER_MANAGEMENT
Keywords: latency, performance, slow orders,
processing delay, OMS, CPU, queue

Symptoms:
- Order processing latency exceeds thresholds.
- P95 or P99 latency increases.
- Trading execution quality may be affected.

Investigation:
1. Identify affected clients and services.
2. Compare latency against historical baselines.
3. Review CPU, memory and thread utilisation.
4. Check application queues and database delays.
5. Correlate recent deployments.

Remediation:
1. Identify the performance bottleneck.
2. Coordinate with application engineering.
3. Consider approved rollback or capacity changes.

Validation:
- Verify latency returns to its baseline.
- Monitor error rates and order acceptance.

Prevention:
Performance testing and latency budget monitoring.

Do not assume CPU or network problems without evidence.
"""
    ),

    (
        "runbooks/RB-005_Trade_Booking.md",
        """
# RB-005 - Trade Booking Failure Recovery

Service: TRADE_BOOKING
Keywords: ACCOUNT_MAPPING_MISSING, trade booking,
reconciliation, account mapping, failed booking

Symptoms:
- Executed trades fail downstream booking.
- Account mapping validation errors.
- Position reconciliation differences.

Investigation:
1. Identify failed trades and affected clients.
2. Check account and reference data mappings.
3. Reconcile executions with booking records.
4. Quantify affected trade notional.

Remediation:
1. Validate and correct approved reference data.
2. Obtain operations and trading approval.
3. Reprocess eligible failed bookings using
   duplicate-safe recovery procedures.

Validation:
- Verify execution and booking reconciliation.
- Confirm no duplicate trades.
- Monitor booking failure rates.

Prevention:
Reference data validation and reconciliation alerts.

Affected trade notional is not equivalent
to realised financial loss.
"""
    ),

    (
        "historical_incidents/HIST-001.md",
        """
# HIST-001 - Historical FIX Routing Incident

Classification: Synthetic historical incident
Service: FIX_GATEWAY

A previous configuration deployment introduced
an incorrect TargetCompID.

Orders were rejected with TARGET_COMP_ID_MISMATCH
while the underlying FIX session remained connected.

The support team compared routing settings with
the last known good configuration and restored
the approved configuration after human approval.

Controlled test orders confirmed recovery.

Related runbook: RB-001
"""
    ),

    (
        "historical_incidents/HIST-002.md",
        """
# HIST-002 - Historical Database Pool Incident

Classification: Synthetic historical incident
Service: ORDER_MANAGEMENT

A previous incident involved DB_POOL_TIMEOUT errors
and exhausted application database connections.

Investigation identified abandoned connections.

The engineering team corrected the connection
handling defect and performed an approved recovery.

Related runbook: RB-002

A similar current symptom does not establish
that the same underlying defect exists.
"""
    ),

    (
        "historical_incidents/HIST-003.md",
        """
# HIST-003 - Historical FIX Disconnection

Classification: Synthetic historical incident
Service: FIX_GATEWAY

A trading session experienced heartbeat timeouts
and FIX_SESSION_DISCONNECTED order rejections.

Network diagnostics identified a connectivity fault.

The session was restored following approval,
sequence reconciliation and exchange confirmation.

Related runbook: RB-003
"""
    ),

    (
        "historical_incidents/HIST-004.md",
        """
# HIST-004 - Historical OMS Latency Incident

Classification: Synthetic historical incident
Service: ORDER_MANAGEMENT

Order processing latency increased after
an application deployment.

Thread diagnostics identified resource contention.

An approved rollback restored normal latency.

Related runbook: RB-004

Resource contention must be independently verified
in any new incident.
"""
    ),

    (
        "historical_incidents/HIST-005.md",
        """
# HIST-005 - Historical Trade Booking Incident

Classification: Synthetic historical incident
Service: TRADE_BOOKING

Executed trades failed downstream booking with
ACCOUNT_MAPPING_MISSING validation errors.

The support team identified incomplete account
reference data and obtained approval to correct it.

Failed bookings were reconciled and safely
reprocessed without duplicate executions.

Related runbook: RB-005
"""
    )
]


def build_documents():

    for relative_path, content in DOCUMENTS:

        file_path = KB_DIR / relative_path

        file_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        file_path.write_text(
            content.strip() + "\n",
            encoding="utf-8"
        )

        print(f"Created: {relative_path}")

    print(
        f"\nKnowledge base ready: "
        f"{len(DOCUMENTS)} documents"
    )


if __name__ == "__main__":
    build_documents()
