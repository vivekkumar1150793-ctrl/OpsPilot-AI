
import json
import re

from database import BASE_DIR


LOG_FILE = BASE_DIR / "logs" / "trading.log"


def normalize(value):
    """Normalize service names and identifiers."""

    return re.sub(
        r"[^A-Z0-9]+",
        "_",
        str(value or "").strip().upper()
    ).strip("_")


def search_logs(
    service="",
    level="",
    keyword="",
    client_id="",
    limit=10
):
    """Search structured trading application logs."""

    if not LOG_FILE.exists():
        return {
            "error": "Trading log file not found."
        }

    limit = max(1, min(int(limit), 15))

    matched_logs = []
    malformed_entries = 0
    available_services = set()

    with LOG_FILE.open(
        "r", encoding="utf-8"
    ) as log_file:

        for line in log_file:

            try:
                entry = json.loads(line)

            except json.JSONDecodeError:
                malformed_entries += 1
                continue

            if not isinstance(entry, dict):
                malformed_entries += 1
                continue

            available_services.add(
                normalize(entry.get("service"))
            )

            if service and (
                normalize(entry.get("service"))
                != normalize(service)
            ):
                continue

            if level and (
                normalize(entry.get("level"))
                != normalize(level)
            ):
                continue

            if client_id and (
                normalize(entry.get("client_id"))
                != normalize(client_id)
            ):
                continue

            if keyword and (
                keyword.lower()
                not in json.dumps(entry).lower()
            ):
                continue

            matched_logs.append(entry)

    matched_logs.sort(
        key=lambda entry: entry.get(
            "timestamp", ""
        )
    )

    result = {
        "total_matches": len(matched_logs),
        "returned_entries": min(
            limit, len(matched_logs)
        ),
        "malformed_entries": malformed_entries,
        "available_services": sorted(
            available_services
        ),
        "filters": {
            "service": normalize(service),
            "level": normalize(level),
            "keyword": keyword,
            "client_id": normalize(client_id)
        },
        "first_matching_event": (
            matched_logs[0]["timestamp"]
            if matched_logs else None
        ),
        "last_matching_event": (
            matched_logs[-1]["timestamp"]
            if matched_logs else None
        ),
        "logs": matched_logs[:limit]
    }

    if not matched_logs:

        result["diagnostic_hint"] = (
            "No records matched these specific filters. "
            "This does not prove that relevant logs "
            "do not exist. Verify the service name, "
            "remove unnecessary filters, search other "
            "severity levels or use broader keywords."
        )

    return result
