import os
from datetime import datetime

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
)

REPORTS_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "generated_reports")
os.makedirs(REPORTS_DIR, exist_ok=True)


def generate_pdf_report(query, module_results, correlations, risk_summary) -> str:
    filename = f"footprint_report_{query.query_id}.pdf"
    file_path = os.path.join(REPORTS_DIR, filename)

    doc = SimpleDocTemplate(file_path, pagesize=A4, topMargin=2 * cm, bottomMargin=2 * cm)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("TitleCustom", parent=styles["Title"], fontSize=18)
    elements = []

    elements.append(Paragraph("Footprint — Investigation Report", title_style))
    elements.append(Spacer(1, 12))
    elements.append(Paragraph(f"Identifier: {query.identifier_value} ({query.identifier_type})", styles["Normal"]))
    elements.append(Paragraph(f"Query ID: {query.query_id}", styles["Normal"]))
    elements.append(Paragraph(f"Generated: {datetime.utcnow().isoformat()} UTC", styles["Normal"]))
    elements.append(Spacer(1, 20))

    if risk_summary:
        elements.append(Paragraph(f"Risk Score: {risk_summary.risk_score} / 100", styles["Heading2"]))
        elements.append(Spacer(1, 10))

    elements.append(Paragraph("Module Results", styles["Heading2"]))
    table_data = [["Module", "Status", "Summary"]]
    for r in module_results:
        summary = str(r.normalised_data)[:80] if r.normalised_data else "-"
        table_data.append([r.module_name, r.status, summary])

    table = Table(table_data, colWidths=[4 * cm, 3 * cm, 9 * cm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1B4965")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    elements.append(table)
    elements.append(Spacer(1, 20))

    if correlations:
        elements.append(Paragraph("Correlated Findings", styles["Heading2"]))
        corr_data = [["Pattern Type", "Matched Value", "Sources"]]
        for c in correlations:
            corr_data.append([c.pattern_type, c.matched_value[:40], ", ".join(c.sources_matched)])
        corr_table = Table(corr_data, colWidths=[4 * cm, 6 * cm, 6 * cm])
        corr_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1B4965")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
        ]))
        elements.append(corr_table)

    doc.build(elements)
    return file_path
