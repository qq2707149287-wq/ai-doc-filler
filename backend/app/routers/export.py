from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from app.models.database import get_db
from app.models.session_model import Session as SessionModel
from app.services.document_exporter import DocumentExporter
import json
import io

router = APIRouter(prefix="/api/v1/export", tags=["export"])


@router.post("/{session_id}")
def export_document(session_id: int, format: str = "pdf", db: Session = Depends(get_db)):
    session = db.query(SessionModel).filter(SessionModel.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    if not session.result_data:
        raise HTTPException(status_code=400, detail="No analysis result to export")

    try:
        fields = json.loads(session.result_data)
    except json.JSONDecodeError:
        raise HTTPException(status_code=500, detail="Invalid result data")

    if format == "pdf":
        content, filename = DocumentExporter.export_to_pdf(fields)
        media_type = "application/pdf"
    elif format == "docx":
        content, filename = DocumentExporter.export_to_docx(fields)
        media_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    else:
        raise HTTPException(status_code=400, detail="Unsupported format. Use 'pdf' or 'docx'")

    return StreamingResponse(
        io.BytesIO(content),
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
