import json

import pytest

from careermatch.engine import REFERENCE
from careermatch.skills import extract
from evaluation.benchmark import metrics
from evaluation.dataset import ROOT, generate


def test_data() -> None:
    assert generate() == generate()
    for name, rows in zip(("resumes", "jobs"), generate(), strict=True):
        assert rows == [
            json.loads(line)
            for line in (ROOT / f"{name}.jsonl").read_text(encoding="utf8").splitlines()
        ]
        assert {r["lang"] for r in rows} == {"en", "vi"}
        assert len({r["text"] for r in rows}) == len(rows)
        for row in rows:
            assert sorted(extract(row["text"])) not in [sorted(doc) for doc in REFERENCE]


def test_metrics() -> None:
    result = metrics([[(80, False), (50, True), (30, False), (10, True)]])
    assert result["MRR"] == result["F1"] == result["Recall@3"] == 0.5
    assert result["Precision@3"] == pytest.approx(1 / 3, abs=0.0001)
    assert result["NDCG@3"] == pytest.approx(0.38685, abs=0.0001)
    assert metrics([[(0, True)]])["F1"] == 0
