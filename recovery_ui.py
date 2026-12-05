
import json
import streamlit as st

from remediation_engine import (
    RECOVERY_SCENARIOS,
    execute_recovery,
    get_recovery
)


def show_recovery_panel(record):

    investigation_id = record["investigation_id"]

    incident_id = record["incident_id"]

    st.divider()

    st.header("Controlled Recovery")

    st.warning(
        "SIMULATION ONLY: No production commands, "
        "order replay, database changes or live "
        "infrastructure changes will be executed."
    )

    if record["status"] != "Completed":

        st.info(
            "Complete the investigation first."
        )

        return

    if record["approval_status"] != "Approved":

        st.info(
            "An approved investigation is required "
            "before simulated recovery."
        )

        return

    scenario = RECOVERY_SCENARIOS.get(
        incident_id
    )

    if not scenario:

        st.warning(
            "No recovery scenario available."
        )

        return

    recovery = get_recovery(
        investigation_id
    )

    if not recovery:

        st.subheader(
            scenario["action"]
        )

        st.write(
            "Affected client:",
            scenario["client"]
        )

        st.info(
            scenario["limitation"]
        )

        with st.expander(
            "Review proposed simulation"
        ):

            st.json({
                "before": scenario["before"],
                "simulated_after": scenario["after"]
            })

        with st.form(
            key=f"recovery_{investigation_id}"
        ):

            operator = st.text_input(
                "Recovery operator name"
            )

            confirmed = st.checkbox(
                "I have reviewed the predefined "
                "recovery scenario and authorise "
                "simulation only."
            )

            submitted = st.form_submit_button(
                "Execute Simulated Recovery",
                type="primary"
            )

            if submitted:

                try:

                    execute_recovery(
                        investigation_id,
                        operator,
                        confirmed
                    )

                except ValueError as error:

                    st.error(str(error))

                else:

                    st.rerun()

        return

    # --------------------------------------------------------
    # DISPLAY SAVED RECOVERY OUTCOME
    # --------------------------------------------------------

    if recovery["validation"]["passed"]:

        st.success(
            "Simulated recovery validation passed."
        )

    else:

        st.error(
            "Simulated recovery validation failed."
        )

    st.caption(
        f'Recovery ID: {recovery["recovery_id"]}'
    )

    st.write(
        "Action:",
        recovery["action"]
    )

    st.write(
        "Executed by:",
        recovery["executed_by"]
    )

    st.write(
        "Executed at:",
        recovery["executed_at"]
    )

    before, after = st.columns(2)

    with before:

        st.subheader(
            "Before Recovery"
        )

        st.json(
            recovery["before"]
        )

    with after:

        st.subheader(
            "Simulated After Recovery"
        )

        st.json(
            recovery["after"]
        )

    st.subheader(
        "Simulation Validation Checks"
    )

    for check, passed in recovery[
        "validation"
    ]["checks"].items():

        if passed:

            st.success(check)

        else:

            st.error(check)

    st.warning(
        recovery["limitation"]
    )

    st.caption(
        "Historical trading data remains unchanged. "
        "The original incident remains open. "
        "A passed simulation does not establish "
        "actual service restoration."
    )

    st.download_button(
        "Download Recovery Report",
        data=json.dumps(
            recovery,
            indent=2
        ),
        file_name=(
            f'{recovery["recovery_id"]}.json'
        ),
        mime="application/json",
        key=f"download_{investigation_id}"
    )
