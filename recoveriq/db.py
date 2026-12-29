import os
import sqlite3
from datetime import datetime, timedelta

from .fmt import TS

DEFAULT_DB = os.environ.get(
    "RECOVERIQ_DB", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "recoveriq.db"))
DEMO_DATE = "2026-10-29"
DEFAULT_CLOCK = "14:20"
VERSION = 1  # PRAGMA user_version: 0 = before mandates, 1 = mandates and notices

SCHEMA = """
CREATE TABLE IF NOT EXISTS cases (
  id TEXT PRIMARY KEY, name TEXT, tier TEXT, tenure INTEGER, amount INTEGER, status TEXT,
  decline_code INTEGER, failure_type TEXT, fail_at TEXT,
  contacts INTEGER DEFAULT 0, retries INTEGER DEFAULT 0, access_until TEXT, on_time TEXT,
  opt_in INTEGER DEFAULT 1, consent_withdrawn_at TEXT, dnd INTEGER DEFAULT 0,
  hard_stop INTEGER DEFAULT 0, blocked_reason TEXT, message TEXT, message_source TEXT,
  next_retry_at TEXT, deferred_until TEXT, pause_until TEXT, confirmation_id TEXT,
  recovered_at TEXT, recovered_amount INTEGER DEFAULT 0
);
CREATE TABLE IF NOT EXISTS settings (k TEXT PRIMARY KEY, v TEXT);
CREATE TABLE IF NOT EXISTS audit (
  n INTEGER PRIMARY KEY, ts TEXT NOT NULL, case_id TEXT, customer TEXT, event TEXT NOT NULL,
  result TEXT, actor TEXT, detail TEXT, amount INTEGER
);
CREATE TABLE IF NOT EXISTS mandates (
  case_id TEXT PRIMARY KEY REFERENCES cases(id), rail TEXT NOT NULL CHECK (rail IN ('UPI','CARD')),
  ref TEXT NOT NULL, max_amount INTEGER NOT NULL,
  status TEXT NOT NULL DEFAULT 'ACTIVE' CHECK (status IN ('ACTIVE','CANCELLED')),
  skipped_at TEXT, replaced INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS notices (
  id INTEGER PRIMARY KEY, case_id TEXT NOT NULL REFERENCES cases(id), ref TEXT NOT NULL,
  debit_at TEXT NOT NULL, sent_at TEXT NOT NULL, amount INTEGER NOT NULL, reason TEXT NOT NULL,
  simulated INTEGER NOT NULL DEFAULT 1 CHECK (simulated = 1)
);
CREATE INDEX IF NOT EXISTS notices_case ON notices(case_id);
CREATE VIEW IF NOT EXISTS audit_gaps AS
SELECT n, case_id, event, ts, LAG(event) OVER w AS prev_event,
       (julianday(ts) - julianday(LAG(ts) OVER w)) * 1440 AS minutes
FROM audit WINDOW w AS (PARTITION BY case_id ORDER BY ts, n);
CREATE TRIGGER IF NOT EXISTS audit_no_update BEFORE UPDATE ON audit
BEGIN SELECT RAISE(ABORT, 'audit log is append-only'); END;
CREATE TRIGGER IF NOT EXISTS audit_no_delete BEFORE DELETE ON audit
BEGIN SELECT RAISE(ABORT, 'audit log is append-only'); END;
"""


def connect(path=None):
    conn = sqlite3.connect(path or DEFAULT_DB)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(conn, reset=False):
    """Create tables and seed on first run; reset=True rebuilds everything from the seed.
    An older database keeps its cases and audit rows and only gains what is missing."""
    version = conn.execute("PRAGMA user_version").fetchone()[0]
    if version > VERSION:
        raise RuntimeError(f"This database is version {version}; this app only knows up to {VERSION}.")
    if reset:
        for t in ("notices", "mandates", "audit", "cases", "settings"):
            conn.execute(f"DROP TABLE IF EXISTS {t}")  # dropping the table drops its triggers
    conn.executescript(SCHEMA)
    if not conn.execute("SELECT 1 FROM cases LIMIT 1").fetchone():
        from . import data_seed
        data_seed.seed(conn)
    from . import mandate
    mandate.backfill(conn)
    conn.execute("INSERT OR IGNORE INTO settings VALUES ('date', ?)", (DEMO_DATE,))
    conn.execute(f"PRAGMA user_version = {VERSION}")
    conn.commit()


def get_clock(conn):
    row = conn.execute("SELECT v FROM settings WHERE k='clock'").fetchone()
    return row["v"] if row else DEFAULT_CLOCK


def set_clock(conn, hhmm):
    hhmm = datetime.strptime(hhmm, "%H:%M").strftime("%H:%M")  # validate
    conn.execute("INSERT OR REPLACE INTO settings VALUES ('clock', ?)", (hhmm,))
    conn.commit()


def get_date(conn):
    row = conn.execute("SELECT v FROM settings WHERE k='date'").fetchone()
    return row["v"] if row else DEMO_DATE


def next_date(conn):
    """Move the demo calendar one day forward. The clock time stays the same."""
    d = datetime.strptime(get_date(conn), "%Y-%m-%d") + timedelta(days=1)
    conn.execute("INSERT OR REPLACE INTO settings VALUES ('date', ?)", (d.strftime("%Y-%m-%d"),))
    conn.commit()


def now(conn):
    """Demo clock as a datetime (stored demo date + stored HH:MM + live seconds). Never the system date."""
    h, m = map(int, get_clock(conn).split(":"))
    d = datetime.strptime(get_date(conn), "%Y-%m-%d")
    return d.replace(hour=h, minute=m, second=datetime.now().second)


def now_str(conn):
    return now(conn).strftime(TS)
