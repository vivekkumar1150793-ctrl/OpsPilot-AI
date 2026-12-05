
from agents.tool_registry import (
    TOOL_FUNCTIONS,
    TOOL_DEFINITIONS
)


# Define diagnostic policies for each incident type.
# Client identities are discovered from SQL results.

INCIDENT_POLICIES = {
    "INC-001": {
        "service": "FIX_GATEWAY",
        "primary_tool": "get_rejection_summary",
        "failure_code": "TARGET_COMP_ID_MISMATCH",
        "allowed_tools": [
            "get_rejection_summary",
            "get_fix_sessions"
        ]
    },
    "INC-002": {
        "service": "ORDER_MANAGEMENT",
        "primary_tool": "get_database_failures",
        "allowed_tools": [
            "get_database_failures"
        ]
    },
    "INC-003": {
        "service": "FIX_GATEWAY",
        "primary_tool": "get_rejection_summary",
        "failure_code": "FIX_SESSION_DISCONNECTED",
        "allowed_tools": [
            "get_rejection_summary",
            "get_fix_sessions"
        ]
    },
    "INC-004": {
        "service": "ORDER_MANAGEMENT",
        "primary_tool": "get_latency_summary",
        "allowed_tools": [
            "get_latency_summary"
        ]
    },
    "INC-005": {
        "service": "TRADE_BOOKING",
        "primary_tool": "get_booking_failures",
        "allowed_tools": [
            "get_booking_failures"
        ]
    }
}


class IncidentScope:

    def __init__(self, incident_id):

        if incident_id not in INCIDENT_POLICIES:
            raise ValueError(
                "No diagnostic policy for this incident."
            )

        self.incident_id = incident_id
        self.policy = INCIDENT_POLICIES[incident_id]

        self.allowed_tools = set(
            self.policy["allowed_tools"]
        )

        self.allowed_tools.update([
            "get_incident_details",
            "search_logs"
        ])

        self.clients = self.discover_affected_clients()

    def discover_affected_clients(self):

        tool = self.policy["primary_tool"]
        rows = TOOL_FUNCTIONS[tool]()

        failure_code = self.policy.get("failure_code")

        if failure_code:

            rows = [
                row for row in rows
                if row.get("reject_reason") == failure_code
            ]

        if tool == "get_latency_summary":

            rows = [
                row for row in rows
                if row["high_latency_orders"] > 0
            ]

        return sorted({
            row["client_id"]
            for row in rows
            if row.get("client_id")
        })

    def get_tool_definitions(self):

        return [
            definition
            for definition in TOOL_DEFINITIONS
            if definition["name"] in self.allowed_tools
        ]

    def execute(self, tool_name, arguments):

        if tool_name not in self.allowed_tools:

            raise ValueError(
                f"Tool outside incident scope: {tool_name}"
            )

        if tool_name == "get_incident_details":

            if arguments.get("incident_id") != self.incident_id:

                raise ValueError(
                    "Only the assigned incident is permitted."
                )

            return TOOL_FUNCTIONS[tool_name](**arguments)

        if tool_name == "search_logs":

            return self.search_scoped_logs(arguments)

        rows = TOOL_FUNCTIONS[tool_name](**arguments)

        scoped_rows = []

        for row in rows:

            client = row.get(
                "client_id",
                row.get("sender_comp_id")
            )

            if client not in self.clients:
                continue

            if tool_name == "get_rejection_summary":

                if (
                    row.get("reject_reason")
                    != self.policy.get("failure_code")
                ):
                    continue

            scoped_rows.append(row)

        return scoped_rows

    def search_scoped_logs(self, arguments):

        if not self.clients:

            return {
                "error": "No affected clients discovered."
            }

        arguments = dict(arguments)

        requested_client = arguments.get("client_id", "")

        if (
            requested_client
            and requested_client not in self.clients
        ):

            return {
                "error": "Client outside incident scope.",
                "allowed_clients": self.clients
            }

        clients = (
            [requested_client]
            if requested_client
            else self.clients
        )

        # Override the service with the incident's
        # permitted application service.

        arguments["service"] = self.policy["service"]

        results = []

        for client in clients:

            arguments["client_id"] = client

            result = TOOL_FUNCTIONS["search_logs"](
                **arguments
            )

            results.append(result)

        return {
            "incident_id": self.incident_id,
            "scoped_clients": clients,
            "results": results
        }
