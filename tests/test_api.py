from fastapi.testclient import TestClient

from careermatch.api import app

client = TestClient(app)
JOB = {"title": "Test", "description": "SQL, Python"}


def test_workflow() -> None:
    assert client.get("/docs").status_code == 200
    assert client.get("/health").json() == {"status": "ok"}
    text = client.post("/parse", files={"file": ("cv.txt", "Kỹ năng: Python".encode())}).json()[
        "text"
    ]
    data = {"resume": text}
    assert client.post("/analyze", json=data).json()["skills"] == ["Python"]
    assert client.post("/rank", json={**data, "jobs": [JOB]}).json()[0]["missing_required"] == [
        "SQL"
    ]
    assert client.post("/match", json={**data, "job": JOB}).json()["roadmap"][0]["skill"] == "SQL"
    assert (
        client.post("/compare", json={**data, "job": JOB, "second": "Python SQL"}).json()["delta"]
        > 0
    )


def test_bad_inputs() -> None:
    assert client.post("/analyze", json={"resume": "Java"}).headers["Cache-Control"] == "no-store"
    assert client.post("/rank", json={"resume": "Python", "jobs": [JOB] * 51}).status_code == 422
    assert client.post("/parse", files={"file": ("cv.doc", b"invalid")}).status_code == 422
    response = client.post("/rank", json={"resume": "PRIVATE TEXT", "jobs": []})
    assert response.status_code == 422 and "PRIVATE TEXT" not in response.text
    assert client.post("/match", json={"resume": "  ", "job": JOB}).status_code == 422
