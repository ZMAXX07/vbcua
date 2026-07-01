import os
from fastapi import APIRouter, Depends, Query
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from backend.dependencies.db import get_db
from backend.dependencies.auth import get_current_user
from backend.models import User, Report, Session as DbSession
from backend.schemas import ReportResponse
from backend.core.exceptions import EntityNotFoundError, VBCUAException
from services.reports import generate_pdf_report
from backend import models

router = APIRouter(prefix="/reports", tags=["PDF Report Generation"])

@router.post("/generate", response_model=ReportResponse, status_code=201)
def generate_report_endpoint(
    evaluation_result_id: int = Query(..., description="ID of the evaluation result to generate a report for"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Triggers PDF generation manually for a given evaluation result ID."""
    # Auth verification: ensure evaluation result belongs to the user
    eval_result = db.query(models.EvaluationResult).filter(models.EvaluationResult.id == evaluation_result_id).first()
    if not eval_result:
        raise EntityNotFoundError(f"Evaluation result with ID {evaluation_result_id} not found")
        
    transcript = db.query(models.Transcript).filter(models.Transcript.id == eval_result.transcript_id).first()
    audio = db.query(models.AudioFile).filter(models.AudioFile.id == transcript.audio_file_id).first()
    
    if audio.user_id != current_user.id:
        raise VBCUAException("Not authorized to generate report for this evaluation", status_code=403)
        
    try:
        report = generate_pdf_report(db, evaluation_result_id)
        return report
    except Exception as e:
        raise VBCUAException(f"Failed to generate report: {str(e)}", status_code=400)

@router.get("/download/{report_id}")
def download_report_endpoint(
    report_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Downloads the generated PDF report corresponding to the report ID."""
    report = db.query(Report).filter(Report.id == report_id).first()
    if not report:
        raise EntityNotFoundError(f"Report with ID {report_id} not found")
        
    # Verify authorization: join report session to user
    session = db.query(DbSession).filter(DbSession.id == report.session_id).first()
    if not session or session.user_id != current_user.id:
        raise VBCUAException("Not authorized to download this report", status_code=403)
        
    if not os.path.exists(report.file_path):
        raise EntityNotFoundError("PDF report file not found on disk")
        
    filename = os.path.basename(report.file_path)
    return FileResponse(
        report.file_path,
        media_type="application/pdf",
        filename=filename
    )

@router.get("/", response_model=list[ReportResponse])
def list_reports_endpoint(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Lists all generated reports belonging to the current user."""
    reports = db.query(Report)\
        .join(DbSession, Report.session_id == DbSession.id)\
        .filter(DbSession.user_id == current_user.id)\
        .offset(skip)\
        .limit(limit)\
        .all()
    return reports
