# Phase I design: Appointment Booking Dialogue Assistant

## Project assignment and team calculation

The four supplied BITS ID suffixes are 5167, 5921, 5718, and 5709.

```text
5167 + 5921 + 5718 + 5709 = 22515
22515 mod 50 = 15
P = 15 + 1 = P16
```

This matches P16, Appointment Booking Dialogue Assistant.

| Member | BITS ID suffix | Role |
|---|---:|---|
| Shriyansh Dwivedi | 5167 | Group coordinator |
| Kamaraj S. | 5921 | Member |
| Prajapati Rutul | 5718 | Member |
| Ranjan Basak | 5709 | Member |

## Problem definition

People booking a routine service often need to provide a service, date, and time across multiple turns. The assistant uses slot filling to collect missing details, checks a synthetic availability calendar, asks for explicit confirmation, and stores the confirmed booking and conversation state. The target users are people interacting with a simple appointment-booking API or its interactive API documentation.

The project demonstrates controlled, context-aware booking dialogue. It does not connect to a real provider, use personal customer data, or perform actual appointments.

### Functional scope

- Accept a conversation ID and user message through a Python API.
- Collect a supported service, ISO date, and time across multiple turns.
- Call a mock availability function and suggest alternatives for unavailable slots.
- Require an explicit yes/no confirmation before writing a booking.
- Persist slot state and confirmed booking history in SQLite; allow retrieval of the latest booking.
- Reject invalid input and prevent duplicate bookings for the same date and time.

### Exclusions and measurable objectives

- No external LLM, real calendar, real customer data, payment, notification, cancellation, or rollback.
- The supported synthetic services are consultation, check-up, and haircut.
- Demonstrate at least five distinct conversation scenarios, retain multi-turn state, call the availability function, and recall a stored booking.
- Pass the automated positive, negative, persistence, and conflict tests in `tests/`.

## Course alignment

| Lesson | Application |
|---|---|
| L1 | Goal-directed dialogue: collect required slots, check a candidate, and only book after confirmation. |
| L2 | Explicit response rules and structured request/response schemas; invalid input is rejected or clarified. |
| L3 | FastAPI boundary, dialogue orchestrator, mock tool, and SQLite state store. |
| L4 | `check_availability` is called by the dialogue workflow with service/date/time arguments; its result controls the next response. |
| L5 | SQLite retains pending slots and confirmed booking history across requests and application instances. |
| L6 | Not selected for Phase I. |
| L7-L8 | Not selected for Phase I. No RAG or external knowledge corpus is needed for appointment-slot checks. |

The two selected L4-L8 capabilities are L4 tool integration and L5 persistent memory. The deterministic dialogue is intentional: it avoids API keys and makes the booking policy, latency, and test results reproducible.

## Conversation scenarios

| ID | Goal | User input and prior context | Expected system operation | Expected response | Measurable success condition | Lessons |
|---|---|---|---|---|---|---|
| UC01 | Book a fully specified available appointment | `Book a consultation on 2027-01-05 at 10:00`; then `yes` | Parse all slots, call availability tool, wait for confirmation, insert booking | Offer the slot, then return a booking number only after yes | First response is `awaiting_confirmation`; second is `booked`; one booking record exists | L1-L4 |
| UC02 | Complete a partial request over multiple turns | `I need a haircut`; then `2027-01-06`; then `11:00`; then `yes` | Save each slot, ask for the next missing slot, call availability, confirm and persist | Targeted follow-up questions, availability offer, confirmation | Service/date/time are retained across turns and the final booking is recorded | L1-L5 |
| UC03 | Handle unavailable time | `Book a check-up on 2027-01-10 at 10:00` | Call availability tool; reject weekend and generate weekday alternatives | Explain closure and offer available alternatives | Response status is `unavailable`; no booking is written | L2-L4 |
| UC04 | Recall a previous booking | After UC01 in the same conversation: `What did I book?` | Read latest booking from SQLite history | Return the stored service/date/time and booking number | Reply matches the saved record after a separate request | L3, L5 |
| UC05 | Decline a proposed booking | `Book a consultation on 2027-01-12 at 14:30`; then `no` | Check availability, wait for confirmation, clear pending state without inserting | Confirm request cancellation and that no booking was created | Status is `cancelled`; booking count remains unchanged | L1-L3, L5 |
| UC06 | Change a slot after receiving an offer | Request 10:00; after the offer, say `Actually, 11:00 works better`; then `yes` | Replace the pending time, re-check availability, and require confirmation for the changed slot | Offer 11:00, then confirm only after the second-turn yes | No booking exists before final confirmation; saved booking time is 11:00 | L1-L5 |
| UC07 | Restart an unfinished request | Provide a full booking request; after the offer, say `start over` | Clear the stored slots and pending-confirmation flag | Tell the user the request was reset and ask for a service again | All booking slots are empty and no booking is created | L1-L3, L5 |

## Overall architecture

```mermaid
flowchart TD
    U[User / API client] --> API[FastAPI request validation]
    API --> ORCH[Dialogue orchestrator]
    ORCH <--> MEM[(SQLite conversation and booking state)]
    ORCH --> SLOT[Extract service, date, and time]
    SLOT -->|missing slot| ASK[Controlled follow-up response]
    SLOT -->|all slots present| TOOL[Mock availability function]
    TOOL -->|unavailable| ALT[Alternative slots]
    TOOL -->|available| CONF[Ask for explicit confirmation]
    CONF -->|yes| WRITE[Insert booking with unique date/time]
    CONF -->|no| CLEAR[Clear pending request]
    WRITE --> MEM
    CLEAR --> MEM
    ASK --> API
    ALT --> API
    CONF --> API
    WRITE --> API
    API --> U
```

## Component-level dialogue sequence

```mermaid
sequenceDiagram
    actor User
    participant API as FastAPI
    participant Agent as Dialogue orchestrator
    participant DB as SQLite state store
    participant Tool as Mock availability tool

    User->>API: POST /chat(conversation_id, message)
    API->>API: Validate request and message bounds
    API->>Agent: handle(conversation_id, message)
    Agent->>DB: Read conversation slots and confirmation state
    DB-->>Agent: Existing state or empty state
    Agent->>Agent: Extract service, date, and time
    alt Required slot is missing
        Agent->>DB: Save accumulated slots
        Agent-->>API: Ask for next missing slot
    else All slots are present
        Agent->>Tool: check_availability(service, date, time)
        Tool->>DB: Check whether date/time is already booked
        DB-->>Tool: Slot occupancy
        Tool-->>Agent: Availability and alternatives
        alt Slot unavailable
            Agent->>DB: Save slots without pending confirmation
            Agent-->>API: Explain and offer alternatives
        else Slot available
            Agent->>DB: Save slots with pending confirmation
            Agent-->>API: Ask user to confirm
            User->>API: POST /chat(..., "yes")
            API->>Agent: handle(conversation_id, "yes")
            Agent->>DB: Read pending slots
            DB-->>Agent: Confirmable booking details
            Agent->>Tool: Re-check availability
            Tool-->>Agent: Current availability
            Agent->>DB: Insert booking (unique date/time)
            Agent->>DB: Clear pending slots
            Agent-->>API: Booking reference
        end
    end
    API-->>User: Structured response (status, reply, actions)
```

### Component responsibilities

| Component | Responsibility |
|---|---|
| `appointment_assistant.api` | Validate request shape, expose `/chat`, `/health`, and conversation-state routes. |
| `appointment_assistant.assistant` | Read/update state, fill slots, control confirmation, select actions, and form bounded responses. |
| `appointment_assistant.tools` | Validate candidate service/date/time against the mock calendar and propose alternatives. |
| `appointment_assistant.store` | Persist conversation slots and booking records; enforce a unique date/time constraint. |
| SQLite | Durable state for follow-up turns and booking recall. |

### Technology choices

| Choice | Reason |
|---|---|
| Python 3.12+ | Familiar course language and straightforward local execution. |
| FastAPI | Small callable API with request validation and interactive `/docs` for demonstrations. |
| SQLite | Built into Python, durable across requests, no server setup, and supports a uniqueness constraint for double-booking prevention. |
| Explicit rules instead of an LLM | The service catalogue and slot policy are narrow; deterministic rules eliminate external cost and make behavior reproducible. |

The API is local and synchronous, with no external model latency or usage cost. Reliability is improved by validating inputs, checking availability again before confirmation writes, and enforcing a database uniqueness constraint. The implementation uses synthetic availability only.

## Phase II plan (not implemented)

The P16 appendix suggests transactional confirmation, cancellation, and rollback as a Phase II extension. This remains a future plan; the Phase I code does not implement cancellation or claim L9-L16 work.

## Items to verify before final report

- Fill in each member's real code/test/review contributions, commit references, individual AI-use declarations, and demo timestamps after the work is actually performed.
- Attach real executed outputs and test results; do not invent video, screenshot, or contribution evidence.

### Contribution plan (not evidence of completed work)

The following is a suggested way to divide the next hands-on learning/review tasks. Each member must make and be able to explain a substantive change, run the related test, and record a verifiable commit before these entries can be reported as contributions.

| Member | Suggested ownership task | Evidence still required |
|---|---|---|
| Shriyansh Dwivedi | Review and extend `appointment_assistant.api` request validation and the end-to-end API flow. | Member-authored change, passing API test, commit reference, demo timestamp. |
| Kamaraj S. | Review and extend the SQLite schema/store behavior in `appointment_assistant.store`. | Member-authored duplicate-slot constraint test, commit reference, cross-review. |
| Prajapati Rutul | Review and extend the mock availability tool and alternative-slot tests. | Member-authored test proving suggestions are chronological and bounded, commit reference, cross-review. |
| Ranjan Basak | Review and extend slot extraction, confirmation flow, and negative dialogue tests. | Member-authored change, dialogue test, commit reference, cross-review. |

### AI-tool use disclosure draft

Copilot assistance was used to inspect the supplied assignment materials, propose the architecture, draft application code and tests, and prepare these design and test documents. The team must run and review the implementation, make its own technical contributions, and complete the individual AI-use declarations required by the course. This draft does not claim that AI-generated work was independently authored by a team member.
