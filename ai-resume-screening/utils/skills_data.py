"""
skills_data.py
--------------
A curated list of common tech / software-engineering skills used to
extract "matched skills" between a resume and a job description.

In a production system you'd load this from a database or a larger
external taxonomy (e.g. ESCO, LinkedIn Skills API). For this project
a static list keeps things dependency-free and easy to extend.
"""

SKILLS_DB = [
    # Programming languages
    "python", "java", "javascript", "typescript", "c++", "c#", "sql", "r",
    "go", "golang", "rust", "php", "kotlin", "swift",

    # Frontend
    "html", "html5", "css", "css3", "react", "react.js", "redux", "next.js",
    "angular", "vue", "vue.js", "tailwind", "bootstrap", "sass",

    # Backend
    "node.js", "nodejs", "express", "express.js", "django", "flask",
    "fastapi", "spring", "spring boot", "rest api", "graphql",
    "microservices", "websocket",

    # Databases
    "mysql", "postgresql", "mongodb", "sqlite", "redis", "oracle",
    "dynamodb", "firebase", "elasticsearch",

    # Cloud / DevOps
    "aws", "ec2", "s3", "iam", "lambda", "vpc", "azure", "gcp",
    "docker", "kubernetes", "ci/cd", "jenkins", "terraform", "git",
    "github", "gitlab", "linux", "nginx",

    # Data / AI / ML
    "machine learning", "deep learning", "nlp", "natural language processing",
    "computer vision", "numpy", "pandas", "scikit-learn", "sklearn",
    "tensorflow", "pytorch", "keras", "opencv", "data preprocessing",
    "model evaluation", "feature engineering", "prompt engineering",
    "generative ai", "llm", "transformers", "hugging face",

    # Tools & practices
    "postman", "jira", "agile", "scrum", "data structures", "algorithms",
    "system design", "unit testing", "tdd", "api testing", "figma",
]


def extract_skills(text: str) -> list[str]:
    """
    Return the list of skills (from SKILLS_DB) that appear in `text`.
    Matching is case-insensitive and uses word boundaries so short
    tokens (like 'r' or 'go') don't match inside unrelated words.
    """
    import re

    text_lower = text.lower()
    found = []
    for skill in SKILLS_DB:
        # Escape special regex chars (e.g. "c++", "node.js") and require
        # the skill to appear as a standalone token/phrase.
        pattern = r"(?<![a-zA-Z0-9])" + re.escape(skill) + r"(?![a-zA-Z0-9])"
        if re.search(pattern, text_lower):
            found.append(skill)
    return sorted(set(found))
