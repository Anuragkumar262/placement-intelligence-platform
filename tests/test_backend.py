import pytest
from fastapi.testclient import TestClient
from unittest.mock import MagicMock
from app.main import app
from app.oauth2 import get_current_student, get_current_tnp_admin
from app import models
from app.database import get_db
import os
from datetime import datetime, timezone

# SAFETY CHECK: Refuse to run if TEST_DATABASE_URL is not set to an explicit safe DB.
# Because we are doing purely isolated mocked tests here, we assert that we DO NOT use the real DB.
# Let's override get_db entirely to guarantee safety.

def override_get_current_tnp():
    return models.User(id=2, role="tnp_admin")

def override_get_current_student():
    u = models.User(id=1, role="student")
    u.roll_number = "23CSD1002"
    return u

# Mock the database session
mock_session = MagicMock()

def override_get_db():
    try:
        yield mock_session
    finally:
        pass

app.dependency_overrides[get_current_student] = override_get_current_student
app.dependency_overrides[get_current_tnp_admin] = override_get_current_tnp
app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

def test_safety_check():
    # Ensure DATABASE_URL is not being accidentally hit by checking the mock
    assert app.dependency_overrides[get_db] == override_get_db

def test_selected_to_placed():
    # Setup mock application
    mock_app = models.Application(
        id=1,
        student_roll_number="23CSD1002",
        job_id=999,
        status="Selected"
    )

    mock_session.query.return_value.filter.return_value.first.return_value = mock_app

    res = client.put("/tnp/applications/1/status", json={"status": "Placed"})

    assert res.status_code == 200
    assert mock_app.status == "Placed"
    assert mock_session.commit.called

def test_placed_to_rejected():
    mock_app = models.Application(
        id=1,
        student_roll_number="23CSD1002",
        job_id=999,
        status="Placed"
    )

    mock_session.query.return_value.filter.return_value.first.return_value = mock_app

    res = client.put("/tnp/applications/1/status", json={"status": "Rejected"})

    assert res.status_code == 200
    assert mock_app.status == "Rejected"
    assert mock_session.commit.called

def test_invalid_transition():
    mock_app = models.Application(
        id=1,
        student_roll_number="23CSD1002",
        job_id=999,
        status="Placed"
    )

    mock_session.query.return_value.filter.return_value.first.return_value = mock_app

    res = client.put("/tnp/applications/1/status", json={"status": "Interview"})

    assert res.status_code == 400
    assert "Invalid transition" in res.json()["detail"]

def test_unauthorized_student_access():
    # Clear TNP override temporarily
    app.dependency_overrides.pop(get_current_tnp_admin, None)

    # Wait, the endpoint expects TNP admin. If we pass student token, it should fail auth.
    # Since we use dependency override, we can just not override TNP, meaning it will use real auth and fail.
    res = client.put("/tnp/applications/1/status", json={"status": "Placed"})

    assert res.status_code == 401

    # Restore override
    app.dependency_overrides[get_current_tnp_admin] = override_get_current_tnp


import json
from unittest.mock import patch

def test_generate_ai_test_success():

    mock_session.query.return_value.filter.return_value.first.return_value = None
    mock_q = MagicMock(); mock_q.id = 1; mock_q.question_text = "Q1?"; mock_q.option_a = "A"; mock_q.option_b = "B"; mock_q.option_c = "C"; mock_q.option_d = "D"; mock_q.correct_option = "A"; mock_session.query.return_value.filter.return_value.all.side_effect = [[], [mock_q]]
    import uuid
    mock_session.refresh.side_effect = lambda obj: setattr(obj, "id", uuid.uuid4()) if hasattr(obj, "student_roll_number") else None
    # Setup mock Groq response
    mock_response = MagicMock()
    mock_response.choices = [MagicMock()]
    mock_response.choices[0].message.content = json.dumps({
        "questions": [
            {
                "question_text": "Q1?",
                "option_a": "A",
                "option_b": "B",
                "option_c": "C",
                "option_d": "D",
                "correct_option": "A"
            }
        ]
    })

    with patch("app.routers.tests.client.models.list") as mock_models, \
         patch("app.routers.tests.client.chat.completions.create") as mock_chat:

        # Mock active models
        mock_model = MagicMock()
        mock_model.id = "llama3-8b-8192"
        mock_models_obj = MagicMock()
        mock_models_obj.data = [mock_model]
        mock_models.return_value = mock_models_obj

        mock_chat.return_value = mock_response

        # Test endpoint
        app.dependency_overrides[get_current_student] = override_get_current_student
        client = TestClient(app)

        response = client.get("/tests/generate/Python?limit=1")
        assert response.status_code == 200
        data = response.json()

        assert "session_id" in data
        assert data["category"] == "Python"
        assert len(data["questions"]) == 1
        assert data["questions"][0]["question_text"] == "Q1?"

def test_generate_ai_test_malformed_json():

    mock_session.query.return_value.filter.return_value.first.return_value = None
    mock_q = MagicMock(); mock_q.id = 1; mock_q.question_text = "Q1?"; mock_q.option_a = "A"; mock_q.option_b = "B"; mock_q.option_c = "C"; mock_q.option_d = "D"; mock_q.correct_option = "A"; mock_session.query.return_value.filter.return_value.all.side_effect = [[], [mock_q]]
    # Setup malformed mock Groq response (missing correct_option)
    mock_response = MagicMock()
    mock_response.choices = [MagicMock()]
    mock_response.choices[0].message.content = json.dumps({
        "questions": [
            {
                "question_text": "Q1?",
                "option_a": "A"
                # Missing fields
            }
        ]
    })

    with patch("app.routers.tests.client.models.list") as mock_models, \
         patch("app.routers.tests.client.chat.completions.create") as mock_chat:

        mock_model = MagicMock()
        mock_model.id = "llama3-8b-8192"
        mock_models_obj = MagicMock()
        mock_models_obj.data = [mock_model]
        mock_models.return_value = mock_models_obj

        mock_chat.return_value = mock_response

        app.dependency_overrides[get_current_student] = override_get_current_student
        client = TestClient(app)

        response = client.get("/tests/generate/Python?limit=1")
        assert response.status_code == 500
        assert "Unable to generate assessment at this time" in response.json()["detail"]



def test_generate_ai_test_db_commit_failure_generate():
    from app.routers.tests import generate_ai_test
    from fastapi import HTTPException
    from unittest.mock import patch, MagicMock
    import json

    fresh_mock_session = MagicMock()
    fresh_mock_session.query.return_value.filter.return_value.first.return_value = None
    fresh_mock_session.query.return_value.filter.return_value.all.return_value = []

    def mock_commit_error():
        raise Exception("DB error on generate")

    # Fail on first commit
    fresh_mock_session.commit.side_effect = mock_commit_error

    mock_response = MagicMock()
    mock_response.choices = [MagicMock()]
    mock_response.choices[0].message.content = json.dumps({
        "questions": [
            {
                "question_text": "Q1?",
                "option_a": "A",
                "option_b": "B",
                "option_c": "C",
                "option_d": "D",
                "correct_option": "A"
            }
        ]
    })

    with patch("app.routers.tests.client.models.list") as mock_models, \
         patch("app.routers.tests.client.chat.completions.create") as mock_chat:

        mock_model = MagicMock()
        mock_model.id = "llama3-8b-8192"
        mock_models_obj = MagicMock()
        mock_models_obj.data = [mock_model]
        mock_models.return_value = mock_models_obj
        mock_chat.return_value = mock_response

        try:
            generate_ai_test(
                category="Python",
                limit=1,
                db=fresh_mock_session,
                current_user=override_get_current_student()
            )
            assert False, "Expected HTTPException"
        except HTTPException as e:
            assert e.status_code == 500
            assert "Unable to generate assessment at this time" in e.detail

        # First commit fails
        assert fresh_mock_session.commit.call_count == 1
        fresh_mock_session.rollback.assert_called_once()


def test_generate_ai_test_db_commit_failure_session():
    from app.routers.tests import generate_ai_test
    from fastapi import HTTPException
    from unittest.mock import patch, MagicMock
    import json

    fresh_mock_session = MagicMock()
    fresh_mock_session.query.return_value.filter.return_value.first.return_value = None
    fresh_mock_session.query.return_value.filter.return_value.all.return_value = []

    # Let the first commit succeed, but the second fail
    fresh_mock_session.commit.side_effect = [None, Exception("DB error on session")]

    mock_response = MagicMock()
    mock_response.choices = [MagicMock()]
    mock_response.choices[0].message.content = json.dumps({
        "questions": [
            {
                "question_text": "Q1?",
                "option_a": "A",
                "option_b": "B",
                "option_c": "C",
                "option_d": "D",
                "correct_option": "A"
            }
        ]
    })

    with patch("app.routers.tests.client.models.list") as mock_models, \
         patch("app.routers.tests.client.chat.completions.create") as mock_chat:

        mock_model = MagicMock()
        mock_model.id = "llama3-8b-8192"
        mock_models_obj = MagicMock()
        mock_models_obj.data = [mock_model]
        mock_models.return_value = mock_models_obj
        mock_chat.return_value = mock_response

        try:
            generate_ai_test(
                category="Python",
                limit=1,
                db=fresh_mock_session,
                current_user=override_get_current_student()
            )
            assert False, "Expected HTTPException"
        except HTTPException as e:
            assert e.status_code == 500
            assert "Unable to start assessment at this time" in e.detail

        # Second commit fails
        assert fresh_mock_session.commit.call_count == 2
        fresh_mock_session.rollback.assert_called_once()

def helper_test_ai_generate_error(response_payload):
    from unittest.mock import patch, MagicMock
    import json
    from fastapi.testclient import TestClient
    from app.main import app
    from app.routers.tests import get_current_student

    # Fresh setup to avoid any global mock state interference
    with patch("tests.test_backend.mock_session", new_callable=MagicMock) as fresh_session:
        fresh_session.query.return_value.filter.return_value.first.return_value = None
        fresh_session.query.return_value.filter.return_value.all.side_effect = [[], []]

        def fresh_override_db():
            yield fresh_session

        original_db = app.dependency_overrides.get(get_db)
        original_student = app.dependency_overrides.get(get_current_student)

        try:
            app.dependency_overrides[get_db] = fresh_override_db
            app.dependency_overrides[get_current_student] = override_get_current_student

            mock_response = MagicMock()
            mock_response.choices = [MagicMock()]
            mock_response.choices[0].message.content = json.dumps(response_payload)

            with patch("app.routers.tests.client.models.list") as mock_models, \
                 patch("app.routers.tests.client.chat.completions.create") as mock_chat:

                mock_model = MagicMock()
                mock_model.id = "llama3-8b-8192"
                mock_models_obj = MagicMock()
                mock_models_obj.data = [mock_model]
                mock_models.return_value = mock_models_obj
                mock_chat.return_value = mock_response

                client = TestClient(app)
                response = client.get("/tests/generate/Python?limit=1")

                assert response.status_code == 500
                assert "Unable to generate assessment at this time" in response.json()["detail"]
        finally:
            if original_db:
                app.dependency_overrides[get_db] = original_db
            else:
                app.dependency_overrides.pop(get_db, None)

            if original_student:
                app.dependency_overrides[get_current_student] = original_student
            else:
                app.dependency_overrides.pop(get_current_student, None)

def test_generate_ai_test_empty_list():
    helper_test_ai_generate_error({"questions": []})

def test_generate_ai_test_invalid_correct_option():
    helper_test_ai_generate_error({"questions": [{
        "question_text": "Q1?",
        "option_a": "A",
        "option_b": "B",
        "option_c": "C",
        "option_d": "D",
        "correct_option": "E"
    }]})

def test_generate_ai_test_blank_text():
    helper_test_ai_generate_error({"questions": [{
        "question_text": "   ",
        "option_a": "A",
        "option_b": "B",
        "option_c": "C",
        "option_d": "D",
        "correct_option": "A"
    }]})

def test_generate_ai_test_non_string():
    helper_test_ai_generate_error({"questions": [{
        "question_text": "Q1?",
        "option_a": "A",
        "option_b": "B",
        "option_c": 3,
        "option_d": "D",
        "correct_option": "A"
    }]})

def test_generate_ai_test_option_a_works():
    from unittest.mock import patch, MagicMock
    import json
    import uuid
    from fastapi.testclient import TestClient
    from app.main import app
    from app.routers.tests import get_current_student

    with patch("tests.test_backend.mock_session", new_callable=MagicMock) as fresh_session:
        fresh_session.query.return_value.filter.return_value.first.return_value = None
        mock_q = MagicMock(); mock_q.id = 1; mock_q.question_text = "Q1?"; mock_q.option_a = "A"; mock_q.option_b = "B"; mock_q.option_c = "C"; mock_q.option_d = "D"; mock_q.correct_option = "A"
        fresh_session.query.return_value.filter.return_value.all.side_effect = [[], [mock_q]]
        fresh_session.refresh.side_effect = lambda obj: setattr(obj, "id", uuid.uuid4()) if hasattr(obj, "student_roll_number") else None

        def fresh_override_db():
            yield fresh_session

        original_db = app.dependency_overrides.get(get_db)
        original_student = app.dependency_overrides.get(get_current_student)

        try:
            app.dependency_overrides[get_db] = fresh_override_db
            app.dependency_overrides[get_current_student] = override_get_current_student

            mock_response = MagicMock()
            mock_response.choices = [MagicMock()]
            mock_response.choices[0].message.content = json.dumps({
                "questions": [
                    {
                        "question_text": "Q1?",
                        "option_a": "A",
                        "option_b": "B",
                        "option_c": "C",
                        "option_d": "D",
                        "correct_option": "Option A"
                    }
                ]
            })

            with patch("app.routers.tests.client.models.list") as mock_models, \
                 patch("app.routers.tests.client.chat.completions.create") as mock_chat:

                mock_model = MagicMock()
                mock_model.id = "llama3-8b-8192"
                mock_models_obj = MagicMock()
                mock_models_obj.data = [mock_model]
                mock_models.return_value = mock_models_obj
                mock_chat.return_value = mock_response

                client = TestClient(app)
                response = client.get("/tests/generate/Python?limit=1")

                assert response.status_code == 200
                data = response.json()
                assert len(data["questions"]) == 1
        finally:
            if original_db:
                app.dependency_overrides[get_db] = original_db
            else:
                app.dependency_overrides.pop(get_db, None)

            if original_student:
                app.dependency_overrides[get_current_student] = original_student
            else:
                app.dependency_overrides.pop(get_current_student, None)

def test_generate_ai_test_garbage_correct_option():
    helper_test_ai_generate_error({"questions": [{
        "question_text": "Q1?",
        "option_a": "A",
        "option_b": "B",
        "option_c": "C",
        "option_d": "D",
        "correct_option": "garbage A"
    }]})
