import json
from pathlib import Path
import tempfile

from fastapi.testclient import TestClient

from appointment_assistant.api import create_app


def send(client: TestClient, scenario: dict, conversation_id: str, message: str) -> None:
    response = client.post(
        "/chat",
        json={"conversation_id": conversation_id, "message": message},
    )
    scenario["steps"].append(
        {
            "input": message,
            "http_status": response.status_code,
            "output": response.json(),
        }
    )


def main() -> None:
    evidence: dict = {
        "execution_method": (
            "Actual POST /chat requests to the FastAPI application using "
            "Starlette TestClient and a temporary SQLite database."
        ),
        "scenarios": [],
        "negative_tests": [],
    }

    with tempfile.TemporaryDirectory() as directory:
        database = Path(directory) / "scenario-evidence.sqlite3"
        client = TestClient(create_app(database))
        try:
            booking = {
                "id": "UC01",
                "purpose": "Book a fully specified available appointment.",
                "steps": [],
            }
            send(
                client,
                booking,
                "uc01",
                "Book a consultation on 2027-01-05 at 10:00",
            )
            send(client, booking, "uc01", "yes")
            evidence["scenarios"].append(booking)

            memory = {
                "id": "UC04",
                "purpose": "Recall a confirmed booking from persistent history.",
                "steps": [],
            }
            send(client, memory, "uc01", "What did I book?")
            evidence["scenarios"].append(memory)

            client.close()
            client = TestClient(create_app(database))
            slot_filling = {
                "id": "UC02",
                "purpose": "Retain slots across several turns and an app-instance recreation.",
                "steps": [],
            }
            send(client, slot_filling, "uc02", "I need a haircut")
            send(client, slot_filling, "uc02", "2027-01-06")
            send(client, slot_filling, "uc02", "11:00")
            send(client, slot_filling, "uc02", "yes")
            evidence["scenarios"].append(slot_filling)

            unavailable = {
                "id": "UC03",
                "purpose": "Reject a weekend slot and offer alternatives.",
                "steps": [],
            }
            send(
                client,
                unavailable,
                "uc03",
                "Book a check-up on 2027-01-10 at 10:00",
            )
            evidence["scenarios"].append(unavailable)

            cancellation = {
                "id": "UC05",
                "purpose": "Decline a proposed booking without creating a record.",
                "steps": [],
            }
            send(
                client,
                cancellation,
                "uc05",
                "Book a consultation on 2027-01-12 at 14:30",
            )
            send(client, cancellation, "uc05", "no")
            evidence["scenarios"].append(cancellation)

            changed_time = {
                "id": "UC06",
                "purpose": "Replace a pending time and confirm only the revised slot.",
                "steps": [],
            }
            send(
                client,
                changed_time,
                "uc06",
                "Book a consultation on 2027-01-13 at 10:00",
            )
            send(
                client,
                changed_time,
                "uc06",
                "Actually, 11:00 works better",
            )
            send(client, changed_time, "uc06", "yes")
            evidence["scenarios"].append(changed_time)

            reset = {
                "id": "UC07",
                "purpose": "Clear a pending booking when the user starts over.",
                "steps": [],
            }
            send(
                client,
                reset,
                "uc07",
                "Book a haircut on 2027-01-15 at 10:00",
            )
            send(client, reset, "uc07", "start over")
            evidence["scenarios"].append(reset)

            invalid_date = {
                "id": "NEG01",
                "purpose": "Reject a date that is not a valid calendar date.",
                "steps": [],
            }
            send(
                client,
                invalid_date,
                "neg01",
                "Book a consultation on 2027-02-30 at 10:00",
            )
            evidence["negative_tests"].append(invalid_date)

            unsupported_service = {
                "id": "NEG02",
                "purpose": "Do not book a service outside the supported catalogue.",
                "steps": [],
            }
            send(
                client,
                unsupported_service,
                "neg02",
                "Book a massage on 2027-01-05 at 10:00",
            )
            evidence["negative_tests"].append(unsupported_service)
        finally:
            client.close()

    output = Path("evidence") / "phase1_execution_evidence.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote actual application responses to {output}")


if __name__ == "__main__":
    main()
