from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # --- Database ---
    database_url: str = 'sqlite:///' + str(Path(__file__).resolve().parents[1] / 'placement.db')

    # --- Ollama (local) ---
    ollama_url: str = 'http://127.0.0.1:11434'
    ollama_model: str = 'qwen2.5:1.5b'
    ollama_context: int = 4096
    ollama_predict: int = 700

    # --- Groq (cloud, used when GROQ_API_KEY is set) ---
    groq_api_key: str = ''
    groq_model: str = 'llama-3.1-8b-instant'  # fast free-tier model on Groq

    # --- Server ---
    allowed_origin: str = 'http://127.0.0.1:5173'
    cookie_secure: bool = False
    cookie_samesite: str = 'strict'

    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[1] / '.env',
        extra='ignore',
    )


settings = Settings()
