from datetime import datetime, timedelta

import pytest

from recoveriq.planner import next_slot, open_slots, why_blocked
from recoveriq.rulebook import BANK, CARD, CURRENT, RULES, UPI


def at(s):
    return datetime.strptime(s, "%d %H:%M").replace(year=2026, month=10)


def test_upi_slots_are_hours_minus_peak_windows():
    assert open_slots(UPI) == [(540, 600), (780, 1020)]
    assert open_slots(CARD) == [(540, 1200)]
    assert open_slots(UPI, BANK) == [(480, 600), (780, 1020)]


@pytest.mark.parametrize("rail,asked,got", [
    (UPI, "29 09:59", "29 09:59"), (UPI, "29 10:00", "29 13:00"), (UPI, "29 12:59", "29 13:00"),
    (UPI, "29 16:59", "29 16:59"), (UPI, "29 17:00", "30 09:00"), (UPI, "29 21:30", "30 09:00"),
    (UPI, "29 03:00", "29 09:00"), (CARD, "29 10:00", "29 10:00"), (CARD, "29 19:59", "29 19:59"),
    (CARD, "29 20:00", "30 09:00"),
])
def test_boundaries(rail, asked, got):
    slot = next_slot(rail, at(asked))
    assert slot.when == at(got) and bool(slot.reasons) == (asked != got)


def test_notice_age_moves_the_slot_and_never_rounds_down():
    notice = at("29 09:30") + timedelta(seconds=20)
    slot = next_slot(CARD, at("29 14:00"), notice)
    assert slot.when == at("30 09:31") and "24 hours" in slot.reasons[0]
    assert next_slot(UPI, at("29 14:00"), notice + timedelta(minutes=29)).when == at("30 13:00")


def test_every_minute_of_a_day_lands_in_a_permitted_time():
    for rail in (UPI, CARD):
        for m in range(1440):
            t = at("29 00:00") + timedelta(minutes=m)
            got = next_slot(rail, t).when
            assert got >= t and why_blocked(rail, got) is None


def test_every_rule_has_a_tag_and_a_source():
    for r in RULES:
        assert r.tag in ("RBI", "NPCI (reported)", "Benchmark", "Project policy") and r.checked
        assert r.url.startswith("https://") or r.tag == r.source == "Project policy"
    assert CURRENT.notice_hours == 24
