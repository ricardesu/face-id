import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


@dataclass(frozen=True)
class Settings:
    app_name: str
    api_prefix: str
    database_url: str
    jwt_secret_key: str
    jwt_algorithm: str
    access_token_expire_minutes: int
    cors_origins: str
    face_match_threshold: float
    face_detection_model: str

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings(
        app_name=os.getenv("APP_NAME", "Нукусский Государственный Технический Университет Face ID"),
        api_prefix=os.getenv("API_PREFIX", ""),
        database_url=os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR / 'face_auth.db'}"),
        jwt_secret_key=os.getenv("JWT_SECRET_KEY", "change-me-in-production"),
        jwt_algorithm=os.getenv("JWT_ALGORITHM", "HS256"),
        access_token_expire_minutes=int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "480")),
        cors_origins=os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"),
        face_match_threshold=float(os.getenv("FACE_MATCH_THRESHOLD", "0.6")),
        face_detection_model=os.getenv("FACE_DETECTION_MODEL", "opencv-haar"),
    )
