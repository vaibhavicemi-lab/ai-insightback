from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL


def build_url(conn, password: str):
    return URL.create(
        "postgresql+psycopg2",
        username=conn.username,
        password=password,
        host=conn.host,
        port=conn.port,
        database=conn.database_name,
    )


def execute_select(conn, password: str, sql: str) -> list[dict]:
    engine = create_engine(build_url(conn, password), pool_pre_ping=True)
    with engine.connect() as db:
        result = db.execute(text(sql))
        return [dict(row._mapping) for row in result.fetchall()]
