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

<!-- Copy the block above for Lab 3, Lab 4 and Lab 5. -->
