import json
from pathlib import Path
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.auth.utils import current_user
from app.common.file_utils import DATA_EXTENSIONS, save_upload
from app.config import get_settings
from app.data_analyst.analyzer import execute_plan, infer_plan, profile_dataframe
from app.data_analyst.anomaly_detector import detect_anomalies
from app.data_analyst.chart_generator import chart_from_result
from app.data_analyst.cleaner import clean_dataframe, cleaning_suggestions
from app.data_analyst.file_loader import load_dataframe, preview
from app.data_analyst.report_generator import data_excel, data_pdf
from app.database import AnalysisResult, Dataset, Report, UploadedFile, User, get_db
from app.llm.prompts import dataset_plan_prompt, insight_prompt
from app.llm.provider import LLMUnavailable, llm

router = APIRouter(prefix="/data", tags=["data"])


class AskRequest(BaseModel):
    dataset_id: int
    question: str


class DatasetRequest(BaseModel):
    dataset_id: int


def get_dataset_file(db: Session, user: User, dataset_id: int):
    dataset = db.query(Dataset).filter(Dataset.id == dataset_id, Dataset.user_id == user.id).first()
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    file = db.query(UploadedFile).filter(UploadedFile.id == dataset.file_id).first()
    return dataset, file


@router.post("/upload")
async def upload_data(file: UploadFile = File(...), db: Session = Depends(get_db), user: User = Depends(current_user)):
    try:
        path, ftype = await save_upload(file, "datasets", DATA_EXTENSIONS)
        df = load_dataframe(path)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    uploaded = UploadedFile(user_id=user.id, file_name=file.filename, file_type=ftype, file_path=path)
    db.add(uploaded)
    db.commit()
    db.refresh(uploaded)
    profile = profile_dataframe(df)
    dataset = Dataset(
        user_id=user.id,
        file_id=uploaded.id,
        dataset_name=file.filename,
        row_count=profile["row_count"],
        column_count=profile["column_count"],
        columns_json=json.dumps(profile["columns"]),
    )
    db.add(dataset)
    db.commit()
    db.refresh(dataset)
    return {"dataset_id": dataset.id, "profile": profile, "preview": preview(df), "suggestions": cleaning_suggestions(df)}


@router.get("/files")
def files(db: Session = Depends(get_db), user: User = Depends(current_user)):
    return db.query(Dataset).filter(Dataset.user_id == user.id).order_by(Dataset.created_at.desc()).all()


@router.get("/preview/{dataset_id}")
def data_preview(dataset_id: int, db: Session = Depends(get_db), user: User = Depends(current_user)):
    dataset, file = get_dataset_file(db, user, dataset_id)
    df = load_dataframe(file.file_path)
    return {"dataset": {"id": dataset.id, "name": dataset.dataset_name}, "profile": profile_dataframe(df), "preview": preview(df)}


@router.post("/ask")
def ask(payload: AskRequest, db: Session = Depends(get_db), user: User = Depends(current_user)):
    dataset, file = get_dataset_file(db, user, payload.dataset_id)
    df = load_dataframe(file.file_path)
    try:
        plan = llm.generate_json(dataset_plan_prompt(payload.question, list(df.columns)))
    except (LLMUnavailable, Exception):
        plan = infer_plan(payload.question, list(df.columns))
    if plan.get("task") == "anomalies":
        result = detect_anomalies(df)
    else:
        result = execute_plan(df, plan)
    chart = chart_from_result(result, plan)
    try:
        summary = llm.generate_text(insight_prompt(profile_dataframe(df), result))
    except Exception:
        summary = "Analysis completed using safe local operations."
    saved = AnalysisResult(
        user_id=user.id,
        dataset_id=dataset.id,
        question=payload.question,
        result_json=json.dumps(result, default=str),
        chart_json=json.dumps(chart, default=str),
        summary=summary,
    )
    db.add(saved)
    db.commit()
    return {"plan": plan, "result": result, "chart": chart, "summary": summary}


@router.post("/clean")
def clean(payload: DatasetRequest, db: Session = Depends(get_db), user: User = Depends(current_user)):
    _, file = get_dataset_file(db, user, payload.dataset_id)
    df = load_dataframe(file.file_path)
    cleaned, summary = clean_dataframe(df)
    cleaned.to_csv(file.file_path, index=False)
    return {"summary": summary, "profile": profile_dataframe(cleaned), "preview": preview(cleaned)}


@router.post("/chart")
def chart(payload: AskRequest, db: Session = Depends(get_db), user: User = Depends(current_user)):
    return ask(payload, db, user)


@router.post("/anomaly")
def anomaly(payload: DatasetRequest, db: Session = Depends(get_db), user: User = Depends(current_user)):
    _, file = get_dataset_file(db, user, payload.dataset_id)
    return detect_anomalies(load_dataframe(file.file_path))


@router.post("/export/pdf")
def export_pdf(payload: AskRequest, db: Session = Depends(get_db), user: User = Depends(current_user)):
    analysis = ask(payload, db, user)
    settings = get_settings()
    path = str(Path(settings.report_dir) / f"data_report_{payload.dataset_id}.pdf")
    data_pdf(path, "AI Data Analysis Report", {"Question": payload.question, "Summary": analysis["summary"], "Result": analysis["result"]})
    report = Report(user_id=user.id, report_name=Path(path).name, report_type="data_pdf", file_path=path)
    db.add(report)
    db.commit()
    return {"report_id": report.id, "path": path}


@router.post("/export/excel")
def export_excel(payload: DatasetRequest, db: Session = Depends(get_db), user: User = Depends(current_user)):
    _, file = get_dataset_file(db, user, payload.dataset_id)
    df = load_dataframe(file.file_path)
    path = str(Path(get_settings().report_dir) / f"dataset_{payload.dataset_id}.xlsx")
    data_excel(path, {"data": df, "profile": profile_dataframe(df)["columns"]})
    report = Report(user_id=user.id, report_name=Path(path).name, report_type="data_excel", file_path=path)
    db.add(report)
    db.commit()
    return {"report_id": report.id, "path": path}
