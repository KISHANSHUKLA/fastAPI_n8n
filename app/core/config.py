from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Environment
    ENV: str = "local"
    
    # Database
    DATABASE_URL: str
    
    # Security
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Rate Limiting
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_DEFAULT: str = "60/minute"
    
    # n8n
    N8N_WEBHOOK_URL: str
    N8N_EMAIL_MODE: str = "smtp"
    N8N_SMTP_HOST: str | None = None
    N8N_SMTP_PORT: int = 465
    N8N_SMTP_SSL: bool = True
    N8N_SMTP_USER: str | None = None
    N8N_SMTP_PASS: str | None = None
    N8N_SMTP_SENDER: str | None = None
    
    # CORS - accepts comma-separated string
    ALLOWED_ORIGINS: str = "http://localhost:3000"
    
    class Config:
        env_file = ".env.local"
        case_sensitive = True
    
    @property
    def allowed_origins_list(self) -> List[str]:
        """Convert comma-separated ALLOWED_ORIGINS to list"""
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",")]


settings = Settings()
