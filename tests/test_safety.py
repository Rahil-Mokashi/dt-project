"""Task 1: message check, closed cases, cross-site POSTs, honest counts and labels."""
import pytest

from app import create_app, local_path
from recoveriq import audit, db, message_check, strategy, workflow
from recoveriq.workflow import IllegalTransition

THREAT = "Pay NOW or we take legal action. ₹499 studypro.in/t/1042"


@pytest.fixture
def conn(tmp_path):
    c = db.connect(str(tmp_path / "t.db"))
    db.init_db(c)
    yield c
    c.close()


@pytest.fixture
def client(tmp_path):
    return create_app(str(tmp_path / "web.db")).test_client()


def draft(extra="", link="studypro.in/t/1042", amount="₹499"):
    return f"Hi Priya, your {amount} renewal didn't go through. {extra}\nDetails: {link}\n{strategy.STOP_LINE}"


def test_every_seeded_and_generated_draft_passes(conn):
    workflow.run_cycle(conn)
    rows = [dict(r) for r in conn.execute("SELECT * FROM cases WHERE message IS NOT NULL")]
    assert len(rows) > 20
    for c in rows:
        assert message_check.check(c, c["message"]) == [], c["id"]


@pytest.mark.parametrize("text,why", [
    (draft("We will take legal action."), "threat"),
    (draft("We will take le\u200bgal   ACTION."), "threat"),
    (draft("Pay immediately."), "urgency"),
    (draft("You failed to pay."), "Shames"),
    (draft("Get 20% off if you pay."), "promotion"),
    (draft("Reply with your OTP."), "secret"),
    (draft(link="studypro.in/t/10422"), "PayTrack link"),
    (draft("Or pay at evil.example/pay"), "not this customer's"),
    (draft(amount="₹4,999"), "other than ₹499"),
    (draft(amount="monthly"), "renewal amount"),
    (draft("x" * 600), "Too long"),
    (draft().replace(strategy.STOP_LINE, ""), "Must end with"),
])
def test_check_refuses_with_a_reason(conn, text, why):
    reasons = message_check.check(workflow.get_case(conn, "SP-1042"), text)
    assert any(why in r for r in reasons), reasons


def test_length_limit_boundary(conn):
    case = workflow.get_case(conn, "SP-1042")
    pad = message_check.MAX_CHARS - len(draft())
    assert message_check.check(case, draft("x" * pad)) == []
    assert message_check.check(case, draft("x" * (pad + 1)))


def test_threat_refused_on_save_and_text_kept_for_fixing(client):
    r = client.post("/cases/SP-1042/edit", data={"message": THREAT})
    html = r.get_data(as_text=True)
    assert r.status_code == 422 and "legal action" in html and "Sounds like a threat" in html
    assert "legal action" not in client.get("/cases/SP-1042").get_data(as_text=True)


def test_threat_in_database_refused_at_send(conn):
    conn.execute("UPDATE cases SET message=? WHERE id='SP-1042'", (THREAT + "\n" + strategy.STOP_LINE,))
    r = workflow.send_message(conn, "SP-1042")
    c = workflow.get_case(conn, "SP-1042")
    assert not r["ok"] and "threat" in r["msg"] and c["status"] == "ANALYSED" and c["contacts"] == 0
    assert audit.for_case(conn, "SP-1042")[0]["result"] == "FAIL message check"


def test_bad_claude_draft_falls_back_to_template(conn, monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "not-a-key")
    monkeypatch.setattr(strategy, "_ask_claude", lambda case, p: draft("Final warning."))
    assert strategy.generate_message(workflow.get_case(conn, "SP-1042"))[1] == "template"
    monkeypatch.setattr(strategy, "_ask_claude", lambda case, p: draft())
    assert strategy.generate_message(workflow.get_case(conn, "SP-1042"))[1] == "claude"


def test_closed_case_cannot_be_changed(conn):
    before, n = workflow.get_case(conn, "SP-1189"), len(audit.query(conn))
    for fn in (lambda: workflow.set_message(conn, "SP-1189", draft()), lambda: workflow.regenerate_message(conn, "SP-1189"),
               lambda: workflow.pause_reminders(conn, "SP-1189"), lambda: workflow.pay_now(conn, "SP-1189"),
               lambda: workflow.update_method(conn, "SP-1189")):
        with pytest.raises(IllegalTransition):
            fn()
    assert workflow.get_case(conn, "SP-1189") == before and len(audit.query(conn)) == n


def test_cross_site_posts_refused(client):
    assert client.post("/reset", headers={"Origin": "https://evil.example"}).status_code == 403
    assert client.post("/reset", headers={"Origin": "null"}).status_code == 403
    assert client.post("/reset", headers={"Sec-Fetch-Site": "cross-site"}).status_code == 403
    assert client.post("/reset", headers={"Origin": "http://localhost"}).status_code == 302


def test_clock_redirects_only_to_local_pages(client):
    go = lambda ref: client.post("/clock", data={"time": "10:00"}, headers={"Referer": ref}).location
    assert go("https://evil.example/x") == "/"
    assert go("http://localhost//evil.example") == "/"
    assert go("http://localhost/cases/SP-1042?edit=1") == "/cases/SP-1042?edit=1"
    assert local_path("http://localhost/\\evil.example", "localhost") is None


def test_headers_and_unknown_codes(client):
    r = client.get("/")
    assert "default-src 'none'" in r.headers["Content-Security-Policy"] and "unsafe" not in r.headers["Content-Security-Policy"]
    assert r.headers["X-Content-Type-Options"] == "nosniff"
    for bad in ("²", "٣", "9" * 5000, "nope"):
        assert client.get(f"/cases/{bad}").status_code == 404
        assert client.post(f"/cases/{bad}/approve").status_code == 404
        assert client.get(f"/t/{bad}").status_code == 404


def test_paytrack_never_asks_for_payment_details(client):
    html = client.get("/t/2217").get_data(as_text=True)
    assert "Demo UPI" in html and "Demo card" in html
    assert not any(f'type="{t}"' in html for t in ("text", "tel", "number", "password")) and "<textarea" not in html
    client.post("/t/2217/method", data={"method": "4111111111111111"})
    assert "ACTION_TAKEN" in client.get("/cases/SP-2217").get_data(as_text=True)
    client.post("/t/2217/method", data={"method": "upi"})
    assert "Payment received" in client.get("/t/2217").get_data(as_text=True)


def test_labels_are_honest(client):
    assert "SIMULATED" in client.get("/").get_data(as_text=True) and ">LIVE" not in client.get("/").get_data(as_text=True)
    html = client.get("/cases/SP-1042").get_data(as_text=True)
    assert "Rule-based strategy" in html and "AI strategy generator" not in html


def test_cycle_after_hours_reports_deferred_not_run(conn):
    db.set_clock(conn, "21:00")
    r = workflow.run_cycle(conn)
    assert (r["retried"], r["deferred"], r["blocked"]) == (0, 7, 0)  # 6 bank timeouts and 1 overdue low-balance retry (SP-3806)


@pytest.mark.parametrize("extra", [
    "We take l\u0435gal action.", "We will take l\u00e9gal action.", "l e g a l action follows.", "_legal_-action follows.",
    "Pay scammer@upi instead.", "Call 98765 43210 to pay.", "Visit evil.shop now.", "Pay 999/- today.",
    "Add 200 rupees late fee.", "You will lose access.", "50 percent off.", "STOP does not work.",
    "\u0915\u093e\u0928\u0942\u0928\u0940 \u0915\u093e\u0930\u094d\u0930\u0935\u093e\u0908"])
def test_check_catches_disguised_wording(conn, extra):
    case = workflow.get_case(conn, "SP-1042")
    link = strategy.link(case)
    good = f"Hi Priya, your \u20b9{case['amount']} renewal didn't go through. You won't lose access. {link}\n{strategy.STOP_LINE}"
    assert message_check.check(case, good) == []
    assert message_check.check(case, good.replace("You won't", extra + " You won't"))


def test_pdf_filters_are_text_not_markup(client):
    r = client.get("/audit.pdf", query_string={"date_from": "<b>x", "date_to": '<img src="/nope.png"/>'})
    assert r.status_code == 200 and r.data.startswith(b"%PDF")


def test_confirmation_only_exists_after_a_stop(client):
    assert client.get("/t/1042/confirmation.txt").status_code == 404
    assert "simulated" in client.get("/t/0388/confirmation.txt").text
