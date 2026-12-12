"""UC2 Request Loan — vertical slice tests: HTTP client -> API -> SQLite database.

Run:   py -m unittest discover -s tests -v
"""
import json
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import api  # noqa: E402
import db as database  # noqa: E402


class RequestLoanApi(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.database_file = str(Path(folder.name) / "test.db")
        database.connect(self.database_file, demo_data=True).close()
        self.server = api.serve(None, port=0)
        self.address = f"http://127.0.0.1:{self.server.server_port}"
        ready = threading.Event()

        def run():
            api.Api.db = database.connect(self.database_file)
            ready.set()
            self.server.serve_forever(poll_interval=0.05)
            api.Api.db.close()

        thread = threading.Thread(target=run, daemon=True)
        thread.start()
        ready.wait()
        self.addCleanup(thread.join)
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)

    def call(self, method, path, body=None):
        request = urllib.request.Request(
            self.address + path,
            method=method,
            data=json.dumps(body).encode() if body is not None else None,
            headers={"Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(request) as response:
                return response.status, json.loads(response.read())
        except urllib.error.HTTPError as error:
            with error:
                return error.code, json.loads(error.read())

    def stored(self, sql):
        db = database.connect(self.database_file)
        try:
            return [tuple(row) for row in db.execute(sql).fetchall()]
        finally:
            db.close()

    def test_main_success_scenario(self):
        status, items = self.call("GET", "/equipment")
        self.assertEqual((status, len(items)), (200, 3))
        status, loan = self.call(
            "POST",
            "/loans",
            {"studentId": 1, "equipmentItemId": 2, "purpose": "Circuit debugging", "dueDate": "2026-12-20"},
        )
        self.assertEqual(status, 201)
        self.assertEqual(loan["status"], "Requested")
        status, fetched = self.call("GET", f"/loans/{loan['id']}")
        self.assertEqual((status, fetched["equipmentItemId"], fetched["studentId"]), (200, 2, 1))
        self.assertEqual(
            self.stored("SELECT recipient, subject FROM outbox"),
            [("o.kovalenko@uni.example", "New loan request for 'Digital Oscilloscope'")],
        )

    def test_extension_4a_student_already_has_active_loan_for_item(self):
        self.call(
            "POST",
            "/loans",
            {"studentId": 1, "equipmentItemId": 2, "purpose": "First", "dueDate": "2026-12-20"},
        )
        status, answer = self.call(
            "POST",
            "/loans",
            {"studentId": 1, "equipmentItemId": 2, "purpose": "Duplicate", "dueDate": "2026-12-21"},
        )
        self.assertEqual((status, answer["error"]), (409, "the student already has an active loan for this item"))
        self.assertEqual((answer["existing"]["equipmentItemId"], answer["existing"]["status"]), (2, "Requested"))

    def test_extension_4b_equipment_has_no_available_units(self):
        _, first = self.call(
            "POST",
            "/loans",
            {"studentId": 1, "equipmentItemId": 2, "purpose": "First", "dueDate": "2026-12-20"},
        )
        self.call("POST", f"/loans/{first['id']}/approve", {"labAssistantId": 1})
        status, answer = self.call(
            "POST",
            "/loans",
            {"studentId": 2, "equipmentItemId": 2, "purpose": "Second", "dueDate": "2026-12-20"},
        )
        self.assertEqual((status, answer["error"]), (409, "the equipment item has no available units left"))
        _, items = self.call("GET", "/equipment")
        self.assertNotIn(2, [item["id"] for item in items])

    def test_decide_and_cancel_through_the_api(self):
        _, loan = self.call(
            "POST",
            "/loans",
            {"studentId": 3, "equipmentItemId": 1, "purpose": "Sensors", "dueDate": "2026-12-20"},
        )
        status, approved = self.call("POST", f"/loans/{loan['id']}/approve", {"labAssistantId": 1})
        self.assertEqual((status, approved["status"]), (200, "Approved"))
        status, _ = self.call("POST", f"/loans/{loan['id']}/decline", {"labAssistantId": 1})
        self.assertEqual(status, 409)
        status, cancelled = self.call("POST", f"/loans/{loan['id']}/cancel")
        self.assertEqual((status, cancelled["status"]), (200, "Cancelled"))

    def test_unknown_things_and_bad_requests(self):
        self.assertEqual(
            self.call(
                "POST",
                "/loans",
                {"studentId": 99, "equipmentItemId": 2, "purpose": "m", "dueDate": "2026-12-20"},
            )[0],
            404,
        )
        self.assertEqual(self.call("GET", "/loans/99")[0], 404)
        self.assertEqual(self.call("POST", "/loans", {"studentId": 1})[0], 400)


if __name__ == "__main__":
    unittest.main()
