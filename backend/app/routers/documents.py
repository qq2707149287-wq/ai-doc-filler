from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from app.models.database import get_db
from app.models.session_model import Session as SessionModel
from app.schemas.document import AnalyzeRequest, TextSubmitRequest, FieldData
from app.schemas.response import success_response
from app.services.document_parser import DocumentParser
from app.services.ai_analyzer import AIAnalyzer
from app.config import settings
import json

router = APIRouter(prefix="/api/v1/documents", tags=["documents"])


@router.post("/upload")
async def upload_document(file: UploadFile = File(...), db: Session = Depends(get_db)):
    filename = file.filename or ""
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    allowed = {"pdf", "docx", "txt"}
    if ext not in allowed:
        raise HTTPException(status_code=415, detail=f"Unsupported format. Allowed: {allowed}")

    content = await file.read()
    if len(content) > settings.MAX_UPLOAD_SIZE:
        raise HTTPException(
            status_code=413, detail=f"File too large. Max: {settings.MAX_UPLOAD_SIZE} bytes"
        )

    try:
        text = DocumentParser.parse_bytes(content, ext)
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"Failed to parse document: {str(e)}")

    session = SessionModel(input_text=text, status="pending")
    db.add(session)
    db.commit()
    db.refresh(session)

    return success_response(data={"session_id": session.id, "extracted_text": text})


@router.post("/text")
def submit_text(data: TextSubmitRequest, db: Session = Depends(get_db)):
    session = SessionModel(input_text=data.text, status="pending", template_id=data.template_id)
    db.add(session)
    db.commit()
    db.refresh(session)
    return success_response(data={"session_id": session.id, "extracted_text": data.text})


@router.post("/analyze")
def analyze_document(data: AnalyzeRequest, db: Session = Depends(get_db)):
    session = db.query(SessionModel).filter(SessionModel.id == data.session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    session.status = "processing"
    db.commit()

    try:
        fields = AIAnalyzer.analyze(data.text, data.template_id, db)
        session.result_data = json.dumps([f.model_dump() for f in fields])
        session.status = "done"
        session.finished_at = session.updated_at
        db.commit()
        return success_response(
            data={"session_id": session.id, "fields": [f.model_dump() for f in fields]}
        )
    except Exception as e:
        session.status = "error"
        db.commit()
        raise HTTPException(status_code=422, detail=f"AI analysis failed: {str(e)}")


@router.get("/{session_id}")
def get_session(session_id: int, db: Session = Depends(get_db)):
    session = db.query(SessionModel).filter(SessionModel.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    result_data = None
    if session.result_data:
        try:
            result_data = json.loads(session.result_data)
        except json.JSONDecodeError:
            result_data = []

    return success_response(
        data={
            "id": session.id,
            "template_id": session.template_id,
            "status": session.status,
            "input_text": session.input_text,
            "result_data": result_data,
            "created_at": session.created_at,
            "finished_at": session.finished_at,
        }
    )
