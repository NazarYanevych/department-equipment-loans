"""Loans: life cycle and operations for UC1 Browse Equipment, UC2 Request Loan,
UC3 Cancel Loan, UC4 Decide on Loan, and UC5 Record Return.

The state machine of docs/3-behavior lives in ONE place: TRANSITIONS and next_state().
"""
import sqlite3
from datetime import datetime, timezone


class NotAllowed(Exception):
    """A business rule says no. The API answers 409 Conflict."""

    def __init__(self, reason, **details):
        super().__init__(reason)
        self.details = details


class NotFound(Exception):
    """No such student, equipment item, lab assistant, or loan. The API answers 404 Not Found."""


# ---------------------------------------------------------------------------------------------------
# The Loan state machine: (state, event) -> next state. Any pair not listed here is rejected.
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
# ---------------------------------------------------------------------------------------------------


def available_quantity(db, equipment_item_id):
    """BR-1: totalQuantity minus the number of Approved loans for this item."""
    row = db.execute(
        "SELECT e.total_quantity - (SELECT COUNT(*) FROM loans l"
        " WHERE l.equipment_item_id = e.id AND l.status = 'Approved')"
        " FROM equipment_items e WHERE e.id = ?",
        (equipment_item_id,),
    ).fetchone()
    if row is None:
        raise NotFound(f"no equipment item {equipment_item_id}")
    return row[0]


def get(db, loan_id):
    row = db.execute(
        "SELECT id, student_id AS studentId, equipment_item_id AS equipmentItemId,"
        " lab_assistant_id AS labAssistantId, purpose, requested_at AS requestedAt,"
        " due_date AS dueDate, status FROM loans WHERE id = ?",
        (loan_id,),
    ).fetchone()
    if row is None:
        raise NotFound(f"no loan {loan_id}")
    return dict(row)


def active_loan(db, student_id, equipment_item_id):
    """The student's active loan (Requested or Approved) for this item (BR-2), or None."""
    row = db.execute(
        "SELECT id FROM loans WHERE student_id = ? AND equipment_item_id = ?"
        " AND status IN ('Requested', 'Approved')",
        (student_id, equipment_item_id),
    ).fetchone()
    return get(db, row["id"]) if row else None


def available_equipment(db):
    """UC1 Browse Equipment: every item with at least one available unit."""
    rows = db.execute(
        "SELECT e.id, e.name, e.description, e.total_quantity AS totalQuantity, c.name AS category"
        " FROM equipment_items e JOIN categories c ON c.id = e.category_id ORDER BY e.id"
    ).fetchall()
    items = [dict(r, availableQuantity=available_quantity(db, r["id"])) for r in rows]
    return [item for item in items if item["availableQuantity"] > 0]


def _notify(db, recipient, subject, now):
    """ADR-001: store the notification in outbox inside the same transaction."""
    db.execute(
        "INSERT INTO outbox (recipient, subject, created_at) VALUES (?, ?, ?)",
        (recipient, subject, now.isoformat()),
    )


def _assistant_inbox(db):
    row = db.execute("SELECT email FROM lab_assistants ORDER BY id LIMIT 1").fetchone()
    return row["email"] if row else "lab@department.uni.example"


def request_loan(db, student_id, equipment_item_id, purpose, due_date, now=None):
    """UC2 Request Loan: steps 4 to 6 of the main success scenario."""
    now = now or datetime.now(timezone.utc)
    with db:
        student = db.execute("SELECT * FROM students WHERE id = ?", (student_id,)).fetchone()
        item = db.execute("SELECT * FROM equipment_items WHERE id = ?", (equipment_item_id,)).fetchone()
        if student is None or item is None:
            raise NotFound("no such student or equipment item")
        existing = active_loan(db, student_id, equipment_item_id)
        if existing:                                                    # extension 4a
            raise NotAllowed("the student already has an active loan for this item", existing=existing)
        if available_quantity(db, equipment_item_id) == 0:              # extension 4b
            raise NotAllowed("the equipment item has no available units left")
        try:
            cursor = db.execute(
                "INSERT INTO loans (student_id, equipment_item_id, purpose, requested_at, due_date, status)"
                " VALUES (?, ?, ?, ?, ?, 'Requested')",
                (student_id, equipment_item_id, purpose, now.isoformat(), due_date),
            )
        except sqlite3.IntegrityError:
            raise NotAllowed(
                "the student already has an active loan for this item",
                existing=active_loan(db, student_id, equipment_item_id),
            ) from None
        _notify(db, _assistant_inbox(db), f"New loan request for '{item['name']}'", now)  # step 6 / ADR-001
    return get(db, cursor.lastrowid)


def change(db, loan_id, event, lab_assistant_id=None, now=None):
    """UC3, UC4, UC5: approve, decline, cancel, or recordReturn on an existing loan."""
    now = now or datetime.now(timezone.utc)
    with db:
        row = db.execute(
            "SELECT l.*, e.name AS item_name, s.email AS student_email"
            " FROM loans l JOIN equipment_items e ON e.id = l.equipment_item_id"
            " JOIN students s ON s.id = l.student_id WHERE l.id = ?",
            (loan_id,),
        ).fetchone()
        if row is None:
            raise NotFound(f"no loan {loan_id}")
        new_status = next_state(row["status"], event)
        if event == "approve" and available_quantity(db, row["equipment_item_id"]) == 0:  # guard
            raise NotAllowed("the equipment item has no available units left")
        if event in ("approve", "decline", "recordReturn") and lab_assistant_id is not None:
            if db.execute("SELECT 1 FROM lab_assistants WHERE id = ?", (lab_assistant_id,)).fetchone() is None:
                raise NotFound(f"no lab assistant {lab_assistant_id}")
            db.execute(
                "UPDATE loans SET status = ?, lab_assistant_id = ? WHERE id = ?",
                (new_status, lab_assistant_id, loan_id),
            )
        else:
            db.execute("UPDATE loans SET status = ? WHERE id = ?", (new_status, loan_id))
        if event == "cancel":
            _notify(db, _assistant_inbox(db), f"Loan for '{row['item_name']}' was cancelled", now)
        else:
            _notify(db, row["student_email"], f"Your loan for '{row['item_name']}': {new_status}", now)
    return get(db, loan_id)
