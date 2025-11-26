from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables.

    All settings can be overridden via environment variables.
    Defaults are suitable for local development.
    """

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False)

    # Database
    database_url: str = "postgresql://gtd_user:gtd_password@localhost:5432/gtd_db"

    # Authentication (JWT)
    secret_key: str = "dev-secret-key-change-in-production"
    algorithm: str = "HS256"

    # Google OAuth
    google_client_id: str = ""
    google_client_secret: str = ""

    # Email Service - Resend.dev
    resend_api_key: str = ""
    resend_from_email: str = "Zen GTD <noreply@zengtd.com>"

    # JWT Token Settings
    access_token_expiry_minutes: int = 60  # 1 hour
    refresh_token_expiry_days: int = 30  # 30 days

    # Frontend URL (for email links)
    frontend_url: str = "http://localhost:3000"

    # Environment
    environment: str = "development"

    # CORS
    allowed_origins: list[str] = ["http://localhost:3000", "http://localhost:8000"]


# Singleton instance
settings = Settings()
