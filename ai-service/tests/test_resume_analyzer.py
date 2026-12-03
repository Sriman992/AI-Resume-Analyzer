
import pytest

from app.services.resume_analyzer import analyze_resume


def test_successful_resume_analysis():
    resume_text = """
    Technical Skills:
    Python
    React
    """

    job_description_text = """
    Job Title: Python Developer

    Requirements:
    Python

    Preferred Skills:
    React
    """

    result = analyze_resume(resume_text, job_description_text)

    assert result["job_title"] == "Python Developer"
    assert "Python" in result["resume_skills"]
    assert result["required_job_skills"] == ["Python"]
    assert result["preferred_job_skills"] == ["React"]

    matching = result["matching_analysis"]

    assert matching["matched_required_skills"] == ["Python"]
    assert matching["matched_preferred_skills"] == ["React"]
    assert matching["overall_match_score"] == 100.0


def test_empty_resume_is_rejected():
    with pytest.raises(ValueError, match="Resume text cannot be empty"):
        analyze_resume(
            "   ",
            "Requirements:\nPython"
        )


def test_empty_job_description_is_rejected():
    with pytest.raises(ValueError, match="Job description cannot be empty"):
        analyze_resume(
            "Technical Skills:\nPython",
            "   "
        )


def test_alias_matching_through_orchestrator():
    resume_text = """
    Technical Skills:
    React.js
    """

    job_description_text = """
    Requirements:
    React
    """

    result = analyze_resume(resume_text, job_description_text)

    assert "React" in result["resume_skills"]
    assert result["matching_analysis"]["matched_required_skills"] == ["React"]
    assert result["matching_analysis"]["overall_match_score"] == 100.0


def test_no_classified_job_skills_produces_no_score():
    resume_text = """
    Technical Skills:
    Python
    """

    job_description_text = """
    Responsibilities:
    Work with the development team.
    """

    result = analyze_resume(resume_text, job_description_text)

    assert result["required_job_skills"] == []
    assert result["preferred_job_skills"] == []
    assert result["matching_analysis"]["overall_match_score"] is None
