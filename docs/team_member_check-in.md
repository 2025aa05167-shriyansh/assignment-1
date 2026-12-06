# Team member ownership and support check-in

Use this form with each member before finalizing the contribution matrix. Each person should answer for work they will personally perform or have already completed. Do not mark a task complete, attribute code, or list a commit until it can be verified in the repository.

See [`team_member_implementation_guide.md`](team_member_implementation_guide.md) for prepared code examples, member-specific tests, and the verify/commit walkthrough.

## Team roster

| Member | BITS ID suffix | Current role |
|---|---:|---|
| Shriyansh Dwivedi | 5167 | Group coordinator |
| Kamaraj S. | 5921 | Member |
| Prajapati Rutul | 5718 | Member |
| Ranjan Basak | 5709 | Member |

Shriyansh Dwivedi is the single group coordinator.

## Message to send each member

> We are completing the Phase I Appointment Booking Dialogue Assistant. Please reply with the component you can personally implement or improve, the files you expect to change, what help/access you need, and when you can demonstrate it. You will need to run the related test and explain your code. We will record your contribution only after the code, test result, peer review, and repository reference exist.

## Individual check-in template

Copy this section once per member and fill it in together:

### Member: `[full name]`

- **Component/task I will own:**
- **What I will implement or materially change:**
- **Files or functions I expect to touch:**
- **Acceptance criteria (observable behavior):**
- **Test I will add or run:**
- **Test command and actual result:**
- **Cross-review I will perform (member and component):**
- **What I need from the team (context, pairing, access, time):**
- **Blockers or risks:**
- **Commit reference after completion:**
- **Demo action and timestamp after recording:**
- **AI-use declaration, if applicable under the course rules:**

## Suggested task areas to discuss

These are options for assigning real work, not claims that anyone has completed it.

| Member | Possible task area | Starting point | Example acceptance evidence |
|---|---|---|---|
| Shriyansh Dwivedi | API request validation and end-to-end integration | `appointment_assistant/api.py`, `tests/test_assistant.py` | Review/adapt the prepared overlong-message boundary test and explain the response contract. |
| Kamaraj S. | SQLite conversation and booking persistence | `appointment_assistant/store.py`, `tests/test_assistant.py` | Review/adapt the prepared duplicate-date/time constraint test and explain how it prevents double booking. |
| Prajapati Rutul | Availability rules and alternative-slot behavior | `appointment_assistant/tools.py`, `tests/test_assistant.py` | Review/adapt the prepared chronological, three-result alternative test. |
| Ranjan Basak | Slot-filling and confirmation dialogue | `appointment_assistant/assistant.py`, `tests/test_assistant.py` | Review/adapt the prepared reset control and test it against an unfinished booking. |

Change these suggestions if a member prefers another meaningful task. Avoid duplicate ownership; agree on interfaces before changing a shared module.

## Coordinator checklist

- [ ] Each member has selected or accepted a concrete task.
- [ ] Each task has a testable acceptance condition and a named reviewer.
- [ ] Members have the repository and can run the app and test suite.
- [ ] Each member has made and can explain a substantive code or test change.
- [ ] Test outputs, cross-reviews, commit references, and demo timestamps match actual work.
- [ ] The contribution matrix and required individual AI-use disclosures are complete and accurate.

If a member cannot contribute, record the situation accurately and ask the instructor how to handle it. Do not create commits, test results, or contribution claims on that member's behalf.

## Commit and contribution-recording steps

After a member has made their own change:

1. Review the changed files and run the relevant test(s), then run the full suite:

   ```powershell
   py -m unittest discover -s tests -v
   git diff --check
   git status --short
   ```

2. Stage only the files they actually changed and commit using their configured Git identity:

   ```powershell
   git add appointment_assistant\tools.py tests\test_assistant.py
   git commit -m "Test availability slot boundaries"
   git show -s --format=fuller HEAD
   ```

   Replace the example paths and message with the member's real change. Do not set another person's Git identity or create commits in their name.

3. Use a factual contribution statement only after verifying the diff and commit:

   > `[Name] implemented [behavior] in [files], added/ran [test] ([actual result]), reviewed [peer/component], commit [SHA], demo [recording timestamp].`

Do not use the example statement before the work, test, review, commit, and demo have actually happened.
