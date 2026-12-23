"""Fixed, independent job and resume templates. Family labels are evaluation-only."""

import json
import random
from pathlib import Path

ROOT = Path("data/synthetic")
SEED = 1729
# Two openings and three independently written candidate profiles per family.
FAMILIES = {
    "analytics": (
        ("SQL, Tableau, Excel", "Statistics, Communication"),
        ("Power BI, SQL, Phân tích dữ liệu", "Excel, Python"),
        (
            "Power BI, spreadsheets, SQL and statistical analysis",
            "Python, trực quan hóa dữ liệu, Excel, SQL",
            "Tableau, data analysis, Pandas, Git",
        ),
    ),
    "ml": (
        ("Machine learning, Python, PyTorch", "SQL, NLP"),
        ("Python, học máy, thống kê", "Scikit-learn, Pandas"),
        (
            "sklearn, Python, feature engineering, SQL",
            "Học sâu, PyTorch, Python, xử lý ngôn ngữ tự nhiên",
            "Statistics, ML, Pandas, Excel",
        ),
    ),
    "frontend": (
        ("TypeScript, React, CSS", "HTML, Git"),
        ("JavaScript, Vue, HTML", "CSS, Figma"),
        (
            "React.js, TS, Git, Figma",
            "Vue.js, CSS3, HTML5, kiểm thử",
            "JS, React, Node.js, RESTful API",
        ),
    ),
    "backend": (
        ("Python, FastAPI, PostgreSQL", "Docker, Git"),
        ("Java, Spring Boot, REST API", "SQL, Docker"),
        (
            "Django, Python, Postgres, RESTful",
            "Java, SpringBoot, Git, MySQL",
            "Docker, Node.js, SQL, REST API",
        ),
    ),
    "operations": (
        ("Linux, Docker, Kubernetes", "Bash, Terraform"),
        ("AWS, Terraform, CI/CD", "Linux, Git"),
        (
            "GitHub Actions, K8s, Docker, Linux",
            "AWS, tự động hóa, tích hợp liên tục, Git",
            "Azure, Terraform, Bash, Python",
        ),
    ),
    "qa": (
        ("Testing, Selenium, Java", "Jira, Git"),
        ("Kiểm thử phần mềm, Postman, Playwright", "JavaScript, SQL"),
        (
            "Selenium, software testing, Jira, Python",
            "Kiểm thử, SQL, Postman, REST API",
            "JavaScript, Cypress, Playwright, Git",
        ),
    ),
    "data_engineering": (
        ("ETL, SQL, Spark", "Python, Kafka"),
        ("Airflow, Python, BigQuery", "dbt, SQL"),
        (
            "PySpark, SQL, data pipelines, Linux",
            "Airflow, ETL, Python, Docker",
            "dbt, BigQuery, SQL, Power BI",
        ),
    ),
    "design": (
        ("Figma, UI/UX, Prototyping", "HTML, CSS"),
        ("Nghiên cứu người dùng, Figma, tạo mẫu", "Giao tiếp, Agile"),
        (
            "UX design, prototyping, Figma, React",
            "Thiết kế giao diện, nghiên cứu người dùng, giao tiếp",
            "Figma, HTML, CSS, design systems",
        ),
    ),
}


def generate() -> tuple[list[dict], list[dict]]:
    rng = random.Random(SEED)
    jobs = []
    resumes = []
    for i, (family, (en, vi, profiles)) in enumerate(FAMILIES.items()):
        for j, (must, nice) in enumerate((en, vi)):
            text = (
                f"Required: {must}\nPreferred: {nice}"
                if not j
                else f"Yêu cầu: {must}\nƯu tiên: {nice}"
            )
            jobs.append({"family": family, "lang": "vi" if j else "en", "text": text})
        for j, skills in enumerate(profiles):
            vietnamese = j == 1 or (j == 2 and i % 2 == 0)
            text = (
                f"Dự án\nCông cụ và kỹ năng đã sử dụng: {skills}."
                if vietnamese
                else f"Projects\nPractical experience with {skills}."
            )
            resumes.append({"family": family, "lang": "vi" if vietnamese else "en", "text": text})
    rng.shuffle(jobs)
    rng.shuffle(resumes)
    for prefix, items in (("J", jobs), ("R", resumes)):
        for index, row in enumerate(items):
            row["id"] = f"{prefix}{index:02}"
    return resumes, jobs


def write() -> None:
    ROOT.mkdir(parents=True, exist_ok=True)
    for name, rows in zip(("resumes", "jobs"), generate(), strict=True):
        (ROOT / f"{name}.jsonl").write_text(
            "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows),
            encoding="utf8",
            newline="\n",
        )


if __name__ == "__main__":
    write()
