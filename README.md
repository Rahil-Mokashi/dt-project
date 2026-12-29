# RecoverIQ Nexus: Intelligent Payment Recovery & Trust Platform

A prototype for Indian subscription businesses that shows *why* a payment retry or message is allowed, *when* it is allowed, and what the customer can control. This is a **Design Thinking course prototype** (JSPM's RSCOE, CSBS). It runs on **47 synthetic failed-payment cases** for a made-up ed-tech business, "StudyPro". **All payments and messages are simulated**: there is no real payment gateway, no real WhatsApp and no real customer data. Testing with real subscribers and a legal review of the compliance rules are future work.

It is not legally reviewed and makes no claim to be legally compliant. The rules page says where each rule comes from and how sure we are.

Pipeline per case: synthetic data → rule-based failure classifier → rule-based strategy → message draft (template, or Claude if a key is set) → message check → 6-point gate → workflow state machine → for automatic retries, mandate check and permitted time → owner dashboard + customer PayTrack page → append-only audit log.

![Overview: 47 made-up cases, from failure reason to current state](docs/overview.png)

| Case page: why the next retry runs when it does | PayTrack: what will be charged, and how to skip it |
|---|---|
| ![Case page with a 24-hour rail](docs/case.png) | ![PayTrack on a phone in light and dark](docs/paytrack.png) |

![Rulebook replay](docs/replay.png)

## Team
Jyoti Prasad · Gargee Waghmare · Ruble Sarvate · Tanmay Mendhe

## Setup
```
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env          # optional: add ANTHROPIC_API_KEY (and ANTHROPIC_MODEL)
flask run                       # http://127.0.0.1:5000
pytest                          # run the tests
```
The SQLite file `recoveriq.db` is created and seeded on first run. **Reset demo data** (sidebar) rebuilds it.
Without an API key the app drafts messages from deterministic templates (the case page says "Template message (no API key)"). With `ANTHROPIC_API_KEY` set, Claude (default model `claude-sonnet-5-5`, override with `ANTHROPIC_MODEL`) drafts the message and any API failure, or a draft that fails the message check, falls back to the template. That call is the only thing in the app that can leave your computer. Export the variables in your shell before `flask run`; the app does not read `.env` itself.

## Demo walkthrough (demo date 29 Oct 2026, clock 14:20)
1. **Priya (SP-1042)**: open from the overview, read the failure, strategy and message, then **Approve and send**. The case moves to ACTION_TAKEN and a retry is scheduled for 1 Nov, 10:00. Click **Preview PayTrack page** to see what she sees.
2. **Rahul (SP-2217)**: card-update link already sent; open his PayTrack page and choose **Use a different card or UPI** to see the retry recover the payment (dashboard "Recovered" ticks up).
3. **Karan (SP-3311)**: on DND. The send button is disabled; the gate shows "DND status: On DND".
4. Set the **Demo clock to 21:00** on the overview. Open any ANALYSED case: the gate shows "Contact hours" failing. Posting the send anyway is blocked and deferred to 9:00 AM next day (logged). **Run recovery cycle** at 21:00 on fresh data reports 0 retries run and 7 deferred.
5. **Anjali (SP-0388)** is already HARD_STOP; on another case use **Simulate: customer replies STOP**, then open its `/t/<id>` page for the hard-stop screen. Every later message or retry is blocked.
6. **Sneha (SP-1730)** pays by UPI. Her case page shows the reported UPI peak windows and her 4:00 PM retry. On her PayTrack page choose **Skip this debit**: the retry is gone, the mandate stays active and Pay now still works.
7. **Finish Priya's story**: press **Reset demo data**, send her message, press **Next day** three times to reach 1 Nov, then **Run recovery cycle**. Her retry runs once and recovers the payment (simulated).
8. **Rulebook replay**: compare "Current project policy" with "Fresh notice for every retry". It lists the recorded actions that would move, and says "Not enough recorded data" where the history cannot answer.
9. **Audit trail** → filter, then **Export CSV** and **Compliance report (PDF)** (both respect the filters).

**Run recovery cycle** classifies the FAILED cases, drafts strategies and runs every due retry in time order. It never sends owner-approval messages and never retries fraud holds, or expired cards and invalid accounts before the customer adds a new method.

## Screens
| URL | Screen |
|---|---|
| `/` | Revenue Risk Overview (KPIs, charts, filterable case table, demo clock) |
| `/cases/<id>` | Customer Recovery Card (failure, strategy, message draft, compliance gate, history) |
| `/audit` | Audit Trail (+ `/audit.csv`, `/audit.pdf`) |
| `/rules` | Rules with label, source, date checked and open questions |
| `/replay` | Rulebook Replay (read-only) |
| `/t/<id>` | PayTrack customer page (pay, skip one debit, cancel mandate, pause, stop); shows the hard-stop state when the case is HARD_STOP |

## Rules and where they come from
Checked 30 Dec 2026. Student research, not legal advice. `/rules` has the full list and the caveats.

| Rule in the app | Label | Source |
|---|---|---|
| Notice at least 24 h before an automatic debit; opt out of one debit or the mandate; extra approval (AFA) | RBI | [E-mandate Framework, 2026](https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=13374) |
| UPI Autopay: at most 3 retries; none from 10:00 to 13:00 or 17:00 to 21:30 | NPCI (reported) | [Business Standard](https://www.business-standard.com/finance/news/upi-api-update-daily-caps-npci-paytm-phonepe-july-2025-125061600735_1.html). We did not read the NPCI circular |
| One notice covers same-amount retries in a cycle | Project policy | Our assumption, needs legal review |
| Messages and retries only 9 AM to 8 PM; 3 contacts a day; 4 retries; full DND block; STOP is final | Project policy | Our choice |
| Recovery calls and visits 08:00 to 19:00 | Benchmark | [RBI, for bank loans](https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=13665). Does not legally apply to StudyPro; only used in Rulebook Replay |

Still open: whether every retry needs its own notice, whether the UPI windows are a ban or a recommendation, and how TRAI's rules treat payment reminders and WhatsApp. WhatsApp's business policy and the DPDP Act were not researched.

## Layout
`app.py` (Flask routes) · `templates/` · `static/` (including IBM Plex fonts, SIL Open Font License) · `tests/` · `recoveriq/`:

| Module | Job |
|---|---|
| `classifier`, `strategy`, `message_check` | decline code to reason, plan and draft, rule-based check of the text |
| `compliance`, `mandate`, `rulebook` | six-point gate, mandate check and notices, rules as cited data |
| `planner`, `replay` | next permitted time (interval subtraction), comparing two rulebooks |
| `workflow`, `db`, `data_seed` | state machine and due-retry queue (heap), schema and upgrade, 47 seeded cases |
| `audit`, `export`, `charts` | append-only log and timing view (SQL window function), CSV/PDF, SVG geometry |

## Tests
`python -m pytest -q` gave **108 passed** on 30 Dec 2026 (Python 3.12 and 3.13). GitHub Actions is set up to run the same command on every push.

## Known limits
- No login. PayTrack links are guessable (`/t/1042`). Run it only on your own computer.
- Payments, notices, mandates, approvals and retry results are simulated. The recovered figure is not evidence that this works.
- The message check knows a list of English patterns and refuses other scripts. It still misses look-alike digits ("c0urt") and anything it has no pattern for, so a person still has to read each message.
- Cross-site POSTs are refused using the browser's `Origin` and `Sec-Fetch-Site` headers; there are no CSRF tokens.
- The payment method of each case (UPI or card) is made up. Seeded history from before the mandate check stays as it was, so some old retries fall inside UPI peak windows.
- "Contacts today" is a stored counter that restarts with **Next day**, not derived from the audit log.
- Headline numbers (47 / ₹11,762 / ₹1,096 / 14 / 5) are computed from the seeded rows, never hardcoded.
- The audit table is append-only: SQLite triggers refuse UPDATE and DELETE. **Reset demo data** rebuilds the whole file.
- An older `recoveriq.db` is upgraded when the app starts and keeps its cases and audit entries.
