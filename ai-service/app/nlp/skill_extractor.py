
import re

from app.nlp.skill_dictionary import SKILL_DICTIONARY


PROFICIENCY_LEVELS = [
    "Strong",
    "Proficient",
    "Familiar"
]


def contains_skill(text: str, aliases: list[str]) -> bool:
    """Check whether any skill alias occurs as a complete term."""

    for alias in aliases:
        pattern = (
            r"(?<![a-zA-Z0-9])"
            + re.escape(alias.lower())
            + r"(?![a-zA-Z0-9])"
        )

        if re.search(pattern, text, re.IGNORECASE):
            return True

    return False


def extract_skills(text: str) -> dict:
    """
    Extract technical skills and their categories.

    Proficiency is assigned only when explicitly stated
    in a Strong, Proficient or Familiar label.
    """

    if not text or not text.strip():
        return {
            "skills": [],
            "categorized_skills": {},
            "skill_details": []
        }

    normalized_text = text.lower()

    categorized_skills = {}
    skill_categories = {}

    # Identify skills throughout the resume
    for category, skills in SKILL_DICTIONARY.items():

        matched_skills = []

        for canonical_name, aliases in skills.items():

            if contains_skill(normalized_text, aliases):
                matched_skills.append(canonical_name)
                skill_categories[canonical_name] = category

        if matched_skills:
            categorized_skills[category] = matched_skills

    all_skills = [
        skill
        for skills in categorized_skills.values()
        for skill in skills
    ]

    # Detect explicitly labelled proficiency levels
    proficiency_map = {}

    proficiency_pattern = re.compile(
        r"^\s*(strong|proficient|familiar)\s*:\s*(.+)$",
        re.IGNORECASE | re.MULTILINE
    )

    for match in proficiency_pattern.finditer(text):

        level = match.group(1).capitalize()
        proficiency_line = match.group(2)

        for category, skills in SKILL_DICTIONARY.items():

            for canonical_name, aliases in skills.items():

                if contains_skill(proficiency_line, aliases):
                    proficiency_map[canonical_name] = level

    # Build structured details without guessing proficiency
    skill_details = []

    for skill in all_skills:
        skill_details.append({
            "skill": skill,
            "category": skill_categories[skill],
            "proficiency": proficiency_map.get(skill),
            "source": (
                "Technical Skills"
                if skill in proficiency_map
                else None
            )
        })

    return {
        "skills": all_skills,
        "categorized_skills": categorized_skills,
        "skill_details": skill_details
    }
