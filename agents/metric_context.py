
"""
Deterministic incident metric definitions.

Prevents incorrect interpretation of counts,
thresholds, latency, timestamps and trade notional.
"""


INCIDENT_METRICS = {

    "INC-001": {

        "primary_metric": "Rejected order count",

        "unit": "orders",

        "detection_threshold": 50,

        "failure_code": "TARGET_COMP_ID_MISMATCH",

        "required_checks": [
            "Include configuration change ID if available.",
            "Distinguish expected and configured routing targets.",
            "A connected FIX session does not prove full health."
        ]
    },

    "INC-002": {

        "primary_metric": "Database timeout failure count",

        "unit": "orders",

        "detection_threshold": 20,

        "failure_code": "DB_POOL_TIMEOUT",

        "required_checks": [
            "Pool exhaustion is the immediate failure mechanism.",
            "Do not assume connection leaks without evidence.",
            "Connection counts in sampled logs do not establish "
            "continuous saturation."
        ]
    },

    "INC-003": {

        "primary_metric": "Disconnected FIX sessions",

        "unit": "sessions",

        "detection_threshold": 1,

        "secondary_metric": "Rejected order count",

        "secondary_metric_unit": "orders",

        "failure_code": "FIX_SESSION_DISCONNECTED",

        "required_checks": [
            "Compare first rejection timestamp with last heartbeat.",
            "Flag any apparent inconsistency between timestamps.",
            "Do not infer an exact disconnect time without evidence.",
            "Network or exchange failure remains a hypothesis "
            "unless independently confirmed."
        ]
    },

    "INC-004": {

        "primary_metric": "High-latency order count",

        "unit": "orders",

        "detection_threshold": 50,

        "per_order_latency_threshold_ms": 500,

        "required_checks": [
            "Observed incident count refers to affected orders.",
            "Detection threshold refers to order count.",
            "Never interpret these counts as milliseconds.",
            "Individual orders breach latency criteria "
            "when latency_ms exceeds 500.",
            "Do not confuse count threshold with latency threshold.",
            "Distinguish latency symptoms from underlying causes.",
            "Do not assume resource contention without evidence."
        ]
    },

    "INC-005": {

        "primary_metric": "Failed trade booking count",

        "unit": "bookings",

        "detection_threshold": 20,

        "failure_code": "ACCOUNT_MAPPING_MISSING",

        "notional_currency": "Not specified",

        "required_checks": [
            "Trade notional is not realised financial loss.",
            "Do not assign a currency unless evidence specifies it.",
            "Do not add a dollar or other currency symbol.",
            "Reconcile executions before booking recovery.",
            "Prevent duplicate booking."
        ]
    }
}


GENERAL_RULES = [

    "All incidents are based on historical synthetic data.",

    "Open incident status does not prove an ongoing failure.",

    "All incident timestamps must use UTC.",

    "Present timeline events in chronological order.",

    "Distinguish first observed failure from detection time.",

    "Separate confirmed facts from unverified hypotheses.",

    "Do not invent metrics or measurement units.",

    "Historical incidents are guidance, not proof.",

    "Do not infer financial losses without supporting evidence.",

    "Preserve exact counts from diagnostic evidence."
]


def get_metric_context(incident_id):

    if incident_id not in INCIDENT_METRICS:

        raise ValueError(
            f"Unsupported incident: {incident_id}"
        )

    return {

        "incident_id": incident_id,

        "metric_definitions": INCIDENT_METRICS[incident_id],

        "general_rules": GENERAL_RULES
    }


if __name__ == "__main__":

    import json

    for incident_id in INCIDENT_METRICS:

        print(
            json.dumps(
                get_metric_context(incident_id),
                indent=2
            )
        )

    print("\nMetric context validation completed.")
