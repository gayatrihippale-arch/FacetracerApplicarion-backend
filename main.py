from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from app.routes import auth, missing_person
from app.config import settings

# Create database tables automatically
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.PROJECT_NAME,
    version="1.0.0",
    description="Cyber AI Backend for Missing Person Detection System"
)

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

@app.get("/")
def root():
    return {"status": "online", "message": "FaceTracer FastAPI Server is running."}