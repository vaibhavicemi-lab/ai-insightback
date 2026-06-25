import json
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.auth.utils import current_user
from app.common.security import decrypt_secret, encrypt_secret
from app.database import DatabaseConnection, SQLQueryHistory, User, get_db
from app.nl_database.query_executor import execute_select
from app.nl_database.result_explainer import explain_result
from app.nl_database.schema_reader import read_schema
from app.nl_database.sql_generator import generate_sql
from app.nl_database.sql_validator import validate_select_sql

router = APIRouter(prefix="/db", tags=["database-query"])


class ConnectionRequest(BaseModel):
    connection_name: str
    host: str
    port: int = 5432
    database_name: str
    username: str
    password: str


class AskDbRequest(BaseModel):
    connection_id: int
    question: str


class SqlRequest(BaseModel):
    connection_id: int | None = None
    sql: str


def get_connection(db: Session, user: User, connection_id: int):
    conn = db.query(DatabaseConnection).filter(DatabaseConnection.id == connection_id, DatabaseConnection.user_id == user.id).first()
    if not conn:
        raise HTTPException(status_code=404, detail="Connection not found")
    return conn


@router.post("/connect")
def connect(payload: ConnectionRequest, db: Session = Depends(get_db), user: User = Depends(current_user)):
    conn = DatabaseConnection(
        user_id=user.id,
        connection_name=payload.connection_name,
        host=payload.host,
        port=payload.port,
        database_name=payload.database_name,
        username=payload.username,
        encrypted_password=encrypt_secret(payload.password),
    )
    db.add(conn)
    db.commit()
    db.refresh(conn)
    try:
        schema = read_schema(conn, payload.password)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Saved connection but schema read failed: {exc}")
    return {"connection_id": conn.id, "schema": schema}


@router.get("/schema/{connection_id}")
def schema(connection_id: int, db: Session = Depends(get_db), user: User = Depends(current_user)):
    conn = get_connection(db, user, connection_id)
    try:
        return read_schema(conn, decrypt_secret(conn.encrypted_password))
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/validate-sql")
def validate_sql(payload: SqlRequest):
    return {"sql": validate_select_sql(payload.sql), "valid": True}


@router.post("/execute")
def execute(payload: SqlRequest, db: Session = Depends(get_db), user: User = Depends(current_user)):
    if payload.connection_id is None:
        raise HTTPException(status_code=400, detail="connection_id is required")
    conn = get_connection(db, user, payload.connection_id)
    try:
        sql = validate_select_sql(payload.sql)
        rows = execute_select(conn, decrypt_secret(conn.encrypted_password), sql)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return {"sql": sql, "rows": rows}


@router.post("/ask")
def ask_db(payload: AskDbRequest, db: Session = Depends(get_db), user: User = Depends(current_user)):
    conn = get_connection(db, user, payload.connection_id)
    password = decrypt_secret(conn.encrypted_password)
    try:
        schema = read_schema(conn, password)
        sql = validate_select_sql(generate_sql(payload.question, schema))
        rows = execute_select(conn, password, sql)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    explanation = explain_result(payload.question, sql, rows)
    history = SQLQueryHistory(
        user_id=user.id,
        connection_id=conn.id,
        question=payload.question,
        generated_sql=sql,
        result_json=json.dumps(rows, default=str),
        explanation=explanation,
    )
    db.add(history)
    db.commit()
    return {"generated_sql": sql, "rows": rows, "explanation": explanation}


@router.get("/history")
def history(db: Session = Depends(get_db), user: User = Depends(current_user)):
    return db.query(SQLQueryHistory).filter(SQLQueryHistory.user_id == user.id).order_by(SQLQueryHistory.created_at.desc()).limit(50).all()
