from functools import lru_cache
from pathlib import Path
from typing import List
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


def _resolve_env_files() -> tuple[str, ...]:
    files: list[str] = [".env"]
    for parent in Path(__file__).resolve().parents:
        candidate = parent / ".env"
        if candidate.is_file() and str(candidate) not in files:
            files.insert(0, str(candidate))
            break
    return tuple(files)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=_resolve_env_files(),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_env: str = Field(default="development", alias="APP_ENV")
    app_name: str = Field(default="GODASE AI", alias="APP_NAME")
    api_v1_prefix: str = Field(default="/api/v1", alias="API_V1_PREFIX")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    # Security
    secret_key: str = Field(
        default="dev-only-change-this-to-a-64-char-random-secret-in-production",
        alias="SECRET_KEY",
    )
    jwt_algorithm: str = Field(default="HS256", alias="JWT_ALGORITHM")
    access_token_expire_minutes: int = Field(default=30, alias="ACCESS_TOKEN_EXPIRE_MINUTES")
    session_token_secret: str = Field(
        default="dev-only-session-signing-secret-change-in-production",
        alias="SESSION_TOKEN_SECRET",
    )

    # Bootstrap admin (dev seed only)
    bootstrap_admin_email: str = Field(
        default="admin@godaseconsultancy.dev", alias="BOOTSTRAP_ADMIN_EMAIL"
    )
    bootstrap_admin_password: str = Field(
        default="ChangeMe!DevOnly2026", alias="BOOTSTRAP_ADMIN_PASSWORD"
    )
    bootstrap_admin_name: str = Field(default="GCS Prototype Admin", alias="BOOTSTRAP_ADMIN_NAME")

    # Database & Redis
    database_url: str = Field(
        default="postgresql+psycopg://godase:godase_dev_password@localhost:5432/godase_ai",
        alias="DATABASE_URL",
    )
    redis_url: str = Field(default="redis://localhost:6379/0", alias="REDIS_URL")

    # AI & RAG
    ai_provider: str = Field(default="auto", alias="AI_PROVIDER")
    gemini_api_key: str = Field(default="", alias="GEMINI_API_KEY")
    gemini_chat_model: str = Field(default="gemini-3.5-flash-lite", alias="GEMINI_CHAT_MODEL")
    gemini_embedding_model: str = Field(default="gemini-embedding-001", alias="GEMINI_EMBEDDING_MODEL")
    openai_api_key: str = Field(default="", alias="OPENAI_API_KEY")
    openai_chat_model: str = Field(default="gpt-4o-mini", alias="OPENAI_CHAT_MODEL")
    openai_embedding_model: str = Field(default="text-embedding-3-small", alias="OPENAI_EMBEDDING_MODEL")

    embedding_dim: int = Field(default=384, alias="EMBEDDING_DIM")
    rag_top_k: int = Field(default=5, alias="RAG_TOP_K")
    rag_confidence_threshold: float = Field(default=0.28, alias="RAG_CONFIDENCE_THRESHOLD")

    # CORS, Limits & Retention
    cors_allowed_origins: str = Field(
        default="http://localhost:3000,http://localhost:4173,http://127.0.0.1:4173,http://localhost:5173,http://localhost:8080",
        alias="CORS_ALLOWED_ORIGINS",
    )
    widget_allowed_origins: str = Field(default="*", alias="WIDGET_ALLOWED_ORIGINS")
    rate_limit_chat_per_minute: int = Field(default=30, alias="RATE_LIMIT_CHAT_PER_MINUTE")
    rate_limit_lead_per_minute: int = Field(default=10, alias="RATE_LIMIT_LEAD_PER_MINUTE")
    max_upload_size_mb: int = Field(default=10, alias="MAX_UPLOAD_SIZE_MB")
    retention_days_analytics: int = Field(default=90, alias="RETENTION_DAYS_ANALYTICS")
    retention_days_leads_chats: int = Field(default=540, alias="RETENTION_DAYS_LEADS_CHATS")
    handoff_webhook_url: str = Field(default="", alias="HANDOFF_WEBHOOK_URL")

    @property
    def cors_origins_list(self) -> List[str]:
        return [o.strip() for o in self.cors_allowed_origins.split(",") if o.strip()]

    def validate_production_secrets(self) -> None:
        if self.app_env.lower() != "production":
            return
        insecure = []
        if "dev-only" in self.secret_key or len(self.secret_key) < 32:
            insecure.append("SECRET_KEY")
        if "dev-only" in self.session_token_secret or len(self.session_token_secret) < 32:
            insecure.append("SESSION_TOKEN_SECRET")
        if self.bootstrap_admin_password == "ChangeMe!DevOnly2026":
            insecure.append("BOOTSTRAP_ADMIN_PASSWORD")
        if insecure:
            raise RuntimeError(
                f"Refusing to boot in production with insecure default values for: {', '.join(insecure)}"
            )


@lru_cache
def get_settings() -> Settings:
    return Settings()
