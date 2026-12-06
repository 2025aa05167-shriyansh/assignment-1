# Team member code and commit guide

This guide labels concrete work separately for each member. The code and tests listed below are now prepared in the shared workspace and pass their tests. They are not yet individual contribution claims: each owner should review and understand their tagged change, adapt or extend it, run the tests, and commit only work they can explain using their own Git identity.

## Tagged code ownership map

| Task tag | Member | Prepared code | Member follow-up |
|---|---|---|---|
| `TASK-SD-API` | Shriyansh Dwivedi (coordinator) | API length validation test in `tests/test_assistant.py`; validation is defined in `appointment_assistant/api.py`. | Review the request bound and test, then adapt or extend it and commit only the owned change. |
| `TASK-KS-STORE` | Kamaraj S. | Duplicate date/time persistence test in `tests/test_assistant.py`; uniqueness is enforced by `appointment_assistant/store.py`. | Review the database constraint and test, then adapt or extend it and commit only the owned change. |
| `TASK-PR-TOOL` | Prajapati Rutul | Availability alternative ordering/limit test in `tests/test_assistant.py`; behavior is in `appointment_assistant/tools.py`. | Review the schedule and test, then adapt or extend it and commit only the owned change. |
| `TASK-RB-DIALOGUE` | Ranjan Basak | “Start over” dialogue behavior in `appointment_assistant/assistant.py` and its test in `tests/test_assistant.py`. | Review the state reset and test, then adapt or extend it and commit only the owned change. |

The task tags identify planned ownership only. They are not evidence that a member has completed or authored the prepared changes.

## Isolated local patches for team handoff

The `handoff` folder contains a clean ZIP snapshot plus one independent patch per member. These patches add separate follow-up work on top of the prepared project, so members can apply them on separate branches without competing edits to the same test file:

| Patch | Member | Follow-up change |
|---|---|---|
| `TASK-SD-API.patch` | Shriyansh Dwivedi | Test that a message at the 1,000-character API limit is accepted. |
| `TASK-KS-STORE.patch` | Kamaraj S. | Test that the SQLite store remains usable after a duplicate-slot rejection. |
| `TASK-PR-TOOL.patch` | Prajapati Rutul | Test that Friday closing-time alternatives skip the weekend. |
| `TASK-RB-DIALOGUE.patch` | Ranjan Basak | Add and test `start again` as a reset command. |

Use `handoff/README.md` for the sharing and commit workflow, and `handoff/member_component_map.md` to distinguish each component already in the shared base from the member's patch delta. Run the focused test and full suite, and commit from the member's own branch. The current prepared tests and implementation described below remain part of the shared base; a patch is a separate follow-up, not a claim that the member authored the base.

## `TASK-SD-API` — Shriyansh: API input validation

### Learn the existing path

`ChatRequest` validates the conversation ID format and message bounds. The `/chat` route then passes a valid request to the dialogue assistant. The shared baseline now tests both an invalid ID and a message over the 1,000-character limit.

### Prepared test

This test is already in `AppointmentAssistantTests` in `tests/test_assistant.py`:

```python
def test_api_rejects_overlong_message(self) -> None:
    response = self.chat("long-message", "x" * 1001)
    self.assertEqual(response.status_code, 422)
```

### Verify

```powershell
py -m unittest discover -s tests -p test_assistant.py -k test_api_rejects_overlong_message -v
```

Explain why validation belongs at the API boundary, what HTTP 422 means, and how the message-size bound avoids handing oversized input to dialogue logic.

## `TASK-KS-STORE` — Kamaraj: SQLite state persistence

### Learn the existing path

`BookingStore` creates the conversation/booking tables and provides `save_conversation` and `get_conversation`. `AppointmentAssistant` uses those methods between turns.

The guided baseline includes `test_store_round_trips_pending_booking_state`, which saves slots and reads them using a new `BookingStore` instance. The duplicate-date/time constraint test below is also prepared in the shared test file.

Its import is:

```python
import sqlite3
```

Prepared method in `AppointmentAssistantTests`:

```python
def test_store_rejects_duplicate_date_time(self) -> None:
    store = self.app.state.store
    store.create_booking(
        "first-customer",
        "consultation",
        "2027-01-05",
        "10:00",
    )

    with self.assertRaises(sqlite3.IntegrityError):
        store.create_booking(
            "second-customer",
            "haircut",
            "2027-01-05",
            "10:00",
        )
```

### Verify

```powershell
py -m unittest discover -s tests -p test_assistant.py -k test_store_rejects_duplicate_date_time -v
```

Explain how the `UNIQUE (appointment_date, appointment_time)` constraint protects against two requests claiming the same slot, even if an earlier availability check becomes stale.

## `TASK-PR-TOOL` — Prajapati: availability boundaries

### Learn the existing path

`check_availability` validates the service, date, and time, then applies the synthetic weekday and 30-minute schedule. The guided baseline now tests opening boundaries and verifies that alternatives skip a slot already booked in SQLite. Study those tests, then verify the ordering and result limit for unoccupied alternatives.

### Prepared test

This method is already in `AppointmentAssistantTests` in `tests/test_assistant.py`:

```python
def test_availability_alternatives_are_ordered_and_limited(self) -> None:
    store = self.app.state.store
    result = check_availability(
        store, "check-up", "2027-01-10", "10:00"
    )

    self.assertFalse(result.available)
    self.assertEqual(
        result.suggested_slots,
        (
            ("2027-01-11", "09:00"),
            ("2027-01-11", "09:30"),
            ("2027-01-11", "10:00"),
        ),
    )
```

The test file already imports:

```python
from appointment_assistant.tools import check_availability
```

### Verify

```powershell
py -m unittest discover -s tests -p test_assistant.py -k test_availability_alternatives_are_ordered_and_limited -v
```

Explain how the tool's return value changes the assistant's next response and why alternatives should be chronological and bounded.

## `TASK-RB-DIALOGUE` — Ranjan: reset an unfinished dialogue

### Learn the existing path

`AppointmentAssistant.handle` reads the existing slots and extracts fields from a new message. It now recognizes the exact reset commands `start over` and `restart booking`, clearing pending slots before other booking actions are processed.

### Prepared behavior

In `AppointmentAssistant.handle`, immediately after:

```python
normalized = text.lower().strip()
```

the following prepared code is present:

```python
if normalized in {"start over", "restart booking"}:
    self._save(conversation_id, None, None, None, False)
    return ChatResult(
        "Starting over. Which service would you like? I can book a consultation, "
        "check-up, or haircut.",
        "reset",
        ("clear_conversation_state",),
    )
```

### Prepared test

This method is already in `AppointmentAssistantTests`:

```python
def test_start_over_clears_pending_booking(self) -> None:
    offered = self.chat(
        "reset-flow",
        "Book a haircut on 2027-01-15 at 10:00",
    )
    self.assertEqual(offered.json()["status"], "awaiting_confirmation")

    reset = self.chat("reset-flow", "start over")
    self.assertEqual(reset.json()["status"], "reset")
    self.assertIn("clear_conversation_state", reset.json()["actions"])
    state = self.client.get("/conversations/reset-flow").json()
    self.assertIsNone(state["service"])
    self.assertIsNone(state["appointment_date"])
    self.assertIsNone(state["appointment_time"])
    self.assertEqual(state["pending_confirmation"], 0)
    self.assertIsNone(self.app.state.store.get_latest_booking("reset-flow"))
```

### Verify

```powershell
py -m unittest discover -s tests -p test_assistant.py -k test_start_over_clears_pending_booking -v
```

Explain which persisted fields are reset and why an explicit control intent is different from accidentally treating “start over” as a date or service.

## Shared review and commit workflow

Work in a coordinated order if sharing one checkout, so one person's uncommitted changes are not accidentally included in another person's commit. Each member should inspect their tagged diff, run their targeted test and the full suite, and make any changes they will claim.

```powershell
git status --short
git diff -- tests\test_assistant.py
py -m unittest discover -s tests -v
git diff --check
```

The four new tests share `tests/test_assistant.py`. If everyone works in one checkout, coordinate one member at a time and stage only that member's test hunk (for example with `git add -p tests\test_assistant.py`). Alternatively, use separate branches/worktrees. After confirming the diff contains only the member's actual work, commit with their configured Git identity. Example for the dialogue change:

```powershell
git add appointment_assistant\assistant.py tests\test_assistant.py
git commit -m "Add reset control for unfinished bookings"
git show -s --format=fuller HEAD
```

Adapt the paths and commit message to the real change. Do not impersonate a teammate or stage another person's unreviewed changes.

Record a contribution only after verifying the member's change, test output, commit, peer review, and demo:

> `[Name] implemented [behavior] in [files], added/ran [test] ([actual result]), reviewed [peer/component], commit [SHA], demo [recording timestamp].`

Each member must also complete the assignment's individual AI-use disclosure accurately.
