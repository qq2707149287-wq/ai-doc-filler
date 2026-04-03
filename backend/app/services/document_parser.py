import pdfplumber
import io
from docx import Document


class DocumentParser:
    @staticmethod
    def parse_bytes(content: bytes, ext: str) -> str:
        if ext == "pdf":
            return DocumentParser._parse_pdf(content)
        elif ext == "docx":
            return DocumentParser._parse_docx(content)
        elif ext == "txt":
            return content.decode("utf-8", errors="replace")
        else:
            raise ValueError(f"Unsupported format: {ext}")

    @staticmethod
    def _parse_pdf(content: bytes) -> str:
        text_parts = []
        with pdfplumber.open(io.BytesIO(content)) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    text_parts.append(text)
        return "\n\n".join(text_parts)

    @staticmethod
    def _parse_docx(content: bytes) -> str:
        doc = Document(io.BytesIO(content))
        return "\n".join(p.text for p in doc.paragraphs)
