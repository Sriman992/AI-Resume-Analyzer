
def normalize_skill(skill: str) -> str:
    """Normalize skill names for case-insensitive comparison."""
    return " ".join(skill.strip().casefold().split())


def unique_skills(skills: list[str]) -> list[str]:
    """Remove duplicate skills while preserving original names and order."""
    result = []
    seen = set()

    for skill in skills:
        normalized = normalize_skill(skill)

        if normalized and normalized not in seen:
            result.append(skill.strip())
            seen.add(normalized)

    return result


def calculate_coverage(
    matched_count: int,
    total_count: int
) -> float | None:
    """Calculate skill coverage as a percentage."""
    if total_count == 0:
        return None

    return round((matched_count / total_count) * 100, 2)


def match_resume_to_job(
    resume_skills: list[str],
    job_description: dict
) -> dict:
    """
    Compare resume skills against required and preferred
    job-description skills.

    Unclassified skills are reported but excluded from scoring.
    """

    if not isinstance(resume_skills, list):
        raise ValueError("Resume skills must be a list.")

    if not isinstance(job_description, dict):
        raise ValueError("Job description must be a dictionary.")

    required_skills = unique_skills(
        job_description.get("required_skills", [])
    )

    preferred_skills = unique_skills(
        job_description.get("preferred_skills", [])
    )

    unclassified_skills = unique_skills(
        job_description.get("unclassified_skills", [])
    )

    resume_skills = unique_skills(resume_skills)

    resume_skill_set = {
        normalize_skill(skill)
        for skill in resume_skills
    }

    matched_required = [
        skill for skill in required_skills
        if normalize_skill(skill) in resume_skill_set
    ]

    missing_required = [
        skill for skill in required_skills
        if normalize_skill(skill) not in resume_skill_set
    ]

    matched_preferred = [
        skill for skill in preferred_skills
        if normalize_skill(skill) in resume_skill_set
    ]

    missing_preferred = [
        skill for skill in preferred_skills
        if normalize_skill(skill) not in resume_skill_set
    ]

    required_coverage = calculate_coverage(
        len(matched_required),
        len(required_skills)
    )

    preferred_coverage = calculate_coverage(
        len(matched_preferred),
        len(preferred_skills)
    )

    if required_coverage is not None and preferred_coverage is not None:
        overall_score = round(
            (0.70 * required_coverage)
            + (0.30 * preferred_coverage),
            2
        )

    elif required_coverage is not None:
        overall_score = required_coverage

    elif preferred_coverage is not None:
        overall_score = preferred_coverage

    else:
        overall_score = None

    return {
        "required_skill_coverage": required_coverage,
        "preferred_skill_coverage": preferred_coverage,
        "overall_match_score": overall_score,

        "matched_required_skills": matched_required,
        "missing_required_skills": missing_required,

        "matched_preferred_skills": matched_preferred,
        "missing_preferred_skills": missing_preferred,

        "unclassified_job_skills": unclassified_skills,

        "required_skill_count": len(required_skills),
        "matched_required_skill_count": len(matched_required),

        "preferred_skill_count": len(preferred_skills),
        "matched_preferred_skill_count": len(matched_preferred)
    }
