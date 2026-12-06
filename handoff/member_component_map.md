# Member component and patch map

The full source code for every component below is included in `prepared_project.zip`. The patch is the incremental change that can be applied on top of that shared baseline; it is not a replacement for the component source file.

| Member / tag | Existing source in the ZIP | What the prepared patch adds | Focused test |
|---|---|---|---|
| Shriyansh / `TASK-SD-API` | `appointment_assistant/api.py`: `ChatRequest`, `create_app`, request validation and the `/chat` route. | Adds a test that verifies a message exactly at the 1,000-character limit is accepted. It does not change `api.py`. | `py -m unittest discover -s tests -p test_api_input_limits.py -v` |
| Kamaraj / `TASK-KS-STORE` | `appointment_assistant/store.py`: SQLite conversation and booking persistence, latest-booking lookup, and the unique date/time constraint. | Adds a test that verifies the store remains usable after a duplicate-slot insert is rejected. It does not change `store.py`. | `py -m unittest discover -s tests -p test_store_recovery.py -v` |
| Prajapati / `TASK-PR-TOOL` | `appointment_assistant/tools.py`: opening-hour checks, availability, and bounded alternative-slot generation. | Adds a test that verifies Friday closing-time alternatives skip Saturday and Sunday. It does not change `tools.py`. | `py -m unittest discover -s tests -p test_availability_friday_alternatives.py -v` |
| Ranjan / `TASK-RB-DIALOGUE` | `appointment_assistant/assistant.py`: slot filling, confirmation, reset behavior, and response actions. | Adds `start again` as a reset alias and adds a test for clearing a pending booking. | `py -m unittest discover -s tests -p test_dialogue_restart.py -v` |

## What this means for D5

The project has code mapped to each member's component, but the shared baseline contains that code already. Applying the prepared patches unchanged would make three test-only additions and one small dialogue change; it would not, by itself, demonstrate that all four members independently own and can explain meaningful implementation work.

Before a member's contribution is recorded, have them inspect their component, make or adapt a meaningful change, run the focused and full test suites, produce a small review/experiment artifact, cross-review another component, and explain and execute their work in the team demonstration. Record only the actual files, test output, review, commit, and demo timestamp.
