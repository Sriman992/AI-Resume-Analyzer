
import pytest

from app.nlp.job_description_extractor import extract_job_description


def test_extract_required_and_preferred_skills():
    text = """
    Job Title: Python Developer

    Requirements:
    - Strong knowledge of Python and SQL.
    - Understanding of Git.

    Preferred Qualifications:
    - Knowledge of Docker and AWS.
    """

    result = extract_job_description(text)

    assert result["job_title"] == "Python Developer"
    assert "Python" in result["required_skills"]
    assert "SQL" in result["required_skills"]
    assert "Git" in result["required_skills"]
    assert "Docker" in result["preferred_skills"]
    assert "AWS" in result["preferred_skills"]


def test_extract_unclassified_skills():
    text = """
    Python Developer

    We are looking for someone experienced in Python and React.
    """

    result = extract_job_description(text)

    assert "Python" in result["unclassified_skills"]
    assert "React" in result["unclassified_skills"]


def test_required_skill_takes_precedence():
    text = """
    Requirements:
    Python

    Preferred Skills:
    Python and Docker
    """

    result = extract_job_description(text)

    assert "Python" in result["required_skills"]
    assert "Python" not in result["preferred_skills"]
    assert "Docker" in result["preferred_skills"]


def test_case_insensitive_heading_detection():
    text = """
    REQUIRED QUALIFICATIONS:
    python and sql

    NICE TO HAVE:
    docker
    """

    result = extract_job_description(text)

    assert "Python" in result["required_skills"]
    assert "SQL" in result["required_skills"]
    assert "Docker" in result["preferred_skills"]


def test_empty_job_description():
    with pytest.raises(ValueError):
        extract_job_description("   ")


def test_missing_job_title():
    text = """
    Requirements:
    Python and Java
    """

    result = extract_job_description(text)

    assert result["job_title"] is None


def test_alternative_section_headings():
    text = """
    Must-have Skills:
    Python and Java

    Good to Have:
    Docker and AWS
    """

    result = extract_job_description(text)

    assert "Python" in result["required_skills"]
    assert "Java" in result["required_skills"]
    assert "Docker" in result["preferred_skills"]
    assert "AWS" in result["preferred_skills"]


def test_duplicate_skills_are_not_repeated():
    text = """
    Requirements:
    Python, Java, Python

    Preferred Skills:
    Docker, AWS
    """

    result = extract_job_description(text)

    assert result["required_skills"].count("Python") == 1
    assert result["all_skills"].count("Python") == 1


def test_role_label_extracts_job_title():
    text = """
    Role: Backend Developer

    Requirements:
    Java and SQL
    """

    result = extract_job_description(text)

    assert result["job_title"] == "Backend Developer"


def test_continuous_job_description_format():
    text = (
        "Job Title: Python Developer "
        "Requirements: Python SQL Machine Learning Git "
        "Preferred Skills: React Docker AWS"
    )

    result = extract_job_description(text)

    assert result["job_title"] == "Python Developer"

    assert result["required_skills"] == [
        "Python",
        "SQL",
        "Machine Learning",
        "Git"
    ]

    assert set(result["preferred_skills"]) == {
        "React",
        "Docker",
        "AWS"
    }

    assert result["unclassified_skills"] == []


