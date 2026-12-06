# Local team handoff

This folder contains a clean project snapshot and one isolated patch per member. The snapshot contains the complete shared application source. Each patch adds a small, testable follow-up task; patches do not create commits.

## Files

- `prepared_project.zip`: project files only; no `.git` directory, local database, or Python cache.
- `TASK-SD-API.patch`: Shriyansh — test the exact 1,000-character API limit.
- `TASK-KS-STORE.patch`: Kamaraj — verify the store remains usable after a duplicate-slot rejection.
- `TASK-PR-TOOL.patch`: Prajapati — verify alternatives skip the weekend after a Friday closing-time booking.
- `TASK-RB-DIALOGUE.patch`: Ranjan — add the `start again` reset alias and its test.

The patches are based on the exact contents of `prepared_project.zip`. Share the ZIP and only the relevant patch with each member.

See [`member_component_map.md`](member_component_map.md) for the source files already present in the ZIP and the exact change each patch adds. Important: the Shriyansh, Kamaraj, and Prajapati patches currently add tests only; Ranjan's patch changes `appointment_assistant/assistant.py` and adds a test. The full API, store, availability, and dialogue implementations are already in the shared project ZIP, so copying those unchanged into a branch will not create a commit.

These are prepared starting points, not proof of D5 ownership. Each member must review and understand their component, make and verify a meaningful contribution they can explain, run their tests, complete a cross-module review, and demonstrate their own work. Do not record a member contribution based only on downloading and committing an unchanged prepared patch.

## Coordinator: publish the common base

The GitHub repository currently has only its initial README. To give the team a common base, clone it, expand the snapshot over the clone, and publish the base under the coordinator's identity:

```powershell
git clone https://github.com/2025aa05167-shriyansh/assignment-1 assignment-1
Expand-Archive -Path .\prepared_project.zip -DestinationPath .\assignment-1 -Force
Set-Location .\assignment-1
git add .gitignore README.md requirements.txt appointment_assistant docs evidence scripts tests
git add handoff\README.md handoff\member_component_map.md handoff\patches
git commit -m "Add prepared Phase I project baseline"
git push -u origin main
```

Keep the ZIP outside the repository checkout while extracting. The instructions and patches can be committed as handoff materials; do not add `handoff\prepared_project.zip` to the repository.

## Each member: apply and commit only their patch

Clone the published base and create an individual branch. Example for Shriyansh:

```powershell
git clone https://github.com/2025aa05167-shriyansh/assignment-1 assignment-1
Set-Location .\assignment-1
git switch -c task/TASK-SD-API
git apply C:\path\to\TASK-SD-API.patch
py -m pip install -r requirements.txt
py -m unittest discover -s tests -p test_api_input_limits.py -v
py -m unittest discover -s tests -v
git diff --check
git status --short
git add tests\test_api_input_limits.py
git commit -m "Test maximum API message length"
git push -u origin task/TASK-SD-API
```

Use the corresponding patch, branch, targeted test, staged files, and commit message for each member. For Ranjan, stage both `appointment_assistant\assistant.py` and `tests\test_dialogue_restart.py`. Open a pull request from the member branch and have another member review it.

If members already have the base clone, they can create their branch there and apply the patch directly. Each person should inspect and understand the patch, run the focused and full test suites, and make any changes they will claim. These prepared patches are not evidence of individual authorship; disclose AI assistance as required by the assignment.
