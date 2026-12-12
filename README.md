# Department Equipment Loans

Department Equipment Loans is a small web system for a university department to manage lending lab and study equipment to students. Students can browse available equipment, submit a loan request, and track its status, while a lab assistant approves or declines requests and records returns. Today this is done through paper logs and chat messages, so nobody knows which items are currently free, equipment is sometimes double-booked, and overdue items are hard to track.

| | |
|---|---|
| **Author** | Yanevych Nazarii, IPZ-33 |
| **Roles** | Student, Lab Assistant |
| **Main use case** | UC2 Request Loan |
| **Entity with a life cycle** | Loan: Requested → Approved, Declined, Cancelled or Returned |
| **External system** | E-mail Service |

## Labs

| Lab | What is in it | Page |
|---|---|---|
| 1 — Requirements | use case diagram; the specification of one use case | [docs/1-requirements](docs/1-requirements/README.md) |
| 2 — Structure and data | class diagram; ERD; how one maps to the other | [docs/2-structure](docs/2-structure/README.md) |
| 3 — Behavior | one sequence diagram; one state machine with its state-event table | [docs/3-behavior](docs/3-behavior/README.md) |
| 4 — Architecture | C4 model: system context and container views; one decision record | [docs/4-architecture](docs/4-architecture/README.md) |
| 5 — Build and check | the code of the main use case, and the code compared with the models | [docs/5-build](docs/5-build/README.md) |

How AI was used: [docs/ai-log.md](docs/ai-log.md).

## Business rules

The rules of your subject area that the system must keep, whoever uses it. Write two in Lab 1; add a row whenever
you find another one (a guard or a time event of your state machine in Lab 3 is a business rule too).

| # | Rule |
|---|---|
| BR-1 | An equipment item has a fixed total quantity, at least one. Its available quantity is its total quantity minus its Approved loans. |
| BR-2 | A student has at most one active loan (Requested or Approved) for the same equipment item. |
| BR-3 | A lab assistant can approve a loan only while the equipment item has at least one available unit. |
| BR-4 | A student can cancel a loan while it is Requested or Approved. |

<!-- Everything marked TODO is yours to replace. When a lab is finished, no TODO is left on its page. -->
