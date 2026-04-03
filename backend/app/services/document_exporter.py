from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.units import inch
import io
from typing import List, Tuple


class DocumentExporter:
    @staticmethod
    def export_to_pdf(fields: List[dict]) -> Tuple[bytes, str]:
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        styles = getSampleStyleSheet()
        story = []

        for f in fields:
            label = f.get("field_label", f.get("field_name", ""))
            value = f.get("value", "")
            story.append(Paragraph(f"<b>{label}:</b>", styles["Normal"]))
            story.append(Paragraph(str(value), styles["Normal"]))
            story.append(Spacer(1, 12))

        doc.build(story)
        buffer.seek(0)
        return buffer.read(), "filled_document.pdf"

    @staticmethod
    def export_to_docx(fields: List[dict]) -> Tuple[bytes, str]:
        from docx import Document

        doc = Document()
        for f in fields:
            label = f.get("field_label", f.get("field_name", ""))
            value = f.get("value", "")
            doc.add_paragraph(f"{label}: {value}")

        buffer = io.BytesIO()
        doc.save(buffer)
        buffer.seek(0)
        return buffer.read(), "filled_document.docx"
