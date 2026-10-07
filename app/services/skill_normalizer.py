import re
from typing import List, Tuple, Set, Any

SKILL_ALIASES = {
    "reactjs": "React",
    "react js": "React",
    "react.js": "React",
    "react": "React",
    "python3": "Python",
    "python 3": "Python",
    "python": "Python",
    "postgres": "PostgreSQL",
    "postgresql": "PostgreSQL",
    "node.js": "Node.js",
    "nodejs": "Node.js",
    "node js": "Node.js",
    "fastapi": "FastAPI",
    "git": "Git",
    "github": "Git", # <--- Note: Aliasing GitHub to Git
    "c++": "C++",
    "c#": "C#",
    ".net": ".NET",
    "html": "HTML",
    "html5": "HTML",
    "css": "CSS",
    "css3": "CSS",
    "javascript": "JavaScript",
    "js": "JavaScript",
    "mysql": "MySQL",
    "sql": "SQL"
}

def clean_skill_string(raw_skill: Any) -> str:
    """Safely handles non-strings and trims excess whitespace."""
    if raw_skill is None:
        return ""
    if not isinstance(raw_skill, str):
        raw_skill = str(raw_skill)
        
    cleaned = raw_skill.lower().strip()
    # Normalize internal spaces to a single space
    cleaned = re.sub(r'\s+', ' ', cleaned)
    return cleaned

def normalize_skills(raw_skills: List[Any]) -> Tuple[Set[str], Set[str]]:
    """Returns (recognized_canonical_skills, unrecognized_skills)"""
    recognized_canonical = set()
    unrecognized = set()

    if not raw_skills:
        return recognized_canonical, unrecognized

    for raw in raw_skills:
        cleaned = clean_skill_string(raw)
        if not cleaned:
            continue

        if cleaned in SKILL_ALIASES:
            recognized_canonical.add(SKILL_ALIASES[cleaned])
        else:
            # Preserve original casing for manual review
            unrecognized.add(str(raw).strip())

    return recognized_canonical, unrecognized