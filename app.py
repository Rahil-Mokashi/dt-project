import os
import re
import secrets
from urllib.parse import urlsplit

from flask import Flask, Response, abort, flash, g, redirect, render_template, request, url_for

from recoveriq import audit, charts, classifier, compliance, db, export, mandate, message_check, planner, replay, strategy, workflow
from recoveriq.fmt import dshort, dtfull, inr, months, pd, pdt, span, tshort
from recoveriq.rulebook import OPEN_QUESTIONS, RULEBOOKS, RULES, clock

PAGE = 10
TIERS = ["Basic", "Premium"]
STEPS = ["FAILED", "ANALYSED", "ACTION_TAKEN"]
FLOW_STATES = ["FAILED", "ANALYSED", "ACTION_TAKEN", "ESCALATED", "HARD_STOP", "RECOVERED"]
TERMINAL = ("RECOVERED", "ESCALATED", "HARD_STOP")
DEMO_METHODS = {"upi": "Demo UPI", "card": "Demo card"}  # fictional: no real payment details are ever asked for
HEADERS = {
    "Content-Security-Policy": "default-src 'none'; script-src 'self'; style-src 'self'; font-src 'self'; "
                               "img-src 'self' data:; form-action 'self'; base-uri 'none'; frame-ancestors 'none'",
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "same-origin",
}


def local_path(url, host):
    """Path of `url` if it is a page of this app, else None. Refuses '//host' paths, which browsers treat as external."""
    u = urlsplit(url or "")
    if u.netloc != host or not re.match(r"/(?![/\\])", u.path):
        return None
    return u.path + (f"?{u.query}" if u.query else "")


def create_app(db_path=None):
    app = Flask(__name__)
    app.config["DB_PATH"] = db_path or db.DEFAULT_DB
    # Signs flash messages only. Without the variable, a new key per start just drops pending flashes.
    app.secret_key = os.environ.get("RECOVERIQ_SECRET") or secrets.token_hex(32)
    with db.connect(app.config["DB_PATH"]) as c:
        db.init_db(c)
    app.jinja_env.filters.update(
        inr=inr, span=span, dshort=dshort, tshort=lambda s: tshort(pdt(s)), months=months,
        label=lambda t: classifier.LABELS.get(t, "Not classified"),
        dt=lambda s: f"{dshort(s)}, {tshort(pdt(s))}")

    def conn():
        if "db" not in g:
            g.db = db.connect(app.config["DB_PATH"])
        return g.db

    @app.before_request
    def refuse_cross_site_posts():
        """Browsers send Origin (or Sec-Fetch-Site) with a POST; one that names another site is refused."""
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return
        origin = request.headers.get("Origin")
        if origin is not None:
            if origin != request.host_url.rstrip("/"):
                abort(403)
        elif request.headers.get("Sec-Fetch-Site", "same-origin") not in ("same-origin", "none"):
            abort(403)

    @app.after_request
    def security_headers(resp):
        for k, v in HEADERS.items():
            resp.headers.setdefault(k, v)
        return resp

    @app.teardown_appcontext
    def close(_):
        d = g.pop("db", None)
        if d:
            d.close()

    @app.context_processor
    def inject():
        c = conn()
        now = db.now(c)
        return {"clock": db.get_clock(c), "today": now, "in_hours": compliance.in_hours(now),
                "ep": request.endpoint or ""}

    def case_or_404(code):
        cid = f"SP-{int(code):04d}" if re.fullmatch(r"[0-9]{1,6}", code) else code
        case = workflow.get_case(conn(), cid)
        if not case:
            abort(404)
        return case

    def back(case_id):
        return redirect(url_for("case_page", cid=case_id))

    # ---------- owner screens ----------
    @app.route("/")
    def dashboard():
        c = conn()
        args = {k: request.args.get(k, "") for k in ("q", "reason", "status", "tier")}
        rows = everything = [dict(r) for r in c.execute("SELECT * FROM cases")]
        q = args["q"].strip().lower()
        rows = [r for r in rows
                if (not q or q in r["name"].lower() or q in r["id"].lower())
                and (not args["reason"] or args["reason"] in (r["failure_type"] or "NONE", classifier.classify(r["decline_code"])["type"]))
                and (not args["status"] or r["status"] == args["status"])
                and (not args["tier"] or r["tier"] == args["tier"])]
        rows.sort(key=workflow.priority)
        pages = max(1, -(-len(rows) // PAGE))
        page = min(max(request.args.get("page", 1, type=int), 1), pages)
        off = mandate.all_off(c)
        for r in rows[(page - 1) * PAGE:page * PAGE]:
            r["next"] = workflow.next_step(dict(r, next_retry_at=workflow.upcoming_debit(c, r)), off.get(r["id"]))
        qs = {k: v for k, v in args.items() if v}
        return render_template("dashboard.html", s=workflow.stats(c), rows=rows[(page - 1) * PAGE:page * PAGE],
                               total=len(rows), page=page, pages=pages, args=args, qs=qs,
                               reasons=classifier.LABELS, states=workflow.STATES, tiers=TIERS,
                               flow=charts.flow(everything, FLOW_STATES, 1000, 6, 16, 190),
                               flow_n=charts.flow(everything, FLOW_STATES, 350, 6, 26, 112))

    @app.post("/clock")
    def set_clock():
        try:
            db.set_clock(conn(), request.form["time"])
        except ValueError:
            flash("Enter the demo clock as HH:MM.")
        workflow.tick(conn())
        return redirect(local_path(request.referrer, request.host) or url_for("dashboard"))

    @app.post("/next-day")
    def next_day():
        workflow.next_day(conn())
        flash(f"Demo calendar moved to {dshort(db.now(conn()).date())}. Contacts today start again at 0.")
        return redirect(local_path(request.referrer, request.host) or url_for("dashboard"))

    @app.post("/run-cycle")
    def run_cycle():
        r = workflow.run_cycle(conn())
        flash(f"Recovery cycle done: {r['classified']} classified, {r['retried']} retries run, "
              f"{r['deferred']} deferred, {r['blocked']} blocked.")
        return redirect(url_for("dashboard"))

    @app.post("/reset")
    def reset():
        db.init_db(conn(), reset=True)
        flash("Demo data rebuilt from the seed.")
        return redirect(url_for("dashboard"))

    @app.route("/cases/<cid>")
    def case_page(cid):
        return render_case(cid, editing=request.args.get("edit") == "1")

    def render_case(cid, editing=False, draft=None, problems=()):
        c = conn()
        case = case_or_404(cid)
        now = db.now(c)
        gate = compliance.check(case, now, "message")
        cls = classifier.classify(case["decline_code"]) if case["failure_type"] else None
        plan = workflow.plan_for(c, case) if case["failure_type"] else None
        mand, note = mandate.get(c, case["id"]), mandate.notice(c, case["id"])
        debit_at = workflow.upcoming_debit(c, case)
        st = case["status"]
        cur = STEPS.index(st) if st in STEPS else 3
        chain = [{"name": n, "state": "done" if i < cur else "now" if i == cur else "todo"}
                 for i, n in enumerate(STEPS)]
        chain.append({"name": st if st in TERMINAL else "RECOVERED | ESCALATED | HARD_STOP",
                      "state": "now" if st in TERMINAL else "todo"})
        can_send = st == "ANALYSED" and gate["ok"] and bool(case["message"])
        gate_log = next((e for e in audit.for_case(c, case["id"]) if e["event"] == "GATE_CHECK"), None)
        since = pd(case["fail_at"]).replace(day=1)
        y, m = since.year, since.month - case["tenure"]
        while m < 1:
            y, m = y - 1, m + 12
        return render_template(
            "case.html", c=case, gate=gate, cls=cls, plan=plan, chain=chain, can_send=can_send,
            now=now, gate_id=gate_log["id"] if gate_log else "—", history=audit.for_case(c, case["id"], 6),
            since=f"{['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][m - 1]} {y}",
            code=int(case["id"][3:]), link=strategy.link(case), next=workflow.next_step(dict(case, next_retry_at=debit_at), mandate.off(mand)),
            mandate=mand, notice=note, mcheck=mandate.check(mand, note, case, now), debit_at=debit_at,
            why_time=workflow.explain_time(c, case), debit_today=bool(debit_at) and pdt(debit_at).date() == now.date(),
            rails=[charts.rail(mand["rail"], w, now, pdt(debit_at) if debit_at else None, step=s) for w, s in ((1000, 3), (350, 6))],
            editing=editing, draft=draft if draft is not None else case["message"], problems=problems,
            max_chars=message_check.MAX_CHARS)

    def act(cid, fn, ok_msg=None):
        cid = case_or_404(cid)["id"]
        try:
            res = fn()
            if isinstance(res, dict):
                flash(res["msg"])
            elif ok_msg:
                flash(ok_msg)
        except workflow.IllegalTransition as e:
            flash(f"Not allowed: {e}")
        return back(cid)

    @app.post("/cases/<cid>/approve")
    def approve(cid):
        return act(cid, lambda: workflow.send_message(conn(), cid, "Owner"))

    @app.post("/cases/<cid>/escalate")
    def escalate(cid):
        return act(cid, lambda: workflow.escalate(conn(), cid), "Escalated to a human.")

    @app.post("/cases/<cid>/hardstop")
    def hardstop(cid):
        return act(cid, lambda: workflow.hard_stop(conn(), cid, "Owner", "hard stop set by the owner"),
                   "Hard stop set. No more messages or retries.")

    @app.post("/cases/<cid>/stop")
    def inbound_stop(cid):
        return act(cid, lambda: workflow.hard_stop(conn(), cid, "Customer", "replied STOP"),
                   "Simulated: customer replied STOP. Hard stop set.")

    @app.post("/cases/<cid>/edit")
    def edit(cid):
        text, res = request.form["message"], {}

        def save():
            res.update(workflow.set_message(conn(), cid, text))
            return res if res["ok"] else None

        page = act(cid, save)
        if res.get("problems"):  # show the refused text again so the owner can fix it
            return render_case(cid, editing=True, draft=text, problems=res["problems"]), 422
        return page

    @app.post("/cases/<cid>/regenerate")
    def regenerate(cid):
        return act(cid, lambda: workflow.regenerate_message(conn(), cid), "Draft regenerated.")

    @app.route("/audit")
    def audit_page():
        c = conn()
        f = audit_filters()
        return render_template("audit.html", rows=audit.query(c, f), s=audit.summary(c), f=f,
                               events=audit.EVENTS, gaps=audit.gaps(c), qs={k: v for k, v in f.items() if v})

    def audit_filters():
        return {k: request.args.get(k, "").strip() for k in ("date_from", "date_to", "q", "event", "result")}

    @app.route("/audit.csv")
    def audit_csv():
        return Response(export.csv_bytes(conn(), audit_filters()), mimetype="text/csv",
                        headers={"Content-Disposition": "attachment; filename=recoveriq-audit-simulated.csv"})

    @app.route("/audit.pdf")
    def audit_pdf():
        return Response(export.pdf_bytes(conn(), audit_filters()), mimetype="application/pdf",
                        headers={"Content-Disposition": "attachment; filename=recoveriq-compliance-report.pdf"})

    @app.route("/rules")
    def rules():
        return render_template("rules.html", rules=RULES, questions=OPEN_QUESTIONS, checks=compliance.check(
            {"contacts": 0, "pause_until": None, "consent_withdrawn_at": None, "opt_in": 1, "dnd": 0,
             "hard_stop": 0, "retries": 0}, db.now(conn()))["checks"])

    @app.route("/replay")
    def replay_page():
        a, b = request.args.get("a", "current"), request.args.get("b", "fresh")
        if a not in RULEBOOKS or b not in RULEBOOKS:
            abort(404)
        both = {k: RULEBOOKS[k] for k in (a, b)}
        return render_template(
            "replay.html", r=replay.compare(conn(), a, b), books=RULEBOOKS,
            rails={k: {m: charts.rail(m, 480, rulebook=v, step=6) for m in ("UPI", "CARD")} for k, v in both.items()},
            slots={k: {m: ", ".join(f"{clock(x)}–{clock(y)}" for x, y in planner.open_slots(m, v)) for m in ("UPI", "CARD")}
                   for k, v in both.items()})

    # ---------- PayTrack (customer) ----------
    @app.route("/t/<code>")
    def paytrack(code):
        c = conn()
        case = case_or_404(code)
        st = case["status"]
        t = case["failure_type"] or classifier.classify(case["decline_code"])["type"]
        sent = c.execute("SELECT COUNT(*) FROM audit WHERE case_id=? AND event='MSG_SENT'", (case["id"],)).fetchone()[0]
        last_msg = c.execute("SELECT ts FROM audit WHERE case_id=? AND event='MSG_SENT' ORDER BY n DESC LIMIT 1",
                             (case["id"],)).fetchone()
        plan = strategy.plan(dict(case, failure_type=t))
        m, note = mandate.get(c, case["id"]), mandate.notice(c, case["id"])
        retry, off = workflow.upcoming_debit(c, case), mandate.off(m)
        if st == "RECOVERED":
            retry_text = "Done"
        elif off:
            retry_text = "You turned off automatic debits. Pay now still works."
        elif t == classifier.BANK_TIMEOUT and retry:
            retry_text = f"We'll retry quietly on {dshort(retry)}, {tshort(pdt(retry))}."
        elif retry:
            retry_text = f"We'll try once on {dshort(retry)}, {tshort(pdt(retry))}" + (
                ", after salary day" if plan["name"].startswith("Reassure") else "")
        elif t in (classifier.EXPIRED_CARD, classifier.INVALID_ACCOUNT):
            retry_text = "Add a new payment method and we'll try once on it."
        else:
            retry_text = "Our team is reviewing this with your bank."
        cur = {"FAILED": 0, "ANALYSED": 1, "ACTION_TAKEN": 2, "ESCALATED": 2, "RECOVERED": 4, "HARD_STOP": 1}[st]
        if st == "ACTION_TAKEN" and sent == 0:
            cur = 2
        steps = [
            ("Payment failed", dshort(case["fail_at"])),
            ("Reminder sent", f"{dshort(last_msg['ts'])} · WhatsApp" if last_msg else
             ("No reminder needed" if plan["action"] != "message" else "Reminder coming soon")),
            ("Awaiting retry" if st != "ESCALATED" else "With our team", retry_text),
            ("Resolved", f"Paid {dshort(case['recovered_at'])}" if st == "RECOVERED" else "Your plan stays active"),
        ]
        total_msgs = plan["max_messages"]
        return render_template(
            "paytrack_stop.html" if st == "HARD_STOP" else "paytrack.html", c=case, why=classifier.WHY_CUSTOMER[t],
            steps=steps, cur=cur, sent=sent, more=max(total_msgs - sent, 0), code=int(case["id"][3:]),
            paused=case["pause_until"] and db.now(conn()).date() < pd(case["pause_until"]),
            can_act=st in ("ANALYSED", "ACTION_TAKEN", "ESCALATED"), first=strategy.first_name(case), methods=DEMO_METHODS,
            mandate=m, notice=note, off=off, debit_at=retry, merchant=mandate.MERCHANT)

    def pt_act(code, fn, ok_msg):
        case = case_or_404(code)
        try:
            res = fn(case["id"])
            flash(res["msg"] if isinstance(res, dict) else ok_msg)
        except workflow.IllegalTransition as e:
            flash(f"Not allowed: {e}")
        return redirect(url_for("paytrack", code=int(case["id"][3:])))

    @app.post("/t/<code>/pay")
    def pt_pay(code):
        return pt_act(code, lambda i: workflow.pay_now(conn(), i), "Payment received (simulated). Thank you.")

    @app.post("/t/<code>/method")
    def pt_method(code):
        if request.form.get("method") not in DEMO_METHODS:
            flash("Choose one of the demo payment methods.")
            return redirect(url_for("paytrack", code=int(case_or_404(code)["id"][3:])))
        return pt_act(code, lambda i: workflow.update_method(conn(), i, request.form["method"].upper()), "New payment method saved (simulated).")

    AFA = {"skip-debit": (workflow.skip_debit, "This debit is skipped. Your mandate stays active."),
           "cancel-mandate": (workflow.cancel_mandate, "Mandate cancelled. We won't debit you automatically again.")}

    @app.get("/t/<code>/<any('skip-debit', 'cancel-mandate'):action>")
    def pt_confirm(code, action):
        c, case = conn(), case_or_404(code)
        return render_template("paytrack_confirm.html", c=case, action=action, code=int(case["id"][3:]),
                               mandate=mandate.get(c, case["id"]), debit_at=workflow.upcoming_debit(c, case))

    @app.post("/t/<code>/<any('skip-debit', 'cancel-mandate'):action>")
    def pt_confirmed(code, action):
        if request.form.get("afa") != "simulated":
            return redirect(url_for("pt_confirm", code=code, action=action))
        fn, ok = AFA[action]
        return pt_act(code, lambda i: fn(conn(), i), ok)

    @app.post("/t/<code>/pause")
    def pt_pause(code):
        return pt_act(code, lambda i: workflow.pause_reminders(conn(), i), "Reminders paused for 7 days.")

    @app.post("/t/<code>/stop")
    def pt_stop(code):
        return pt_act(code, lambda i: workflow.hard_stop(conn(), i, "Customer", "tapped Stop all reminders"),
                      "Reminders stopped.")

    @app.post("/t/<code>/keep")
    def pt_keep(code):
        case = case_or_404(code)
        flash("Demo: a customer-initiated payment would be handled outside reminders. The hard stop stays in force.")
        return redirect(url_for("paytrack", code=int(case["id"][3:])))

    @app.route("/t/<code>/confirmation.txt")
    def pt_confirmation(code):
        c = case_or_404(code)
        if c["status"] != "HARD_STOP":  # nothing was stopped, so there is nothing to confirm
            abort(404)
        text = (f"StudyPro: reminders stopped\nCase: {c['id']}\nConfirmation: {c['confirmation_id']}\n"
                f"Stopped at: {dtfull(pdt(c['consent_withdrawn_at'])) if c['consent_withdrawn_at'] else 'n/a'}\n"
                "No further reminders or automatic charge attempts will be made.\n(Synthetic demo data. Payments and messages are simulated.)\n")
        return Response(text, mimetype="text/plain",
                        headers={"Content-Disposition": f"attachment; filename={c['confirmation_id']}.txt"})

    return app


app = create_app()
