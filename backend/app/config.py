from pydantic_settings import BaseSettings
from typing import Optional
import os

class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./department_twin.db"
    MONGODB_URI: str = "mongodb+srv://anuanukargam_db_user:hkYMk89psF4G1JBT@departmentdigitaltwin.zud3r1g.mongodb.net/?retryWrites=true&w=majority&appName=DepartmentDigitalTwin"
    MONGODB_DB_NAME: str = "department_digital_twin"
    JWT_SECRET: str = "hackathon-secret-change-in-production-2026"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_HOURS: int = 24
    AI_API_KEY: Optional[str] = None
    AI_MODEL: str = "gpt-4"
    AI_BASE_URL: str = "https://api.openai.com/v1"
    UPLOAD_DIR: str = "uploads"
    MAX_FILE_SIZE: int = 5 * 1024 * 1024  # 5MB
    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:3000,http://localhost:8000,https://vaagdevi-dims-twin.vercel.app"

    class Config:
        env_file = ".env"

settings = Settings()

# Create upload directories
os.makedirs(os.path.join(settings.UPLOAD_DIR, "profiles"), exist_ok=True)
os.makedirs(os.path.join(settings.UPLOAD_DIR, "certificates"), exist_ok=True)
os.makedirs(os.path.join(settings.UPLOAD_DIR, "projects"), exist_ok=True)
