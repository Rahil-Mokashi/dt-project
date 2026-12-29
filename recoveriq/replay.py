"""Rulebook Replay: which recorded sends and retries would two rulebooks treat differently?

Read-only. It re-checks recorded times and never guesses: where the history has no time or notice for an action,
the answer is 'Not enough recorded data'. It says nothing about money or recovery rates."""
from datetime import timedelta

from . import db, planner
from .compliance import in_hours, next_open
from .fmt import dshort, pdt, tshort
from .rulebook import RULEBOOKS

UNKNOWN = "Not enough recorded data"
_SQL_ACTIONS = """
SELECT a.case_id, a.customer, a.ts, a.event, m.rail FROM audit a JOIN mandates m ON m.case_id = a.case_id
WHERE a.event = 'MSG_SENT' OR a.event = 'RETRY_RUN'
   OR (a.event = 'RECOVERED' AND a.actor = 'System' AND NOT EXISTS (
         SELECT 1 FROM audit r WHERE r.case_id = a.case_id AND r.event = 'RETRY_RUN'))
ORDER BY a.ts, a.n"""
_SQL_SCHEDULED = """
SELECT c.id AS case_id, c.name AS customer, c.next_retry_at AS ts, c.retries, m.rail,
       (SELECT n.sent_at FROM notices n WHERE n.case_id = c.id AND n.ref = m.ref ORDER BY n.id DESC LIMIT 1) AS sent_at,
       (SELECT MAX(n.sent_at) FROM notices n WHERE n.case_id = c.id AND n.ref = m.ref AND n.debit_at = c.next_retry_at) AS own_notice
FROM cases c JOIN mandates m ON m.case_id = c.id
WHERE c.next_retry_at IS NOT NULL AND c.status IN ('ANALYSED', 'ACTION_TAKEN', 'ESCALATED')
ORDER BY c.next_retry_at, c.id"""
_SQL_UNRECORDED = """
SELECT c.id AS case_id, c.name AS customer, c.retries - COUNT(a.n) AS missing FROM cases c
LEFT JOIN audit a ON a.case_id = c.id AND (a.event = 'RETRY_RUN' OR (a.event = 'RECOVERED' AND a.actor = 'Customer'
     AND a.detail LIKE '%retry succeeded%'))
GROUP BY c.id HAVING missing > 0 ORDER BY c.id"""


def _show(t):
    return f"{dshort(t)}, {tshort(t)}"


def _allowed(when, reasons=()):
    return {"kind": "at", "when": when, "text": _show(when), "why": "; ".join(reasons)}


def _message(row, book):
    t = pdt(row["ts"])
    return _allowed(t) if in_hours(t, book) else _allowed(next_open(t, book), [f"outside {book.hours_text}"])


def _past_retry(row, book):
    if book.fresh_notice:
        return {"kind": "unknown", "when": None, "text": UNKNOWN, "why": "no separate notice time was recorded for this retry"}
    return _allowed(*planner.next_slot(row["rail"], pdt(row["ts"]).replace(second=0), None, book))


def _scheduled(row, book, now):
    limit = min(book.rail_retries[row["rail"]], book.max_retries)
    if row["retries"] >= limit:
        return {"kind": "blocked", "when": None, "text": "Blocked", "why": f"{row['rail']} retry limit {limit} reached"}
    if not book.fresh_notice:
        return _allowed(*planner.next_slot(row["rail"], pdt(row["ts"]), pdt(row["sent_at"]) if row["sent_at"] else None, book))
    # A notice for exactly this retry may exist; if not, the earliest one could be sent is now.
    sent = pdt(row["own_notice"]) if row["own_notice"] else now
    slot = planner.next_slot(row["rail"], pdt(row["ts"]), sent, book)
    return _allowed(slot.when, [r.replace("notice must be", "this retry's own notice must be") for r in slot.reasons])


def _rule(x, y, b):
    if not y["why"]:
        return f"not in “{b.name}”: {x['why']}"
    return y["why"] if y["why"] != x["why"] else f"{y['why']}, then the next opening in {b.hours_text}"


def compare(conn, a_key, b_key):
    """Actions the two rulebooks treat differently. Runs SELECT statements only."""
    a, b = RULEBOOKS[a_key], RULEBOOKS[b_key]
    now = db.now(conn).replace(second=0)
    jobs = []
    for r in conn.execute(_SQL_ACTIONS):
        fn, kind = (_message, "Message sent") if r["event"] == "MSG_SENT" else (_past_retry, "Past retry")
        jobs.append((r, kind, fn(r, a), fn(r, b)))
    for r in conn.execute(_SQL_SCHEDULED):
        jobs.append((r, "Scheduled retry", _scheduled(r, a, now), _scheduled(r, b, now)))
    rows, unchanged = [], 0
    for r, kind, x, y in jobs:
        if (x["kind"], x["when"]) == (y["kind"], y["when"]):
            unchanged += 1
            continue
        result = "unknown" if "unknown" in (x["kind"], y["kind"]) else "blocked" if y["kind"] == "blocked" else \
            "allowed" if x["kind"] == "blocked" else "moved"
        rows.append(dict(case_id=r["case_id"], customer=r["customer"], kind=kind, recorded=_show(pdt(r["ts"])),
                         a=x["text"], b=y["text"], result=result,
                         rule=_rule(x, y, b)))
    if a != b:
        for r in conn.execute(_SQL_UNRECORDED):
            n = r["missing"]
            rows.append(dict(case_id=r["case_id"], customer=r["customer"], kind=f"{n} earlier retr{'y' if n == 1 else 'ies'}",
                             recorded="No time recorded", a=UNKNOWN, b=UNKNOWN, result="unknown",
                             rule="only a count was stored for these retries"))
    count = lambda k: sum(r["result"] == k for r in rows)
    return {"a": a, "b": b, "rows": rows, "unchanged": unchanged, "moved": count("moved"), "blocked": count("blocked"),
            "allowed": count("allowed"), "unknown": count("unknown"), "changed": len(rows) - count("unknown"), "now": now}
