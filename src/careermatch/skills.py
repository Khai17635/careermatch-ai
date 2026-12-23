"""Controlled bilingual vocabulary and requirement classification."""

import re
from collections.abc import Iterable

from .documents import fold

VOCABULARY = """
Python|python3|python 3
SQL|structured query language|truy van sql
Excel|microsoft excel
Power BI|powerbi
Tableau
Pandas
NumPy
Statistics|statistical analysis|thong ke
Data analysis|data analytics|phan tich du lieu
Data visualization|data visualisation|truc quan hoa du lieu
Machine learning|ml|hoc may|may hoc
Deep learning|hoc sau
NLP|natural language processing|xu ly ngon ngu tu nhien
Computer vision|thi giac may tinh
Scikit-learn|sklearn|scikit learn
PyTorch
TensorFlow
Spark|pyspark|apache spark
Airflow|apache airflow
Kafka|apache kafka
ETL|extract transform load
dbt
BigQuery
Snowflake
R language|r programming|ngon ngu r|r
Java
Spring Boot|springboot
C++
C#
.NET|dotnet|asp.net
Go|golang|ngon ngu go|go programming
Rust
PHP
Laravel
Kotlin
Swift
Flutter
Dart
HTML|html5
CSS|css3
JavaScript|js|ecmascript
TypeScript|ts
React|reactjs|react.js
Vue|vuejs|vue.js
Angular
Node.js|nodejs|node js
Next.js|nextjs
Tailwind CSS|tailwind
FastAPI|fast api
Django
Flask
REST API|restful|restful api|rest apis|rest
GraphQL
PostgreSQL|postgres|psql
MySQL
SQL Server|mssql
SQLite
MongoDB|mongo
Redis
Git|version control|quan ly phien ban
GitHub Actions
Docker|containerization
Kubernetes|k8s
Linux
Bash|shell scripting
AWS|amazon web services
Azure|microsoft azure
GCP|google cloud|google cloud platform
Terraform
Ansible
CI/CD|ci cd|continuous integration|tich hop lien tuc
Networking|mang may tinh
Cybersecurity|an ninh mang
Testing|software testing|kiem thu|kiem thu phan mem
Unit testing|unit tests|kiem thu don vi
Pytest
Selenium
Playwright
Cypress
Postman
Jira
Agile
Scrum
Figma
UI/UX|ux/ui|ux design|thiet ke giao dien
Prototyping|tao mau
User research|nghien cuu nguoi dung
Communication|giao tiep
Teamwork|lam viec nhom
Project management|quan ly du an
Business analysis|phan tich nghiep vu
Requirements gathering|thu thap yeu cau
SEO
Google Analytics|ga4
Digital marketing|tiep thi so
Content marketing|tiep thi noi dung
A/B testing|ab testing
"""
ALIASES = {
    fold(alias): row.split("|")[0]
    for row in VOCABULARY.strip().splitlines()
    for alias in row.split("|")
}
CATALOG = sorted(set(ALIASES.values()))
PATTERN = re.compile(
    r"(?<![\w+#])("
    + "|".join(re.escape(k) for k in sorted(ALIASES, key=len, reverse=True))
    + r")(?![\w+#])"
)
PERSONAL = re.compile(
    r"^(?:full name|name|gender|sex|age|dob|date of birth|phone|address|email|religion|"
    r"nationality|ethnicity|marital status|ho ten|ho va ten|gioi tinh|tuoi|ngay sinh|"
    r"dia chi|dien thoai|ton giao|quoc tich|dan toc|tinh trang hon nhan)\b"
)
MARKER = re.compile(
    r"\b(preferred|desirable|nice[- ]to[- ]have|bonus|plus|optional|uu tien|loi the|diem cong|"
    r"required|requirements?|must[- ]have|essential|bat buoc|yeu cau)\b"
)
REQUIRED = re.compile(r"required|requirements?|must[- ]have|essential|bat buoc|yeu cau")


def _lines(text: str) -> Iterable[str]:
    for line in fold(text).splitlines():
        line = re.sub(r"\s+", " ", line.strip(" \t•-*:"))
        if PERSONAL.match(line):
            continue
        yield re.sub(r"(?:https?://|www\.)\S+|(?<!\S)\S+@\S+", "", line)


def _find(line: str) -> set[str]:
    result = set()
    for match in PATTERN.finditer(line):
        token = match[0]
        if token in ("go", "r") and not re.search(rf"(?:^|[:,/|])\s*{token}\s*(?:$|[,/|])", line):
            continue
        if re.search(
            r"\b(?:no|without|khong biet|chua biet|no experience with)\s+$",
            line[max(0, match.start() - 32) : match.start()],
        ):
            continue
        result.add(ALIASES[token])
    return result


def extract(text: str) -> list[str]:
    return sorted({skill for line in _lines(text) for skill in _find(line)})


def requirements(text: str) -> tuple[list[str], list[str]]:
    buckets: list[set[str]] = [set(), set()]
    optional = 0
    for line in _lines(text):
        if re.match(r"^(responsibilities|mo ta cong viec|benefits|quyen loi)\b", line):
            optional = 0
        for clause in re.split(
            r";|\.\s+|,(?=\s*(?:preferred|optional|uu tien|required|yeu cau))", line
        ):
            if re.search(r"\b(?:not required|not needed|khong yeu cau|khong bat buoc)\b", clause):
                buckets[1].update(_find(clause))
                continue
            start = 0
            for marker in MARKER.finditer(clause):
                before = _find(clause[start : marker.start()])
                category = int(not REQUIRED.fullmatch(marker[0]))
                if before and not clause[marker.end() :].strip(" .:"):
                    buckets[category].update(before)
                    start = marker.end()
                    break
                buckets[optional].update(before)
                optional = category
                start = marker.end()
            buckets[optional].update(_find(clause[start:]))
    return sorted(buckets[0]), sorted(buckets[1] - buckets[0])
