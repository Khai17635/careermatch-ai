from pathlib import Path

from careermatch.analysis import analyze, compare, report
from careermatch.engine import Job, rank
from careermatch.history import History

JOB = Job("Private role", "Required: SQL, Python\nPreferred: Docker")


def test_report() -> None:
    text = "Name: Private Person\nKỹ năng: SQL\nDự án: SQL cho 45 người dùng"
    info = analyze(text, "vi")
    assert info["checks"]["outcome"] and info["checks"]["evidence"]
    data = report(text, JOB, hours=4, lang="vi")
    assert "Private Person" not in str(data)
    assert [item["end_week"] for item in data["roadmap"]] == [2, 3]
    assert "Viết" in data["roadmap"][0]["practice"]
    assert compare("Java", "SQL", JOB)["delta"] > 0
    assert not report("SQL Python Docker", JOB)["roadmap"]


def test_history(tmp_path: Path) -> None:
    store = History(tmp_path / "local.db")
    first = store.save(rank("SQL", [JOB])[0])
    second = store.save(rank("Python", [JOB])[0])
    assert "Private" not in str(store.rows())
    store.delete(first)
    assert [row["id"] for row in store.rows()] == [second]
    store.delete(None)
    assert not store.rows()
    store.engine.dispose()
