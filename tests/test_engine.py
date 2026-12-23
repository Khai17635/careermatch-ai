import pytest

from careermatch.engine import Job, rank
from careermatch.skills import extract, requirements


def test_language_and_boundaries() -> None:
    assert extract("Học máy, xử lý ngôn ngữ tự nhiên, React.js, C++, C#, JavaScript, MySQL") == [
        "C#",
        "C++",
        "JavaScript",
        "Machine learning",
        "MySQL",
        "NLP",
        "React",
    ]
    assert extract("JavaScript, sklearn, PSQL, RESTful API, K8s") == [
        "JavaScript",
        "Kubernetes",
        "PostgreSQL",
        "REST API",
        "Scikit-learn",
    ]
    assert extract("No Python, without Java") == []


def test_categories() -> None:
    assert requirements("SQL; Docker not required") == (["SQL"], ["Docker"])
    assert extract("Python, R, SQL") == ["Python", "R language", "SQL"]
    assert requirements("Yêu cầu: Python và SQL\nƯu tiên: Python, Docker") == (
        ["Python", "SQL"],
        ["Docker"],
    )
    assert requirements("Required: C#; React is a plus") == (["C#"], ["React"])


@pytest.mark.parametrize("method", ["keyword", "tfidf", "hybrid"])
def test_ranking_and_privacy(method: str) -> None:
    jobs = [Job("Java engineer", "Java"), Job("Analyst", "SQL; preferred: Excel")]
    results = rank("SQL", jobs, method)
    assert results == rank(
        "Age: 22\nHọ tên: Java\nGender: Female\nSQL\nexcel@example.org", jobs, method
    )
    assert results[0].title == "Analyst" and results[1].score == 0
    assert results[0].missing_preferred == ["Excel"]
    if method == "keyword":
        assert results[0].score == 66.67
    assert rank("music", jobs, method)[0].score == 0
    assert rank("Python", [Job("x", "Unknown")], method)[0].score == 0
    assert rank("Python", [Job("x", "Python")], method)[0].score == 100
