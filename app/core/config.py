from functools import lru_cache
from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    

    app_name: str = "pdf_chat"
    log_level: str = "INFO"
    google_api_key: SecretStr | None = SecretStr("")
    groq_api_key: SecretStr = SecretStr("")

    gemini_model: str = "gemini-3.6-flash"
    groq_model: str = "openai/gpt-oss-120b"
    embedding_model: str = "gemini-embedding-001"

    data_dir: Path = Path(__file__).resolve().parents[2] / "data"
    chroma_collection: str = "pdf_chunks"

    max_pdf_size_mb: int = 10
    max_pdf_pages: int = 50
    max_chats: int = 5
    chunk_size: int = 1000
    chunk_overlap: int = 150

    @property
    def sqlite_url(self) -> str:
        return f"sqlite:///{self.data_dir / 'pdf_chat.db'}"

    @property
    def chroma_dir(self) -> Path:
        return self.data_dir / "chroma"




@lru_cache
def get_settings() -> Settings:
    return Settings()

settings = get_settings()