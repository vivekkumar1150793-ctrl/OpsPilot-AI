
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


# Functions the AI is permitted to execute

TOOL_FUNCTIONS = {
    "get_incident_details": get_incident_details,
    "get_order_summary": get_order_summary,
    "get_rejection_summary": get_rejection_summary,
    "get_database_failures": get_database_failures,
    "get_fix_sessions": get_fix_sessions,
    "get_latency_summary": get_latency_summary,
    "get_booking_failures": get_booking_failures,
    "search_logs": search_logs
}


def define_tool(name, description, properties=None):
    """Build an OpenAI function tool definition."""

    properties = properties or {}

    return {
        "type": "function",
        "name": name,
        "description": description,
        "strict": True,
        "parameters": {
            "type": "object",
            "properties": properties,
            "required": list(properties.keys()),
            "additionalProperties": False
        }
    }


TOOL_DEFINITIONS = [

    define_tool(
        "get_incident_details",
        "Retrieve the details of a production incident.",
        {
            "incident_id": {
                "type": "string",
                "description": "Incident identifier."
            }
        }
    ),

    define_tool(
        "get_order_summary",
        "Retrieve overall order counts, failure rates "
        "and average processing latency."
    ),

    define_tool(
        "get_rejection_summary",
        "Investigate rejected orders grouped by client "
        "and rejection reason, including timestamps."
    ),

    define_tool(
        "get_database_failures",
        "Investigate database connection pool timeouts."
    ),

    define_tool(
        "get_fix_sessions",
        "Retrieve FIX session connectivity, heartbeat "
        "and sequence number information."
    ),

    define_tool(
        "get_latency_summary",
        "Investigate order processing latency by client."
    ),

    define_tool(
        "get_booking_failures",
        "Investigate failed trade bookings and "
        "affected synthetic trade notional."
    ),

    define_tool(
        "search_logs",
        "Search structured application logs for errors, "
        "configuration changes and operational evidence.",
        {
            "service": {
    "type": "string",
    "enum": [
        "",
        "FIX_GATEWAY",
        "ORDER_MANAGEMENT",
        "TRADE_BOOKING"
    ],
    "description": (
        "Application service. Use an empty string "
        "to search across all services."
    )
},
            "level": {
                "type": "string",
                "enum": ["", "INFO", "WARN", "ERROR"]
            },
            "keyword": {
                "type": "string",
                "description": "Search keyword or empty string."
            },
            "client_id": {
                "type": "string",
                "description": "Client ID or empty string."
            },
            "limit": {
    "type": "integer",
    "description": (
        "Number of sample logs to retrieve. "
        "Use 3 to 5 for initial investigation. "
        "Maximum 15."
    )
}
        }
    )
]
