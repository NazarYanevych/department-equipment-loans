# Lab 5 — Build and check

## What was built

One vertical slice — the main use case **UC2 Request Loan**, from an HTTP API call down to a real SQLite database — together with the **Loan** state machine (`approve`, `decline`, `cancel`, `recordReturn`) and automated tests.

| File | What it is | Model it follows |
|---|---|---|
| [`src/api.py`](../../src/api.py) | the **API** container (`GET /equipment`, `POST /loans`, `GET /loans/{id}`, `POST /loans/{id}/approve\|decline\|cancel\|recordReturn`) | `POST /loans` is the message of the [sequence diagram](../3-behavior/README.md); transition endpoints follow the state machine |
| [`src/loans.py`](../../src/loans.py) | business rules and the **Loan** state machine (`TRANSITIONS`, `next_state`) | [UC2 Request Loan](../1-requirements/README.md) and the [state machine](../3-behavior/README.md) |
| [`src/db.py`](../../src/db.py) | the **Database** container: SQLite schema and demo data | the [ERD](../2-structure/README.md) and [ADR-001](../4-architecture/README.md) |
| [`tests/`](../../tests/) | 12 automated tests (`test_state_machine.py`, `test_request_loan.py`) | UC2, extensions 4a/4b, and `TC1`–`TC5` of Lab 3 |

## How to run it

Requires **Python 3.10 or newer** (tested with Python 3.13.5); no third-party libraries need to be installed.
Commands below are for Windows (`py` in Command Prompt / Git Bash; on macOS/Linux use `python3` instead of `py`).

Start the API (creates `equipment_loans.db` with demo categories, equipment items, lab assistants, and students):

```bash
py src/api.py
```

Run all automated tests:

```bash
py -m unittest discover -s tests -v
```

Example requests in a second terminal (Git Bash on Windows, or macOS/Linux):

1. Main success scenario (`201 Created`):

```bash
curl -X POST http://127.0.0.1:8000/loans -H "Content-Type: application/json" -d '{"studentId": 1, "equipmentItemId": 2, "purpose": "Circuit debugging", "dueDate": "2026-12-20"}'
```

Response:

```json
{
  "id": 1,
  "studentId": 1,
  "equipmentItemId": 2,
  "labAssistantId": null,
  "purpose": "Circuit debugging",
  "requestedAt": "2026-12-12T18:35:00+00:00",
  "dueDate": "2026-12-20",
  "status": "Requested"
}
```

2. Refused request — extension 4a (`409 Conflict`):

```bash
curl -X POST http://127.0.0.1:8000/loans -H "Content-Type: application/json" -d '{"studentId": 1, "equipmentItemId": 2, "purpose": "Duplicate", "dueDate": "2026-12-21"}'
```

Response:

```json
{
  "error": "the student already has an active loan for this item",
  "existing": {
    "id": 1,
    "studentId": 1,
    "equipmentItemId": 2,
    "labAssistantId": null,
    "purpose": "Circuit debugging",
    "requestedAt": "2026-12-12T18:35:00+00:00",
    "dueDate": "2026-12-20",
    "status": "Requested"
  }
}
```

## The state machine in the code

All allowed transitions of `Loan` are decided in one place — `TRANSITIONS` and `next_state()` in [`src/loans.py`](../../src/loans.py):

```python
TRANSITIONS = {
    ("Requested", "approve"):      "Approved",   # guard: [item has available unit], checked in change()
    ("Requested", "decline"):      "Declined",
    ("Requested", "cancel"):       "Cancelled",
    ("Approved",  "recordReturn"): "Returned",
    ("Approved",  "cancel"):       "Cancelled",  # finding F1
}


def next_state(state, event):
    """The only place that decides whether an event is allowed in a state."""
    if (state, event) not in TRANSITIONS:
        raise NotAllowed(f"'{event}' is not allowed when the loan is {state}")
    return TRANSITIONS[(state, event)]
```

## Code against the models

| # | In the models | In the code | Verdict | Decision |
|---|---|---|---|---|
| 1 | Lab 2 (`Loan`, `loans`, `LoanStatus`) and Lab 3 (`Loan` state machine: 5 states, 5 transitions, guard) | `loans` table `CHECK` constraint, `TRANSITIONS` dictionary, `change()` guard, and `tests/test_state_machine.py` use the exact same names and rules | convergence | — |
| 2 | Lab 2 rules: BR-2 (`at most one active loan per student and equipment item`) and BR-1 (`total_quantity >= 1`) | Enforced in `src/db.py` (`one_active_loan_per_item` partial unique index and `CHECK`) and checked in `request_loan()` | convergence | — |
| 3 | Lab 1 (`UC2` step 6): system notifies the lab assistant, while Lab 2 ERD has no assistant assigned on `equipment_items` | `request_loan()` calls `_assistant_inbox()` in `src/loans.py`, picking the first row of `lab_assistants` | divergence | accept for the MVP: without an owner per item or a shared inbox config, notifying the first assistant exercises `outbox`; a shared lab e-mail should be configured before production |
| 4 | Lab 3 sequence diagram: only `POST /loans` (`201` or `409`) is drawn | `src/api.py` also exposes `GET /equipment`, `GET /loans/{id}`, transition endpoints, and `400`/`404` error responses | divergence | accept: Lab 3 models only `UC2`; the extra endpoints come from `UC1`, `UC3`–`UC5` and the state machine, and `400`/`404` handle invalid input |
| 5 | Lab 4 container view: **Web App** (`HTML, JavaScript`) | Not built: the slice is driven by `curl` and automated tests in `tests/` | absence | accept for the MVP: the vertical slice proves API + database first; browser pages come next |
| 6 | Lab 4 container view & Lab 3 sequence diagram: `API -> E-mail Service (SMTP)` | `outbox` rows are written in `src/loans.py`, but no background worker sends SMTP e-mails | absence | accept for the MVP: the external system is simulated via `outbox`, making `ADR-001` behavior inspectable without an SMTP server |
| 7 | Lab 1 (`UC2` precondition): the student is signed in | No authentication: `studentId` and `labAssistantId` are passed directly in the JSON body | absence | accept for the MVP only: before real deployment, sign-in must be implemented so users cannot submit or approve loans in someone else's name |

**What the comparison showed.** The code and models agree on all domain names, database keys/rules, and the 5-state `Loan` life cycle. Coding `UC2` revealed one minor modeling gap — `equipment_items` has no assigned lab assistant for step 6 notifications — which was accepted for the MVP via `_assistant_inbox()`. Three unbuilt parts (`Web App`, SMTP sender, and sign-in) are documented as deliberate MVP boundaries.
