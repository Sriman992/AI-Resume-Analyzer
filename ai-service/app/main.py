
from fastapi import FastAPI

from app.api.resume import router as resume_router
from app.api.job_description import router as job_description_router


app = FastAPI(
    title="AI Resume Analyzer",
    description="AI-powered resume analysis and job matching service",
    version="1.0.0"
)


@app.get("/")
def root():
    return {
        "message": "AI Resume Analyzer API is running",
        "status": "success"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "ai-service"
    }


app.include_router(
    resume_router,
    prefix="/api",
    tags=["Resume"]
)

app.include_router(
    job_description_router,
    prefix="/api",
    tags=["Job Description"]
)
