from io import BytesIO
from zipfile import ZipFile

import pytest

from careermatch.documents import MAX_BYTES, parse, sections


def test_txt_and_sections() -> None:
    assert sections("## Projects — Developed a library in C#")["projects"].endswith("C#")
    text = "HỌC VẤN: Cử nhân\nKinh nghiệm làm việc\n- Analyst\nDự án: Sales\nSkills\nSQL"
    assert sections(parse("cv.TXT", text.encode("utf-8-sig"))) == {
        "education": "Cử nhân",
        "experience": "Analyst",
        "projects": "Sales",
        "skills": "SQL",
    }


def test_word_table() -> None:
    buf = BytesIO()
    with ZipFile(buf, "w") as doc:
        doc.writestr(
            "word/document.xml",
            """<w:tbl xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
        <w:p><w:r><w:t>Py</w:t><w:t>thon</w:t></w:r></w:p></w:tbl>""",
        )
    assert parse("test.docx", buf.getvalue()) == "Python"


def test_pdf() -> None:
    from pypdf import PdfWriter
    from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

    writer = PdfWriter()
    page = writer.add_blank_page(300, 300)
    font = DictionaryObject(
        {
            NameObject("/Type"): NameObject("/Font"),
            NameObject("/Subtype"): NameObject("/Type1"),
            NameObject("/BaseFont"): NameObject("/Helvetica"),
        }
    )
    page[NameObject("/Resources")] = DictionaryObject(
        {NameObject("/Font"): DictionaryObject({NameObject("/F1"): writer._add_object(font)})}
    )
    stream = DecodedStreamObject()
    stream.set_data(b"BT /F1 12 Tf 20 20 Td (Data analyst) Tj ET")
    page[NameObject("/Contents")] = writer._add_object(stream)
    buf = BytesIO()
    writer.write(buf)
    assert parse("demo.pdf", buf.getvalue()) == "Data analyst"


@pytest.mark.parametrize(
    ("name", "data"),
    [
        ("a.doc", b"a"),
        ("a.docx", b"bad"),
        ("a.pdf", b"bad"),
        ("a.txt", b"\x00"),
        ("a.txt", b" "),
        ("a.txt", b"a" * (MAX_BYTES + 1)),
    ],
)
def test_bad_files(name: str, data: bytes) -> None:
    with pytest.raises(ValueError):
        parse(name, data)
