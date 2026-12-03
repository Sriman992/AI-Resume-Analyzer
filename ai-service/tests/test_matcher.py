
import pytest

from app.scoring.matcher import match_resume_to_job


def test_normal_skill_matching():
    resume_skills = ["Python", "Java", "SQL", "AWS"]

    job_description = {
        "required_skills": ["Python", "Java", "React", "Docker"],
        "preferred_skills": ["AWS", "Kubernetes"],
        "unclassified_skills": []
    }

    result = match_resume_to_job(resume_skills, job_description)

    assert result["required_skill_coverage"] == 50.0
    assert result["preferred_skill_coverage"] == 50.0
    assert result["overall_match_score"] == 50.0

    assert result["matched_required_skills"] == ["Python", "Java"]
    assert result["missing_required_skills"] == ["React", "Docker"]

    assert result["matched_preferred_skills"] == ["AWS"]
    assert result["missing_preferred_skills"] == ["Kubernetes"]


def test_only_required_skills():
    resume_skills = ["Python", "Java"]

    job_description = {
        "required_skills": ["Python", "Java", "SQL"],
        "preferred_skills": [],
        "unclassified_skills": []
    }

    result = match_resume_to_job(resume_skills, job_description)

    assert result["required_skill_coverage"] == 66.67
    assert result["preferred_skill_coverage"] is None
    assert result["overall_match_score"] == 66.67


def test_only_preferred_skills():
    resume_skills = ["Python"]

    job_description = {
        "required_skills": [],
        "preferred_skills": ["Python", "Docker"],
        "unclassified_skills": []
    }

    result = match_resume_to_job(resume_skills, job_description)

    assert result["required_skill_coverage"] is None
    assert result["preferred_skill_coverage"] == 50.0
    assert result["overall_match_score"] == 50.0


def test_no_classified_skills():
    resume_skills = ["Python"]

    job_description = {
        "required_skills": [],
        "preferred_skills": [],
        "unclassified_skills": ["Python", "Java"]
    }

    result = match_resume_to_job(resume_skills, job_description)

    assert result["required_skill_coverage"] is None
    assert result["preferred_skill_coverage"] is None
    assert result["overall_match_score"] is None

    assert result["unclassified_job_skills"] == ["Python", "Java"]


def test_case_insensitive_matching():
    resume_skills = ["PYTHON", "java", "Sql"]

    job_description = {
        "required_skills": ["Python", "Java", "SQL"],
        "preferred_skills": [],
        "unclassified_skills": []
    }

    result = match_resume_to_job(resume_skills, job_description)

    assert result["required_skill_coverage"] == 100.0
    assert result["overall_match_score"] == 100.0


def test_duplicate_skills_are_counted_once():
    resume_skills = ["Python", "Python", "JAVA"]

    job_description = {
        "required_skills": ["Python", "python", "Java", "JAVA"],
        "preferred_skills": [],
        "unclassified_skills": []
    }

    result = match_resume_to_job(resume_skills, job_description)

    assert result["required_skill_count"] == 2
    assert result["matched_required_skill_count"] == 2
    assert result["overall_match_score"] == 100.0


def test_unclassified_skills_do_not_affect_score():
    resume_skills = ["Python", "Java"]

    job_description = {
        "required_skills": ["Python"],
        "preferred_skills": ["Docker"],
        "unclassified_skills": ["Java", "React"]
    }

    result = match_resume_to_job(resume_skills, job_description)

    assert result["overall_match_score"] == 70.0
    assert result["unclassified_job_skills"] == ["Java", "React"]


def test_invalid_resume_skills():
    job_description = {
        "required_skills": ["Python"],
        "preferred_skills": [],
        "unclassified_skills": []
    }

    with pytest.raises(ValueError):
        match_resume_to_job("Python", job_description)


def test_invalid_job_description():
    with pytest.raises(ValueError):
        match_resume_to_job(["Python"], "Python Developer")
