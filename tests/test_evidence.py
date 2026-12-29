import io

import pytest
from pypdf import PdfReader

from recoveriq import audit, db, export
from recoveriq.fmt import span


@pytest.fixture
def conn(tmp_path):
    c = db.connect(str(tmp_path / "t.db"))
    db.init_db(c)
    yield c
    c.close()


def test_pdf_says_simulated_on_every_page_and_tags_rules(conn):
    pages = [p.extract_text() for p in PdfReader(io.BytesIO(export.pdf_bytes(conn, {}))).pages]
    assert all("All payments and messages are simulated" in p for p in pages)
    text = " ".join(" ".join(pages).split())
    for want in ("NPCI (reported)", "Benchmark", "Project policy", "not proof of legal compliance", "Rs 1,096"):
        assert want in text


def test_pdf_works_when_a_filter_matches_nothing(conn):
    assert export.pdf_bytes(conn, {"q": "nobody"}).startswith(b"%PDF")


def test_csv_header_is_unchanged(conn):
    assert export.csv_bytes(conn, {}).decode("utf-8-sig").splitlines()[0] == \
        "Entry,Time (IST),Case,Customer,Event,Compliance,By,Detail,Amount"


def test_gaps_view(conn):
    rows = [dict(r) for r in conn.execute("SELECT * FROM audit_gaps WHERE case_id='SP-1042' ORDER BY ts, n")]
    assert rows[0]["prev_event"] is None and rows[0]["minutes"] is None
    assert (rows[1]["prev_event"], rows[1]["event"], round(rows[1]["minutes"])) == ("FAILED", "CLASSIFIED", 2)
    assert conn.execute("SELECT MIN(minutes) FROM audit_gaps").fetchone()[0] >= 0
    assert audit.gaps(conn)[0]["times"] == 41  # every classified case


def test_span():
    assert [span(m) for m in (2, 60, 200, 1440, 1680, 3000)] == ["2 min", "1 h", "3 h 20 min", "1 day", "1 day 4 h", "2 days 2 h"]
