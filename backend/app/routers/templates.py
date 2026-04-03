from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.models.database import get_db
from app.models.template import Template
from app.models.session_model import TemplateField
from app.schemas.template import (
    TemplateCreate,
    TemplateUpdate,
    TemplateResponse,
    TemplateFieldCreate,
    TemplateFieldResponse,
)
from app.schemas.response import success_response, error_response
from typing import List

router = APIRouter(prefix="/api/v1/templates", tags=["templates"])


@router.get("")
def list_templates(db: Session = Depends(get_db)):
    templates = db.query(Template).all()
    result = []
    for t in templates:
        result.append(
            {
                "id": t.id,
                "name": t.name,
                "description": t.description,
                "field_count": len(t.fields),
                "created_at": t.created_at,
            }
        )
    return success_response(data=result)


@router.post("")
def create_template(data: TemplateCreate, db: Session = Depends(get_db)):
    template = Template(name=data.name, description=data.description or "")
    db.add(template)
    db.flush()
    for i, f in enumerate(data.fields):
        field = TemplateField(
            template_id=template.id,
            field_name=f.field_name,
            field_label=f.field_label,
            field_type=f.field_type,
            is_required=f.is_required,
            default_value=f.default_value,
            sort_order=f.sort_order if f.sort_order else i,
        )
        db.add(field)
    db.commit()
    db.refresh(template)
    return success_response(data=_to_response(template))


@router.get("/{template_id}")
def get_template(template_id: int, db: Session = Depends(get_db)):
    template = db.query(Template).filter(Template.id == template_id).first()
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    return success_response(data=_to_response(template))


@router.put("/{template_id}")
def update_template(template_id: int, data: TemplateUpdate, db: Session = Depends(get_db)):
    template = db.query(Template).filter(Template.id == template_id).first()
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    if data.name is not None:
        template.name = data.name
    if data.description is not None:
        template.description = data.description
    db.commit()
    db.refresh(template)
    return success_response(data=_to_response(template))


@router.delete("/{template_id}")
def delete_template(template_id: int, db: Session = Depends(get_db)):
    template = db.query(Template).filter(Template.id == template_id).first()
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    db.delete(template)
    db.commit()
    return success_response(message="Template deleted")


@router.post("/{template_id}/fields")
def add_field(template_id: int, data: TemplateFieldCreate, db: Session = Depends(get_db)):
    template = db.query(Template).filter(Template.id == template_id).first()
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    field = TemplateField(
        template_id=template_id,
        field_name=data.field_name,
        field_label=data.field_label,
        field_type=data.field_type,
        is_required=data.is_required,
        default_value=data.default_value,
        sort_order=data.sort_order,
    )
    db.add(field)
    db.commit()
    db.refresh(field)
    return success_response(data=_field_to_response(field))


@router.put("/{template_id}/fields/{field_id}")
def update_field(
    template_id: int, field_id: int, data: TemplateFieldCreate, db: Session = Depends(get_db)
):
    field = (
        db.query(TemplateField)
        .filter(
            TemplateField.id == field_id,
            TemplateField.template_id == template_id,
        )
        .first()
    )
    if not field:
        raise HTTPException(status_code=404, detail="Field not found")
    field.field_name = data.field_name
    field.field_label = data.field_label
    field.field_type = data.field_type
    field.is_required = data.is_required
    field.default_value = data.default_value
    field.sort_order = data.sort_order
    db.commit()
    db.refresh(field)
    return success_response(data=_field_to_response(field))


@router.delete("/{template_id}/fields/{field_id}")
def delete_field(template_id: int, field_id: int, db: Session = Depends(get_db)):
    field = (
        db.query(TemplateField)
        .filter(
            TemplateField.id == field_id,
            TemplateField.template_id == template_id,
        )
        .first()
    )
    if not field:
        raise HTTPException(status_code=404, detail="Field not found")
    db.delete(field)
    db.commit()
    return success_response(message="Field deleted")


def _to_response(template: Template) -> dict:
    return {
        "id": template.id,
        "name": template.name,
        "description": template.description,
        "field_count": len(template.fields),
        "created_at": template.created_at,
        "fields": [
            _field_to_response(f) for f in sorted(template.fields, key=lambda x: x.sort_order)
        ],
    }


def _field_to_response(field: TemplateField) -> dict:
    return {
        "id": field.id,
        "template_id": field.template_id,
        "field_name": field.field_name,
        "field_label": field.field_label,
        "field_type": field.field_type,
        "is_required": field.is_required,
        "default_value": field.default_value,
        "sort_order": field.sort_order,
    }
