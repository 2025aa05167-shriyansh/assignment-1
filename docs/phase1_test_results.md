# Phase I test plan and observed results

## Execution

The test suite was run locally with:

```powershell
py -m unittest discover -s tests -v
```

Result: **19 tests passed**. The output is preserved in [`unit_test_run.txt`](../evidence/unit_test_run.txt). The API dialogue inputs and outputs for seven scenarios and two negative cases are preserved in [`phase1_execution_evidence.json`](../evidence/phase1_execution_evidence.json). Both use temporary SQLite data and synthetic appointment slots.

## Results

| Test ID | Coverage | Expected result | Observed result | Status |
|---|---|---|---|---|
| TC01 | Full booking and confirmation | Offer an available slot; only create after explicit yes | `awaiting_confirmation`, then `booked`; booking number returned | PASS |
| TC02 | Multi-turn slot filling | Preserve service/date while asking for missing fields | Service and date retained; time completed; confirmation offered | PASS |
| TC03 | Weekend availability | Reject weekend request and suggest weekday alternatives | `unavailable`; next weekday slots returned; no booking stored | PASS |
| TC04 | Duplicate slot | Prevent a second conversation from booking an occupied time | Second request returned `unavailable` | PASS |
| TC05 | Persistent booking memory | Recall a confirmed booking in a later request | Stored service/date/time and booking number returned | PASS |
| TC06 | SQLite persistence | Retain partially completed slots after recreating the app instance | Saved service and date restored; assistant asked for time | PASS |
| TC07 | Time normalization | Convert AM/PM input to 24-hour stored format | `2:30 PM` stored as `14:30` | PASS |
| TC08 | Store round-trip | Read pending slots using a newly created store instance | Service, date, time, and pending-confirmation state restored from SQLite | PASS |
| TC09 | Availability boundaries | Allow 09:00; reject 17:00 and fractional seconds | Opening slot available; closing and fractional-second slots rejected | PASS |
| TC10 | Change after offer | Recheck a changed time and require fresh confirmation | 11:00 becomes pending; booking is created only after the second `yes` | PASS |
| TC11 | Alternatives and memory | Omit a time already reserved in SQLite from alternatives | 09:00 skipped; 09:30 offered instead | PASS |
| TC12 | API input limit | Reject a message longer than 1,000 characters | HTTP 422 validation response | PASS |
| TC13 | Database uniqueness | Reject a second booking at the same date/time | SQLite raises `IntegrityError` | PASS |
| TC14 | Alternative ordering and limit | Return the first three free slots in chronological order | 09:00, 09:30, and 10:00 returned | PASS |
| TC15 | Restart pending request | Clear all slots after `start over` | Pending state cleared; no booking recorded | PASS |
| NEG01 | Invalid calendar date | Reject a date such as February 30 | `invalid_input`; no availability check or booking | PASS |
| NEG02 | Unsupported service | Do not book a service outside the catalogue | Asked user to choose one of the supported services | PASS |
| NEG03 | Blank message | Reject whitespace-only API input | HTTP 422 validation response | PASS |
| NEG04 | Invalid conversation ID | Reject an ID containing spaces before dialogue processing | HTTP 422 validation response | PASS |

## Limitations observed

- Date parsing accepts ISO dates only; relative phrases such as “tomorrow” are not supported.
- The service catalogue and opening hours are synthetic and fixed. No real calendar, provider, duration, timezone, or customer data is connected.
- Appointment slots are 30 minutes from 09:00 through 16:30, Monday to Friday. All services share the same slot capacity.
- “No” declines a pending booking request; cancelling an already-confirmed booking is not implemented.
- Service and time extraction use explicit patterns, so broad free-form language and ambiguous requests need follow-up improvements.
- Tests establish functional behavior for these cases, not production load, external integrations, or security review.
