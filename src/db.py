"""The Database container of Department Equipment Loans: one SQLite file.

The tables match the ERD of docs/2-structure — same names, same keys.
"""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS students (
  id         INTEGER PRIMARY KEY,
  name       TEXT NOT NULL,
  email      TEXT NOT NULL UNIQUE,
  group_name TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS lab_assistants (
  id    INTEGER PRIMARY KEY,
  name  TEXT NOT NULL,
  email TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS categories (
  id   INTEGER PRIMARY KEY,
  name TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS equipment_items (
  id             INTEGER PRIMARY KEY,
  category_id    INTEGER NOT NULL REFERENCES categories (id),
  name           TEXT NOT NULL,
  description    TEXT NOT NULL,
  total_quantity INTEGER NOT NULL CHECK (total_quantity >= 1)
);
CREATE TABLE IF NOT EXISTS loans (
  id                INTEGER PRIMARY KEY,
  student_id        INTEGER NOT NULL REFERENCES students (id),
  equipment_item_id INTEGER NOT NULL REFERENCES equipment_items (id),
  lab_assistant_id  INTEGER REFERENCES lab_assistants (id),
  purpose           TEXT NOT NULL,
  requested_at      TEXT NOT NULL,
  due_date          TEXT NOT NULL,
  status            TEXT NOT NULL CHECK (status IN ('Requested', 'Approved', 'Declined', 'Cancelled', 'Returned'))
);
-- BR-2: a student has at most one active loan (Requested or Approved) for the same equipment item
CREATE UNIQUE INDEX IF NOT EXISTS one_active_loan_per_item
  ON loans (student_id, equipment_item_id) WHERE status IN ('Requested', 'Approved');
-- ADR-001: e-mails waiting to be sent
CREATE TABLE IF NOT EXISTS outbox (
  id         INTEGER PRIMARY KEY,
  recipient  TEXT NOT NULL,
  subject    TEXT NOT NULL,
  created_at TEXT NOT NULL,
  sent_at    TEXT
);
"""

DEMO_DATA = """
INSERT INTO lab_assistants (id, name, email) VALUES
  (1, 'Olena Kovalenko', 'o.kovalenko@uni.example'),
  (2, 'Taras Melnyk',    't.melnyk@uni.example');
INSERT INTO categories (id, name) VALUES
  (1, 'Microcontrollers'),
  (2, 'Measurement'),
  (3, 'Soldering');
INSERT INTO equipment_items (id, category_id, name, description, total_quantity) VALUES
  (1, 1, 'Arduino Uno Kit',      'Board, breadboard, jumper wires and basic sensors.', 2),
  (2, 2, 'Digital Oscilloscope', 'Dual-channel 100 MHz benchtop oscilloscope.',        1),
  (3, 3, 'Soldering Station',    'Temperature-controlled soldering iron with stand.',   1);
INSERT INTO students (id, name, email, group_name) VALUES
  (1, 'Ana Shevchuk',  'ana.shevchuk@student.uni.example',  'IPZ-33'),
  (2, 'Borys Tkachuk', 'borys.tkachuk@student.uni.example', 'IPZ-33'),
  (3, 'Daryna Bondar', 'daryna.bondar@student.uni.example', 'IPZ-31');
"""


def connect(path="equipment_loans.db", demo_data=False):
    """Open the SQLite database, enable foreign keys, ensure schema, and optionally seed demo data."""
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript(SCHEMA)
    if demo_data and db.execute("SELECT COUNT(*) FROM equipment_items").fetchone()[0] == 0:
        db.executescript(DEMO_DATA)
    return db
