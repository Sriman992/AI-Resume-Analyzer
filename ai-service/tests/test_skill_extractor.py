
from app.nlp.skill_extractor import extract_skills


def test_extract_basic_skills():
    text = """
    Skills: Python, Java, SQL, React, Git and AWS.
    """

    result = extract_skills(text)

    assert "Python" in result["skills"]
    assert "Java" in result["skills"]
    assert "SQL" in result["skills"]
    assert "React" in result["skills"]
    assert "Git" in result["skills"]
    assert "AWS" in result["skills"]


def test_skill_aliases():
    text = "Experience with JS, sklearn and nodejs."

    result = extract_skills(text)

    assert "JavaScript" in result["skills"]
    assert "Scikit-learn" in result["skills"]
    assert "Node.js" in result["skills"]


def test_java_not_matched_from_javascript():
    result = extract_skills("Experienced in JavaScript.")

    assert "JavaScript" in result["skills"]
    assert "Java" not in result["skills"]


def test_empty_text():
    result = extract_skills("")

    assert result["skills"] == []
    assert result["categorized_skills"] == {}
    assert result["skill_details"] == []


def test_skill_categories():
    result = extract_skills(
        "Python, PostgreSQL, Docker, Git, AWS and Machine Learning"
    )

    categories = result["categorized_skills"]

    assert "Programming Languages" in categories
    assert "Databases" in categories
    assert "DevOps and Infrastructure" in categories
    assert "Development Tools" in categories
    assert "Cloud Platforms" in categories
    assert "AI and Machine Learning" in categories


def test_explicit_proficiency_detection():
    text = """
    TECHNICAL SKILLS
    Strong: C, React
    Proficient: Python, Java
    Familiar: SQL, Git, AWS
    """

    result = extract_skills(text)

    proficiency = {
        item["skill"]: item["proficiency"]
        for item in result["skill_details"]
    }

    assert proficiency["C"] == "Strong"
    assert proficiency["React"] == "Strong"
    assert proficiency["Python"] == "Proficient"
    assert proficiency["Java"] == "Proficient"
    assert proficiency["SQL"] == "Familiar"
    assert proficiency["Git"] == "Familiar"
    assert proficiency["AWS"] == "Familiar"


def test_no_inferred_proficiency():
    text = """
    Built a project using Python and Java.
    """

    result = extract_skills(text)

    proficiency = {
        item["skill"]: item["proficiency"]
        for item in result["skill_details"]
    }

    assert proficiency["Python"] is None
    assert proficiency["Java"] is None


def test_skill_category_separation():
    text = "AWS, Git, GitHub, Docker and Kubernetes"

    result = extract_skills(text)

    categories = result["categorized_skills"]

    assert "AWS" in categories["Cloud Platforms"]
    assert "Git" in categories["Development Tools"]
    assert "GitHub" in categories["Development Tools"]
    assert "Docker" in categories["DevOps and Infrastructure"]
    assert "Kubernetes" in categories["DevOps and Infrastructure"]
