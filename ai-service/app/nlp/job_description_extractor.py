
import re

from app.nlp.skill_extractor import extract_skills


REQUIRED_HEADINGS = [
    r"requirements?",
    r"required qualifications?",
    r"minimum qualifications?",
    r"must[- ]have(?: skills?)?",
    r"essential skills?",
    r"what you(?:'ll| will) need",
]

PREFERRED_HEADINGS = [
    r"preferred qualifications?",
    r"preferred skills?",
    r"desired qualifications?",
    r"nice to have",
    r"good to have",
    r"bonus skills?",
    r"plus points?",
]

TITLE_PATTERN = re.compile(
    r"^\s*(?:job title|position|role)\s*:\s*(.+?)\s*$",
    re.IGNORECASE
)


def normalize_heading(line: str) -> str:
    return line.strip().lstrip("#").strip().rstrip(":").strip()


def classify_heading(line: str) -> str | None:
    heading = normalize_heading(line).lower()

    for pattern in REQUIRED_HEADINGS:
        if re.fullmatch(pattern, heading):
            return "required"

    for pattern in PREFERRED_HEADINGS:
        if re.fullmatch(pattern, heading):
            return "preferred"

    return None



def normalize_job_description_format(text: str) -> str:
    """
    Insert line breaks around recognized section headings.
    Supports continuous and multiline job descriptions.
    """

    headings = REQUIRED_HEADINGS + PREFERRED_HEADINGS

    heading_pattern = "|".join(
        f"(?:{heading})"
        for heading in headings
    )

    pattern = re.compile(
        rf"\b({heading_pattern})\s*:",
        re.IGNORECASE
    )

    return pattern.sub(
        lambda match: "\n" + match.group(1) + ":\n",
        text.strip()
    )


def extract_job_title(text: str) -> str | None:
    for line in text.splitlines():
        match = TITLE_PATTERN.match(line)

        if match:
            return match.group(1).strip()

    return None


def extract_job_description(text: str) -> dict:
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Job description cannot be empty.")

    text = normalize_job_description_format(text)

    sections = {
        "required": [],
        "preferred": [],
        "unclassified": [],
    }

    current_section = "unclassified"

    for line in text.splitlines():
        heading = classify_heading(line)

        if heading:
            current_section = heading
            continue

        cleaned_line = line.strip().lstrip("#").strip()

        if cleaned_line.endswith(":") and len(cleaned_line) < 100:
            current_section = "unclassified"
            continue

        sections[current_section].append(line)

    def get_skills(lines: list[str]) -> list[str]:
        section_text = "\n".join(lines)
        return extract_skills(section_text)["skills"]

    required_skills = get_skills(sections["required"])
    preferred_skills = get_skills(sections["preferred"])
    unclassified_skills = get_skills(sections["unclassified"])

    required_set = set(required_skills)

    preferred_skills = [
        skill for skill in preferred_skills
        if skill not in required_set
    ]

    classified_set = required_set | set(preferred_skills)

    unclassified_skills = [
        skill for skill in unclassified_skills
        if skill not in classified_set
    ]

    all_skills = list(dict.fromkeys(
        required_skills
        + preferred_skills
        + unclassified_skills
    ))

    return {
        "job_title": extract_job_title(text),
        "required_skills": required_skills,
        "preferred_skills": preferred_skills,
        "unclassified_skills": unclassified_skills,
        "all_skills": all_skills,
    }
