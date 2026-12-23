"""Bounded, in-memory extraction for text documents."""

import re
import unicodedata
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

from defusedxml import ElementTree

MAX_BYTES = 5 * 1024 * 1024
MAX_CHARS = 60_000
WORD = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def clean(text: str) -> str:
    text = unicodedata.normalize("NFC", text).strip()
    if len(text) > MAX_CHARS:
        raise ValueError("Text exceeds 60,000 characters.")
    if not text or any(ord(c) < 32 and c not in "\n\r\t\f" for c in text):
        raise ValueError("Expected readable text. Scans need OCR first.")
    return text


def parse(name: str, data: bytes) -> str:
    if not 0 < len(data) <= MAX_BYTES:
        raise ValueError("Expected a nonempty file up to 5 MiB.")
    ext = Path(name).suffix.lower()
    try:
        if ext == ".txt":
            result = data.decode(
                "utf-16" if data.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
            )
        elif ext == ".docx":
            with ZipFile(BytesIO(data)) as doc:
                entry = doc.getinfo("word/document.xml")
                if entry.file_size > 2 * MAX_BYTES:
                    raise ValueError
                root = ElementTree.fromstring(doc.read(entry))
                result = "\n".join(
                    "".join(node.text or "" for node in p.iter(WORD + "t"))
                    for p in root.iter(WORD + "p")
                )
        elif ext == ".pdf":
            from pypdf import PdfReader

            pdf = PdfReader(BytesIO(data))
            if pdf.is_encrypted or len(pdf.pages) > 30:
                raise ValueError
            result = "\n".join(page.extract_text() for page in pdf.pages)
        else:
            raise ValueError
    except Exception:
        raise ValueError("Use a readable TXT, DOCX or unlocked PDF (up to 30 pages).") from None
    return clean(result)


def fold(text: str) -> str:
    return "".join(
        c
        for c in unicodedata.normalize("NFD", text.casefold().replace("đ", "d"))
        if not unicodedata.combining(c)
    )


HEADINGS = {
    "education": ("education", "academic background", "hoc van", "trinh do hoc van", "dao tao"),
    "experience": (
        "work experience",
        "experience",
        "employment",
        "professional experience",
        "kinh nghiem",
        "kinh nghiem lam viec",
        "qua trinh cong tac",
    ),
    "projects": ("projects", "personal projects", "selected projects", "du an", "du an ca nhan"),
    "skills": (
        "skills",
        "technical skills",
        "technologies",
        "ky nang",
        "ky nang chuyen mon",
        "cong nghe",
    ),
    "other": (
        "summary",
        "objective",
        "certifications",
        "languages",
        "contact",
        "chung chi",
        "ngoai ngu",
        "lien he",
        "muc tieu",
    ),
}
LOOKUP = {heading: key for key, headings in HEADINGS.items() for heading in headings}


def sections(text: str) -> dict[str, str]:
    """Retain source wording. Do not infer degrees, seniority or dates."""
    groups: dict[str, list[str]] = {k: [] for k in HEADINGS if k != "other"}
    active = "other"
    for line in text.splitlines():
        line = line.lstrip(" \t#•-").rstrip()
        parts = re.split(r"[:：]\s*|(?<=\s)[-–—]\s+", line, maxsplit=1)
        key = LOOKUP.get(fold(parts[0]).strip())
        if key:
            active = key
            line = parts[1] if len(parts) > 1 else ""
        if active in groups and line:
            groups[active].append(line)
    return {k: "\n".join(lines) for k, lines in groups.items()}
