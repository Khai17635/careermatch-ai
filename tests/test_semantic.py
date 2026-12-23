"""Opt in to tests that require local model weights."""

import os

import pytest

from careermatch.engine import Job, rank


def test_unavailable_model(monkeypatch: pytest.MonkeyPatch, tmp_path) -> None:
    from careermatch.semantic import _model

    _model.cache_clear()
    monkeypatch.setenv("CAREERMATCH_MODEL", str(tmp_path))
    with pytest.raises(RuntimeError, match="semantic"):
        rank("Java", [Job("A", "Java")], "semantic")


@pytest.mark.skipif(
    os.getenv("CAREERMATCH_TEST_MODEL") != "1", reason="requires optional local model"
)
def test_real_model() -> None:
    jobs = [Job("Different", "Figma, HTML"), Job("Exact", "ML, Python")]
    for method in ("semantic", "hybrid_semantic"):
        results = rank("Python, học máy", jobs, method)
        assert results[0].title == "Exact" and results[0].score == 100
        assert 0 <= results[1].score < 100
        assert rank("unrelated", jobs, method)[0].score == 0
