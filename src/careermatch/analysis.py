"""Evidence checks and learning suggestions, separate from compatibility."""

import math
import re
from typing import Literal

from .documents import clean, sections
from .engine import Job, Match, Method, rank
from .skills import extract

Language = Literal["en", "vi"]
TIPS = {
    "education": (
        "List completed or ongoing education if relevant.",
        "Nêu chương trình đã học hoặc đang học nếu phù hợp.",
    ),
    "experience": (
        "Describe a real contribution under Experience.",
        "Mô tả đóng góp thực tế trong mục Kinh nghiệm.",
    ),
    "projects": (
        "Name a project and explain what you delivered.",
        "Nêu tên một dự án và sản phẩm bạn đã thực hiện.",
    ),
    "skills": (
        "Group tools you can demonstrate under Skills.",
        "Nhóm các công cụ bạn có thể sử dụng trong mục Kỹ năng.",
    ),
    "outcome": (
        "Add a verified result to a project or role if available. Never invent metrics.",
        "Bổ sung kết quả đã xác minh cho dự án hoặc công việc nếu có. Không bịa số liệu.",
    ),
    "evidence": (
        "Show where you used a listed skill in experience or projects.",
        "Nêu cách bạn đã áp dụng một kỹ năng trong kinh nghiệm hoặc dự án.",
    ),
}


def analyze(text: str, lang: Language = "en") -> dict:
    text = clean(text)
    parts = sections(text)
    work = parts["experience"] + "\n" + parts["projects"]
    evidence = extract(work)
    checks = {name: bool(value) for name, value in parts.items()}
    checks["outcome"] = bool(
        re.search(
            r"(?<![\d,.])\d[\d,.]*\s*(?:%|users\b|customers\b|hours\b|records\b|giờ\b|người dùng\b|bản ghi\b|khách hàng\b)",
            work,
            re.I,
        )
    )
    checks["evidence"] = bool(set(evidence) & set(extract(parts["skills"])))
    return {
        "skills": extract(text),
        "sections": parts,
        "checks": checks,
        "evidenced_skills": evidence,
        "word_count": len(text.split()),
        "suggestions": [TIPS[k][lang == "vi"] for k, v in checks.items() if not v],
    }


EXERCISES = [
    (
        "SQL PostgreSQL MySQL SQLite",
        "Join two tables and check totals against a manual calculation.",
        "Nối hai bảng và so sánh tổng với kết quả tính tay.",
    ),
    (
        "Excel Tableau Power BI Pandas NumPy Statistics Data analysis Data visualization",
        "Clean a sample sales table, plot a trend and check a total.",
        "Làm sạch bảng doanh số mẫu, vẽ xu hướng và kiểm tra tổng.",
    ),
    (
        "Python Java JavaScript TypeScript C# C++ Go Rust PHP",
        "Build a CSV validator with three failing input cases.",
        "Viết chương trình kiểm tra CSV với ba trường hợp đầu vào sai.",
    ),
    (
        "Machine learning Deep learning Scikit-learn PyTorch TensorFlow NLP",
        "Train a small classifier and explain two held-out errors.",
        "Huấn luyện bộ phân loại nhỏ và giải thích hai lỗi trên tập kiểm tra.",
    ),
    (
        "Docker Kubernetes Linux AWS Azure Terraform CI/CD GitHub Actions GCP",
        "Deploy a local demo or dry run and document how to roll it back.",
        "Chạy thử triển khai và ghi lại cách khôi phục phiên bản trước.",
    ),
    (
        "FastAPI Node.js Spring Boot Django Flask REST API GraphQL",
        "Create a searchable endpoint and test an invalid request.",
        "Tạo API tìm kiếm và kiểm thử một yêu cầu không hợp lệ.",
    ),
    (
        "React Vue Angular CSS HTML Figma UI/UX",
        "Build a responsive search view and check keyboard navigation.",
        "Tạo giao diện tìm kiếm thích ứng và kiểm tra thao tác bàn phím.",
    ),
    (
        "Testing Pytest Playwright Selenium Postman Cypress Unit testing",
        "Write a regression test, reproduce the failure and verify a fix.",
        "Viết kiểm thử hồi quy, tái hiện lỗi và xác minh bản sửa.",
    ),
    (
        "Airflow Spark Kafka ETL dbt",
        "Process a sample event log twice and verify that rows are not duplicated.",
        "Xử lý nhật ký mẫu hai lần và xác minh không có dòng trùng.",
    ),
]


def roadmap(match: Match, hours: int = 5, lang: Language = "en") -> list[dict]:
    if not 1 <= hours <= 40:
        raise ValueError("Weekly hours must be between 1 and 40.")
    elapsed = 0
    plan = []
    for priority, skills in (
        ("required", match.missing_required),
        ("preferred", match.missing_preferred),
    ):
        for skill in skills:
            exercise = next(
                ((en, vi) for names, en, vi in EXERCISES if f" {skill} " in f" {names} "),
                (
                    "Complete a guided exercise, then reproduce it unaided and document the result.",
                    "Làm bài tập có hướng dẫn, tự làm lại và ghi kết quả.",
                ),
            )
            effort = 8 if priority == "required" else 4
            plan.append(
                {
                    "skill": skill,
                    "priority": priority,
                    "hours": effort,
                    "start_week": elapsed // hours + 1,
                    "end_week": math.ceil((elapsed + effort) / hours),
                    "practice": exercise[lang == "vi"],
                }
            )
            elapsed += effort
    return plan


def compare(first: str, second: str, job: Job, method: Method = "hybrid") -> dict:
    a, b = (rank(cv, [job], method)[0] for cv in (first, second))
    old, new = set(extract(first)), set(extract(second))
    return {
        "before": a.export(),
        "after": b.export(),
        "delta": round(b.score - a.score, 2),
        "added": sorted(new - old),
        "removed": sorted(old - new),
    }


def report(
    resume: str, job: Job, method: Method = "hybrid", hours: int = 5, lang: Language = "en"
) -> dict:
    match = rank(resume, [job], method)[0]
    content = analyze(resume, lang)
    return export_report(match, content, hours, lang)


def export_report(match: Match, content: dict, hours: int, lang: Language) -> dict:
    return {
        "notice": "Điểm tham khảo theo kỹ năng, không phải xác suất tuyển dụng hay điểm ATS chính thức."
        if lang == "vi"
        else "Heuristic skill match. No hiring probability or official ATS score.",
        "analysis": match.export(),
        "skills": content["skills"],
        "checks": content["checks"],
        "suggestions": content["suggestions"],
        "roadmap": roadmap(match, hours, lang),
    }
