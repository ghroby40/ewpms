from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import field_validator
class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    database_url: str = "sqlite:///./ewpms.db"
    secret_key: str
    algorithm: str = "HS256"
    access_token_minutes: int = 15
    refresh_token_days: int = 7
    cookie_secure: bool = True
    cookie_samesite: str = "lax"
    allowed_origins: str = "http://localhost:5173"
    bootstrap_admin_email: str | None = None
    bootstrap_admin_password: str | None = None
    @field_validator("secret_key")
    @classmethod
    def strong_secret(cls, v):
        if len(v) < 32 or v.lower() in {"changeme", "secret", "your-secret-key"}:
            raise ValueError("SECRET_KEY must be a unique random value of at least 32 characters")
        return v
    @property
    def origins(self): return [x.strip() for x in self.allowed_origins.split(",") if x.strip()]
settings = Settings()
