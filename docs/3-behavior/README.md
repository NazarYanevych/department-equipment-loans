# Lab 3 — Behavior

## Sequence diagram: UC2 Request Loan

```mermaid
sequenceDiagram
    actor Student
    participant Web as Web App
    participant API
    participant DB as Database
    participant Mail as E-mail Service

    Note over Student,Web: the list of available equipment is on the screen (steps 1–2)
    Student->>Web: requestLoan(equipmentItem, purpose, dueDate)
    Web->>API: POST /loans
    API->>DB: read the equipment item, its Approved loans, and the student's active loan
    DB-->>API: rows
    alt the student has an active loan for this item (4a)
        API-->>Web: 409 Conflict, with the existing loan
        Web-->>Student: shows the existing loan
    else the equipment item has no available units (4b)
        API-->>Web: 409 Conflict, with the reason
        Web-->>Student: shows the reason
    else the loan request is allowed
        API->>DB: insert the loan (Requested) and the e-mail for the lab assistant
        DB-->>API: saved
        API-->>Web: 201 Created, with the loan
        Web-->>Student: shows the loan and its status
    end
    Note over API,Mail: later, outside this request
    API-)Mail: send "New loan request" to the lab assistant
```

How it follows the use case:

| Use case | In the diagram |
|---|---|
| steps 1–2: student chooses an item, system shows details | not drawn: the note at the top says where the diagram starts (`GET /equipment`) |
| steps 3–4: student submits request, system checks rules | `requestLoan`, `POST /loans`, the read from `Database` |
| extension 4a: student already has an active loan for this item | the first branch of `alt`: `409 Conflict`, with the existing loan |
| extension 4b: equipment item has no available units | the second branch of `alt`: `409 Conflict`, with the reason |
| steps 5 and 7: store loan, show loan | the third branch of `alt`: insert loan, `201 Created` |
| step 6 and extension 6a: notify lab assistant, even if e-mail is down | the e-mail is stored with the loan and sent later asynchronously (`-)`) |

## State machine: Loan

```mermaid
stateDiagram-v2
    direction LR
    [*] --> Requested : request / notify lab assistant
    Requested --> Approved : approve [item has available unit] / notify student
    Requested --> Declined : decline / notify student
    Requested --> Cancelled : cancel / notify lab assistant
    Approved --> Returned : recordReturn / notify student
    Approved --> Cancelled : cancel / notify lab assistant
    Declined --> [*]
    Cancelled --> [*]
    Returned --> [*]
```

The states are the values of the `LoanStatus` enumeration in the [class diagram](../2-structure/README.md).

## State-event table

Every state meets every event. A cell says what happens: **→ State** (a transition), **reject** (the user gets an
error, nothing changes), **ignore** (nothing changes, no error) or **n/a** (the event cannot occur in this state).
No cell stays empty.

| State \ Event | approve | decline | cancel | recordReturn |
|---|---|---|---|---|
| **Requested** | → Approved, if item has available unit; else reject | → Declined | → Cancelled | reject |
| **Approved** | reject | reject | → Cancelled **(F1)** | → Returned |
| **Declined** | reject | reject | reject | reject |
| **Cancelled** | reject **(F2)** | reject | reject | reject |
| **Returned** | reject | reject | reject | reject |

## Findings

| # | Cell | What the table showed | Decision |
|---|---|---|---|
| **F1** | Approved × cancel | The first version only allowed cancelling a `Requested` loan. If a student changes their mind after approval before picking up the item, the unit stays blocked forever. | Allowed. Added transition `Approved → Cancelled : cancel / notify lab assistant`. The unit becomes available again. |
| **F2** | Cancelled × approve | A lab assistant may look at a stale list and approve a request that the student just cancelled. | Reject with message `"'approve' is not allowed when the loan is Cancelled"`. The code must check the current state at update time. |

## Tests that follow from the model

| Test | Events | Expected | Covers |
|---|---|---|---|
| TC1 | request, approve, recordReturn | Returned | the main path |
| TC2 | two students request the last unit; approve first, approve second | second approve is rejected; loan stays Requested | the guard |
| TC3 | request, approve, cancel | Cancelled; equipment unit becomes available again | F1 |
| TC4 | request, cancel, approve | approve is rejected; loan stays Cancelled | F2 |
| TC5 | request, recordReturn | recordReturn is rejected; loan stays Requested | a "reject" cell |
