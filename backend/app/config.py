from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # Google Gemini API
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-2.5-flash"

    # Naver Search API
    NAVER_CLIENT_ID: str = ""
    NAVER_CLIENT_SECRET: str = ""

    # Database
    DATABASE_URL: str = "sqlite:///./cafepro.db"

    # Server
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    DEBUG: bool = True

    # CORS
    CORS_ORIGINS: str = "http://localhost:3000,http://localhost:5173"

    # Content Generation - 네이버 카페 기준
    MAX_CONTENT_LENGTH: int = 800  # 카페 글은 짧게 (기존: 2000)
    MIN_CONTENT_LENGTH: int = 200  # 카페 글은 200자부터 (기존: 500)
    KEYWORD_DENSITY_MIN: float = 1.0  # 자연스럽게 (기존: 2.0)
    KEYWORD_DENSITY_MAX: float = 3.0  # 억지로 넣지 않음 (기존: 5.0)
    QUALITY_THRESHOLD: int = 70  # 카페는 기준 완화 (기존: 80)

    @property
    def cors_origins_list(self) -> List[str]:
        """Parse CORS origins string into list"""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
