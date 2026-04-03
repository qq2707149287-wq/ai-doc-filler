from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class TemplateFieldCreate(BaseModel):
    field_name: str
    field_label: str
    field_type: str = "text"
    is_required: bool = False
    default_value: Optional[str] = None
    sort_order: int = 0


class TemplateFieldResponse(BaseModel):
    id: int
    template_id: int
    field_name: str
    field_label: str
    field_type: str
    is_required: bool
    default_value: Optional[str]
    sort_order: int

    class Config:
        from_attributes = True


class TemplateCreate(BaseModel):
    name: str
    description: Optional[str] = ""
    fields: list[TemplateFieldCreate] = []


class TemplateUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None


class TemplateResponse(BaseModel):
    id: int
    name: str
    description: str
    field_count: int = 0
    created_at: datetime
    fields: list[TemplateFieldResponse] = []

    class Config:
        from_attributes = True
