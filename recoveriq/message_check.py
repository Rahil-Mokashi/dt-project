"""Rule-based check of a drafted message. It catches known bad patterns; it cannot prove a message is fine.

It reads English patterns only, so the owner still has to read every draft before approving it."""
import re
import unicodedata

from . import classifier, strategy
from .fmt import dshort

MAX_CHARS = 600

# (reason shown to the owner, pattern). Text is normalised to lower case with single spaces first.
_PATTERNS = [
    ("Sounds like a threat", r"legal (action|notice|proceeding)|\bcourt\b|\bpolice\b|\blawyer|\bsue\b|\barrest|\bfir\b|"
     r"recovery agent|collection agen|credit (score|rating)|\bcibil\b|blacklist|consequences|\bpenalt(y|ies)\b|"
     r"(contact|call|tell|inform|visit) your (family|parents|employer|college|friends|home)"),
    ("Creates false urgency", r"\burgent|\bimmediate(ly)?\b|pay now or (we|you|your|else|lose)\b|or else|last (chance|warning)|final (warning|notice|reminder)|"
     r"act (now|fast)|\bhurry\b|right away|\basap\b|expires? (today|tonight)|within \d+ (minutes?|hours?)|(only|just) \d+ (minutes?|hours?) left"),
    ("Shames the customer", r"\bshame|\bdefaulter|\birresponsib|\bembarrass|\bdisappoint|\bdishonest|\bcheat|\bfraud|\bcareless|"
     r"you (have )?failed to|your fault|\bexcuses?\b"),
    ("Contains promotion", r"\bdiscount|\d+ ?% ?off|\bcashback|\bcoupon|\bpromo|\boffers?\b|\bupgrade\b|(?<!feel )\bfree\b|\bsale\b|\bdeals?\b|refer (a|your) friend"),
    ("Asks for secret payment details", r"\bpin\b|\botp\b|\bcvv\b|\bpassword|card number|account number"),
]
_LINK = re.compile(r"(?:https?://|www\.)\S+|\b(?:[a-z0-9-]+\.)+[a-z]{2,}/\S*|\b(?:[a-z0-9-]+\.)+(?:com|in|net|org|io|co|app|me|ly|link|xyz)\b")
_AMOUNT = re.compile(r"(?:₹|\brs\.?|\binr)\s*([\d,]+(?:\.\d+)?)")


def _normalise(text):
    text = unicodedata.normalize("NFKC", text)
    text = "".join(ch for ch in text if unicodedata.category(ch) != "Cf")  # zero-width characters
    text = text.replace("’", "'").lower()
    return re.sub(r"\s+", " ", text).strip()


_ANY = object()


def _retry_promise(case, flat, retry_at):
    """A promise to retry has to match what will really happen."""
    if retry_at is _ANY or case["failure_type"] != classifier.INSUFFICIENT_FUNDS:
        return []
    if retry_at is None:
        return ["Promises an automatic retry, but none is planned"] if re.search(
            r"\bwe('ll| will) (try|retry|charge|attempt)", flat) else []
    said = re.findall(r"\b(?:try|retry|charge|attempt)\b[^.]*?\bon (\d{1,2} [a-z]{3})", flat)
    want = dshort(retry_at)
    return [f"Gives a different retry date; the next permitted retry is {want}. Regenerate the draft"] \
        if any(d != want.lower() for d in said) else []


def check(case, text, retry_at=_ANY):
    """Return the list of reasons this text must not be sent. An empty list means no known problem was found.
    `retry_at` is the planned retry time, or None when no automatic retry will run."""
    text = (text or "").strip()
    flat, reasons = _normalise(text), []
    if not text:
        return ["The message is empty"]
    if len(text) > MAX_CHARS:
        reasons.append(f"Too long: {len(text)} characters, the limit is {MAX_CHARS}")
    if not text.endswith(strategy.STOP_LINE):
        reasons.append(f"Must end with “{strategy.STOP_LINE}”")
    want = strategy.link(case)
    links = [re.sub(r"^https?://", "", m.rstrip(".,;:!?)")) for m in _LINK.findall(flat)]
    if want not in links:
        reasons.append(f"Must contain this customer's PayTrack link, {want}")
    if any(l != want for l in links):
        reasons.append("Contains a link that is not this customer's PayTrack link")
    amounts = [float(a.replace(",", "") or 0) for a in _AMOUNT.findall(flat)]
    if case["amount"] not in amounts:
        reasons.append(f"Must state the renewal amount, ₹{case['amount']}")
    if any(a != case["amount"] for a in amounts):
        reasons.append(f"States an amount other than ₹{case['amount']}")
    for reason, pattern in _PATTERNS:
        m = re.search(pattern, flat)
        if m:
            reasons.append(f"{reason}: “{m.group(0)}”")
    return reasons + _retry_promise(case, flat, retry_at)
