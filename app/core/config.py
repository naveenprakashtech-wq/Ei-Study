from pydantic_settings import BaseSettings
from pydantic import Field
from pathlib import Path


class Settings(BaseSettings):
    SECRET_KEY: str = Field(default="change-this-secret")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 8
    ALGORITHM: str = "HS256"

    BASE_DIR: Path = Path(__file__).resolve().parent.parent.parent
    STORAGE_DIR: Path = BASE_DIR / "storage"
    STORAGE_UPLOAD_DIR: str = str(STORAGE_DIR / "uploads")
    STORAGE_RESULTS_DIR: str = str(STORAGE_DIR / "results")

    DATABASE_URL: str = Field(default=f"sqlite:///{(BASE_DIR / 'storage' / 'app.db').as_posix()}")

    STATIC_DIR: Path = BASE_DIR / "app" / "static"
    TEMPLATES_DIR: Path = BASE_DIR / "app" / "templates"

    MODEL_PATH: str | None = None

    class Config:
        env_file = ".env"


settings = Settings()
