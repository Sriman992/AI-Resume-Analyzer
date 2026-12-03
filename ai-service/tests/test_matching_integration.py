
from app.nlp.skill_extractor import extract_skills
from app.nlp.job_description_extractor import extract_job_description
from app.scoring.matcher import match_resume_to_job


def test_react_alias_matching():
    resume_text = """
    Technical Skills:
    React.js
    """

    job_text = """
    Requirements:
    React
    """

    resume_skills = extract_skills(resume_text)["skills"]
    job_description = extract_job_description(job_text)

    result = match_resume_to_job(resume_skills, job_description)

    assert "React" in resume_skills
    assert result["matched_required_skills"] == ["React"]
    assert result["overall_match_score"] == 100.0


def test_javascript_alias_matching():
    resume_text = """
    Technical Skills:
    JS
    """

    job_text = """
    Requirements:
    JavaScript
    """

    resume_skills = extract_skills(resume_text)["skills"]
    job_description = extract_job_description(job_text)

    result = match_resume_to_job(resume_skills, job_description)

    assert "JavaScript" in resume_skills
    assert result["matched_required_skills"] == ["JavaScript"]
    assert result["overall_match_score"] == 100.0


def test_kubernetes_alias_matching():
    resume_text = """
    Technical Skills:
    k8s
    """

    job_text = """
    Requirements:
    Kubernetes
    """

    resume_skills = extract_skills(resume_text)["skills"]
    job_description = extract_job_description(job_text)

    result = match_resume_to_job(resume_skills, job_description)

    assert "Kubernetes" in resume_skills
    assert result["matched_required_skills"] == ["Kubernetes"]
    assert result["overall_match_score"] == 100.0
