import uuid
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.auth.utils import current_user
from app.common.file_utils import DOC_EXTENSIONS, save_upload
from app.database import ChatHistory, Document, UploadedFile, User, get_db
from app.document_ai.chunker import chunk_pages
from app.document_ai.document_compare import compare_documents
from app.document_ai.document_loader import extract_document_text
from app.document_ai.rag_engine import answer_question, important_points, summarize
from app.document_ai.vector_store import save_collection

router = APIRouter(prefix="/docs", tags=["document-ai"])


class DocAskRequest(BaseModel):
    document_id: int
    question: str


class CompareRequest(BaseModel):
    left_document_id: int
    right_document_id: int


def get_doc(db: Session, user: User, document_id: int) -> Document:
    doc = db.query(Document).filter(Document.id == document_id, Document.user_id == user.id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc


@router.post("/upload")
async def upload_doc(file: UploadFile = File(...), db: Session = Depends(get_db), user: User = Depends(current_user)):
    try:
        path, ftype = await save_upload(file, "documents", DOC_EXTENSIONS)
        pages, page_count = extract_document_text(path)
        chunks = chunk_pages(pages)
        collection = f"doc_{user.id}_{uuid.uuid4().hex[:12]}"
        save_collection(collection, chunks)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    uploaded = UploadedFile(user_id=user.id, file_name=file.filename, file_type=ftype, file_path=path)
    db.add(uploaded)
    db.commit()
    db.refresh(uploaded)
    doc = Document(user_id=user.id, file_id=uploaded.id, document_name=file.filename, page_count=page_count, vector_collection_name=collection)
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return {"document_id": doc.id, "name": doc.document_name, "page_count": page_count, "chunks": len(chunks)}


@router.get("/list")
def list_docs(db: Session = Depends(get_db), user: User = Depends(current_user)):
    return db.query(Document).filter(Document.user_id == user.id).order_by(Document.uploaded_at.desc()).all()


@router.post("/ask")
def ask_doc(payload: DocAskRequest, db: Session = Depends(get_db), user: User = Depends(current_user)):
    doc = get_doc(db, user, payload.document_id)
    result = answer_question(doc.vector_collection_name, payload.question)
    db.add(ChatHistory(user_id=user.id, module_type="document", question=payload.question, answer=result["answer"]))
    db.commit()
    return result


@router.post("/summarize")
def summarize_doc(payload: DocAskRequest, db: Session = Depends(get_db), user: User = Depends(current_user)):
    doc = get_doc(db, user, payload.document_id)
    return summarize(doc.vector_collection_name)


@router.post("/extract-important-points")
def points_doc(payload: DocAskRequest, db: Session = Depends(get_db), user: User = Depends(current_user)):
    doc = get_doc(db, user, payload.document_id)
    return important_points(doc.vector_collection_name)


@router.post("/compare")
def compare(payload: CompareRequest, db: Session = Depends(get_db), user: User = Depends(current_user)):
    left = get_doc(db, user, payload.left_document_id)
    right = get_doc(db, user, payload.right_document_id)
    return compare_documents(left.vector_collection_name, right.vector_collection_name)
