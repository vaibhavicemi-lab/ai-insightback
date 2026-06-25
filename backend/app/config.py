from functools import lru_cache
import os
from pathlib import Path


def load_dotenv(path: str = ".env") -> None:
    env_path = Path(path)
    if not env_path.exists():
        return
    for line in env_path.read_text().splitlines():
        if not line or line.strip().startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())


class Settings:
    def __init__(self):
        load_dotenv()
        self.app_name = os.getenv("APP_NAME", "AI InsightHub")
        self.environment = os.getenv("ENVIRONMENT", "development")
        self.database_url = os.getenv("DATABASE_URL", "postgresql+psycopg2://insighthub:insighthub@localhost:5432/insighthub")
        self.jwt_secret = os.getenv("JWT_SECRET", "change-me-in-production")
        self.jwt_algorithm = os.getenv("JWT_ALGORITHM", "HS256")
        self.access_token_expire_minutes = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", str(60 * 24)))
        self.cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")
        self.upload_dir = os.getenv("UPLOAD_DIR", "uploads")
        self.report_dir = os.getenv("REPORT_DIR", "generated_reports")
        self.max_upload_mb = int(os.getenv("MAX_UPLOAD_MB", "25"))
        self.llm_provider = os.getenv("LLM_PROVIDER", "ollama")
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        self.openai_model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        self.ollama_base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        self.ollama_model = os.getenv("OLLAMA_MODEL", "llama3.1")
        self.chroma_path = os.getenv("CHROMA_PATH", "uploads/chroma")


@lru_cache
def get_settings() -> Settings:
    return Settings()
