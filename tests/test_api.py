"""Small API integration tests using an isolated SQLite test database."""
from __future__ import annotations

import os
import tempfile
from pathlib import Path

_test_db = tempfile.NamedTemporaryFile(prefix="cloudquiz-test-", suffix=".db", delete=False)
_test_db_path = Path(_test_db.name)
_test_db.close()
os.environ["DATABASE_URL"] = f"sqlite:///{_test_db_path}"

from fastapi.testclient import TestClient  # noqa: E402
from app.main import app  # noqa: E402


def test_question_endpoint_hides_answers():
    with TestClient(app) as client:
        response = client.get("/api/questions")
        assert response.status_code == 200
        payload = response.json()
        assert payload["total"] == 5
        assert all("answer" not in question for question in payload["questions"])


def test_submit_and_leaderboard_persist_attempt():
    with TestClient(app) as client:
        response = client.post(
            "/api/attempts",
            json={
                "student_name": "Test Student",
                "answers": {"q1": "A", "q2": "B", "q3": "C", "q4": "B", "q5": "C"},
            },
        )
        assert response.status_code == 201
        assert response.json()["score"] == 5
        board = client.get("/api/leaderboard")
        assert board.status_code == 200
        assert board.json()["attempts"][0]["student_name"] == "Test Student"


def test_invalid_short_name_is_rejected():
    with TestClient(app) as client:
        response = client.post("/api/attempts", json={"student_name": " ", "answers": {}})
        assert response.status_code == 422


def teardown_module():
    try:
        _test_db_path.unlink(missing_ok=True)
    except OSError:
        pass
