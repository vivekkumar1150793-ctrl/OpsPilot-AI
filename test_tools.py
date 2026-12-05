
import json

from tools.sql_tools import (
    get_incident_details,
    get_order_summary,
    get_rejection_summary,
    get_database_failures,
    get_fix_sessions,
    get_latency_summary,
    get_booking_failures
)

from tools.log_tools import search_logs


def display_result(title, result):

    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)

    print(
        json.dumps(
            result,
            indent=2,
            default=str
        )
    )


def run_tests():

    display_result(
        "TEST 1: Incident Details",
        get_incident_details("INC-001")
    )

    display_result(
        "TEST 2: Order Summary",
        get_order_summary()
    )

    display_result(
        "TEST 3: Rejection Summary",
        get_rejection_summary()
    )

    display_result(
        "TEST 4: Database Failures",
        get_database_failures()
    )

    display_result(
        "TEST 5: FIX Sessions",
        get_fix_sessions()
    )

    display_result(
        "TEST 6: Latency Summary",
        get_latency_summary()
    )

    display_result(
        "TEST 7: Booking Failures",
        get_booking_failures()
    )

    display_result(
        "TEST 8: Log Search",
        search_logs(
            service="FIX_GATEWAY",
            level="ERROR",
            client_id="CLIENT_ALPHA",
            limit=3
        )
    )

    display_result(
        "TEST 9: Configuration Change Search",
        search_logs(
            keyword="CHG-SIM-001",
            limit=3
        )
    )

    print("\nDiagnostic tool checks completed.")


if __name__ == "__main__":
    run_tests()
