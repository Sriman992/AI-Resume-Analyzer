from fastapi import APIRouter, HTTPException

from app.schemas.job_description import JobDescriptionRequest
from app.nlp.job_description_extractor import extract_job_description


router = APIRouter()


@router.post("/extract-job-description")
def extract_job_description_endpoint(
    request: JobDescriptionRequest
):
    try:
        result = extract_job_description(request.job_description)

        return {
            "status": "success",
            "message": "Job description processed successfully",
            "data": result
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )