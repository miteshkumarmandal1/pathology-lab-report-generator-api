from base64 import b64decode
from datetime import datetime
from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    KeepTogether, HRFlowable
)


PAGE_WIDTH, PAGE_HEIGHT = A4
NAVY = colors.HexColor("#173B70")
BLUE = colors.HexColor("#1D4ED8")
PALE_BLUE = colors.HexColor("#EDF3FB")
LIGHT_GREY = colors.HexColor("#F7F9FC")
BORDER = colors.HexColor("#DBE2EA")
TEXT = colors.HexColor("#172033")
MUTED = colors.HexColor("#64748B")
ABNORMAL = colors.HexColor("#B42318")


def _plain(value, fallback="—"):
    if value is None or value == "":
        return fallback
    return str(value)


def _p(value, style):
    """Create an XML-safe ReportLab paragraph."""
    value = _plain(value)
    value = escape(value).replace("\n", "<br/>")
    return Paragraph(value, style)


def _pretty_date(value):
    if not value:
        return "—"
    try:
        if isinstance(value, str):
            value = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return value.strftime("%d-%m-%Y %I:%M %p")
    except (ValueError, TypeError, AttributeError):
        return str(value)


def _reference_text(reference):
    reference = reference or {}
    if reference.get("text"):
        return str(reference["text"])
    minimum = reference.get("min")
    maximum = reference.get("max")
    if minimum is not None and maximum is not None:
        return f"{minimum} - {maximum}"
    if minimum is not None:
        return f">= {minimum}"
    if maximum is not None:
        return f"<= {maximum}"
    return "—"


def _is_abnormal(field, value):
    if field.get("type") != "number" or value is None or value == "":
        return False
    reference = field.get("reference_range") or {}
    try:
        numeric_value = float(value)
        minimum = reference.get("min")
        maximum = reference.get("max")
        return (
            (minimum is not None and numeric_value < float(minimum))
            or (maximum is not None and numeric_value > float(maximum))
        )
    except (TypeError, ValueError):
        return False


def _logo_bytes(data_uri):
    if not data_uri or not isinstance(data_uri, str):
        return None
    if not data_uri.startswith("data:") or "," not in data_uri:
        return None
    try:
        header, encoded = data_uri.split(",", 1)
        if ";base64" not in header:
            return None
        return b64decode(encoded, validate=True)
    except (ValueError, TypeError):
        return None


def _make_styles():
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "ReportTitle", parent=base["Heading2"], fontName="Helvetica-Bold",
            fontSize=13, leading=16, alignment=TA_CENTER, textColor=NAVY,
            spaceBefore=5 * mm, spaceAfter=4 * mm,
        ),
        "section": ParagraphStyle(
            "SectionTitle", parent=base["Normal"], fontName="Helvetica-Bold",
            fontSize=9.5, leading=12, textColor=NAVY,
        ),
        "body": ParagraphStyle(
            "BodyCustom", parent=base["Normal"], fontName="Helvetica",
            fontSize=8.5, leading=11, textColor=TEXT,
        ),
        "small": ParagraphStyle(
            "SmallCustom", parent=base["Normal"], fontName="Helvetica",
            fontSize=7.5, leading=9, textColor=MUTED,
        ),
        "table_header": ParagraphStyle(
            "TableHeader", parent=base["Normal"], fontName="Helvetica-Bold",
            fontSize=7.5, leading=9, textColor=colors.HexColor("#475569"),
        ),
        "table_body": ParagraphStyle(
            "TableBody", parent=base["Normal"], fontName="Helvetica",
            fontSize=8, leading=10, textColor=TEXT,
        ),
        "table_abnormal": ParagraphStyle(
            "TableAbnormal", parent=base["Normal"], fontName="Helvetica-Bold",
            fontSize=8, leading=10, textColor=ABNORMAL,
        ),
        "patient_label": ParagraphStyle(
            "PatientLabel", parent=base["Normal"], fontName="Helvetica",
            fontSize=7, leading=8, textColor=MUTED,
        ),
        "patient_value": ParagraphStyle(
            "PatientValue", parent=base["Normal"], fontName="Helvetica-Bold",
            fontSize=8, leading=10, textColor=TEXT,
        ),
        "center": ParagraphStyle(
            "CenterCustom", parent=base["Normal"], fontName="Helvetica",
            fontSize=8, leading=10, alignment=TA_CENTER, textColor=TEXT,
        ),
        "right": ParagraphStyle(
            "RightCustom", parent=base["Normal"], fontName="Helvetica",
            fontSize=8, leading=10, alignment=TA_RIGHT, textColor=TEXT,
        ),
    }


def _draw_page(canvas, doc, lab):
    canvas.saveState()

    # Laboratory header is repeated on every page.
    left = doc.leftMargin
    right = PAGE_WIDTH - doc.rightMargin
    top = PAGE_HEIGHT - 12 * mm

    logo_data = _logo_bytes(lab.get("logo_data_uri"))
    if logo_data:
        try:
            reader = ImageReader(BytesIO(logo_data))
            iw, ih = reader.getSize()
            max_w, max_h = 22 * mm, 18 * mm
            scale = min(max_w / iw, max_h / ih)
            canvas.drawImage(
                reader, left, top - max_h,
                width=iw * scale, height=ih * scale,
                preserveAspectRatio=True, mask="auto",
            )
        except Exception:
            # A malformed/unsupported logo should not prevent report creation.
            pass

    text_left = left + (26 * mm if logo_data else 0)
    text_width = right - text_left
    canvas.setFillColor(NAVY)
    canvas.setFont("Helvetica-Bold", 15)
    canvas.drawCentredString(text_left + text_width / 2, top - 5 * mm,
                             _plain(lab.get("lab_name"), "Diagnostic Laboratory")[:100])

    canvas.setFillColor(MUTED)
    canvas.setFont("Helvetica", 8)
    tagline = _plain(lab.get("tagline"), "")
    if tagline != "—":
        canvas.drawCentredString(text_left + text_width / 2, top - 10 * mm, tagline[:150])

    contact_parts = [
        _plain(lab.get("address"), ""),
        _plain(lab.get("phone"), ""),
        _plain(lab.get("email"), ""),
    ]
    contact = " | ".join(part for part in contact_parts if part and part != "—")
    if contact:
        canvas.setFont("Helvetica", 7)
        canvas.drawCentredString(text_left + text_width / 2, top - 14 * mm, contact[:190])

    registration = _plain(lab.get("registration_number"), "")
    if registration and registration != "—":
        canvas.setFont("Helvetica", 7)
        canvas.drawCentredString(text_left + text_width / 2, top - 18 * mm,
                                 f"Registration: {registration}"[:150])

    canvas.setStrokeColor(BLUE)
    canvas.setLineWidth(1.5)
    canvas.line(left, top - 22 * mm, right, top - 22 * mm)

    # Footer and page number.
    footer_y = 10 * mm
    footer_note = _plain(lab.get("footer_note"), "")
    if footer_note and footer_note != "—":
        canvas.setFillColor(MUTED)
        canvas.setFont("Helvetica", 7)
        canvas.drawCentredString(PAGE_WIDTH / 2, footer_y + 4 * mm, footer_note[:220])

    canvas.setStrokeColor(BORDER)
    canvas.setLineWidth(0.5)
    canvas.line(left, footer_y + 1 * mm, right, footer_y + 1 * mm)
    canvas.setFillColor(MUTED)
    canvas.setFont("Helvetica", 7)
    canvas.drawRightString(right, 5 * mm, f"Page {doc.page}")
    canvas.restoreState()


def render_report_pdf(report: dict) -> bytes:
    """
    Render a pathology report as PDF.

    This function intentionally keeps the existing public signature so the
    FastAPI route can continue calling render_report_pdf(report).
    """
    lab = report.get("lab_settings_snapshot") or {}
    patient = report.get("patient") or {}
    template = report.get("template_snapshot") or {}
    styles = _make_styles()

    output = BytesIO()
    doc = SimpleDocTemplate(
        output,
        pagesize=A4,
        rightMargin=16 * mm,
        leftMargin=16 * mm,
        topMargin=43 * mm,
        bottomMargin=23 * mm,
        title=f"{_plain(report.get('template_name'), 'Laboratory Report')} - "
              f"{_plain(report.get('report_number'), '')}",
        author=_plain(lab.get("lab_name"), "Diagnostic Laboratory"),
    )

    story = []
    story.append(_p(report.get("template_name"), styles["title"]))

    def patient_cell(label, value):
        return Paragraph(
            f'<font size="7" color="#64748B">{escape(label)}</font>'
            f'<br/><font name="Helvetica-Bold" size="8" color="#172033">'
            f'{escape(_plain(value))}</font>',
            styles["body"],
        )

    patient_data = [
        [
            patient_cell("Patient Name", patient.get("name")),
            patient_cell("Age / Sex", f"{_plain(patient.get('age'))} / {_plain(patient.get('sex'))}"),
            patient_cell("Patient ID", patient.get("patient_id")),
            patient_cell("Report No.", report.get("report_number")),
        ],
        [
            patient_cell("Referred By", patient.get("referring_doctor")),
            patient_cell("Sample", report.get("sample_type")),
            patient_cell("Collected At", _pretty_date(report.get("collected_at"))),
            patient_cell("Reported At", _pretty_date(report.get("reported_at"))),
        ],
    ]
    patient_table = Table(patient_data, colWidths=[doc.width / 4] * 4)
    patient_table.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
        ("BACKGROUND", (0, 0), (-1, -1), colors.white),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(patient_table)
    story.append(Spacer(1, 5 * mm))

    results = report.get("results") or {}
    sections = template.get("sections") or []

    for section in sections:
        section_title = _p(section.get("title"), styles["section"])
        section_bar = Table([[section_title]], colWidths=[doc.width])
        section_bar.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), PALE_BLUE),
            ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#D7E2F0")),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ]))

        rows = [[
            _p("Investigation", styles["table_header"]),
            _p("Result", styles["table_header"]),
            _p("Unit", styles["table_header"]),
            _p("Biological Reference", styles["table_header"]),
        ]]

        for field in section.get("fields") or []:
            field_id = field.get("id")
            value = results.get(field_id)
            abnormal = _is_abnormal(field, value)
            value_style = styles["table_abnormal"] if abnormal else styles["table_body"]
            display_value = _plain(value)
            if abnormal:
                display_value += " *"

            label = _p(field.get("label") or field_id, styles["table_body"])
            if field.get("method"):
                label = [
                    label,
                    Spacer(1, 1 * mm),
                    _p(f"Method: {field.get('method')}", styles["small"]),
                ]

            rows.append([
                label,
                _p(display_value, value_style),
                _p(field.get("unit"), styles["table_body"]),
                _p(_reference_text(field.get("reference_range")), styles["table_body"]),
            ])

        result_table = Table(
            rows,
            colWidths=[doc.width * 0.34, doc.width * 0.17,
                       doc.width * 0.14, doc.width * 0.35],
            repeatRows=1,
            hAlign="LEFT",
        )
        result_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), LIGHT_GREY),
            ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 7),
            ("RIGHTPADDING", (0, 0), (-1, -1), 7),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ]))

        story.append(KeepTogether([section_bar, Spacer(1, 1.5 * mm)]))
        story.append(result_table)
        story.append(Spacer(1, 3 * mm))

    if report.get("remarks"):
        remarks_table = Table(
            [[Paragraph("<b>Remarks:</b> " + escape(str(report["remarks"])).replace("\n", "<br/>"),
                        styles["body"])]],
            colWidths=[doc.width],
        )
        remarks_table.setStyle(TableStyle([
            ("BOX", (0, 0), (-1, -1), 0.6, BORDER),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ]))
        story.extend([Spacer(1, 3 * mm), remarks_table])

    story.append(Spacer(1, 13 * mm))
    signature_data = [[
        _p(f"Verified by: {_plain(report.get('verified_by'))}", styles["body"]),
        Paragraph(
            f"<b>{escape(_plain(lab.get('signatory_name'), 'Authorized Signatory'))}</b>"
            f"<br/><font color='#64748B'>{escape(_plain(lab.get('signatory_qualification'), ''))}</font>",
            styles["center"],
        ),
    ]]
    signature_table = Table(signature_data, colWidths=[doc.width * 0.5, doc.width * 0.5])
    signature_table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "BOTTOM"),
        ("LINEABOVE", (1, 0), (1, 0), 0.6, MUTED),
        ("TOPPADDING", (1, 0), (1, 0), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
    ]))
    story.append(signature_table)

    doc.build(
        story,
        onFirstPage=lambda canvas, doc: _draw_page(canvas, doc, lab),
        onLaterPages=lambda canvas, doc: _draw_page(canvas, doc, lab),
    )
    return output.getvalue()
