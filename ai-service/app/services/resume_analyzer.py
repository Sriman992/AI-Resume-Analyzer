
from app.nlp.skill_extractor import extract_skills
from app.nlp.job_description_extractor import extract_job_description
from app.scoring.matcher import match_resume_to_job


def analyze_resume(resume_text: str, job_description_text: str) -> dict:
    """
    Analyze a resume against a job description.

    Steps:
    1. Extract skills from the resume.
    2. Extract job requirements and preferred skills.
    3. Compare both using the matching engine.
    4. Return a combined analysis result.
    """

    if not isinstance(resume_text, str) or not resume_text.strip():
        raise ValueError("Resume text cannot be empty.")

    if not isinstance(job_description_text, str) or not job_description_text.strip():
        raise ValueError("Job description cannot be empty.")

    # Step 1: Extract resume information and skills
    resume_results = extract_skills(resume_text)

    # Step 2: Extract job description information
    job_results = extract_job_description(job_description_text)

    # Step 3: Match resume skills against job requirements
    matching_results = match_resume_to_job(
        resume_results["skills"],
        job_results
    )

    # Step 4: Combine all results
    return {
        "job_title": job_results["job_title"],

        "resume_skills": resume_results["skills"],
        "resume_categorized_skills": resume_results["categorized_skills"],

        "required_job_skills": job_results["required_skills"],
        "preferred_job_skills": job_results["preferred_skills"],
        "unclassified_job_skills": job_results["unclassified_skills"],

        "matching_analysis": matching_results
    }
