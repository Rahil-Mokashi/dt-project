"""Rule-based check of a drafted message. It catches known bad patterns; it cannot prove a message is fine.

It reads English patterns only, so the owner still has to read every draft before approving it."""
import re
import unicodedata

from . import classifier, strategy
from .fmt import dshort

MAX_CHARS = 600

# (reason shown to the owner, pattern). Text is normalised to lower case with single spaces first.
_PATTERNS = [
    ("Sounds like a threat", r"\blegal|\bcourt\b|\bpolice\b|\blawyer|\bsue\b|\barrest|\bfir\b|"
     r"recovery agent|collection agen|credit (score|rating)|\bcibil\b|blacklist|consequences|\bpenalt(y|ies)\b|"
     r"(contact|call|tell|inform|visit) your (family|parents|employer|college|friends|home)|"
     r"your (family|parents|employer|friends) will"),
    ("Creates false urgency", r"\burgent|\bimmediate(ly)?\b|pay now or (we|you|your|else|lose)\b|or else|last (chance|warning)|final (warning|notice|reminder)|"
     r"act (now|fast)|\bhurry\b|right away|\basap\b|expires? (today|tonight)|within \d+ (minutes?|hours?)|(only|just) \d+ (minutes?|hours?) left|(?<!n't )(?<!not )\blose\b"),
    ("Shames the customer", r"\bshame|\bdefaulter|\birresponsib|\bembarrass|\bdisappoint|\bdishonest|\bcheat|\bfraud|\bcareless|"
     r"you (have )?failed to|your fault|\bexcuses?\b"),
    ("Contains promotion", r"\bdiscount|\d+ ?(%|percent) ?off|\bbonus\b|\blimited time\b|\bcashback|\bcoupon|\bpromo|\boffers?\b|\bupgrade\b|(?<!feel )\bfree\b|\bsale\b|\bdeals?\b|refer (a|your) friend"),
    ("Asks for secret payment details", r"\bpin\b|\botp\b|\bcvv\b|\bpassword|card number|account number"),
    ("Gives another way to pay or a number to contact", r"\S+@\S+|(?<!\d)[6-9]\d{4} ?\d{5}(?!\d)"),
    ("Undermines the STOP line", r"\bstop (does not|doesn't|will not|won't|is not|isn't)|\bignore\b"),
    ("Letters are spaced out", r"(?<![\w'])(?:[a-z] ){3,}[a-z]\b"),
]
_LINK = re.compile(r"(?:https?://|www\.)\S+|\b(?:[a-z0-9-]+\.)+[a-z]{2,}/\S*|\b(?:[a-z0-9-]+\.)+[a-z]{2,}\b|\b\w+://\S*")
_AMOUNT = re.compile(r"(?:₹|\brs\.?|\binr)\s*([\d,]+(?:\.\d+)?)|(\d[\d,]*(?:\.\d+)?)\s*(?:rupees?\b|rs\b|inr\b|/-)")


def _normalise(text):
    text = unicodedata.normalize("NFKC", text)
    text = "".join(ch for ch in text if unicodedata.category(ch) != "Cf")  # zero-width characters
    text = text.replace("’", "'").lower()
    return re.sub(r"\s+", " ", text).strip()


def _words(flat):
    """Text for the word patterns: accents dropped, and - _ * ~ treated as spaces ("legal-action", "_legal_")."""
    text = "".join(ch for ch in unicodedata.normalize("NFKD", flat) if unicodedata.category(ch) != "Mn")
    return re.sub(r"[\s\-\u2010-\u2015_*~]+", " ", text)


def _other_script(text):
    """True if a letter is not Latin: a look-alike letter, or a language these patterns cannot read."""
    return any(ch.isalpha() and "LATIN" not in unicodedata.name(ch, "") for ch in unicodedata.normalize("NFKC", text))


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
    if len(text) > 10 * MAX_CHARS:  # do not run the patterns over a huge paste
        return [f"Too long: {len(text)} characters, the limit is {MAX_CHARS}"]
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
    amounts = [float((a or b).replace(",", "") or 0) for a, b in _AMOUNT.findall(flat)]
    if case["amount"] not in amounts:
        reasons.append(f"Must state the renewal amount, ₹{case['amount']}")
    if any(a != case["amount"] for a in amounts):
        reasons.append(f"States an amount other than ₹{case['amount']}")
    if _other_script(text):
        reasons.append("Uses letters this English-only check cannot read")
    words = _words(flat)
    for reason, pattern in _PATTERNS:
        m = re.search(pattern, words)
        if m:
            reasons.append(f"{reason}: “{m.group(0)}”")
    return reasons + _retry_promise(case, flat, retry_at)
