from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from app.auth.routes import router as auth_router
from app.config import get_settings
from app.data_analyst.routes import router as data_router
from app.database import init_db
from app.document_ai.routes import router as docs_router
from app.nl_database.routes import router as db_router
from app.reports.routes import router as reports_router

settings = get_settings()
app = FastAPI(title=settings.app_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.cors_origins.split(",")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Path(settings.upload_dir).mkdir(exist_ok=True)
Path(settings.report_dir).mkdir(exist_ok=True)
app.mount("/generated_reports", StaticFiles(directory=settings.report_dir), name="generated_reports")


@app.on_event("startup")
def startup():
    init_db()


@app.get("/health")
def health():
    return {"status": "ok", "service": settings.app_name}


app.include_router(auth_router)
app.include_router(data_router)
app.include_router(db_router)
app.include_router(docs_router)
app.include_router(reports_router)
