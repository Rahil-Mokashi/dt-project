"""CSV and PDF exports of the audit trail. Both take the same filters as the Audit screen."""
import csv
import io

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from xml.sax.saxutils import escape

from . import audit, db
from .fmt import inr
from .rulebook import RULES

SIMULATED = "All payments and messages are simulated."

HEAD = ["Entry", "Time (IST)", "Case", "Customer", "Event", "Compliance", "By", "Detail", "Amount"]


def _row(e):
    return [e["id"], e["ts"], e["case_id"], e["customer"], e["event"], e["result"], e["actor"],
            e["detail"], e["amount"] if e["amount"] is not None else ""]


def csv_bytes(conn, filters):
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(HEAD)
    w.writerows(_row(e) for e in audit.query(conn, filters))
    return out.getvalue().encode("utf-8-sig")


def pdf_bytes(conn, filters):
    rows = audit.query(conn, filters)
    s = audit.summary(conn)
    lo = filters.get("date_from") or (rows[-1]["ts"][:10] if rows else "-")
    hi = filters.get("date_to") or (rows[0]["ts"][:10] if rows else "-")
    st = getSampleStyleSheet()
    small = st["BodyText"].clone("small", fontSize=7, leading=8.5)
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=landscape(A4), leftMargin=24, rightMargin=24, topMargin=24, bottomMargin=24,
                            title="RecoverIQ Nexus compliance report")
    text = lambda t: escape(str(t).replace("₹", "Rs "))  # the built-in PDF fonts have no rupee sign
    cell = lambda t: Paragraph(text(t), small)

    def footer(canvas, d):
        canvas.setFont("Helvetica", 7)
        canvas.drawString(24, 12, f"{SIMULATED} Student prototype, no legal review. Page {d.page}")

    data = [HEAD] + [[cell(x) for x in _row(e)] for e in rows]
    t = Table(data, repeatRows=1, colWidths=[40, 78, 44, 58, 92, 80, 46, 300, 40])
    t_style = TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#15201C")),
                           ("TEXTCOLOR", (0, 0), (-1, 0), colors.white), ("FONTSIZE", (0, 0), (-1, 0), 7),
                           ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#DDE1DC")),
                           ("VALIGN", (0, 0), (-1, -1), "TOP")])
    t.setStyle(t_style)
    rules = Table([["Label", "Rule", "Source", "Checked"]] + [
        [cell(r.tag), cell(f"{r.title}. {r.text} {r.caveat}"), cell(r.source), cell(r.checked)] for r in RULES],
        repeatRows=1, colWidths=[80, 440, 190, 68])
    rules.setStyle(t_style)
    doc.build([
        Paragraph("RecoverIQ Nexus: compliance report", st["Title"]),
        Paragraph(f"StudyPro workspace · synthetic demo data · period {text(lo)} to {text(hi)} · "
                  f"{len(rows)} entries · generated {db.now(conn).strftime('%d %b %Y')} (demo date)", st["BodyText"]),
        Spacer(1, 6),
        Paragraph(f"Cases logged: {s['cases']} · Actions blocked: {s['blocked']} · Hard stops: {s['hard_stops']} · "
                  f"Contacts outside rules: {s['outside']} · Recovered: {text(inr(s['recovered']))}", st["BodyText"]),
        Paragraph(f"<b>{SIMULATED}</b> This lists what the prototype's own rules allowed or blocked. "
                  "It is not proof of legal compliance.", st["BodyText"]),
        Spacer(1, 8), t,
        Spacer(1, 6),
        Paragraph("Entries can't be edited or deleted. A correction is added as a new entry that points to the old one.", small),
        Spacer(1, 10), Paragraph("Rules used and where they come from", st["Heading3"]), rules,
    ], onFirstPage=footer, onLaterPages=footer)
    return buf.getvalue()
