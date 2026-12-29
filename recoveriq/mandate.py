"""Mandates, pre-debit notices and the check that runs before every automatic retry.

Everything here is simulated: references are made up, no notice leaves the app and no bank is contacted."""
from datetime import timedelta

from . import audit, classifier as C, db
from .fmt import TS, dshort, inr, pdt, tshort
from .rulebook import CARD, CURRENT, UPI

MERCHANT = "StudyPro (made-up demo business)"
MAX_AMOUNT = {"Basic": 500, "Premium": 1000}
NEEDS_NEW_METHOD = (C.EXPIRED_CARD, C.INVALID_ACCOUNT)
_FIXED_RAIL = {"SP-1042": CARD, "SP-1730": UPI}  # the two cases the demo walkthrough relies on


def rail_for(case):
    """Made-up but repeatable payment method. Does not touch the seed's random generator."""
    if case["id"] in _FIXED_RAIL:
        return _FIXED_RAIL[case["id"]]
    if case["decline_code"] == 54 or case["retries"] >= CURRENT.max_retries:
        return CARD
    return CARD if int(case["id"][3:]) % 3 == 0 else UPI


def reference(case_id, rail, version=1):
    return f"DEMO-{rail}-{case_id[3:]}-{version:02d}"


def backfill(conn):
    """Give every case that has none a mandate and the notice for its original debit. Writes no audit entries."""
    for c in conn.execute("SELECT * FROM cases WHERE id NOT IN (SELECT case_id FROM mandates)").fetchall():
        rail = rail_for(c)
        ref = reference(c["id"], rail)
        conn.execute("INSERT INTO mandates(case_id, rail, ref, max_amount) VALUES (?,?,?,?)",
                     (c["id"], rail, ref, MAX_AMOUNT[c["tier"]]))
        sent = (pdt(c["fail_at"]) - timedelta(hours=26)).strftime(TS)
        _add_notice(conn, c, ref, c["fail_at"], sent, f"Monthly renewal of the {c['tier']} plan")


def _add_notice(conn, case, ref, debit_at, sent_at, reason):
    conn.execute("INSERT INTO notices(case_id, ref, debit_at, sent_at, amount, reason) VALUES (?,?,?,?,?,?)",
                 (case["id"], ref, debit_at, sent_at, case["amount"], reason))


def get(conn, case_id):
    return dict(conn.execute("SELECT * FROM mandates WHERE case_id=?", (case_id,)).fetchone())


def notice(conn, case_id):
    """Latest notice for the case's current mandate, or None."""
    r = conn.execute("SELECT n.* FROM notices n JOIN mandates m ON m.case_id=n.case_id AND m.ref=n.ref "
                     "WHERE n.case_id=? ORDER BY n.id DESC LIMIT 1", (case_id,)).fetchone()
    return dict(r) if r else None


def all_off(conn):
    """{case_id: 'cancelled' | 'skipped'} for cases whose automatic debits the customer turned off."""
    return {r[0]: r[1] for r in conn.execute(
        "SELECT case_id, CASE WHEN status='CANCELLED' THEN 'cancelled' ELSE 'skipped' END FROM mandates "
        "WHERE status='CANCELLED' OR skipped_at IS NOT NULL")}


def off(m):
    return "cancelled" if m["status"] == "CANCELLED" else "skipped" if m["skipped_at"] else None


def check(m, n, case, now, rulebook=CURRENT):
    """Checks before an automatic retry, on top of the six-point gate. Returns {'checks', 'ok', 'result', 'route'}."""
    limit = min(rulebook.rail_retries[m["rail"]], rulebook.max_retries)
    ready = pdt(n["sent_at"]) + timedelta(hours=rulebook.notice_hours) if n else None
    rows = [  # key, name, rule, ok, value, audit result, route
        ("active", "Mandate active", "The customer has not cancelled it", m["status"] == "ACTIVE",
         m["status"].capitalize(), "FAIL mandate cancelled", "block"),
        ("skipped", "Debit not skipped", "The customer has not skipped this debit", not m["skipped_at"],
         "Skipped" if m["skipped_at"] else "Not skipped", "FAIL debit skipped", "block"),
        ("amount", "Amount within mandate", f"At most {inr(m['max_amount'])}", case["amount"] <= m["max_amount"],
         inr(case["amount"]), "FAIL mandate amount", "block"),
        ("rail_limit", f"{m['rail']} retry limit", f"Max {limit} retries on {m['rail']}", case["retries"] < limit,
         f"{case['retries']} of {limit}", f"FAIL retries {case['retries']}/{limit}", "escalate"),
        ("notice", "Notice given", f"Sent at least {rulebook.notice_hours} hours before", bool(ready and now >= ready),
         f"{dshort(n['sent_at'])}, {tshort(pdt(n['sent_at']))}" if n else "None", "FAIL notice under 24 h", "defer"),
    ]
    checks = [dict(key=k, name=a, rule=b, ok=ok, value=v) for k, a, b, ok, v, _, _ in rows]
    bad = next((r for r in rows if not r[3]), None)
    return {"checks": checks, "ok": bad is None, "result": bad[5] if bad else "PASS mandate", "route": bad[6] if bad else "ok"}


# ---------- customer actions; the caller has already asked for the simulated approval ----------
def skip(conn, case):
    conn.execute("UPDATE mandates SET skipped_at=? WHERE case_id=?", (db.now_str(conn), case["id"]))
    audit.log(conn, case["id"], case["name"], "DEBIT_SKIPPED", "—", "Customer",
              "Customer skipped this debit and its retries; the mandate stays active (simulated approval)", commit=False)


def cancel(conn, case):
    conn.execute("UPDATE mandates SET status='CANCELLED' WHERE case_id=?", (case["id"],))
    audit.log(conn, case["id"], case["name"], "MANDATE_CANCELLED", "—", "Customer",
              "Customer cancelled the mandate: no more automatic debits (simulated approval)", commit=False)


def register(conn, case, rail):
    """New payment method: replaces the mandate with a fresh one."""
    old = get(conn, case["id"])
    version = int(old["ref"].rsplit("-", 1)[1]) + 1
    ref = reference(case["id"], rail, version)
    conn.execute("UPDATE mandates SET rail=?, ref=?, status='ACTIVE', skipped_at=NULL, replaced=1 WHERE case_id=?",
                 (rail, ref, case["id"]))
    audit.log(conn, case["id"], case["name"], "MANDATE_CREATED", "—", "Customer",
              f"New {rail} mandate {ref} replaces {old['ref']} (simulated approval)", commit=False)
    return get(conn, case["id"])


def send_notice(conn, case, m, debit_at, reason):
    _add_notice(conn, case, m["ref"], debit_at, db.now_str(conn), reason)
    audit.log(conn, case["id"], case["name"], "NOTICE_SENT", "—", "System",
              f"Pre-debit notice for {dshort(debit_at)}, {tshort(pdt(debit_at))} (simulated)", commit=False)
