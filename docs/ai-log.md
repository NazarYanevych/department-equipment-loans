# AI log

One short entry per lab — a few honest lines are enough.
If you did not use AI in a lab, write one line instead: "Lab 2 — AI not used."
Never give an AI tool passwords, keys or other people's personal data.

## Lab 1 — 2026-12-12

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | Helped structure and review the initial README, PlantUML use case diagram, and UC2 Request Loan specification. |
| **What I accepted** | Kept 2 primary human actors (`Student`, `Lab Assistant`), 1 external system (`E-mail Service`), 5 user-goal use cases (`UC1`–`UC5`), and 3 extensions (`4a`, `4b`, `6a`). |
| **What I rejected, and why** | Rejected copying extra roles (`Supplier`, `Accountants`, `Administration`). |

## Lab 2 — 2026-12-12

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | Helped build and review the domain class diagram, database rules in `docs/2-structure/README.md`. |
| **What I accepted** | 5 domain classes (`Student`, `LabAssistant`, `Category`, `EquipmentItem`, `Loan`). |
| **What I rejected, and why** | Kept plain associations instead of composition so loan history is preserved even if an equipment item is archived. |

## Lab 3 — 2026-12-12

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | Helped review and fix the sequence diagram. |
| **What I accepted** | Sequence diagram for `UC2 Request Loan`, `Loan` state machine matching `LoanStatus`, and findings F1 (`Approved × cancel`) and F2 (`Cancelled × approve`). |
| **What I rejected, and why** | Rejected adding an `Expired` state and timeout timer to keep the state machine minimal and aligned with Lab 2. |

## Lab 4 — 2026-12-12

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | Helped review the Structurizr DSL C4 model, container table, and `ADR-001` in `docs/4-architecture/README.md`. |
| **What I accepted** | Еxternal `E-mail Service`, and `ADR-001` (transactional `outbox` for e-mails), plus adding `outbox` to the ERD. |
| **What I rejected, and why** | Rejected adding a separate message broker container, because deploying and monitoring another container is unnecessary for a small department system. |

## Lab 5 — 2026-12-12

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | Shared my implementation of `src/db.py`, `src/loans.py`, and `src/api.py` to consult on SQLite foreign key constraints, structure the `Loan` state machine, and check consistency with Labs 1–4. |
| **What I accepted** | Accepted mapping `snake_case` database columns to `camelCase` JSON keys in `get()`, enabling `PRAGMA foreign_keys = ON` on connection, and structuring the consistency table in `docs/5-build/README.md`; verified by running `unittest` (12 tests passing). |
| **What I rejected, and why** | Rejected building a full HTML `Web App` and a background SMTP e-mail worker, keeping the implementation focused on the `UC2 Request Loan` API vertical slice and `outbox` simulation. |
