from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os
from app.database import engine, Base
from app.routes import auth, missing_person, ai_assistant
from app.config import settings

# Create uploads directory automatically
os.makedirs("uploads", exist_ok=True)

# Import models so SQLAlchemy binds all tables on startup
import app.models

# Create database tables automatically
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.PROJECT_NAME,
    version="2.0.0",
    description="Cyber AI Backend for Missing Person Detection System"
)

# Serve static uploads directory
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# Enable CORS for Flutter Client App
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register Sub-routers
app.include_router(auth.router)
app.include_router(missing_person.router)
app.include_router(ai_assistant.router)

@app.get("/")
def root():
    return {
        "status": "online",
        "app": "FaceTracer AI Engine v2.0",
        "message": "Cyber AI Backend is running with Face Recognition & AI Assistant."
    }