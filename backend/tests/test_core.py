import os
import sys
from pathlib import Path
os.environ["DATABASE_URL"] = "sqlite:///./test_insighthub.db"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd
import pytest

from app.common.file_utils import validate_extension
from app.data_analyst.analyzer import profile_dataframe
from app.document_ai.chunker import chunk_pages
from app.main import health
from app.nl_database.sql_validator import validate_select_sql


def test_health_endpoint():
    response = health()
    assert response["status"] == "ok"
    assert response["service"] == "AI InsightHub"


def test_sql_validator_blocks_destructive_sql():
    with pytest.raises(ValueError):
        validate_select_sql("DROP TABLE users")
    with pytest.raises(ValueError):
        validate_select_sql("SELECT * FROM users; DELETE FROM users")


def test_sql_validator_adds_limit():
    assert validate_select_sql("SELECT * FROM customers").lower().endswith("limit 500")


def test_file_type_validation():
    assert validate_extension("sales.csv", {".csv"}) == ".csv"
    with pytest.raises(ValueError):
        validate_extension("script.exe", {".csv"})


def test_data_summary_function():
    df = pd.DataFrame({"city": ["Delhi", "Pune", None], "sales": [10, 20, None]})
    profile = profile_dataframe(df)
    assert profile["row_count"] == 3
    assert profile["column_count"] == 2
    assert profile["missing_values"]["city"] == 1


def test_document_chunking_function():
    chunks = chunk_pages([{"text": "a" * 1200, "page": 1, "source": "demo.pdf"}], chunk_size=500, overlap=50)
    assert len(chunks) == 3
    assert chunks[0]["page"] == 1
