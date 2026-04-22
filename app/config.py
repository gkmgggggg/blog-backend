from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    app_env: str = "development"
    port: int = 8000
    database_url: str = "sqlite+aiosqlite:///./blog.db"

    jwt_secret: str = "change-this-secret-min-32-chars-xxxx"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 30

    allowed_origins: str = "http://localhost:5175"
    upload_dir: str = "./uploads"
    max_upload_size_mb: int = 10

    admin_email: str = "admin@example.com"
    admin_password: str = "change-me"

    @property
    def cors_origins(self) -> List[str]:
        base = ["http://localhost:5173", "http://localhost:5174", "http://localhost:5175"]
        extra = [o.strip() for o in self.allowed_origins.split(",") if o.strip()]
        return list(set(base + extra))


settings = Settings()
