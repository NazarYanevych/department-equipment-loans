"""Tests from the Loan state machine and state-event table of docs/3-behavior.

Run:   py -m unittest discover -s tests -v
"""
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import db as database  # noqa: E402
import loans  # noqa: E402


class StateMachineTable(unittest.TestCase):
    """Every arrow in the diagram works; every other (state, event) pair is rejected."""

    def test_every_transition_of_the_diagram(self):
        self.assertEqual(loans.next_state("Requested", "approve"), "Approved")
        self.assertEqual(loans.next_state("Requested", "decline"), "Declined")
        self.assertEqual(loans.next_state("Requested", "cancel"), "Cancelled")
        self.assertEqual(loans.next_state("Approved", "recordReturn"), "Returned")
        self.assertEqual(loans.next_state("Approved", "cancel"), "Cancelled")  # finding F1

    def test_every_other_pair_is_rejected(self):
        states = ["Requested", "Approved", "Declined", "Cancelled", "Returned"]
        events = ["approve", "decline", "cancel", "recordReturn"]
        allowed = set(loans.TRANSITIONS)
        self.assertEqual(len(allowed), 5)
        for state in states:
            for event in events:
                if (state, event) not in allowed:
                    with self.assertRaises(loans.NotAllowed, msg=f"{state} x {event}"):
                        loans.next_state(state, event)


class LifeCycleInTheDatabase(unittest.TestCase):
    """TC1-TC5 from docs/3-behavior through real database operations."""

    def setUp(self):
        self.db = database.connect(":memory:", demo_data=True)
        self.now = datetime(2026, 12, 12, 10, 0, tzinfo=timezone.utc)
        self.addCleanup(self.db.close)

    def request_item(self, student_id, item_id):
        return loans.request_loan(self.db, student_id, item_id, "Lab project", "2026-12-20", self.now)

    def test_tc1_approve_and_return(self):
        loan = self.request_item(1, 2)
        self.assertEqual(loans.change(self.db, loan["id"], "approve", lab_assistant_id=1)["status"], "Approved")
        self.assertEqual(loans.change(self.db, loan["id"], "recordReturn", lab_assistant_id=1)["status"], "Returned")

    def test_tc2_guard_no_available_unit(self):
        first, second = self.request_item(1, 2), self.request_item(2, 2)  # item 2 has total_quantity = 1
        loans.change(self.db, first["id"], "approve", lab_assistant_id=1)
        with self.assertRaises(loans.NotAllowed):
            loans.change(self.db, second["id"], "approve", lab_assistant_id=1)
        self.assertEqual(loans.get(self.db, second["id"])["status"], "Requested")

    def test_tc3_cancel_after_approval_frees_unit(self):  # finding F1
        loan = self.request_item(1, 2)
        loans.change(self.db, loan["id"], "approve", lab_assistant_id=1)
        self.assertEqual(loans.available_quantity(self.db, 2), 0)
        cancelled = loans.change(self.db, loan["id"], "cancel")
        self.assertEqual(cancelled["status"], "Cancelled")
        self.assertEqual(loans.available_quantity(self.db, 2), 1)

    def test_tc4_approve_after_cancel_is_rejected(self):  # finding F2
        loan = self.request_item(1, 2)
        loans.change(self.db, loan["id"], "cancel")
        with self.assertRaises(loans.NotAllowed):
            loans.change(self.db, loan["id"], "approve", lab_assistant_id=1)
        self.assertEqual(loans.get(self.db, loan["id"])["status"], "Cancelled")

    def test_tc5_record_return_when_requested_is_rejected(self):
        loan = self.request_item(1, 2)
        with self.assertRaises(loans.NotAllowed):
            loans.change(self.db, loan["id"], "recordReturn", lab_assistant_id=1)
        self.assertEqual(loans.get(self.db, loan["id"])["status"], "Requested")


if __name__ == "__main__":
    unittest.main()
