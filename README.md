# Appointment Booking Dialogue Assistant

Phase I implementation for project P16. The assistant collects a service, date, and time over one or more turns, checks a deterministic mock availability tool, and records confirmed bookings and conversation state in SQLite.

## Phase I scope

- L1-L3: goal-directed slot-filling dialogue, controlled response rules, and a small API/orchestrator/store architecture.
- L4: validated mock availability function called by the conversation workflow.
- L5: SQLite-backed conversation state and booking history, retained across requests and app instances.
- A `start over` / `restart booking` control clears a pending request without creating a booking.
- Synthetic data only. No external LLM, account, or live booking system is used.
- Phase II transactional cancellation/rollback is not implemented in Phase I.

## Requirements and run

Python 3.12 or newer is recommended.

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
py -m uvicorn appointment_assistant.api:app --reload
```

Open `http://127.0.0.1:8000/docs` to try the API. Send `POST /chat` with a stable conversation ID and a message, for example:

```json
{
  "conversation_id": "demo-1",
  "message": "Book a consultation on 2027-01-05 at 10:00"
}
```

The assistant asks for missing details, offers an available slot for confirmation, and only creates the booking after a `yes` reply. Dates use `YYYY-MM-DD`; times accept 24-hour or AM/PM notation. The synthetic availability calendar is Monday-Friday, 09:00-17:00, in 30-minute slots.

By default, the SQLite database is `data/appointments.sqlite3`. Set `APPOINTMENT_DB_PATH` to use another file.

## Tests

```powershell
py -m unittest discover -s tests -v
py -m scripts.capture_scenarios
```

Tests use temporary SQLite databases and do not alter real appointment systems. The scenario command writes the actual API responses to `evidence/phase1_execution_evidence.json`.

## Limitations

The Phase I dialogue uses explicit rules, recognizes a small service catalogue, and requires ISO-format dates. Availability is synthetic and has no real-world timezone, staff, or service-duration integration. Unsupported services and invalid date/time formats are not booked.

## Team

| Member | BITS ID suffix | Role |
|---|---:|---|
| Shriyansh Dwivedi | 5167 | Group coordinator |
| Kamaraj S. | 5921 | Member |
| Prajapati Rutul | 5718 | Member |
| Ranjan Basak | 5709 | Member |

Individual implementation ownership, tests, cross-reviews, commit references, and demo timestamps must be filled in from work each member actually completes. This roster is not contribution evidence.

The starter implementation and documentation were prepared with AI assistance. The team must review and understand the work, add its own verifiable contributions, and complete the required individual AI-use disclosures.

Use [`docs/team_member_check-in.md`](docs/team_member_check-in.md) to collect each member's task, support needs, real test result, review, commit, and demo evidence.
Use [`docs/team_member_implementation_guide.md`](docs/team_member_implementation_guide.md) for code paths, prepared test/code changes, and member-specific commit steps.
