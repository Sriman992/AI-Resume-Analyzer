
from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from app.services.resume_analyzer import analyze_resume

from app.extractors.pdf_extractor import extract_pdf_text
from app.extractors.docx_extractor import extract_docx_text
from app.nlp.skill_extractor import extract_skills


router = APIRouter()

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB


@router.post("/extract-resume")
async def extract_resume(file: UploadFile = File(...)):

    filename = file.filename or ""
    extension = filename.lower().rsplit(".", 1)[-1] if "." in filename else ""

    # Validate file extension
    if extension not in ["pdf", "docx"]:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and DOCX files are supported."
        )

    # Read file with size limit
    file_bytes = await file.read(MAX_FILE_SIZE + 1)

    if not file_bytes:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty."
        )

    # Validate file size
    if len(file_bytes) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size exceeds the 5 MB limit."
        )

    # Extract document text
    try:
        if extension == "pdf":
            extracted_text, page_count = extract_pdf_text(file_bytes)
            file_type = "PDF"

        else:
            extracted_text = extract_docx_text(file_bytes)
            page_count = None
            file_type = "DOCX"

    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Unable to read the document. It may be corrupted or invalid."
        )

    # Validate extracted text
    if not extracted_text.strip():
        raise HTTPException(
            status_code=422,
            detail="No readable text found in the document. Scanned PDFs may require OCR."
        )

    # Extract technical skills
    skill_results = extract_skills(extracted_text)

    # Return analysis response
    return {
        "filename": filename,
        "file_type": file_type,
        "page_count": page_count,
        "character_count": len(extracted_text),
        "extracted_text": extracted_text,
        "skills": skill_results["skills"],
        "categorized_skills": skill_results["categorized_skills"],
        "skill_details": skill_results["skill_details"]
    }


@router.post("/analyze")
async def analyze_resume_endpoint(
    file: UploadFile = File(...),
    job_description: str = Form(
        ...,
        min_length=1,
        max_length=50000
    )
):
    # Validate job description
    if not job_description.strip():
        raise HTTPException(
            status_code=422,
            detail="Job description cannot be empty."
        )

    # Validate uploaded file extension
    filename = file.filename or ""
    extension = (
        filename.lower().rsplit(".", 1)[-1]
        if "." in filename else ""
    )

    if extension not in ["pdf", "docx"]:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and DOCX files are supported."
        )

    # Read file with size limit
    file_bytes = await file.read(MAX_FILE_SIZE + 1)

    if not file_bytes:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty."
        )

    if len(file_bytes) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size exceeds the 5 MB limit."
        )

    # Extract resume text
    try:
        if extension == "pdf":
            resume_text, _ = extract_pdf_text(file_bytes)
        else:
            resume_text = extract_docx_text(file_bytes)

    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Unable to read the document. It may be corrupted or invalid."
        )

    if not resume_text.strip():
        raise HTTPException(
            status_code=422,
            detail="No readable text found in the document."
        )

    # Run complete resume analysis
    try:
        result = analyze_resume(
            resume_text,
            job_description.strip()
        )

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

    return {
        "status": "success",
        "message": "Resume analysis completed successfully.",
        "data": result
    }

