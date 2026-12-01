import os
import sys
import uuid
import json
import subprocess
from unittest.mock import MagicMock, patch

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from groq import Groq

from app.main import app
from app.database import get_db
from app.oauth2 import get_current_student, get_current_user
from app import models
from app.services.groq_client import get_groq_client, LazyGroqClient


def test_import_app_main_without_groq_api_key_subprocess():
    """
    Verify that importing app.main succeeds in an isolated subprocess with
    GROQ_API_KEY absent, preventing .env loading, and avoiding network/DB access.
    """
    env = os.environ.copy()
    env.pop("GROQ_API_KEY", None)
    env["JWT_SECRET_KEY"] = "mock_secret_for_isolated_test"
    env["APP_ENV"] = "development"
    env["ALLOWED_ORIGINS"] = "http://localhost:3000"

    # Subprocess script: patches dotenv.load_dotenv so it does not load local .env,
    # then verifies app.main imports cleanly without GroqError or table creation.
    code = (
        "import sys\n"
        "from unittest.mock import patch\n"
        "with patch('dotenv.load_dotenv'):\n"
        "    import app.main\n"
        "    assert app.main.app is not None\n"
        "    print('APP_MAIN_IMPORT_SUCCESS')\n"
    )

    result = subprocess.run(
        [sys.executable, "-c", code],
        env=env,
        capture_output=True,
        text=True,
        check=False
    )

    assert result.returncode == 0, f"Subprocess failed with stderr: {result.stderr}"
    assert "APP_MAIN_IMPORT_SUCCESS" in result.stdout


def test_get_groq_client_missing_key_raises_503(monkeypatch):
    """
    Verify get_groq_client raises HTTPException 503 when GROQ_API_KEY is not set.
    """
    monkeypatch.delenv("GROQ_API_KEY", raising=False)

    with pytest.raises(HTTPException) as exc_info:
        get_groq_client()

    assert exc_info.value.status_code == 503
    assert "AI features are currently unavailable" in exc_info.value.detail
    assert "GROQ_API_KEY" in exc_info.value.detail


@pytest.mark.parametrize("blank_key", ["", "   ", "\t\n  "])
def test_get_groq_client_whitespace_key_raises_503(monkeypatch, blank_key):
    """
    Verify get_groq_client raises HTTPException 503 when GROQ_API_KEY is blank/whitespace.
    """
    monkeypatch.setenv("GROQ_API_KEY", blank_key)

    with pytest.raises(HTTPException) as exc_info:
        get_groq_client()

    assert exc_info.value.status_code == 503
    assert "AI features are currently unavailable" in exc_info.value.detail


def test_get_groq_client_constructs_with_dummy_key_no_network(monkeypatch):
    """
    Verify get_groq_client constructs Groq instance without making network calls
    when a valid dummy key is provided.
    """
    dummy_key = "gsk_test_dummy_key_1234567890abcdef"
    monkeypatch.setenv("GROQ_API_KEY", dummy_key)

    client = get_groq_client()
    assert isinstance(client, Groq)
    assert client.api_key == dummy_key


def test_ai_dependent_route_returns_503_when_groq_key_absent(monkeypatch):
    """
    Verify that an AI-dependent route (GET /tests/generate/{category}) returns
    HTTP 503 Service Unavailable when GROQ_API_KEY is absent.
    Uses mocked database and auth to avoid real database or network access.
    """
    monkeypatch.delenv("GROQ_API_KEY", raising=False)

    mock_db = MagicMock()
    # No existing session, no existing aptitude questions in DB -> forces AI generation path
    mock_db.query.return_value.filter.return_value.first.return_value = None
    mock_db.query.return_value.filter.return_value.all.return_value = []

    def override_get_db():
        yield mock_db

    def override_get_student():
        student_user = models.User(id=99, role="student")
        student_user.roll_number = "23CSD9999"
        return student_user

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_student] = override_get_student

    try:
        test_client = TestClient(app)
        response = test_client.get("/tests/generate/Python?limit=1")
        assert response.status_code == 503
        data = response.json()
        assert "AI features are currently unavailable" in data["detail"]
    finally:
        app.dependency_overrides.pop(get_db, None)
        app.dependency_overrides.pop(get_current_student, None)


def test_skill_gap_route_returns_503_when_groq_key_absent(monkeypatch):
    """
    Verify that GET /jobs/{job_id}/analyze-gap/{roll_number} returns HTTP 503
    when GROQ_API_KEY is absent.
    """
    monkeypatch.delenv("GROQ_API_KEY", raising=False)

    mock_db = MagicMock()
    mock_job = models.JobDrive(
        id=1,
        company_name="Acme Corp",
        role="Backend Engineer",
        jd_text="Python FastAPI SQL",
        cgpa_cutoff=7.0,
        is_active=True
    )
    mock_db.query.return_value.filter.return_value.first.return_value = mock_job

    def override_get_db():
        yield mock_db

    def override_get_user():
        user = models.User(id=1, role="tnp_admin")
        return user

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_user] = override_get_user

    try:
        with patch("app.routers.jobs.perform_skill_gap_analysis", return_value={
            "match_percentage": 50.0,
            "matched_skills": ["Python"],
            "missing_skills": ["SQL"]
        }):
            test_client = TestClient(app)
            response = test_client.get("/jobs/1/analyze-gap/23CSD1001")
            assert response.status_code == 503
            assert "AI features are currently unavailable" in response.json()["detail"]
    finally:
        app.dependency_overrides.pop(get_db, None)
        app.dependency_overrides.pop(get_current_user, None)


def test_mocked_groq_client_remains_compatible(monkeypatch):
    """
    Verify that when Groq client methods are mocked (as in existing test suite),
    AI generation routes proceed normally without attempting real Groq calls.
    """
    monkeypatch.setenv("GROQ_API_KEY", "dummy_key_for_test")

    mock_db = MagicMock()
    mock_db.query.return_value.filter.return_value.first.return_value = None
    mock_q = MagicMock(
        id=101,
        question_text="Sample Q?",
        option_a="A",
        option_b="B",
        option_c="C",
        option_d="D",
        correct_option="A"
    )
    mock_db.query.return_value.filter.return_value.all.side_effect = [[], [mock_q]]
    mock_db.refresh.side_effect = lambda obj: setattr(obj, "id", uuid.uuid4()) if hasattr(obj, "student_roll_number") else None

    def override_get_db():
        yield mock_db

    def override_get_student():
        student_user = models.User(id=99, role="student")
        student_user.roll_number = "23CSD9999"
        return student_user

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_student] = override_get_student

    mock_response = MagicMock()
    mock_response.choices = [MagicMock()]
    mock_response.choices[0].message.content = json.dumps({
        "questions": [{
            "question_text": "Sample Q?",
            "option_a": "A",
            "option_b": "B",
            "option_c": "C",
            "option_d": "D",
            "correct_option": "A"
        }]
    })

    with patch("app.routers.tests.client.models.list") as mock_models, \
         patch("app.routers.tests.client.chat.completions.create") as mock_chat:
        mock_model = MagicMock(id="llama3-8b-8192")
        mock_models.return_value = MagicMock(data=[mock_model])
        mock_chat.return_value = mock_response

        try:
            test_client = TestClient(app)
            response = test_client.get("/tests/generate/Python?limit=1")
            assert response.status_code == 200
            data = response.json()
            assert data["category"] == "Python"
            assert len(data["questions"]) == 1
            assert data["questions"][0]["question_text"] == "Sample Q?"
            assert mock_models.called
            assert mock_chat.called
        finally:
            app.dependency_overrides.pop(get_db, None)
            app.dependency_overrides.pop(get_current_student, None)
