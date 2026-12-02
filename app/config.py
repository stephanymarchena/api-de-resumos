"""Configuração validada no início da aplicação."""
import os
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel, Field, SecretStr

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class Settings(BaseModel):
    api_key: SecretStr = Field(min_length=1)
    model: str = Field(default="gemini-3.6-flash", min_length=1)
    timeout_seconds: float = Field(default=30, gt=0, le=300)


@lru_cache
def get_settings() -> Settings:
    load_dotenv(PROJECT_ROOT / ".env")
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise ValueError("Defina GEMINI_API_KEY no ambiente ou no arquivo .env.")
    return Settings(
        api_key=api_key,
        model=os.getenv("GEMINI_MODEL", "gemini-3.6-flash").strip(),
        timeout_seconds=os.getenv("GEMINI_TIMEOUT_SECONDS", "30"),
    )
