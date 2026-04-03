from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class FieldData(BaseModel):
    field_name: str
    field_label: str
    value: str = ""
    confidence: float = 0.0


class AnalyzeRequest(BaseModel):
    session_id: int
    template_id: int
    text: str


class AnalyzeResponse(BaseModel):
    session_id: int
    fields: List[FieldData]


class TextSubmitRequest(BaseModel):
    text: str
    template_id: Optional[int] = None


class SessionResponse(BaseModel):
    id: int
    template_id: Optional[int] = None
    status: str
    input_text: str
    result_data: Optional[List[FieldData]] = None
    created_at: datetime
    finished_at: Optional[datetime] = None

    class Config:
        from_attributes = True
