from pydantic_settings import BaseSettings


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

    model_config = {"env_file": ".env", "env_prefix": "BUFFETT_"}


settings = Settings()
