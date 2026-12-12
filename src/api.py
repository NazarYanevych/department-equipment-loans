"""The API container of Department Equipment Loans.

Run:   py src/api.py   (or python3 src/api.py)
Then open http://127.0.0.1:8000/equipment
"""
import json
import re
from http.server import BaseHTTPRequestHandler, HTTPServer

import db as database
import loans


class Api(BaseHTTPRequestHandler):
    db = None

    def do_GET(self):
        if self.path == "/equipment":                                           # UC1 Browse Equipment
            return self.answer(200, loans.available_equipment(self.db))
        match = re.fullmatch(r"/loans/(\d+)", self.path)
        if match:
            return self.run(200, loans.get, int(match[1]))
        self.answer(404, {"error": "no such address"})

    def do_POST(self):
        if self.path == "/loans":                                               # UC2 Request Loan
            body = self.read_json()
            required = ("studentId", "equipmentItemId", "purpose", "dueDate")
            if not all(key in body for key in required):
                return self.answer(400, {"error": "studentId, equipmentItemId, purpose and dueDate are required"})
            return self.run(
                201,
                loans.request_loan,
                body["studentId"],
                body["equipmentItemId"],
                body["purpose"],
                body["dueDate"],
            )
        match = re.fullmatch(r"/loans/(\d+)/(approve|decline|cancel|recordReturn)", self.path)
        if match:                                                               # UC3, UC4, UC5
            body = self.read_json()
            return self.run(200, loans.change, int(match[1]), match[2], body.get("labAssistantId"))
        self.answer(404, {"error": "no such address"})

    def run(self, success_status, operation, *arguments):
        try:
            self.answer(success_status, operation(self.db, *arguments))
        except loans.NotAllowed as rule:
            self.answer(409, {"error": str(rule), **rule.details})
        except loans.NotFound as missing:
            self.answer(404, {"error": str(missing)})

    def read_json(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
            return json.loads(self.rfile.read(length) or b"{}")
        except json.JSONDecodeError:
            return {}

    def answer(self, status, body):
        data = json.dumps(body, ensure_ascii=False, indent=2).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass


def serve(db, port=8000):
    Api.db = db
    return HTTPServer(("127.0.0.1", port), Api)


if __name__ == "__main__":
    server = serve(database.connect("equipment_loans.db", demo_data=True))
    print("Department Equipment Loans API: http://127.0.0.1:8000/equipment   (stop with Ctrl+C)")
    server.serve_forever()
