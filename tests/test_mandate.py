"""Tasks 2 and 3: mandates, notices, customer control, database upgrade and the demo calendar."""
import pathlib
import sqlite3
from datetime import timedelta

import pytest

from app import create_app
from recoveriq import audit, db, mandate, planner, workflow
from recoveriq.fmt import TS, pdt
from recoveriq.workflow import IllegalTransition

V0 = pathlib.Path(__file__).parent / "fixtures" / "db_v0_ff7dbc7.sql"  # dumped from the app at commit ff7dbc7


@pytest.fixture
def conn(tmp_path):
    c = db.connect(str(tmp_path / "t.db"))
    db.init_db(c)
    yield c
    c.close()


@pytest.fixture
def web(tmp_path):
    path = str(tmp_path / "web.db")
    return create_app(path).test_client(), db.connect(path)


def due_now(conn, case_id, **case):
    """Schedule an automatic retry for the current demo minute."""
    workflow._set(conn, case_id, status="ACTION_TAKEN", next_retry_at=db.now(conn).strftime("%Y-%m-%d %H:%M:00"), **case)


def test_rails(conn):
    rails = {r["case_id"]: r["rail"] for r in conn.execute("SELECT * FROM mandates")}
    assert len(rails) == 47 and rails["SP-1042"] == "CARD" and rails["SP-1730"] == "UPI"
    for r in conn.execute("SELECT id FROM cases WHERE decline_code=54 OR retries>=4"):
        assert rails[r["id"]] == "CARD"


def test_notice_age_boundary(conn):
    case, m, n = workflow.get_case(conn, "SP-1730"), mandate.get(conn, "SP-1730"), mandate.notice(conn, "SP-1730")
    now = db.now(conn).replace(second=0)
    for age, ok in ((timedelta(hours=23, minutes=59), False), (timedelta(hours=24), True)):
        n["sent_at"] = (now - age).strftime(TS)
        r = mandate.check(m, n, case, now)
        assert r["ok"] is ok and r["route"] == ("ok" if ok else "defer")


def test_young_notice_defers_the_retry(conn):
    due_now(conn, "SP-1730")
    conn.execute("UPDATE notices SET sent_at=? WHERE case_id='SP-1730'", ("2026-10-29 10:00:00",))
    assert workflow.attempt_retry(conn, "SP-1730")["outcome"] == "defer"
    c = workflow.get_case(conn, "SP-1730")
    assert c["retries"] == 1 and c["next_retry_at"] == "2026-10-30 13:00:00"  # 10:00 is a UPI peak window


def test_upi_allows_three_retries_and_refuses_a_fourth(conn):
    due_now(conn, "SP-1730", retries=2)
    r = workflow.attempt_retry(conn, "SP-1730", success=False)
    assert r["ok"] and workflow.get_case(conn, "SP-1730")["retries"] == 3
    due_now(conn, "SP-1730")
    r = workflow.attempt_retry(conn, "SP-1730")
    c = workflow.get_case(conn, "SP-1730")
    assert not r["ok"] and c["retries"] == 3 and c["status"] == "ESCALATED" and c["next_retry_at"] is None


def test_amount_over_the_mandate_is_blocked(conn):
    due_now(conn, "SP-1730")
    conn.execute("UPDATE mandates SET max_amount=100 WHERE case_id='SP-1730'")
    assert workflow.attempt_retry(conn, "SP-1730")["msg"] == "Blocked: FAIL mandate amount"


def test_skip_blocks_the_debit_and_keeps_the_mandate(web):
    client, conn = web
    page = client.get("/t/1730/skip-debit").get_data(as_text=True)
    assert "simulated" in page and "<input" not in page
    client.post("/t/1730/skip-debit")                      # no approval: nothing happens
    assert mandate.off(mandate.get(conn, "SP-1730")) is None
    client.post("/t/1730/skip-debit", data={"afa": "simulated"})
    m = mandate.get(conn, "SP-1730")
    assert m["status"] == "ACTIVE" and m["skipped_at"]
    due_now(conn, "SP-1730")
    assert not workflow.attempt_retry(conn, "SP-1730")["ok"]
    assert workflow.get_case(conn, "SP-1730")["retries"] == 1
    assert "You skipped this debit" in client.get("/t/1730").get_data(as_text=True)


def test_cancel_blocks_retries_but_pay_now_works(web):
    client, conn = web
    client.post("/t/1730/cancel-mandate", data={"afa": "simulated"})
    assert workflow.get_case(conn, "SP-1730")["hard_stop"] == 0  # separate from stopping reminders
    due_now(conn, "SP-1730")
    assert workflow.attempt_retry(conn, "SP-1730")["msg"] == "Blocked: FAIL mandate cancelled"
    client.post("/t/1730/pay")
    assert workflow.get_case(conn, "SP-1730")["status"] == "RECOVERED"


def test_draft_drops_the_retry_promise_after_a_skip(conn):
    assert "try once more" in workflow.get_case(conn, "SP-1042")["message"]
    workflow.skip_debit(conn, "SP-1042")
    assert "try once more" not in workflow.get_case(conn, "SP-1042")["message"]
    assert workflow.send_message(conn, "SP-1042")["ok"]
    assert workflow.get_case(conn, "SP-1042")["next_retry_at"] is None


def test_notice_card_shows_all_five_fields(web):
    html = web[0].get("/t/1042").get_data(as_text=True)
    for text in ("StudyPro (made-up demo business)", "₹499", "1 Nov, 10:00 AM", "DEMO-CARD-1042-01", "Monthly renewal of the Premium plan"):
        assert text in html


def test_closed_cases_cannot_change_mandates(conn):
    for cid in ("SP-1189", "SP-0388", "SP-3021"):
        for fn in (workflow.skip_debit, workflow.cancel_mandate):
            with pytest.raises(IllegalTransition):
                fn(conn, cid)


def test_new_method_after_hours_gets_its_own_notice(conn):
    db.set_clock(conn, "21:00")
    workflow.update_method(conn, "SP-2217", "UPI")
    m, n, c = mandate.get(conn, "SP-2217"), mandate.notice(conn, "SP-2217"), workflow.get_case(conn, "SP-2217")
    assert m["ref"] == n["ref"] == "DEMO-UPI-2217-02" and c["next_retry_at"] == n["debit_at"] == "2026-10-31 09:00:00"
    workflow.next_day(conn), workflow.next_day(conn), db.set_clock(conn, "09:30")
    workflow.run_cycle(conn)
    assert workflow.get_case(conn, "SP-2217")["retries"] == 1


def test_expired_and_invalid_methods_are_never_retried(conn):
    for cid in ("SP-2217", "SP-3612"):
        due_now(conn, cid)
        assert not workflow.attempt_retry(conn, cid)["ok"] and workflow.get_case(conn, cid)["retries"] == 0


# ---------- database upgrade ----------
def test_old_database_upgrades_without_losing_anything(tmp_path):
    path = str(tmp_path / "old.db")
    old = sqlite3.connect(path)
    old.executescript(V0.read_text(encoding="utf-8"))
    before = [old.execute(f"SELECT * FROM {t} ORDER BY 1").fetchall() for t in ("cases", "audit")]
    old.close()
    client = create_app(path).test_client()
    create_app(path)  # opening it twice changes nothing more
    conn = sqlite3.connect(path)
    assert [conn.execute(f"SELECT * FROM {t} ORDER BY 1").fetchall() for t in ("cases", "audit")] == before
    assert len(before[1]) == 197 and conn.execute("PRAGMA user_version").fetchone()[0] == db.VERSION
    assert [conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in ("mandates", "notices")] == [47, 47]
    with pytest.raises(sqlite3.IntegrityError, match="append-only"):
        conn.execute("DELETE FROM audit")
    for url in ("/", "/cases/SP-2806", "/t/1982", "/audit"):
        assert client.get(url).status_code == 200


def test_newer_database_is_refused(conn):
    conn.execute("PRAGMA user_version = 99")
    with pytest.raises(RuntimeError):
        db.init_db(conn)


# ---------- calendar and planner in use ----------
def test_salary_day_retry_runs_exactly_once(conn):
    workflow.send_message(conn, "SP-1042")
    for _ in range(3):
        workflow.next_day(conn)
    assert db.get_date(conn) == "2026-11-01"
    workflow.run_cycle(conn), workflow.run_cycle(conn)
    runs = [e for e in audit.for_case(conn, "SP-1042") if e["event"] == "RETRY_RUN"]
    c = workflow.get_case(conn, "SP-1042")
    assert len(runs) == 1 and c["retries"] == 1 and c["status"] == "RECOVERED"
    db.init_db(conn, reset=True)
    assert (db.get_date(conn), db.get_clock(conn)) == ("2026-10-29", "14:20")


def test_due_retry_in_peak_window_moves_with_a_reason(conn):
    db.set_clock(conn, "17:10")
    assert workflow.run_cycle(conn)["deferred"] > 0
    c, top = workflow.get_case(conn, "SP-1730"), audit.for_case(conn, "SP-1730")[0]
    assert c["next_retry_at"] == "2026-10-30 09:00:00" and c["retries"] == 1
    assert top["event"] == "DEFERRED" and "UPI peak window" in top["detail"]


def test_due_retries_run_in_time_then_id_order(conn, monkeypatch):
    db.set_clock(conn, "16:30")
    seen, real = [], workflow.attempt_retry
    monkeypatch.setattr(workflow, "attempt_retry", lambda c, i: (seen.append((workflow.get_case(c, i)["next_retry_at"], i)), real(c, i))[1])
    workflow.run_cycle(conn)
    assert len(seen) == 4 and seen == sorted(seen)


def test_no_new_retry_is_scheduled_outside_its_slots(conn):
    for day in range(6):
        for hhmm in ("08:30", "09:50", "11:00", "14:20", "16:40", "18:00", "21:00"):
            db.set_clock(conn, hhmm)
            old = {r["id"]: r["next_retry_at"] for r in conn.execute("SELECT id, next_retry_at FROM cases")}
            workflow.run_cycle(conn)
            if hhmm == "14:20":
                for r in conn.execute("SELECT id FROM cases WHERE status='ANALYSED'").fetchall():
                    workflow.regenerate_message(conn, r["id"]), workflow.send_message(conn, r["id"])
            for r in conn.execute("SELECT c.id, c.next_retry_at, c.retries, m.rail FROM cases c JOIN mandates m ON m.case_id=c.id"):
                if r["next_retry_at"] and r["next_retry_at"] != old[r["id"]]:
                    assert planner.why_blocked(r["rail"], pdt(r["next_retry_at"])) is None, tuple(r)
        workflow.next_day(conn)
    assert conn.execute("SELECT COUNT(*) FROM cases c JOIN mandates m ON m.case_id=c.id WHERE m.rail='UPI' AND c.retries>3").fetchone()[0] == 0


def test_next_day_resets_daily_contacts(web):
    client, conn = web
    client.post("/next-day")
    assert conn.execute("SELECT SUM(contacts) FROM cases").fetchone()[0] == 0
    assert "30 Oct" in client.get("/").get_data(as_text=True)
