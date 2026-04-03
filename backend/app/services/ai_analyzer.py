import httpx
import json
from typing import List
from app.schemas.document import FieldData
from app.config import settings
from app.models.template import Template
from sqlalchemy.orm import Session


class AIAnalyzer:
    @staticmethod
    def analyze(text: str, template_id: int, db: Session) -> List[FieldData]:
        template = db.query(Template).filter(Template.id == template_id).first()
        if not template:
            raise ValueError(f"Template {template_id} not found")

        fields_desc = []
        for f in sorted(template.fields, key=lambda x: x.sort_order):
            fields_desc.append(
                f"- {f.field_name} ({f.field_label}, type: {f.field_type}, required: {f.is_required})"
            )

        prompt = f"""You are a document information extraction assistant. Given the following text and a list of fields to extract, return a JSON array of objects with field_name, value, and confidence (0.0-1.0).

Fields to extract:
{chr(10).join(fields_desc)}

Text to analyze:
{text}

Return ONLY a valid JSON array, no other text. Example:
[{{"field_name": "company_name", "value": "Example Corp", "confidence": 0.95}}]
"""

        response = httpx.post(
            f"{settings.OPENROUTER_BASE_URL}/chat/completions",
            headers={
                "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": settings.AI_MODEL,
                "messages": [{"role": "user", "content": prompt}],
                "response_format": {"type": "json_object"},
            },
            timeout=60,
        )
        response.raise_for_status()
        data = response.json()
        content = data["choices"][0]["message"]["content"]

        results = json.loads(content)
        if isinstance(results, dict) and "fields" in results:
            results = results["fields"]

        fields = []
        for item in results:
            fields.append(
                FieldData(
                    field_name=item.get("field_name", ""),
                    field_label=item.get("field_label", ""),
                    value=str(item.get("value", "")),
                    confidence=float(item.get("confidence", 0.0)),
                )
            )

        return fields
