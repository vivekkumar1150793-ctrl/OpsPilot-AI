
import time
import json

import pandas as pd
import plotly.express as px
import streamlit as st

from recovery_ui import show_recovery_panel
from database import get_connection
from detector import detect_incidents
from cost_tracker import estimate_llm_cost

from agents.investigation_agent import (
    investigate_incident
)

from tools.rag_tools import load_documents

from investigation_store import (
    initialize_store,
    start_investigation,
    record_event,
    complete_investigation,
    fail_investigation,
    get_investigation,
    list_investigations,
    get_audit_events,
    review_investigation
)


# ============================================================
# APPLICATION CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="OpsPilot AI",
    page_icon="🛡️",
    layout="wide"
)

initialize_store()


# ============================================================
# DATABASE HELPERS
# ============================================================

def query_database(query):

    conn = get_connection()

    try:
        return pd.read_sql_query(query, conn)
    finally:
        conn.close()


def table(data):

    st.dataframe(
        data,
        width="stretch",
        hide_index=True
    )


# ============================================================
# SIDEBAR
# ============================================================

st.sidebar.title("🛡️ OpsPilot AI")

st.sidebar.caption(
    "Agentic Production Intelligence"
)

st.sidebar.success(
    "Local database available"
)

page = st.sidebar.radio(
    "Navigation",
    [
        "Operations Overview",
        "Incident Management",
        "Trading Analytics",
        "AI Investigation",
        "Investigation History",
        "Knowledge Library"
    ]
)

st.sidebar.divider()

if st.sidebar.button(
    "Run Incident Detection",
    width="stretch"
):

    detected = detect_incidents()

    st.sidebar.success(
        f"{len(detected)} rule breaches detected"
    )

st.sidebar.info(
    "Synthetic Trading Environment"
)

st.sidebar.caption(
    "Version 0.4 | Agentic AI + RAG"
)

st.sidebar.caption(
    "Read-only diagnostics | Human review"
)


# ============================================================
# LOAD TRADING DATA
# ============================================================

orders = query_database(
    "SELECT * FROM orders"
)

trades = query_database(
    "SELECT * FROM trades"
)

sessions = query_database(
    "SELECT * FROM fix_sessions"
)

incidents = query_database(
    "SELECT * FROM incidents ORDER BY incident_id"
)

active_incidents = incidents[
    incidents["status"] != "Resolved"
]

rejected_orders = len(
    orders[orders["status"] == "REJECTED"]
)

reject_rate = (
    rejected_orders / len(orders) * 100
    if len(orders) else 0
)


# ============================================================
# INVESTIGATION RESULT COMPONENT
# ============================================================

def show_investigation(investigation_id):

    record = get_investigation(
        investigation_id
    )

    if not record:

        st.warning(
            "Investigation record not found."
        )

        return

    st.subheader(investigation_id)

    st.caption(
        f'Incident: {record["incident_id"]} | '
        f'Status: {record["status"]} | '
        f'Approval: {record["approval_status"]}'
    )

    result = record["result"]

    if not result:

        if record["error"]:
            st.error(record["error"])
        else:
            st.info(
                "No completed report available."
            )

        st.json(
            get_audit_events(investigation_id)
        )

        return

    # Investigation statistics

    cols = st.columns(4)

    cols[0].metric(
        "AI Iterations",
        result["iterations"]
    )

    cols[1].metric(
        "LLM Tokens",
        f'{result["total_tokens"]:,}'
    )

    cols[2].metric(
        "Affected Clients",
        len(result["affected_clients"])
    )

    cols[3].metric(
        "Knowledge Sources",
        len(
            result.get(
                "knowledge_sources", []
            )
        )
    )
    cost = estimate_llm_cost(
        model=result["model"],
        input_tokens=result["input_tokens"],
        output_tokens=result["output_tokens"]
    )

    if cost is not None:

        cost_cols = st.columns(3)

        cost_cols[0].metric(
            "Input Tokens",
            f'{result["input_tokens"]:,}'
        )

        cost_cols[1].metric(
            "Output Tokens",
            f'{result["output_tokens"]:,}'
        )

        cost_cols[2].metric(
            "Estimated LLM Cost",
            f'${cost["total_cost_usd"]:.5f}'
        )

        st.caption(
            "Estimated USD cost at configured standard "
            "model rates. Excludes embeddings, caching "
            "discounts and other API charges."
        )

    else:

        st.info(
            "Cost estimate unavailable for this model."
        )





    started = pd.Timestamp(
        record["started_at"]
    )

    completed = pd.Timestamp(
        record["completed_at"]
    )

    duration = (
        completed - started
    ).total_seconds()

    st.caption(
        f'Model: {result["model"]} | '
        f'Duration: {duration:.1f} seconds | '
        "Token count excludes embedding calls"
    )

    # Investigation detail tabs

    report_tab, evidence_tab, knowledge_tab, audit_tab = (
        st.tabs([
            "RCA Report",
            "Diagnostic Evidence",
            "Retrieved Knowledge",
            "Audit Trail"
        ])
    )

    with report_tab:

        st.markdown(result["report"])

        st.download_button(
            "Download RCA Report",
            data=result["report"],
            file_name=(
                f"{investigation_id}_RCA.md"
            ),
            mime="text/markdown",
            key=f"report_{investigation_id}"
        )

    with evidence_tab:

        evidence = [
            event
            for event in result["trace"]
            if event["type"] == "tool_result"
        ]

        st.write(
            f"{len(evidence)} diagnostic results"
        )

        for event in evidence:

            label = (
                f'{event["evidence_id"]} | '
                f'{event["tool"]}'
            )

            with st.expander(label):

                st.caption(
                    event["timestamp"]
                )

                st.json(
                    event["result"]
                )

    with knowledge_tab:

        sources = result.get(
            "knowledge_sources", []
        )

        if not sources:

            st.warning(
                "No knowledge sources retrieved."
            )

        for source in sources:

            label = (
                f'{source["document_id"]} | '
                f'{source["similarity_score"]:.4f}'
            )

            with st.expander(label):

                st.write(
                    "Source:",
                    source["source"]
                )

                st.write(
                    "Category:",
                    source["category"]
                )

                # Display the actual document snapshot
                # returned during the investigation.

                document = None

                for event in result["trace"]:

                    if (
                        event["type"] == "tool_result"
                        and event["tool"]
                        == "search_knowledge_base"
                    ):

                        for item in event[
                            "result"
                        ].get("results", []):

                            if (
                                item["document_id"]
                                == source["document_id"]
                            ):

                                document = item

                if document:

                    st.markdown(
                        document["content"]
                    )

        st.caption(
            "Historical knowledge is guidance, "
            "not proof of the current root cause."
        )

    with audit_tab:

        events = get_audit_events(
            investigation_id
        )

        for event in events:

            label = (
                f'{event["event_id"]} | '
                f'{event["event_type"]}'
            )

            with st.expander(label):

                st.caption(
                    event["timestamp"]
                )

                st.json(
                    event["details"]
                )

        st.download_button(
            "Download Audit Trail",
            data=json.dumps(
                events,
                indent=2,
                default=str
            ),
            file_name=(
                f"{investigation_id}_audit.json"
            ),
            mime="application/json",
            key=f"audit_{investigation_id}"
        )

    # Human approval section

    st.divider()

    st.header("Human Review & Approval")

    st.info(
        "Approval records a decision about the "
        "proposed recovery plan. It does not execute "
        "remediation or modify trading records."
    )

    approval = record["approval_status"]

    if approval == "Pending":

        with st.form(
            key=f"review_{investigation_id}"
        ):

            reviewer = st.text_input(
                "Reviewer name"
            )

            notes = st.text_area(
                "Review notes and justification"
            )

            decision = st.radio(
                "Review decision",
                ["Approved", "Rejected"],
                horizontal=True
            )

            submitted = st.form_submit_button(
                "Record Review Decision",
                type="primary"
            )

            if submitted:

                try:

                    review_investigation(
                        investigation_id,
                        decision,
                        reviewer,
                        notes
                    )

                except ValueError as error:

                    st.error(str(error))

                else:

                    st.rerun()

    else:

        if approval == "Approved":

            st.success(
                "Recovery plan approved."
            )

        elif approval == "Rejected":

            st.error(
                "Recovery plan rejected."
            )

        st.write(
            "Reviewed by:",
            record["reviewed_by"]
        )

        st.write(
            "Reviewed at:",
            record["reviewed_at"]
        )

        st.write(
            "Review notes:",
            record["review_notes"]
        )

        st.caption(
            "No actual production remediation has been executed."
        )

    show_recovery_panel(record)




# ============================================================
# PAGE 1: OPERATIONS OVERVIEW
# ============================================================

if page == "Operations Overview":

    st.title("Operations Overview")

    st.caption(
        "Electronic Trading Operations Command Centre"
    )

    cols = st.columns(4)

    cols[0].metric(
        "Active Incidents",
        len(active_incidents)
    )

    cols[1].metric(
        "Critical Incidents",
        len(active_incidents[
            active_incidents["severity"]
            == "Critical"
        ])
    )

    cols[2].metric(
        "Orders Processed",
        f"{len(orders):,}"
    )

    cols[3].metric(
        "FIX Reject Rate",
        f"{reject_rate:.2f}%"
    )

    cols = st.columns(4)

    cols[0].metric(
        "Executed Trades",
        f"{len(trades):,}"
    )

    cols[1].metric(
        "Failed Orders",
        len(orders[
            orders["status"] == "FAILED"
        ])
    )

    cols[2].metric(
        "Failed Bookings",
        len(trades[
            trades["booking_status"] == "FAILED"
        ])
    )

    cols[3].metric(
        "Disconnected Sessions",
        len(sessions[
            sessions["status"] == "DISCONNECTED"
        ])
    )

    st.divider()

    left, right = st.columns(2)

    with left:

        st.subheader(
            "Order Status Distribution"
        )

        status_data = (
            orders["status"]
            .value_counts()
            .reset_index()
        )

        status_data.columns = [
            "Status", "Count"
        ]

        fig = px.pie(
            status_data,
            names="Status",
            values="Count",
            hole=0.55,
            color="Status",
            color_discrete_map={
                "FILLED": "#22c55e",
                "REJECTED": "#ef4444",
                "FAILED": "#f59e0b"
            }
        )

        st.plotly_chart(
            fig,
            width="stretch"
        )

    with right:

        st.subheader(
            "Order Failure Reasons"
        )

        errors = (
            orders["reject_reason"]
            .dropna()
            .value_counts()
            .reset_index()
        )

        errors.columns = [
            "Reason", "Count"
        ]

        fig = px.bar(
            errors,
            x="Count",
            y="Reason",
            orientation="h"
        )

        st.plotly_chart(
            fig,
            width="stretch"
        )

    st.subheader(
        "Active Production Incidents"
    )

    table(active_incidents)

    st.subheader(
        "AI Investigation Activity"
    )

    history = list_investigations()

    cols = st.columns(3)

    cols[0].metric(
        "Investigations",
        len(history)
    )

    cols[1].metric(
        "Completed",
        sum(
            item["status"] == "Completed"
            for item in history
        )
    )

    cols[2].metric(
        "Approved Plans",
        sum(
            item["approval_status"] == "Approved"
            for item in history
        )
    )


# ============================================================
# PAGE 2: INCIDENT MANAGEMENT
# ============================================================

elif page == "Incident Management":

    st.title("Incident Management")

    severity = st.selectbox(
        "Filter by severity",
        ["All", "Critical", "High", "Medium"]
    )

    filtered = incidents

    if severity != "All":

        filtered = incidents[
            incidents["severity"] == severity
        ]

    table(filtered)

    if not filtered.empty:

        selected = st.selectbox(
            "Select Incident",
            filtered["incident_id"]
        )

        incident = filtered[
            filtered["incident_id"] == selected
        ].iloc[0]

        st.subheader(incident["title"])

        st.write(
            "Service:", incident["service"]
        )

        st.write(
            "Severity:", incident["severity"]
        )

        st.write(
            "Status:", incident["status"]
        )

        st.warning(
            incident["description"]
        )

        st.subheader(
            "Previous Investigations"
        )

        history = list_investigations(
            selected
        )

        if history:

            table(pd.DataFrame(history))

        else:

            st.info(
                "No saved investigations."
            )


# ============================================================
# PAGE 3: TRADING ANALYTICS
# ============================================================

elif page == "Trading Analytics":

    st.title("Trading Analytics")

    st.subheader("FIX Session Status")

    table(sessions)

    st.subheader(
        "Order Processing Latency"
    )

    latency = orders.copy()

    latency["minute"] = pd.to_datetime(
        latency["created_at"],
        utc=True
    ).dt.floor("min")

    summary = (
        latency
        .groupby("minute")["latency_ms"]
        .agg(
            average_latency="mean",
            p95_latency=lambda x: x.quantile(.95),
            p99_latency=lambda x: x.quantile(.99)
        )
        .reset_index()
    )

    fig = px.line(
        summary,
        x="minute",
        y=[
            "average_latency",
            "p95_latency",
            "p99_latency"
        ],
        labels={
            "value": "Latency (ms)",
            "minute": "Time (UTC)",
            "variable": "Metric"
        }
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )

    st.subheader("Order Records")

    client = st.selectbox(
        "Filter by client",
        ["All"] + sorted(
            orders["client_id"].unique().tolist()
        )
    )

    filtered = orders

    if client != "All":

        filtered = orders[
            orders["client_id"] == client
        ]

    table(filtered.tail(500))


# ============================================================
# PAGE 4: AI INVESTIGATION
# ============================================================

elif page == "AI Investigation":

    st.title("AI Incident Investigation")

    st.caption(
        "Autonomous diagnostics | RAG | Evidence-based RCA"
    )

    if active_incidents.empty:

        st.info("No active incidents.")

    else:

        selected = st.selectbox(
            "Select incident",
            active_incidents["incident_id"]
        )

        incident = active_incidents[
            active_incidents["incident_id"] == selected
        ].iloc[0]

        st.subheader(incident["title"])

        st.write(
            "Severity:", incident["severity"]
        )

        st.warning(
            incident["description"]
        )

        if st.button(
            "Start AI Investigation",
            type="primary",
            width="stretch"
        ):

            investigation_id = (
                start_investigation(selected)
            )

            st.session_state[
                "latest_investigation"
            ] = investigation_id

            started = time.monotonic()

            with st.status(
                "AI investigation in progress...",
                expanded=True
            ) as status:

                def on_event(event):

                    record_event(
                        investigation_id,
                        event
                    )

                    if event["type"] == "iteration":

                        st.write(
                            f'AI iteration '
                            f'{event["iteration"]}'
                        )

                    elif event["type"] == "tool_call":

                        st.write(
                            f'Calling: {event["tool"]}'
                        )

                    elif event["type"] == "tool_result":

                        st.write(
                            f'Evidence collected: '
                            f'{event["evidence_id"]}'
                        )

                try:

                    result = investigate_incident(
                        selected,
                        on_event=on_event
                    )

                    complete_investigation(
                        investigation_id,
                        result
                    )

                    elapsed = (
                        time.monotonic() - started
                    )

                    status.update(
                        label=(
                            "Investigation completed "
                            f"in {elapsed:.1f} seconds"
                        ),
                        state="complete",
                        expanded=False
                    )

                except Exception as error:

                    fail_investigation(
                        investigation_id,
                        error
                    )

                    status.update(
                        label="Investigation failed",
                        state="error"
                    )

                    st.error(
                        str(error)
                    )

        history = list_investigations(
            selected
        )

        if history:

            ids = [
                item["investigation_id"]
                for item in history
            ]

            latest = st.session_state.get(
                "latest_investigation"
            )

            index = (
                ids.index(latest)
                if latest in ids
                else 0
            )

            chosen = st.selectbox(
                "View investigation",
                ids,
                index=index,
                key=f"history_{selected}"
            )

            show_investigation(chosen)


# ============================================================
# PAGE 5: INVESTIGATION HISTORY
# ============================================================

elif page == "Investigation History":

    st.title("Investigation History")

    history = list_investigations()

    if not history:

        st.info(
            "No investigations recorded yet."
        )

    else:

        table(pd.DataFrame(history))

        selected = st.selectbox(
            "Review investigation",
            [
                item["investigation_id"]
                for item in history
            ]
        )

        show_investigation(selected)


# ============================================================
# PAGE 6: KNOWLEDGE LIBRARY
# ============================================================

elif page == "Knowledge Library":

    st.title("Operational Knowledge Library")

    st.caption(
        "Synthetic runbooks and historical incidents"
    )

    documents = load_documents()

    cols = st.columns(3)

    cols[0].metric(
        "Total Documents",
        len(documents)
    )

    cols[1].metric(
        "Runbooks",
        sum(
            doc["category"] == "runbooks"
            for doc in documents
        )
    )

    cols[2].metric(
        "Historical Incidents",
        sum(
            doc["category"]
            == "historical_incidents"
            for doc in documents
        )
    )

    category = st.selectbox(
        "Document category",
        [
            "All",
            "runbooks",
            "historical_incidents"
        ]
    )

    for document in documents:

        if (
            category != "All"
            and document["category"] != category
        ):
            continue

        with st.expander(
            document["document_id"]
        ):

            st.caption(
                document["source"]
            )

            st.markdown(
                document["content"]
            )


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "OpsPilot AI v0.3 | Agentic AI + RAG | "
    "Synthetic Data | Human-in-the-Loop | "
    "Read-only Investigation"
)
