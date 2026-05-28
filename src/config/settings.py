import os
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    # LLM Selection: "gemini", "groq", "openai"
    LLM_PROVIDER: str = "gemini"

    # API Keys
    GROQ_API_KEY: str = ""
    GOOGLE_API_KEY: str = ""
    OPENAI_API_KEY: str = ""

    # Server Configuration
    APP_HOST: str = "127.0.0.1"
    APP_PORT: int = 8000

    # Paths
    CHECKPOINT_DB_PATH: str = "./checkpoints/flood_monitor.db"
    REPORTS_DIR: str = "./reports"

    # Auto-create directories on init
    def __init__(self, **values):
        super().__init__(**values)
        os.makedirs(os.path.dirname(self.CHECKPOINT_DB_PATH), exist_ok=True)
        os.makedirs(self.REPORTS_DIR, exist_ok=True)

settings = Settings()
