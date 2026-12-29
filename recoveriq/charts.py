"""Geometry for the two server-drawn SVG charts. Templates turn it into shapes; no chart library is needed."""
from collections import Counter

from . import classifier as C, planner
from .rulebook import CURRENT, clock

REASONS = [C.INSUFFICIENT_FUNDS, C.EXPIRED_CARD, C.BANK_TIMEOUT, C.INVALID_ACCOUNT, C.FRAUD_HOLD]


def flow(cases, states, width, unit, gap, side):
    """Failure reason -> current state. Every case is one `unit` of height, so ribbons add up to the case count."""
    pairs = Counter((C.classify(c["decline_code"])["type"], c["status"]) for c in cases)
    left = [(r, sum(n for (a, _), n in pairs.items() if a == r)) for r in REASONS]
    right = [(s, sum(n for (_, b), n in pairs.items() if b == s)) for s in states]
    left, right = [x for x in left if x[1]], [x for x in right if x[1]]
    total = sum(pairs.values())
    height = unit * total + gap * (max(len(left), len(right)) - 1)
    bar = 12
    x0, x1 = side + bar, width - side - bar

    def column(items):
        y = (height - unit * total - gap * (len(items) - 1)) / 2
        out = {}
        for key, n in items:
            out[key] = dict(key=key, n=n, y=round(y, 1), h=n * unit, mid=round(y + n * unit / 2, 1), used=0)
            y += n * unit + gap
        return out

    lefts, rights, ribbons = column(left), column(right), []
    mid = (x0 + x1) / 2
    for a in lefts.values():
        for b in rights.values():
            n = pairs[(a["key"], b["key"])]
            if not n:
                continue
            ya, yb, h = a["y"] + a["used"], b["y"] + b["used"], n * unit
            a["used"] += h
            b["used"] += h
            ribbons.append(dict(reason=a["key"], state=b["key"], n=n, d=(
                f"M{x0} {ya:g}C{mid:g} {ya:g} {mid:g} {yb:g} {x1} {yb:g}V{yb + h:g}"
                f"C{mid:g} {yb + h:g} {mid:g} {ya + h:g} {x0} {ya + h:g}Z")))
    return dict(width=width, height=height, bar=bar, side=side, x0=x0, x1=x1, left=list(lefts.values()),
                right=list(rights.values()), ribbons=ribbons, total=total)


def rail(method, width, now=None, debit=None, rulebook=CURRENT, step=3):
    """One day from midnight to midnight: permitted time, peak windows, the clock and the next retry."""
    pad = 14
    x = lambda minutes: round(pad + minutes / 1440 * (width - 2 * pad), 1)
    span = lambda a, b: dict(x=x(a), w=round(x(b) - x(a), 1), label=f"{clock(a)} to {clock(b)}")
    lo, hi = rulebook.open_min, rulebook.close_min
    mark = lambda t: dict(x=x(t.hour * 60 + t.minute)) if t else None
    out = dict(width=width, x0=x(0), x1=x(1440), open=[span(a, b) for a, b in planner.open_slots(method, rulebook)],
               peak=[span(max(a, lo), min(b, hi)) for a, b in rulebook.blocked[method] if a < hi and b > lo],
               ticks=[dict(x=x(h * 60), text={0: "12 AM", 12: "12 PM", 24: "12 AM"}.get(h, f"{h % 12} {'AM' if h < 12 else 'PM'}"),
                           anchor="start" if h == 0 else "end" if h == 24 else "middle") for h in range(0, 25, step)],
               now=mark(now), debit=mark(debit))
    for m in (out["now"], out["debit"]):  # keep the label inside the picture
        if m:
            m["anchor"] = "start" if m["x"] < 90 else "end" if m["x"] > width - 90 else "middle"
    return out
