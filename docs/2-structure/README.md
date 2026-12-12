# Lab 2 — Structure and data

## Class diagram (domain model)

```mermaid
classDiagram
    direction LR
    class Student {
        name
        email
        groupName
    }
    class LabAssistant {
        name
        email
    }
    class Category {
        name
    }
    class EquipmentItem {
        name
        description
        totalQuantity
        /availableQuantity
    }
    class Loan {
        purpose
        requestedAt
        dueDate
        status : LoanStatus
    }
    class LoanStatus {
        <<enumeration>>
        Requested
        Approved
        Declined
        Cancelled
        Returned
    }
    Student "1" -- "0..*" Loan : requests
    Loan "0..*" -- "1" EquipmentItem : is for
    EquipmentItem "0..*" -- "1" Category : belongs to
    LabAssistant "0..1" -- "0..*" Loan : decides on
    Loan ..> LoanStatus
```

How to read it:

- A **Student** requests any number of **Loans** over time; a loan is requested by exactly one student.
- A **Loan** is for exactly one **EquipmentItem**; an equipment item has any number of loans over time.
- An **EquipmentItem** belongs to exactly one **Category** (e.g. Microcontrollers, Sensors, Tools); a category has any number of equipment items.
- A **LabAssistant** decides on any number of **Loans**; a loan is decided on by zero or one lab assistant (zero while it is still `Requested`).
- `/availableQuantity` is derived: `totalQuantity` minus the number of `Approved` loans for that item. It is computed, not stored.

A rule that the diagram cannot show: **a student has at most one active loan (`Requested` or `Approved`) for the same equipment item.**

## ERD

```mermaid
erDiagram
    students ||--o{ loans : requests
    equipment_items ||--o{ loans : "is for"
    categories ||--o{ equipment_items : "belongs to"
    lab_assistants |o--o{ loans : "decides on"
    students {
        integer id PK
        text name
        text email UK
        text group_name
    }
    lab_assistants {
        integer id PK
        text name
        text email UK
    }
    categories {
        integer id PK
        text name UK
    }
    equipment_items {
        integer id PK
        integer category_id FK
        text name
        text description
        integer total_quantity
    }
    loans {
        integer id PK
        integer student_id FK
        integer equipment_item_id FK
        integer lab_assistant_id FK
        text purpose
        text requested_at
        date due_date
        text status
    }
    outbox {
        integer id PK
        text recipient
        text subject
        text created_at
        text sent_at
    }
```

`outbox` holds e-mails waiting to be sent (see [ADR-001](../4-architecture/README.md)). It is a technical table, so it belongs to the ERD and not to the domain class diagram.

## From the class diagram to the ERD

| In the class diagram | In the ERD | Rule used |
|---|---|---|
| class `Student` | table `students` | a class becomes a table; its name is plural and snake_case |
| — (domain classes have no identifiers) | `id PK` in every table | every table needs a primary key so other tables can reference it |
| `Student.groupName` | `students.group_name` | attributes become columns; camelCase in classes becomes snake_case in the database |
| `email` of `Student` / `LabAssistant`; `Category.name` | `UK` | a value that must not repeat becomes a unique key |
| `Student "1" -- "0..*" Loan` | `loans.student_id FK` | one-to-many: the foreign key is on the "many" side |
| `Loan "0..*" -- "1" EquipmentItem` | `loans.equipment_item_id FK` | one-to-many: the foreign key is on the "many" side |
| `EquipmentItem "0..*" -- "1" Category` | `equipment_items.category_id FK` | one-to-many: the foreign key is on the "many" side |
| `LabAssistant "0..1" -- "0..*" Loan` | `loans.lab_assistant_id FK` (nullable) | optional one-to-many: the foreign key is on the "many" side and may be null |
| `status : LoanStatus` | `loans.status` | an enumeration becomes a text column with a fixed list of values |
| `/availableQuantity` | — | derived attribute: computed with a query, not stored |

**A rule the ERD cannot express — and where it will be enforced:**

- **At most one active loan (`Requested` or `Approved`) per student and equipment item (BR-2):** enforced by a partial unique index in the database (`loans (student_id, equipment_item_id) WHERE status IN ('Requested', 'Approved')`).
- **Total quantity is at least 1 (BR-1):** enforced by a `CHECK (total_quantity >= 1)` constraint in the database schema.
