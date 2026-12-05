
from pathlib import Path
from tempfile import TemporaryDirectory

import investigation_store as store

from remediation_engine import (
    execute_recovery,
    get_recovery,
    validate_simulated_state,
    RECOVERY_SCENARIOS
)


def expect_blocked(function, label):

    try:

        function()

    except ValueError as error:

        print(f"PASS: {label}")
        print(f"  {error}")

    else:

        raise AssertionError(
            f"FAIL: {label}"
        )


def create_completed_investigation():

    investigation_id = store.start_investigation(
        "INC-002"
    )

    store.complete_investigation(
        investigation_id,
        {
            "report": "Synthetic test report"
        }
    )

    return investigation_id


def run_tests():

    original_path = store.DB_PATH

    try:

        with TemporaryDirectory() as directory:

            store.DB_PATH = (
                Path(directory) / "test.db"
            )

            store.initialize_store()

            investigation_id = (
                create_completed_investigation()
            )

            expect_blocked(
                lambda: execute_recovery(
                    investigation_id,
                    "Test Operator",
                    True
                ),
                "Unapproved recovery blocked"
            )

            store.review_investigation(
                investigation_id,
                "Approved",
                "Test Reviewer",
                "Approved synthetic recovery"
            )

            expect_blocked(
                lambda: execute_recovery(
                    investigation_id,
                    "Test Operator",
                    False
                ),
                "Unconfirmed recovery blocked"
            )

            result = execute_recovery(
                investigation_id,
                "Test Operator",
                True
            )

            assert result["validation"]["passed"]

            assert result["simulation_only"]

            assert not result[
                "production_changes_executed"
            ]

            assert not result[
                "historical_records_modified"
            ]

            print(
                "PASS: Approved recovery simulation"
            )

            assert get_recovery(
                investigation_id
            ) == result

            print(
                "PASS: Recovery result persisted"
            )

            expect_blocked(
                lambda: execute_recovery(
                    investigation_id,
                    "Test Operator",
                    True
                ),
                "Duplicate recovery blocked"
            )

            rejected_id = (
                create_completed_investigation()
            )

            store.review_investigation(
                rejected_id,
                "Rejected",
                "Test Reviewer",
                "Recovery not approved"
            )

            expect_blocked(
                lambda: execute_recovery(
                    rejected_id,
                    "Test Operator",
                    True
                ),
                "Rejected recovery blocked"
            )

            for incident_id, scenario in (
                RECOVERY_SCENARIOS.items()
            ):

                before = validate_simulated_state(
                    incident_id,
                    scenario["before"]
                )

                after = validate_simulated_state(
                    incident_id,
                    scenario["after"]
                )

                assert not before["passed"]
                assert after["passed"]

                print(
                    f"PASS: {incident_id} "
                    "before/after validation"
                )

            events = store.get_audit_events(
                investigation_id
            )

            event_types = [
                event["event_type"]
                for event in events
            ]

            assert "recovery_started" in event_types
            assert "recovery_completed" in event_types

            print(
                "PASS: Recovery audit events persisted"
            )

    finally:

        store.DB_PATH = original_path

    print(
        "\nAll recovery validation tests passed."
    )


if __name__ == "__main__":
    run_tests()
