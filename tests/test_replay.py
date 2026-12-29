import re

import pytest

from app import create_app
from recoveriq import charts, classifier, db, replay, workflow
from recoveriq.rulebook import RULEBOOKS


@pytest.fixture
def conn(tmp_path):
    c = db.connect(str(tmp_path / "t.db"))
    db.init_db(c)
    yield c
    c.close()


@pytest.mark.parametrize("key", list(RULEBOOKS))
def test_a_rulebook_against_itself_changes_nothing(conn, key):
    r = replay.compare(conn, key, key)
    assert r["rows"] == [] and r["changed"] == r["unknown"] == 0 and r["unchanged"] > 0


def test_replay_writes_nothing(tmp_path):
    path = str(tmp_path / "w.db")
    client, conn = create_app(path).test_client(), db.connect(path)
    snap = lambda: list(conn.iterdump())
    before = snap()
    for a in RULEBOOKS:
        for b in RULEBOOKS:
            assert client.get(f"/replay?a={a}&b={b}").status_code == 200
    assert snap() == before
    assert client.get("/replay?a=nope").status_code == 404


def test_benchmark_flags_a_retry_at_19_30(conn):
    conn.execute("UPDATE cases SET next_retry_at='2026-10-29 19:30:00' WHERE id='SP-2424'")  # pays by card
    row = next(r for r in replay.compare(conn, "current", "bank")["rows"] if r["case_id"] == "SP-2424")
    assert (row["result"], row["a"], row["b"]) == ("moved", "29 Oct, 7:30 PM", "30 Oct, 8:00 AM")
    assert "outside 8:00 AM–7:00 PM" in row["rule"]


def test_missing_history_is_said_not_guessed(conn):
    r = replay.compare(conn, "current", "fresh")
    past = [x for x in r["rows"] if x["kind"] == "Past retry"]
    assert past and all(x["b"] == replay.UNKNOWN and x["result"] == "unknown" for x in past)
    assert r["changed"] == r["moved"] + r["blocked"] + r["allowed"]


def test_send_outside_the_benchmark_hours_is_flagged(conn):
    db.set_clock(conn, "19:30")
    workflow.send_message(conn, "SP-1042")
    assert any(r["case_id"] == "SP-1042" and r["kind"] == "Message sent" for r in replay.compare(conn, "current", "bank")["rows"])


def test_page_makes_no_forecast_and_rules_page_has_tags(tmp_path):
    client = create_app(str(tmp_path / "w.db")).test_client()
    assert "₹" not in client.get("/replay").get_data(as_text=True)
    html = client.get("/rules").get_data(as_text=True)
    items = html.split('class="rule-item"')[1:]
    assert len(items) == 13 and all('class="tag tag-' in i and "Source:" in i and "checked 30 Dec 2026" in i for i in items)
    assert "legally compliant" not in html and "not legal advice" in html


def test_flow_counts_add_up_and_match_the_filters(tmp_path):
    path = str(tmp_path / "w.db")
    client, conn = create_app(path).test_client(), db.connect(path)
    f = charts.flow([dict(r) for r in conn.execute("SELECT * FROM cases")], workflow.STATES, 1000, 6, 16, 190)
    assert f["total"] == sum(r["n"] for r in f["ribbons"]) == sum(n["n"] for n in f["left"]) == sum(n["n"] for n in f["right"]) == 47
    shown = lambda url: int(re.search(r'(\d+) shown', client.get(url).get_data(as_text=True))[1])
    for r in f["ribbons"]:
        assert shown(f"/?reason={r['reason']}&status={r['state']}") == r["n"]
    for n in f["left"]:
        assert shown(f"/?reason={n['key']}") == n["n"]


def test_every_page_says_simulated_and_loads_nothing_from_elsewhere(tmp_path):
    client = create_app(str(tmp_path / "w.db")).test_client()
    for url in ("/", "/cases/SP-1042", "/audit", "/rules", "/replay", "/t/1042", "/t/0388", "/t/1042/skip-debit"):
        html = client.get(url).get_data(as_text=True)
        assert "Simulated demo" in html.split("<h1")[0], url
        assert not re.findall(r'(?:src|<link[^>]*href)="(?:https?:)?//', html) and ' style="' not in html
    assert not re.findall(r"url\(\"?https?:", client.get("/static/css/app.css").get_data(as_text=True))
