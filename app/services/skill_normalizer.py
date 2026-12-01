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
    "github": "Git",
    "gitlab": "Git",
    "c++": "C++",
    "cpp": "C++",
    "c": "C",
    "c#": "C#",
    "csharp": "C#",
    ".net": ".NET",
    "dotnet": ".NET",
    "java": "Java",
    "javascript": "JavaScript",
    "js": "JavaScript",
    "typescript": "TypeScript",
    "ts": "TypeScript",
    "html": "HTML",
    "html5": "HTML",
    "css": "CSS",
    "css3": "CSS",
    "tailwind": "Tailwind CSS",
    "tailwindcss": "Tailwind CSS",
    "bootstrap": "Bootstrap",
    "angular": "Angular",
    "vue": "Vue.js",
    "vuejs": "Vue.js",
    "vue.js": "Vue.js",
    "next.js": "Next.js",
    "nextjs": "Next.js",
    "express": "Express.js",
    "expressjs": "Express.js",
    "django": "Django",
    "flask": "Flask",
    "spring": "Spring Boot",
    "springboot": "Spring Boot",
    "spring boot": "Spring Boot",
    "mysql": "MySQL",
    "mongodb": "MongoDB",
    "redis": "Redis",
    "sqlite": "SQLite",
    "sql": "SQL",
    "docker": "Docker",
    "kubernetes": "Kubernetes",
    "k8s": "Kubernetes",
    "aws": "AWS",
    "azure": "Azure",
    "gcp": "GCP",
    "linux": "Linux",
    "rest api": "REST API",
    "graphql": "GraphQL",
    "machine learning": "Machine Learning",
    "ml": "Machine Learning",
    "deep learning": "Deep Learning",
    "generative ai": "Generative AI",
    "genai": "Generative AI",
    "data structures": "Data Structures",
    "algorithms": "Algorithms"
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