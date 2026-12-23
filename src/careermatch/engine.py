"""Only canonical skills enter any scoring function."""

from dataclasses import asdict, dataclass
from functools import lru_cache
from typing import Literal

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .documents import clean
from .skills import CATALOG, extract, requirements

Method = Literal["keyword", "tfidf", "hybrid", "semantic", "hybrid_semantic"]
# Fixed background examples for inverse document frequencies. Never fit on user or test data.
REFERENCE = [
    ["SQL", "Python", "Pandas", "Excel", "Tableau", "Data analysis"],
    ["SQL", "Power BI", "Excel", "Statistics", "Communication"],
    ["Python", "Machine learning", "Statistics", "SQL", "NumPy", "PyTorch"],
    ["Java", "SQL", "Git", "Docker", "REST API", "Spring Boot"],
    ["JavaScript", "CSS", "HTML", "React", "Git", "TypeScript"],
    ["Python", "FastAPI", "Docker", "PostgreSQL", "Git", "REST API"],
    ["Linux", "AWS", "Docker", "Git", "Kubernetes", "CI/CD"],
    ["Testing", "Selenium", "Python", "SQL", "Jira", "Git"],
    ["Figma", "UI/UX", "User research", "Communication"],
    ["Python", "SQL", "Spark", "Airflow", "ETL", "AWS"],
    ["Agile", "Jira", "Communication", "Excel", "Project management"],
]


@dataclass(frozen=True)
class Job:
    title: str
    description: str


@dataclass(frozen=True)
class Match:
    title: str
    score: float
    method: Method
    components: dict[str, float]
    weights: dict[str, float]
    matched_required: list[str]
    missing_required: list[str]
    matched_preferred: list[str]
    missing_preferred: list[str]

    def export(self) -> dict:
        return asdict(self)


@lru_cache(maxsize=1)
def vectorizer() -> TfidfVectorizer:
    return TfidfVectorizer(
        analyzer=list, lowercase=False, vocabulary=CATALOG, dtype=np.float32
    ).fit(REFERENCE)


def rank(resume: str, jobs: list[Job], method: Method = "hybrid") -> list[Match]:
    if not 1 <= len(jobs) <= 50:
        raise ValueError("Supply 1 to 50 jobs.")
    skills = extract(clean(resume))
    targets = [requirements(clean(job.description)) for job in jobs]
    docs = [skills] + [sorted(req + pref) for req, pref in targets]
    weights = {
        "keyword": {"keyword": 1.0},
        "tfidf": {"tfidf": 1.0},
        "semantic": {"semantic": 1.0},
        "hybrid": {"keyword": 0.65, "tfidf": 0.35},
        "hybrid_semantic": {"keyword": 0.55, "tfidf": 0.25, "semantic": 0.20},
    }[method]
    similarities: dict[str, np.ndarray] = {}
    for key in ("tfidf", "semantic"):
        if key not in weights:
            continue
        if key == "tfidf":
            matrix = vectorizer().transform(docs)
        else:
            from .semantic import embed

            matrix = embed(docs)
        similarities[key] = cosine_similarity(matrix[:1], matrix[1:])[0].clip(0, 1)
    results = []
    have = set(skills)
    for i, (required, preferred) in enumerate(targets):
        req, pref = set(required), set(preferred)
        values = {}
        if "keyword" in weights:
            denominator = 2 * len(req) + len(pref)
            values["keyword"] = (
                (2 * len(req & have) + len(pref & have)) / denominator if denominator else 0.0
            )
        for key, sim in similarities.items():
            values[key] = float(sim[i]) if skills and (req or pref) else 0.0
        score = sum(weights[key] * value for key, value in values.items())
        results.append(
            Match(
                clean(jobs[i].title),
                round(100 * score, 2),
                method,
                {k: round(100 * v, 3) for k, v in values.items()},
                weights,
                sorted(req & have),
                sorted(req - have),
                sorted(pref & have),
                sorted(pref - have),
            )
        )
    return sorted(results, key=lambda item: -item.score)
