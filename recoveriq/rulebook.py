"""Rules as data. A Rulebook holds the values the app enforces; RULES says where each rule comes from and
how sure we are of it. Student research, checked on the date shown. Not legal advice."""
from dataclasses import dataclass, field, replace

RBI, NPCI, BENCHMARK, POLICY = "RBI", "NPCI (reported)", "Benchmark", "Project policy"
CHECKED = "30 Dec 2026"
UPI, CARD = "UPI", "CARD"


@dataclass(frozen=True)
class Rulebook:
    key: str
    name: str
    note: str
    open_min: int = 9 * 60            # contact and retry hours, minutes after midnight IST
    close_min: int = 20 * 60          # not included
    blocked: dict = field(default_factory=lambda: {UPI: ((10 * 60, 13 * 60), (17 * 60, 21 * 60 + 30)), CARD: ()}, hash=False)
    rail_retries: dict = field(default_factory=lambda: {UPI: 3, CARD: 4}, hash=False)
    notice_hours: int = 24
    fresh_notice: bool = False        # True: every retry needs its own notice
    max_contacts: int = 3
    max_retries: int = 4

    @property
    def hours_text(self):
        return f"{clock(self.open_min)}–{clock(self.close_min)}"


def clock(minutes):
    """570 -> '9:30 AM'"""
    h, m = divmod(minutes, 60)
    return f"{h % 12 or 12}:{m:02d} {'AM' if h < 12 else 'PM'}"


CURRENT = Rulebook("current", "Current project policy", "The rules this app enforces today.")
FRESH = replace(CURRENT, key="fresh", name="Fresh notice for every retry", fresh_notice=True,
                note="A stricter reading of the open question: each retry needs its own notice at least 24 hours before.")
BANK = replace(CURRENT, key="bank", name="Bank-loan hours benchmark", open_min=8 * 60, close_min=19 * 60,
               note="08:00–19:00, from RBI's conduct rules for bank loans. It does not legally apply to StudyPro.")
RULEBOOKS = {b.key: b for b in (CURRENT, FRESH, BANK)}


@dataclass(frozen=True)
class Rule:
    title: str
    text: str
    tag: str
    source: str = "Project policy"
    url: str = ""
    checked: str = CHECKED
    caveat: str = ""


_RBI = "https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=13374"
_LOAN = "https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=13665"
_BS = ("https://www.business-standard.com/finance/news/"
       "upi-api-update-daily-caps-npci-paytm-phonepe-july-2025-125061600735_1.html")
_EM = "RBI Digital Payments: E-mandate Framework, 2026"

RULES = [
    Rule("Notice before a debit", "Tell the customer at least 24 hours before an automatic debit: merchant, amount, date and time, "
         "mandate reference and reason.", RBI, _EM, _RBI),
    Rule("Opt out of one debit or the whole mandate", "The customer can skip one debit or cancel the mandate, with an extra approval step (AFA).",
         RBI, _EM, _RBI, caveat="The approval step is only simulated here."),
    Rule("Approval step by amount", "Recurring debits up to ₹15,000 need no extra approval each time. Registration and the first debit do.",
         RBI, _EM, _RBI, caveat="StudyPro's ₹199 and ₹499 plans are under the limit."),
    Rule("UPI Autopay retry limit", "One attempt and at most 3 retries.", NPCI, "Business Standard, June 2025", _BS,
         caveat="Taken from press reports. The NPCI circular itself was not read."),
    Rule("UPI Autopay peak windows", "No automatic UPI debit from 10:00 AM to 1:00 PM or from 5:00 PM to 9:30 PM.", NPCI,
         "Business Standard, June 2025", _BS,
         caveat="Taken from press reports. Razorpay describes off-peak running as encouraged, not required."),
    Rule("One notice covers the cycle", "The original notice also covers same-amount retries in the same billing cycle.", POLICY,
         caveat="Project assumption, needs legal review."),
    Rule("Contact and retry hours", "Messages and automatic retries only from 9:00 AM to 8:00 PM.", POLICY,
         caveat="Ends one hour later than the bank-loan benchmark below."),
    Rule("Daily contact cap", "At most 3 contacts per customer per day.", POLICY),
    Rule("Retry cap", "At most 4 retries per case on any payment method.", POLICY),
    Rule("DND numbers", "No WhatsApp or SMS at all to a number on DND.", POLICY,
         caveat="Stricter than the TRAI texts we read in part, which separate promotional from service messages."),
    Rule("STOP is final", "After STOP: no more messages and no more automatic retries for the case.", POLICY),
    Rule("Fraud holds", "Never retried automatically. A person reviews them.", POLICY),
    Rule("Bank-loan recovery hours", "Recovery calls and visits only from 08:00 to 19:00, effective 1 Jan 2027.", BENCHMARK,
         "RBI Commercial Banks Fourth Amendment, 6 Aug 2026", _LOAN,
         caveat="Covers bank loans. It does not legally apply to StudyPro and is not enforced here."),
]

OPEN_QUESTIONS = [
    "Does every retry need its own 24-hour notice? The RBI page we read does not mention retries.",
    "Are the UPI peak windows a strict ban or a recommendation? Our sources disagree and we did not read the NPCI circular.",
    "How do TRAI's rules treat payment reminders, and do they reach WhatsApp? We read both regulations only in part.",
    "WhatsApp's business policy and the DPDP Act were not researched.",
    "No lawyer has reviewed any of this.",
]
