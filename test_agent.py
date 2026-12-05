
import sys

from agents.investigation_agent import (
    investigate_incident
)


def display_event(event):

    if event["type"] == "iteration":

        print(
            f'\n--- Investigation iteration '
            f'{event["iteration"]} ---',
            flush=True
        )

    elif event["type"] == "tool_call":

        print(
            f'Calling tool: {event["tool"]}',
            flush=True
        )

        print(
            f'Arguments: {event["arguments"]}',
            flush=True
        )

    elif event["type"] == "tool_result":

        print(
            f'Evidence collected: '
            f'{event["evidence_id"]}',
            flush=True
        )


if __name__ == "__main__":

    incident_id = (
        sys.argv[1]
        if len(sys.argv) > 1
        else "INC-001"
    )

    print("=" * 60)
    print("OpsPilot AI Autonomous Investigation")
    print(f"Incident: {incident_id}")
    print("=" * 60)

    try:

        result = investigate_incident(
            incident_id,
            on_event=display_event
        )

        print("\n" + "=" * 60)
        print("FINAL INVESTIGATION REPORT")
        print("=" * 60)

        print(result["report"])

        print("\n--- Investigation Statistics ---")

        print(f'Model: {result["model"]}')
        print(f'Iterations: {result["iterations"]}')
        print(f'Input tokens: {result["input_tokens"]}')
        print(f'Output tokens: {result["output_tokens"]}')
        print(f'Total tokens: {result["total_tokens"]}')

        print("\nInvestigation completed successfully.")

    except Exception as error:

        print(
            f"Investigation failed: "
            f"{type(error).__name__}"
        )

        print(error)
        sys.exit(1)
