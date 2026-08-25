from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

from app.config import settings
from app.database import init_db
from app.api import auth, dashboard, students, faculty, infrastructure, alerts, ai, reports, profile, hod

app = FastAPI(
    title="Department Digital Twin - CSE (AI & ML)",
    description="Vaagdevi College of Engineering - CSE (AI & ML) Department Digital Twin API",
    version="1.0.0"
)

# Setup CORS
origins = [origin.strip() for origin in settings.CORS_ORIGINS.split(",")]
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all during development/hackathon demo
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount uploads directory for static assets (profile pictures, certificates, etc.)
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")

# Register API Routers
app.include_router(auth.router)
app.include_router(dashboard.router)
app.include_router(students.router)
app.include_router(faculty.router)
app.include_router(infrastructure.router)
app.include_router(alerts.router)
app.include_router(ai.router)
app.include_router(reports.router)
app.include_router(profile.router)
app.include_router(hod.router)

@app.on_event("startup")
def on_startup():
    init_db()

@app.get("/api/status")
def api_status():
    from app.mongodb import ping_mongo
    return {
        "platform": "Department Digital Twin",
        "institution": "Vaagdevi College of Engineering",
        "department": "CSE (AI & ML)",
        "status": "Online",
        "version": "1.0.0",
        "academic_year": "2026–27",
        "database": {
            "mongodb_atlas": "Connected" if ping_mongo() else "Offline",
            "cluster": "departmentdigitaltwin.zud3r1g.mongodb.net",
            "database_name": settings.MONGODB_DB_NAME
        }
    }

@app.get("/health")
def health_check():
    from app.mongodb import ping_mongo
    return {
        "status": "healthy",
        "mongodb": "connected" if ping_mongo() else "disconnected"
    }

# Mount frontend directory for SPA UI
frontend_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "frontend"))
if os.path.exists(frontend_path):
    app.mount("/", StaticFiles(directory=frontend_path, html=True), name="frontend")

