
import random
import json
from datetime import datetime, timedelta, timezone

from database import (
    BASE_DIR,
    get_connection,
    initialize_database
)

LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)

LOG_FILE = LOG_DIR / "trading.log"

CLIENTS = [
    "CLIENT_ALPHA",
    "CLIENT_BETA",
    "CLIENT_GAMMA",
    "CLIENT_DELTA",
    "CLIENT_OMEGA"
]

SYMBOLS = [
    "AAPL",
    "MSFT",
    "NVDA",
    "AMZN",
    "GOOGL",
    "TSLA"
]

TOTAL_ORDERS = 10000


def write_log(log_file, timestamp, level,
              service, message, **details):
    """Write a structured JSON log entry."""

    entry = {
        "timestamp": timestamp,
        "level": level,
        "service": service,
        "message": message,
        **details
    }

    log_file.write(json.dumps(entry) + "\n")


def generate_trading_data():
    """Generate synthetic orders, trades and failures."""

    random.seed(42)

    initialize_database()

    now = datetime.now(timezone.utc)
    start_time = now - timedelta(hours=1)

    conn = get_connection()

    rejected_count = 0
    trade_count = 0
    booking_failures = 0
    latency_issues = 0
    database_errors = 0

    try:
        with conn:

            # Reset previous synthetic simulation data
            conn.execute("DELETE FROM trades")
            conn.execute("DELETE FROM orders")
            conn.execute("DELETE FROM fix_sessions")
            conn.execute("DELETE FROM incidents")

            with LOG_FILE.open(
                "w", encoding="utf-8"
            ) as log_file:

                # Create FIX sessions
                for index, client in enumerate(
                    CLIENTS, start=1
                ):
                    disconnected = (
                        client == "CLIENT_OMEGA"
                    )

                    session_status = (
                        "DISCONNECTED"
                        if disconnected
                        else "CONNECTED"
                    )

                    heartbeat = (
                        now - timedelta(minutes=5)
                        if disconnected
                        else now
                    )

                    conn.execute("""
                        INSERT INTO fix_sessions
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (
                        f"FIX-{index:03d}",
                        client,
                        "EXCHANGE_SIM",
                        session_status,
                        heartbeat.isoformat(),
                        random.randint(1000, 9000)
                    ))

                # Record configuration change
                change_time = (
                    start_time + timedelta(minutes=30)
                ).isoformat()

                write_log(
                    log_file,
                    change_time,
                    "WARN",
                    "FIX_GATEWAY",
                    "Routing configuration updated",
                    client_id="CLIENT_ALPHA",
                    expected_target="EXCHANGE_SIM",
                    configured_target="EXCHANGE_OLD",
                    change_id="CHG-SIM-001"
                )

                # Generate trading orders
                for i in range(1, TOTAL_ORDERS + 1):

                    timestamp = (
                        start_time + timedelta(
                            seconds=3600 * i / TOTAL_ORDERS
                        )
                    ).isoformat()

                    order_id = f"ORD-{i:06d}"
                    client = random.choice(CLIENTS)
                    symbol = random.choice(SYMBOLS)
                    side = random.choice(["BUY", "SELL"])
                    quantity = random.randint(10, 1000)
                    price = round(
                        random.uniform(50, 500), 2
                    )

                    status = "FILLED"
                    reject_reason = None

                    latency = round(
                        random.uniform(2, 30), 2
                    )

                    # Failures begin halfway through
                    # the simulation.
                    incident_window = (
                        i > TOTAL_ORDERS // 2
                    )

                    # Scenario 1: FIX configuration mismatch
                    if (
                        incident_window
                        and client == "CLIENT_ALPHA"
                        and random.random() < 0.70
                    ):
                        status = "REJECTED"
                        reject_reason = (
                            "TARGET_COMP_ID_MISMATCH"
                        )

                        rejected_count += 1

                        write_log(
                            log_file,
                            timestamp,
                            "ERROR",
                            "FIX_GATEWAY",
                            "Order routing rejected",
                            order_id=order_id,
                            client_id=client,
                            error_code=reject_reason,
                            expected_target="EXCHANGE_SIM",
                            configured_target="EXCHANGE_OLD"
                        )

                    # Scenario 2: Database exhaustion
                    elif (
                        incident_window
                        and client == "CLIENT_BETA"
                        and random.random() < 0.20
                    ):
                        status = "FAILED"
                        reject_reason = "DB_POOL_TIMEOUT"

                        database_errors += 1
                        latency = 5000.0

                        write_log(
                            log_file,
                            timestamp,
                            "ERROR",
                            "ORDER_MANAGEMENT",
                            "Database connection pool exhausted",
                            order_id=order_id,
                            client_id=client,
                            active_connections=50,
                            max_connections=50,
                            timeout_ms=5000
                        )

                    # Scenario 3: FIX disconnection
                    elif (
                        incident_window
                        and client == "CLIENT_OMEGA"
                    ):
                        status = "REJECTED"
                        reject_reason = (
                            "FIX_SESSION_DISCONNECTED"
                        )

                        rejected_count += 1

                        write_log(
                            log_file,
                            timestamp,
                            "ERROR",
                            "FIX_GATEWAY",
                            "FIX session unavailable",
                            order_id=order_id,
                            client_id=client,
                            error_code=reject_reason
                        )

                    # Scenario 4: Latency spike
                    elif (
                        incident_window
                        and client == "CLIENT_GAMMA"
                        and random.random() < 0.30
                    ):
                        latency = round(
                            random.uniform(500, 2500), 2
                        )

                        latency_issues += 1

                        write_log(
                            log_file,
                            timestamp,
                            "WARN",
                            "ORDER_MANAGEMENT",
                            "Order processing latency exceeded",
                            order_id=order_id,
                            client_id=client,
                            latency_ms=latency
                        )

                    # Insert order into SQLite
                    conn.execute("""
                        INSERT INTO orders
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        order_id,
                        client,
                        symbol,
                        side,
                        quantity,
                        price,
                        status,
                        reject_reason,
                        latency,
                        timestamp
                    ))

                    # Generate trades for filled orders
                    if status == "FILLED":

                        trade_count += 1
                        booking_status = "BOOKED"

                        # Scenario 5: Trade booking failure
                        if (
                            incident_window
                            and client == "CLIENT_DELTA"
                            and random.random() < 0.25
                        ):
                            booking_status = "FAILED"
                            booking_failures += 1

                            write_log(
                                log_file,
                                timestamp,
                                "ERROR",
                                "TRADE_BOOKING",
                                "Trade booking validation failed",
                                order_id=order_id,
                                client_id=client,
                                error_code="ACCOUNT_MAPPING_MISSING"
                            )

                        conn.execute("""
                            INSERT INTO trades
                            VALUES (?, ?, ?, ?, ?, ?)
                        """, (
                            f"TRD-{trade_count:06d}",
                            order_id,
                            quantity,
                            price,
                            booking_status,
                            timestamp
                        ))

                        write_log(
                            log_file,
                            timestamp,
                            "INFO",
                            "ORDER_MANAGEMENT",
                            "Order filled",
                            order_id=order_id,
                            client_id=client,
                            symbol=symbol,
                            latency_ms=latency
                        )

                write_log(
                    log_file,
                    now.isoformat(),
                    "ERROR",
                    "FIX_GATEWAY",
                    "Heartbeat timeout detected",
                    session_id="FIX-005",
                    client_id="CLIENT_OMEGA",
                    status="DISCONNECTED"
                )

    finally:
        conn.close()

    print("\n--- OpsPilot AI Simulation Summary ---")
    print(f"Total orders       : {TOTAL_ORDERS}")
    print(f"Total trades       : {trade_count}")
    print(f"Rejected orders    : {rejected_count}")
    print(f"Database errors    : {database_errors}")
    print(f"Latency issues     : {latency_issues}")
    print(f"Booking failures   : {booking_failures}")
    print(f"FIX sessions       : {len(CLIENTS)}")
    print(f"Log file           : {LOG_FILE}")
    print("\nSimulation completed successfully.")


if __name__ == "__main__":
    generate_trading_data()
