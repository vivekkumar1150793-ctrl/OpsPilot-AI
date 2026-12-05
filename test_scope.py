
from agents.incident_scope import IncidentScope


scope = IncidentScope("INC-001")

print("\n--- Incident Scope Validation ---")

print("Incident:", scope.incident_id)
print("Affected clients:", scope.clients)
print("Allowed tools:", sorted(scope.allowed_tools))

assert scope.clients == ["CLIENT_ALPHA"]

print("\n--- Scoped SQL Results ---")

rejections = scope.execute(
    "get_rejection_summary",
    {}
)

print(rejections)

assert len(rejections) == 1

assert rejections[0]["rejected_orders"] == 738

print("\n--- Unauthorized Client Test ---")

blocked = scope.execute(
    "search_logs",
    {"client_id": "CLIENT_OMEGA"}
)

print(blocked)

assert "error" in blocked

print("\n--- Unauthorized Tool Test ---")

try:

    scope.execute("get_database_failures", {})

except ValueError:

    print("Unrelated tool successfully blocked.")

else:

    raise AssertionError(
        "Unrelated tool should have been blocked."
    )

print("\n--- Configuration Change Search ---")

changes = scope.execute(
    "search_logs",
    {
        "keyword": "configuration",
        "limit": 3
    }
)

print(changes)

assert any(
    log.get("change_id") == "CHG-SIM-001"
    for result in changes["results"]
    for log in result.get("logs", [])
)

print("\nAll scope validation tests passed.")
