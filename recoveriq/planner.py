"""Finds the next time an automatic retry may run: opening hours minus the payment method's blocked windows."""
from collections import namedtuple
from datetime import datetime, time, timedelta

from .rulebook import CURRENT, clock

Slot = namedtuple("Slot", "when reasons")


def open_slots(rail, rulebook=CURRENT):
    """Permitted [start, end) minute ranges in one day, by interval subtraction."""
    slots = [(rulebook.open_min, rulebook.close_min)]
    for lo, hi in rulebook.blocked[rail]:
        slots = [part for a, b in slots for part in ((a, min(b, lo)), (max(a, hi), b)) if part[0] < part[1]]
    return slots


def why_blocked(rail, when, rulebook=CURRENT):
    """Reason `when` is not permitted, or None if it is."""
    m = when.hour * 60 + when.minute
    for lo, hi in rulebook.blocked[rail]:
        if lo <= m < hi:
            return f"{rail} peak window {clock(lo)}–{clock(hi)}"
    if not rulebook.open_min <= m < rulebook.close_min:
        return f"outside {rulebook.hours_text}"
    return None


def next_slot(rail, earliest, notice_time=None, rulebook=CURRENT):
    """First permitted time at or after `earliest`, and the reasons it moved (empty if it did not)."""
    t, reasons = earliest, []
    if notice_time and t < notice_time + timedelta(hours=rulebook.notice_hours):
        t = notice_time + timedelta(hours=rulebook.notice_hours)
        reasons.append(f"notice must be {rulebook.notice_hours} hours old")
    if t.second or t.microsecond:  # times are stored to the minute, so round up, never down
        t = t.replace(second=0, microsecond=0) + timedelta(minutes=1)
    why = why_blocked(rail, t, rulebook)
    if why is None:
        return Slot(t, reasons)
    reasons.append(why)
    slots, m = open_slots(rail, rulebook), t.hour * 60 + t.minute
    if not slots:
        raise ValueError(f"no permitted time for {rail}")
    start, day = next((a for a, b in slots if a > m), None), t.date()
    if start is None:
        start, day = slots[0][0], day + timedelta(days=1)
    return Slot(datetime.combine(day, time(*divmod(start, 60))), reasons)
