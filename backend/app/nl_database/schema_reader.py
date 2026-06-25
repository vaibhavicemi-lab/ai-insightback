from sqlalchemy import create_engine, inspect
from app.nl_database.query_executor import build_url


def read_schema(conn, password: str) -> dict:
    engine = create_engine(build_url(conn, password), pool_pre_ping=True)
    inspector = inspect(engine)
    schema = {}
    for table in inspector.get_table_names():
        schema[table] = [{"name": c["name"], "type": str(c["type"])} for c in inspector.get_columns(table)]
    return schema
