from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.endpoints import router as api_router
from app.core.database import engine, Base
from app import models  # Ensures models are registered before create_all

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Prep AI Backend",
    description="Edge-Assisted Micro-Learning & Assessment API for Loksewa Preparation",
    version="0.1.0",
)

# Allow frontend requests during local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(api_router, prefix="/api/v1")

@app.get("/")
def read_root():
    return {
        "status": "online",
        "system": "Prep AI Engine",
        "target_exam": "Loksewa Aayog"
    }