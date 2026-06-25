from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.auth.utils import current_user
from app.config import get_settings
from app.database import Report, User, get_db
from app.reports.pdf_export import write_pdf_report

router = APIRouter(prefix="/reports", tags=["reports"])


class GenerateReportRequest(BaseModel):
    report_name: str
    report_type: str = "general"
    payload: dict


@router.get("")
def list_reports(db: Session = Depends(get_db), user: User = Depends(current_user)):
    return db.query(Report).filter(Report.user_id == user.id).order_by(Report.created_at.desc()).all()


@router.get("/download/{report_id}")
def download(report_id: int, db: Session = Depends(get_db), user: User = Depends(current_user)):
    report = db.query(Report).filter(Report.id == report_id, Report.user_id == user.id).first()
    if not report or not Path(report.file_path).exists():
        raise HTTPException(status_code=404, detail="Report file not found")
    return FileResponse(report.file_path, filename=Path(report.file_path).name)


@router.get("/{report_id}")
def get_report(report_id: int, db: Session = Depends(get_db), user: User = Depends(current_user)):
    report = db.query(Report).filter(Report.id == report_id, Report.user_id == user.id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    return report


@router.post("/generate")
def generate(payload: GenerateReportRequest, db: Session = Depends(get_db), user: User = Depends(current_user)):
    path = str(Path(get_settings().report_dir) / f"{payload.report_name.replace(' ', '_')}.pdf")
    write_pdf_report(path, payload.report_name, payload.payload)
    report = Report(user_id=user.id, report_name=payload.report_name, report_type=payload.report_type, file_path=path)
    db.add(report)
    db.commit()
    db.refresh(report)
    return report
