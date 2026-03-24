import logging
from pathlib import Path

from pydantic_settings import BaseSettings

logger = logging.getLogger(__name__)

_ENV_FILE = Path(__file__).resolve().parent.parent / ".env"


class Settings(BaseSettings):
    app_name: str = "Buffett & Munger Investment Simulator"
    debug: bool = True
    openai_api_key: str = ""
    openai_model: str = "gpt-4"
    openai_base_url: str = "https://api.openai.com/v1"
    chromadb_path: str = "./data/chromadb"
    sqlite_url: str = "sqlite+aiosqlite:///./data/buffett.db"
    knowledge_base_path: str = "./knowledge"
    cors_origins: list[str] = ["http://localhost:3000"]

    fallback_api_key: str = ""
    fallback_model: str = "qwen-plus"
    fallback_base_url: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"

    model_config = {"env_file": str(_ENV_FILE), "env_prefix": "BUFFETT_"}

    @property
    def has_fallback(self) -> bool:
        return bool(self.fallback_api_key)


settings = Settings()

_key_preview = lambda k: f"{k[:8]}..." if k else "(empty)"
logger.info(
    "[Config] primary: model=%s, base_url=%s, api_key=%s",
    settings.openai_model,
    settings.openai_base_url,
    _key_preview(settings.openai_api_key),
)
if settings.has_fallback:
    logger.info(
        "[Config] fallback: model=%s, base_url=%s, api_key=%s",
        settings.fallback_model,
        settings.fallback_base_url,
        _key_preview(settings.fallback_api_key),
    )
