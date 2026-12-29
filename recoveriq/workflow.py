"""Workflow state machine plus every action that changes a case. Each transition is audited."""
import heapq
from datetime import timedelta

from . import audit, classifier, compliance, db, mandate, message_check, planner, strategy
from .fmt import TS, dshort, pdt, tshort
from .rulebook import CURRENT

STATES = ["FAILED", "ANALYSED", "ACTION_TAKEN", "RECOVERED", "ESCALATED", "HARD_STOP"]
OPEN = ("FAILED", "ANALYSED", "ACTION_TAKEN", "ESCALATED")
TRANSITIONS = {
    "FAILED": {"ANALYSED", "ESCALATED", "HARD_STOP"},
    "ANALYSED": {"ACTION_TAKEN", "ESCALATED", "HARD_STOP", "RECOVERED"},
    "ACTION_TAKEN": {"RECOVERED", "ESCALATED", "HARD_STOP"},
    "ESCALATED": {"HARD_STOP", "RECOVERED"},
    "RECOVERED": set(),
    "HARD_STOP": set(),
}
_EVENT = {"ANALYSED": "STRATEGY", "ACTION_TAKEN": "MSG_SENT", "RECOVERED": "RECOVERED",
          "ESCALATED": "ESCALATED", "HARD_STOP": "HARD_STOP"}


class IllegalTransition(Exception):
    pass


# ---------- helpers ----------
def get_case(conn, case_id):
    r = conn.execute("SELECT * FROM cases WHERE id=?", (case_id,)).fetchone()
    return dict(r) if r else None


def _set(conn, case_id, **kw):
    conn.execute(f"UPDATE cases SET {', '.join(k + '=?' for k in kw)} WHERE id=?", (*kw.values(), case_id))


def _log(conn, case, event, result, actor, detail, amount=None):
    return audit.log(conn, case["id"], case["name"], event, result, actor, detail, amount)


def transition(conn, case_id, new, actor, reason, event=None, result="—", amount=None):
    """Move a case to `new`, or raise IllegalTransition. Writes the audit entry with its reason."""
    case = get_case(conn, case_id)
    if new not in TRANSITIONS[case["status"]]:
        raise IllegalTransition(f"{case['status']} → {new} is not allowed")
    _set(conn, case_id, status=new)
    if new == "ESCALATED":
        _set(conn, case_id, next_retry_at=None)  # a person decides from here
    return _log(conn, case, event or _EVENT[new], result, actor, f"{case['status']} → {new}: {reason}", amount)


# ---------- retry times ----------
def next_retry_slot(conn, case, earliest):
    """First permitted time for an automatic retry of this case at or after `earliest`."""
    m, n = mandate.get(conn, case["id"]), mandate.notice(conn, case["id"])
    return planner.next_slot(m["rail"], earliest, pdt(n["sent_at"]) if n else None, CURRENT)


def planned_slot(conn, case):
    """Permitted time for the low-balance retry this strategy wants, or None if there will be no automatic retry."""
    ideal = strategy.plan(case)["retry_at"]
    if not ideal or mandate.off(mandate.get(conn, case["id"])):
        return None
    now = db.now(conn)
    return next_retry_slot(conn, case, pdt(ideal) if pdt(ideal) > now else now + timedelta(hours=2))


def plan_for(conn, case):
    """The case's strategy with the retry time that will really be used."""
    if case["status"] not in ("FAILED", "ANALYSED", "ACTION_TAKEN"):
        return strategy.plan(case)  # closed or with a person: show the original plan
    if case["next_retry_at"] and case["status"] == "ACTION_TAKEN":
        return strategy.plan(case, _runs_at(conn, case))
    slot = planned_slot(conn, case)
    return strategy.plan(case, slot.when.strftime(TS) if slot else None)


def _runs_at(conn, case):
    """When a scheduled retry will really run: not in the past and not in a blocked window."""
    return next_retry_slot(conn, case, max(pdt(case["next_retry_at"]), db.now(conn))).when.strftime(TS)


def upcoming_debit(conn, case):
    """Time of the next automatic debit that is scheduled or planned, or None."""
    if case["status"] not in ("ANALYSED", "ACTION_TAKEN", "ESCALATED") or mandate.off(mandate.get(conn, case["id"])):
        return None
    if case["next_retry_at"]:
        return _runs_at(conn, case)
    return plan_for(conn, case)["retry_at"] if case["status"] == "ANALYSED" else None


def explain_time(conn, case):
    """Plain sentence: when the next automatic retry runs and why then."""
    m = mandate.get(conn, case["id"])
    if case["status"] == "FAILED":
        return "No retry is planned yet. This case has not been classified."
    if case["status"] in ("RECOVERED", "HARD_STOP"):
        return "No retry is planned. This case is closed."
    if mandate.off(m):
        what = "skipped this debit" if mandate.off(m) == "skipped" else "cancelled the mandate"
        return f"No automatic retry will run. The customer {what}."
    at = upcoming_debit(conn, case)
    if not at:
        return ("No automatic retry is planned. A person is handling this case." if case["status"] == "ESCALATED"
                else "No automatic retry is planned. The customer has to add a new payment method first.")
    when = lambda t: f"{dshort(t)}, {tshort(pdt(t))}"
    verb = "is set for" if case["next_retry_at"] else "would run on"
    if case["next_retry_at"] and case["next_retry_at"] != at:
        why = planner.why_blocked(m["rail"], pdt(case["next_retry_at"]))
        return (f"The next retry was set for {when(case['next_retry_at'])}, " +
                (f"which is blocked ({why}). It can run on {when(at)}." if why else f"and is overdue. It can run from {when(at)}."))
    rail = ("outside the reported UPI peak windows" if m["rail"] == "UPI"
            else "and this case pays by card, so UPI peak windows do not apply")
    return f"The next retry {verb} {when(at)}. That is inside our {CURRENT.hours_text} hours, {rail}."


# ---------- classification + strategy ----------
def _when(slot):
    """'30 Oct, 9:00 AM (moved: UPI peak window ...)'"""
    return f"{dshort(slot.when)}, {tshort(slot.when)}" + (f" (moved: {'; '.join(slot.reasons)})" if slot.reasons else "")


def classify_and_draft(conn, case_id, actor="Agent"):
    case = get_case(conn, case_id)
    c = classifier.classify(case["decline_code"])
    _set(conn, case_id, failure_type=c["type"])
    case["failure_type"] = c["type"]
    _log(conn, case, "CLASSIFIED", "—", actor, c["rule"])
    p = plan_for(conn, case)
    transition(conn, case_id, "ANALYSED", actor, f"strategy: {p['name']}")
    if p["action"] == "message":
        text, src = strategy.generate_message(case, p)
        _set(conn, case_id, message=text, message_source=src)
    elif p["action"] == "silent_retry":
        slot = next_retry_slot(conn, case, db.now(conn) + timedelta(hours=2))
        _set(conn, case_id, next_retry_at=slot.when.strftime(TS))
        transition(conn, case_id, "ACTION_TAKEN", "System", f"silent retry at {_when(slot)}, no message sent",
                   event="RETRY_SCHEDULED")
    else:
        transition(conn, case_id, "ESCALATED", actor, "fraud hold: human review, never auto-retried")
    conn.commit()


def run_cycle(conn):
    """Classify FAILED cases, draft strategies, run every due retry in time order. Never sends owner-approval messages.
    'retried' counts retries that reached the (simulated) gateway; the rest are 'deferred' or 'blocked'."""
    done = {"classified": 0, "retried": 0, "deferred": 0, "blocked": 0}
    for r in conn.execute("SELECT id FROM cases WHERE status='FAILED' ORDER BY id").fetchall():
        classify_and_draft(conn, r["id"])
        done["classified"] += 1
    due = [(r["next_retry_at"], r["id"]) for r in conn.execute(
        "SELECT c.id, c.next_retry_at FROM cases c JOIN mandates m ON m.case_id=c.id WHERE c.next_retry_at<=? AND "
        "(c.status='ACTION_TAKEN' OR (m.replaced=1 AND c.status IN ('ANALYSED','ESCALATED')))", (db.now_str(conn),))]
    heapq.heapify(due)
    while due:
        _, case_id = heapq.heappop(due)
        res = attempt_retry(conn, case_id)
        done["retried" if res["ok"] else "deferred" if res["outcome"] == "defer" else "blocked"] += 1
    return done


# ---------- gated actions ----------
def _route_block(conn, case, gate, what, now):
    """Apply the routing rules after a failed gate. Returns the routing action."""
    action, res = gate["route"], gate["result"]
    if action == "hard_stop":
        _log(conn, case, "BLOCKED", res, "System", f"{what} blocked: hard-stop flag set, no contact or retry")
    elif action == "escalate":
        reason = "RETRY_LIMIT" if "retries" in gate["failed"] else "CONTACT_CAP"
        _set(conn, case["id"], blocked_reason=reason)
        if "ESCALATED" in TRANSITIONS[case["status"]]:
            why = "4th contact prevented" if reason == "CONTACT_CAP" else "next retry prevented"
            transition(conn, case["id"], "ESCALATED", "System", f"{what} blocked ({res[5:]}), {why}", result=res)
        else:
            _log(conn, case, "BLOCKED", res, "System", f"{what} blocked: {res[5:]}")
    elif action == "defer":
        nxt = (compliance.next_open(now) if what == "message" else next_retry_slot(conn, case, now).when).strftime(TS)
        _set(conn, case["id"], **({"deferred_until": nxt} if what == "message" else {"next_retry_at": nxt}))
        _log(conn, case, "DEFERRED", res, "System",
             f"{what} blocked outside 9 AM–8 PM IST (demo clock {tshort(now)}); moved to {dshort(nxt)}, {tshort(pdt(nxt))}")
    elif action == "paytrack_only":
        _set(conn, case["id"], blocked_reason="DND")
        _log(conn, case, "BLOCKED", res, "System", "Number on DND: no WhatsApp/SMS, PayTrack status only")
    else:
        paused = gate["checks"][3]["value"].startswith("Paused")
        _set(conn, case["id"], blocked_reason="PAUSED" if paused else "CONSENT")
        _log(conn, case, "BLOCKED", res, "System", f"{what} blocked: consent {gate['checks'][3]['value'].lower()}")
    return action


def send_message(conn, case_id, actor="Owner"):
    """Approve and send the drafted message (simulated). Returns {'ok', 'outcome', 'msg'}."""
    case = get_case(conn, case_id)
    now = db.now(conn)
    gate = compliance.check(case, now, "message")
    _log(conn, case, "GATE_CHECK", gate["result"], "System", "Pre-send compliance check")
    if not gate["ok"]:
        out = _route_block(conn, case, gate, "message", now)
        conn.commit()
        return {"ok": False, "outcome": out, "msg": f"Blocked: {gate['result']}"}
    if case["status"] != "ANALYSED" or not case["message"]:
        return {"ok": False, "outcome": "state", "msg": f"Cannot send in state {case['status']}"}
    p = plan_for(conn, case)
    problems = message_check.check(case, case["message"], p["retry_at"])
    if problems:
        _log(conn, case, "BLOCKED", "FAIL message check", "System", "Message not sent. " + "; ".join(problems))
        conn.commit()
        return {"ok": False, "outcome": "message", "msg": "Not sent. " + "; ".join(problems), "problems": problems}
    slot = planned_slot(conn, case)
    _set(conn, case_id, contacts=case["contacts"] + 1, deferred_until=None)
    transition(conn, case_id, "ACTION_TAKEN", actor, "WhatsApp message sent (simulated)", result=gate["result"])
    if slot:
        _set(conn, case_id, next_retry_at=slot.when.strftime(TS))
        _log(conn, case, "RETRY_SCHEDULED", "—", "System", f"Retry scheduled {_when(slot)}")
    conn.commit()
    return {"ok": True, "outcome": "sent", "msg": "Message sent (simulated)"}


def _refuse_automatic(conn, case, now):
    """Rules that apply only to automatic retries. Returns a result dict if the retry must not run now, else None."""
    cid = case["id"]
    m = mandate.get(conn, cid)
    if case["failure_type"] in mandate.NEEDS_NEW_METHOD and not m["replaced"]:
        _set(conn, cid, next_retry_at=None)
        _log(conn, case, "BLOCKED", "FAIL needs new method", "System", "Retry refused: the saved method cannot be charged")
        return {"ok": False, "outcome": "block", "msg": "Needs a new payment method first"}
    chk = mandate.check(m, mandate.notice(conn, cid), case, now)
    if not chk["ok"] and chk["route"] == "block":
        _set(conn, cid, next_retry_at=None)
        _log(conn, case, "BLOCKED", chk["result"], "System", f"Automatic retry blocked: {chk['result'][5:]}. Pay now still works")
    elif not chk["ok"] and chk["route"] == "escalate":
        _set(conn, cid, blocked_reason="RETRY_LIMIT", next_retry_at=None)
        why = f"retry blocked ({chk['result'][5:]} on {m['rail']}), next retry prevented"
        if "ESCALATED" in TRANSITIONS[case["status"]]:
            transition(conn, cid, "ESCALATED", "System", why, result=chk["result"])
        else:
            _log(conn, case, "BLOCKED", chk["result"], "System", why)
    else:
        peak = planner.why_blocked(m["rail"], now)
        if chk["ok"] and not peak:
            return None
        chk = chk if not chk["ok"] else {"result": f"FAIL {m['rail']} peak window", "route": "defer"}
        slot = next_retry_slot(conn, case, now)
        _set(conn, cid, next_retry_at=slot.when.strftime(TS))
        _log(conn, case, "DEFERRED", chk["result"], "System", f"Automatic retry held, next at {_when(slot)}")
    return {"ok": False, "outcome": chk["route"], "msg": f"Blocked: {chk['result']}"}


def attempt_retry(conn, case_id, success=None, actor="System", note=None, customer_present=False):
    """Retry the charge (simulated). The six-point gate always runs first; automatic retries then need the mandate
    check and a permitted time. A customer approving on PayTrack is present, so those two do not apply."""
    case = get_case(conn, case_id)
    if case["status"] in ("FAILED", "RECOVERED"):
        raise IllegalTransition(f"no retry in state {case['status']}")
    now = db.now(conn)
    if case["failure_type"] == classifier.FRAUD_HOLD or case["decline_code"] in (59, 62):
        _log(conn, case, "BLOCKED", "FAIL fraud hold", "System", "Retry refused: fraud hold is never auto-retried")
        conn.commit()
        return {"ok": False, "outcome": "fraud", "msg": "Fraud holds are never retried"}
    gate = compliance.check(case, now, "retry")
    _log(conn, case, "GATE_CHECK", gate["result"], "System", "Pre-retry compliance check")
    if not gate["ok"]:
        out = _route_block(conn, case, gate, "retry", now)
        conn.commit()
        return {"ok": False, "outcome": out, "msg": f"Blocked: {gate['result']}"}
    if not customer_present:
        refused = _refuse_automatic(conn, case, now)
        if refused:
            conn.commit()
            return refused
    n = case["retries"] + 1
    m = mandate.get(conn, case_id)
    _set(conn, case_id, retries=n, next_retry_at=None)
    if not customer_present:
        _log(conn, case, "RETRY_RUN", "PASS mandate", "System", f"Automatic {m['rail']} retry {n} sent to the simulated gateway")
    if success is None:
        success = (int(case["id"][3:]) + case["retries"]) % 2 == 0  # deterministic simulated outcome
    if success:
        _recover(conn, case, actor, note or f"retry {n} succeeded (simulated), ₹{case['amount']} matched to invoice")
        conn.commit()
        return {"ok": True, "outcome": "recovered", "msg": "Payment recovered (simulated)"}
    limit = min(CURRENT.rail_retries[m["rail"]], CURRENT.max_retries)
    if n >= limit:
        _set(conn, case_id, blocked_reason="RETRY_LIMIT")
        why, res = f"retry {n} failed (simulated), {m['rail']} retry limit reached", f"FAIL retries {n}/{limit}"
        if "ESCALATED" in TRANSITIONS[case["status"]]:
            transition(conn, case_id, "ESCALATED", "System", why, result=res)
        else:
            _log(conn, case, "BLOCKED", res, "System", why)
    else:
        slot = next_retry_slot(conn, case, now + timedelta(hours=2))
        _set(conn, case_id, next_retry_at=slot.when.strftime(TS))
        _log(conn, case, "RETRY_SCHEDULED", "—", "System", f"Retry {n} failed (simulated); next at {_when(slot)}")
    conn.commit()
    return {"ok": True, "outcome": "failed", "msg": "Retry failed (simulated)"}


def _recover(conn, case, actor, reason):
    transition(conn, case["id"], "RECOVERED", actor, reason, amount=case["amount"])
    _set(conn, case["id"], recovered_amount=case["amount"], recovered_at=db.now_str(conn), next_retry_at=None)


# ---------- owner / customer actions ----------
def escalate(conn, case_id, actor="Owner"):
    transition(conn, case_id, "ESCALATED", actor, "escalated to a human by the owner")
    conn.commit()


def hard_stop(conn, case_id, actor, how):
    """Final. Customer-initiated stops count as consent withdrawn."""
    case = get_case(conn, case_id)
    if case["status"] == "HARD_STOP":
        return
    now = db.now(conn)
    kw = dict(hard_stop=1, next_retry_at=None, deferred_until=None)
    if actor == "Customer":
        kw.update(consent_withdrawn_at=now.strftime("%Y-%m-%d %H:%M:%S"), blocked_reason="HARD_STOP",
                  confirmation_id=f"HS-{int(case['id'][3:]):04d}-{now.day:02d}{now.month:02d}")
    transition(conn, case_id, "HARD_STOP", actor, f"customer {how}" if actor == "Customer" else how, result="FLAG SET")
    _set(conn, case_id, **kw)
    conn.commit()


def pay_now(conn, case_id):
    case = get_case(conn, case_id)
    _recover(conn, case, "Customer", "customer paid on PayTrack (simulated), amount matched")
    conn.commit()


def update_method(conn, case_id, rail="CARD"):
    """Customer adds a new method on PayTrack (simulated): a new mandate, then one charge through the gate.
    Outside hours the charge waits, and because it then runs without the customer it gets its own notice."""
    case = get_case(conn, case_id)
    if case["status"] in ("FAILED", "RECOVERED"):
        raise IllegalTransition(f"no new payment method in state {case['status']}")
    gate = compliance.check(case, db.now(conn), "retry")
    fraud = case["failure_type"] == classifier.FRAUD_HOLD
    if fraud or gate["route"] not in ("ok", "defer"):
        return attempt_retry(conn, case_id, customer_present=True)  # refused and logged there
    m = mandate.register(conn, case, rail)
    if gate["route"] == "defer":
        now = db.now(conn)
        slot = planner.next_slot(rail, now, now, CURRENT)
        mandate.send_notice(conn, case, m, slot.when.strftime(TS), "First automatic debit on the new payment method")
        _set(conn, case_id, next_retry_at=slot.when.strftime(TS))
        _log(conn, case, "DEFERRED", gate["result"], "System", f"New method saved; automatic charge at {_when(slot)}")
        conn.commit()
        return {"ok": False, "outcome": "defer",
                "msg": f"New method saved (simulated). We'll charge it on {dshort(slot.when)}, {tshort(slot.when)}."}
    return attempt_retry(conn, case_id, success=True, actor="Customer", customer_present=True,
                         note="new payment method added on PayTrack; retry succeeded (simulated), amount matched")


def _turn_off_debits(conn, case_id, action):
    case = get_case(conn, case_id)
    if case["status"] not in ("ANALYSED", "ACTION_TAKEN", "ESCALATED"):
        raise IllegalTransition(f"automatic debits cannot be changed in state {case['status']}")
    m = mandate.get(conn, case_id)
    if m["status"] == "CANCELLED":
        raise IllegalTransition("the mandate is already cancelled")
    if action is mandate.skip and not upcoming_debit(conn, case):
        raise IllegalTransition("no automatic debit is planned")
    action(conn, case)
    _set(conn, case_id, next_retry_at=None)
    if case["status"] == "ANALYSED" and case["message"]:  # the old draft may promise a retry that will not happen
        case["next_retry_at"] = None
        text, src = strategy.generate_message(case, plan_for(conn, case))
        _set(conn, case_id, message=text, message_source=src)
        _log(conn, case, "STRATEGY", "—", "Agent", f"Message redrafted without an automatic retry ({src})")
    conn.commit()


def skip_debit(conn, case_id):
    """Customer skips this debit and its retries. The mandate stays active for later cycles."""
    _turn_off_debits(conn, case_id, mandate.skip)


def cancel_mandate(conn, case_id):
    """Customer cancels the whole mandate. Pay now still works."""
    _turn_off_debits(conn, case_id, mandate.cancel)


def tick(conn):
    """Clear waits that the demo clock has passed."""
    now = db.now(conn)
    conn.execute("UPDATE cases SET deferred_until=NULL WHERE deferred_until<=?", (now.strftime(TS),))
    conn.execute("UPDATE cases SET blocked_reason=NULL WHERE blocked_reason='PAUSED' AND pause_until<=?",
                 (now.strftime("%Y-%m-%d"),))
    conn.commit()


def next_day(conn):
    """Move the demo calendar one day on. 'Contacts today' starts again at 0."""
    db.next_date(conn)
    conn.execute("UPDATE cases SET contacts=0")
    tick(conn)


def pause_reminders(conn, case_id, days=7):
    case = get_case(conn, case_id)
    if case["status"] not in OPEN:
        raise IllegalTransition(f"reminders cannot be paused in state {case['status']}")
    until = (db.now(conn) + timedelta(days=days)).strftime("%Y-%m-%d")
    _set(conn, case_id, pause_until=until)
    _log(conn, case, "PAUSED", "—", "Customer", f"Customer paused reminders for {days} days (until {dshort(until)})")
    conn.commit()


def _editable(case):
    if case["status"] != "ANALYSED" or not case["message"]:
        raise IllegalTransition(f"the draft cannot be changed in state {case['status']}")


def set_message(conn, case_id, text):
    """Save the owner's edit if the message check finds no problem. A refused edit leaves the old draft in place."""
    case = get_case(conn, case_id)
    _editable(case)
    text = text.replace("\r\n", "\n").strip()
    if not text.endswith(strategy.STOP_LINE):
        text += "\n" + strategy.STOP_LINE
    problems = message_check.check(case, text, plan_for(conn, case)["retry_at"])
    if problems:
        return {"ok": False, "msg": "Draft not saved. " + "; ".join(problems), "problems": problems}
    _set(conn, case_id, message=text, message_source="edited")
    _log(conn, case, "STRATEGY", "—", "Owner", "Message draft edited by the owner")
    conn.commit()
    return {"ok": True, "msg": "Draft saved."}


def regenerate_message(conn, case_id):
    case = get_case(conn, case_id)
    _editable(case)
    text, src = strategy.generate_message(case, plan_for(conn, case))
    _set(conn, case_id, message=text, message_source=src)
    _log(conn, case, "STRATEGY", "—", "Owner", f"Message draft regenerated ({src})")
    conn.commit()


# ---------- views ----------
def next_step(c, off=None):
    """One line for the owner. `off` is 'skipped' or 'cancelled' when the customer turned automatic debits off."""
    s, t = c["status"], c["failure_type"]
    at = f"{dshort(c['next_retry_at'])}, {tshort(pdt(c['next_retry_at']))}" if c["next_retry_at"] else None
    if s == "RECOVERED":
        return f"₹{c['recovered_amount']} collected {dshort(c['recovered_at'])} · closed"
    if s == "HARD_STOP":
        return (f"Consent withdrawn {dshort(c['consent_withdrawn_at'])} — no contact"
                if c["consent_withdrawn_at"] else "Hard stop set by owner — no contact")
    if s == "ESCALATED":
        if t == classifier.FRAUD_HOLD:
            return "Human review — never auto-retried"
        if c["contacts"] >= compliance.MAX_CONTACTS:
            return "Contact cap reached — call by owner"
        if c["retries"] >= compliance.MAX_RETRIES:
            return "Retry limit reached — owner review"
        return "Escalated — owner follow-up"
    if s == "FAILED":
        return "Waiting for the classifier"
    if s == "ANALYSED":
        if c["dnd"]:
            return "Blocked: number on DND — PayTrack only"
        if c["deferred_until"]:
            return f"Deferred to {dshort(c['deferred_until'])}, {tshort(pdt(c['deferred_until']))}"
        if c["blocked_reason"] == "PAUSED":
            return "Customer paused reminders — PayTrack only"
        return "Message ready for approval"
    if off:
        return f"Customer {off} " + ("this debit" if off == "skipped" else "the mandate") + " — Pay now only"
    if t == classifier.BANK_TIMEOUT:
        return f"Silent retry on {at}" if at else "Silent retry done"
    if at:
        return f"Retry on {at}"
    if t == classifier.EXPIRED_CARD:
        return "Card-update link sent — waiting for customer"
    return "Waiting for a new payment method"


def priority(c):
    s = c["status"]
    if s == "ANALYSED":
        rank = 3 if c["blocked_reason"] or c["deferred_until"] else 0
    else:
        rank = {"ESCALATED": 1, "FAILED": 2, "ACTION_TAKEN": 4, "RECOVERED": 5, "HARD_STOP": 6}[s]
    return (rank, -c["amount"], c["fail_at"], c["id"])


BLOCK_LABEL = {"HARD_STOP": "consent withdrawn", "DND": "DND", "CONTACT_CAP": "contact cap",
               "RETRY_LIMIT": "retry limit", "CONSENT": "no consent", "PAUSED": "paused"}


def stats(conn):
    one = lambda sql, *a: conn.execute(sql, a).fetchone()[0]
    marks = ",".join("?" * len(OPEN))
    esc = one("SELECT COUNT(*) FROM cases WHERE status='ESCALATED'")
    wait = one("SELECT COUNT(*) FROM cases WHERE status='ANALYSED' AND blocked_reason IS NULL")
    latest = conn.execute("SELECT * FROM cases WHERE status='RECOVERED' ORDER BY recovered_at DESC LIMIT 1").fetchone()
    blocked = {r[0]: r[1] for r in conn.execute(
        "SELECT blocked_reason, COUNT(*) FROM cases WHERE blocked_reason IS NOT NULL GROUP BY 1")}
    reasons = {}
    for r in conn.execute("SELECT decline_code FROM cases"):
        label = classifier.LABELS[classifier.classify(r[0])["type"]]
        reasons[label] = reasons.get(label, 0) + 1
    return {
        "failed": one("SELECT COUNT(*) FROM cases"),
        "at_risk": one(f"SELECT COALESCE(SUM(amount),0) FROM cases WHERE status IN ({marks})", *OPEN),
        "recovered": one("SELECT COALESCE(SUM(recovered_amount),0) FROM cases WHERE status='RECOVERED'"),
        "latest": dict(latest) if latest else None,
        "escalated": esc, "awaiting": wait, "attention": esc + wait,
        "blocked_total": sum(blocked.values()),
        "blocked_text": " · ".join(f"{blocked[k]} {l}" for k, l in BLOCK_LABEL.items() if k in blocked),
        "reasons": sorted(reasons.items(), key=lambda kv: -kv[1]),
        "states": {s: one("SELECT COUNT(*) FROM cases WHERE status=?", s) for s in STATES},
    }
