"""Document checklist and the draft application PDF. No AI is used here."""
from datetime import date
from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from agents import rule_fields
from texts import field_label, person_label, value_label

DRAFT_LINE = "DRAFT: check before submitting. This is not an official form."
HANDWRITTEN = ("Full name", "CNIC or B-Form number", "Phone number", "Address")
BLANK = "_" * 34


def checklist(scheme, have):
    """Split the scheme's documents into positions that are ready and missing."""
    positions = range(len(scheme["documents"]))
    return [i for i in positions if i in have], [i for i in positions if i not in have]


def draft_details(scheme, family, member_id):
    """Only the profile fields this scheme uses, as (field, value). Unknown values are None."""
    member = family.member(member_id)
    rows = []
    for field in rule_fields(scheme["rules"]):
        scope, name = field.split(".")
        if name == "age_months" and (member.age or 0) >= 2:
            continue
        if name == "pregnant_or_lactating" and member.gender != "female":
            continue
        rows.append((field, getattr(family.household if scope == "household" else member, name)))
    return rows


def build_draft(scheme, family, member_id, have, today=None):
    """Return the draft application as PDF bytes."""
    today = today or date.today()
    styles = getSampleStyleSheet()
    body = ParagraphStyle("body", parent=styles["BodyText"], fontSize=10.5, leading=15)
    heading = ParagraphStyle("heading", parent=styles["Heading2"], fontSize=13, spaceBefore=10,
                             textColor=colors.HexColor("#0B5D4B"))

    def table(rows):
        cells = [[Paragraph(escape(a), body), Paragraph(escape(b), body)] for a, b in rows]
        result = Table(cells, colWidths=[75 * mm, 95 * mm])
        result.setStyle(TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#B8C4C0")),
            ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#EEF4F2")),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ]))
        return result

    details = [(field_label(field, "en"), BLANK if value is None else value_label(value, "en"))
               for field, value in draft_details(scheme, family, member_id)]
    ready, missing = checklist(scheme, have)
    papers = ([(scheme["documents"][i], "Ready") for i in ready]
              + [(scheme["documents"][i], "Still needed") for i in missing])
    applicant = ("the person named above" if member_id == "self"
                 else f"the person named above ({person_label(member_id, 'en').lower()})")

    story = [
        Paragraph("Draft application", styles["Title"]),
        Paragraph(escape(scheme["name"]), heading),
        Paragraph(f"Prepared on {today:%d %B %Y}", body),
        Paragraph("Applicant: complete by hand", heading),
        table([(label, BLANK) for label in HANDWRITTEN]),
        Paragraph("Details provided", heading),
        table(details),
        Paragraph("Request", heading),
        Paragraph("Respected Sir or Madam,", body),
        Spacer(1, 4),
        Paragraph(escape(
            f"I request that {applicant} be considered for {scheme['name']}. The details above were provided "
            "by the family. I understand that your office will check them and make the final decision. "
            "Please tell me if any other document is needed."), body),
        Spacer(1, 14),
        Paragraph(f"Signature: {BLANK} &nbsp; Date: {'_' * 18}", body),
        Paragraph("Document checklist", heading),
        table(papers),
        Paragraph("How to apply", heading),
        Paragraph(escape(scheme["how_to_apply"]), body),
        Paragraph(escape(f"Please note: {scheme['official_check_note']}"), body),
        Paragraph(escape(f"Source: {scheme['source_url']} (last checked {scheme['last_checked']})"), body),
    ]

    def stamp(canvas, document):
        canvas.saveState()
        canvas.setFont("Helvetica-Bold", 9)
        canvas.setFillColor(colors.HexColor("#A33A1B"))
        canvas.drawCentredString(A4[0] / 2, A4[1] - 11 * mm, DRAFT_LINE)
        canvas.setFont("Helvetica", 8)
        canvas.drawCentredString(A4[0] / 2, 9 * mm, f"Prepared with Haq Dost, an independent tool. Page {document.page}")
        canvas.restoreState()

    output = BytesIO()
    SimpleDocTemplate(
        output, pagesize=A4, topMargin=18 * mm, bottomMargin=16 * mm, leftMargin=20 * mm, rightMargin=20 * mm,
        title=f"Draft application: {scheme['name']}", author="Haq Dost",
    ).build(story, onFirstPage=stamp, onLaterPages=stamp)
    return output.getvalue()
