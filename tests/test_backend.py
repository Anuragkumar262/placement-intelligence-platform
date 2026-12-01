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

# ============================================================================
# TNP ACCOUNT LINKING TESTS
# ============================================================================

from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException, status

def mock_db_for_link(tnp=None, roll_prof=None, user=None, user_prof=None, commit_side_effect=None):
    session = MagicMock()

    prof_query = MagicMock()
    prof_query.filter.return_value.first.side_effect = [roll_prof, user_prof]

    tnp_query = MagicMock()
    tnp_query.filter.return_value.first.return_value = tnp

    user_query = MagicMock()
    user_query.filter.return_value.first.return_value = user

    def query_router(model):
        if model == models.TnPMasterData:
            return tnp_query
        elif model == models.StudentProfile:
            return prof_query
        elif model == models.User:
            return user_query
        return MagicMock()

    session.query.side_effect = query_router
    if commit_side_effect:
        session.commit.side_effect = commit_side_effect
    return session

def run_link_test(mock_db, roll_number="23CSD1001", email="student@test.com"):
    def link_override_db():
        yield mock_db

    original_db = app.dependency_overrides.get(get_db)
    try:
        app.dependency_overrides[get_db] = link_override_db
        return client.post(f"/tnp/students/{roll_number}/link-user", json={"email": email})
    finally:
        if original_db:
            app.dependency_overrides[get_db] = original_db
        else:
            app.dependency_overrides.pop(get_db, None)

def test_link_student_unauthenticated():
    original_tnp = app.dependency_overrides.get(get_current_tnp_admin)
    try:
        app.dependency_overrides.pop(get_current_tnp_admin, None)
        res = client.post("/tnp/students/23CSD1001/link-user", json={"email": "student@test.com"})
        assert res.status_code == 401
    finally:
        if original_tnp:
            app.dependency_overrides[get_current_tnp_admin] = original_tnp

def test_link_student_student_role_forbidden():
    original_tnp = app.dependency_overrides.get(get_current_tnp_admin)
    try:
        def student_caller():
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized")
        app.dependency_overrides[get_current_tnp_admin] = student_caller
        res = client.post("/tnp/students/23CSD1001/link-user", json={"email": "student@test.com"})
        assert res.status_code == 403
    finally:
        if original_tnp:
            app.dependency_overrides[get_current_tnp_admin] = original_tnp

def test_link_student_missing_roll_number():
    mock_db = mock_db_for_link(tnp=None)
    res = run_link_test(mock_db, roll_number="UNKNOWN_ROLL")
    assert res.status_code == 404
    assert "Roll number not found" in res.json()["detail"]

def test_link_student_already_claimed_roll_number():
    tnp_record = models.TnPMasterData(roll_number="23CSD1001", official_name="Alice", official_cgpa=8.5, branch="CSE")
    existing_prof = models.StudentProfile(id=1, roll_number="23CSD1001", user_id=99)
    mock_db = mock_db_for_link(tnp=tnp_record, roll_prof=existing_prof)
    res = run_link_test(mock_db, roll_number="23CSD1001")
    assert res.status_code == 409
    assert "roll number is already linked" in res.json()["detail"]

def test_link_student_missing_user():
    tnp_record = models.TnPMasterData(roll_number="23CSD1001", official_name="Alice", official_cgpa=8.5, branch="CSE")
    mock_db = mock_db_for_link(tnp=tnp_record, roll_prof=None, user=None)
    res = run_link_test(mock_db, roll_number="23CSD1001", email="missing@test.com")
    assert res.status_code == 404
    assert "Registered student user account not found" in res.json()["detail"]

def test_link_student_non_student_target():
    tnp_record = models.TnPMasterData(roll_number="23CSD1001", official_name="Alice", official_cgpa=8.5, branch="CSE")
    staff_user = models.User(id=3, email="admin@test.com", role="tnp")
    mock_db = mock_db_for_link(tnp=tnp_record, roll_prof=None, user=staff_user)
    res = run_link_test(mock_db, roll_number="23CSD1001", email="admin@test.com")
    assert res.status_code == 400
    assert "Target user does not have the student role" in res.json()["detail"]

def test_link_student_already_linked_user():
    tnp_record = models.TnPMasterData(roll_number="23CSD1001", official_name="Alice", official_cgpa=8.5, branch="CSE")
    student_user = models.User(id=5, email="student@test.com", role="student")
    user_existing_prof = models.StudentProfile(id=2, roll_number="23CSD1002", user_id=5)
    mock_db = mock_db_for_link(tnp=tnp_record, roll_prof=None, user=student_user, user_prof=user_existing_prof)
    res = run_link_test(mock_db, roll_number="23CSD1001", email="student@test.com")
    assert res.status_code == 409
    assert "student user is already linked to a roll number" in res.json()["detail"]

def test_link_student_success():
    tnp_record = models.TnPMasterData(roll_number="23CSD1001", official_name="Alice", official_cgpa=8.5, branch="CSE")
    student_user = models.User(id=5, email="student@test.com", role="student")
    mock_db = mock_db_for_link(tnp=tnp_record, roll_prof=None, user=student_user, user_prof=None)
    res = run_link_test(mock_db, roll_number="23CSD1001", email="student@test.com")
    assert res.status_code == 200
    data = res.json()
    assert data["roll_number"] == "23CSD1001"
    assert data["user_id"] == 5
    assert data["email"] == "student@test.com"
    assert data["message"] == "Student account linked successfully."
    assert mock_db.commit.called
    assert not mock_db.refresh.called
    added_obj = mock_db.add.call_args[0][0]
    assert isinstance(added_obj, models.StudentProfile)
    assert added_obj.user_id == 5
    assert added_obj.roll_number == "23CSD1001"
    assert added_obj.is_verified is False

def test_link_student_simulated_uniqueness_conflict():
    tnp_record = models.TnPMasterData(roll_number="23CSD1001", official_name="Alice", official_cgpa=8.5, branch="CSE")
    student_user = models.User(id=5, email="student@test.com", role="student")
    integ_err = IntegrityError("statement", "params", "duplicate key")
    mock_db = mock_db_for_link(tnp=tnp_record, roll_prof=None, user=student_user, user_prof=None, commit_side_effect=integ_err)
    res = run_link_test(mock_db, roll_number="23CSD1001", email="student@test.com")
    assert res.status_code == 409
    assert "Concurrent linking conflict" in res.json()["detail"]
    assert mock_db.rollback.called

def test_link_student_unexpected_db_error():
    tnp_record = models.TnPMasterData(roll_number="23CSD1001", official_name="Alice", official_cgpa=8.5, branch="CSE")
    student_user = models.User(id=5, email="student@test.com", role="student")
    mock_db = mock_db_for_link(tnp=tnp_record, roll_prof=None, user=student_user, user_prof=None, commit_side_effect=Exception("Database failure"))
    res = run_link_test(mock_db, roll_number="23CSD1001", email="student@test.com")
    assert res.status_code == 500
    assert "Unable to complete account linking" in res.json()["detail"]
    assert mock_db.rollback.called

# ============================================================================
# STUDENT RESUME PARSING TESTS (PHASE 2A)
# ============================================================================

def run_parse_resume_test(db_session, student_user, roll_number="23CSD1001", file_tuple=("resume.pdf", b"%PDF-1.4 dummy", "application/pdf")):
    def override_db():
        yield db_session

    def override_student():
        return student_user

    original_db = app.dependency_overrides.get(get_db)
    original_student = app.dependency_overrides.get(get_current_student)

    try:
        app.dependency_overrides[get_db] = override_db
        app.dependency_overrides[get_current_student] = override_student
        return client.post(
            "/student/parse-resume",
            data={"roll_number": roll_number},
            files={"file": file_tuple}
        )
    finally:
        if original_db:
            app.dependency_overrides[get_db] = original_db
        else:
            app.dependency_overrides.pop(get_db, None)

        if original_student:
            app.dependency_overrides[get_current_student] = original_student
        else:
            app.dependency_overrides.pop(get_current_student, None)

def test_parse_resume_unlinked_user_rejected():
    mock_db = MagicMock()
    unlinked_user = models.User(id=1, role="student")
    unlinked_user.roll_number = None

    with patch("app.routers.student.fitz.open") as mock_fitz, \
         patch("app.routers.student.client.chat.completions.create") as mock_groq:
        res = run_parse_resume_test(mock_db, unlinked_user, roll_number="23CSD1001")
        assert res.status_code == 403
        assert "Not authorized" in res.json()["detail"]
        mock_fitz.assert_not_called()
        mock_groq.assert_not_called()

def test_parse_resume_linked_user_submitting_other_roll_number_rejected():
    mock_db = MagicMock()
    linked_user = models.User(id=1, role="student")
    linked_user.roll_number = "23CSD1001"

    with patch("app.routers.student.fitz.open") as mock_fitz, \
         patch("app.routers.student.client.chat.completions.create") as mock_groq:
        res = run_parse_resume_test(mock_db, linked_user, roll_number="23CSD1002")
        assert res.status_code == 403
        assert "Not authorized" in res.json()["detail"]
        mock_fitz.assert_not_called()
        mock_groq.assert_not_called()

def test_parse_resume_missing_profile_rejected():
    mock_db = MagicMock()
    mock_db.query.return_value.filter.return_value.first.return_value = None
    linked_user = models.User(id=1, role="student")
    linked_user.roll_number = "23CSD1001"

    with patch("app.routers.student.fitz.open") as mock_fitz, \
         patch("app.routers.student.client.chat.completions.create") as mock_groq:
        res = run_parse_resume_test(mock_db, linked_user, roll_number="23CSD1001")
        assert res.status_code == 403
        assert "Student profile not linked" in res.json()["detail"]
        mock_fitz.assert_not_called()
        mock_groq.assert_not_called()

def test_parse_resume_foreign_profile_rejected_no_overwrite():
    mock_db = MagicMock()
    foreign_profile = models.StudentProfile(id=10, user_id=1, roll_number="23CSD9999", is_verified=False)
    mock_db.query.return_value.filter.return_value.first.return_value = foreign_profile
    linked_user = models.User(id=1, role="student")
    linked_user.roll_number = "23CSD1001"

    with patch("app.routers.student.fitz.open") as mock_fitz, \
         patch("app.routers.student.client.chat.completions.create") as mock_groq:
        res = run_parse_resume_test(mock_db, linked_user, roll_number="23CSD1001")
        assert res.status_code == 403
        assert "Student profile not linked or roll number mismatch" in res.json()["detail"]
        mock_fitz.assert_not_called()
        mock_groq.assert_not_called()
        mock_db.commit.assert_not_called()

def test_parse_resume_linked_user_authorized_flow_no_new_profile_created():
    mock_db = MagicMock()
    linked_user = models.User(id=1, role="student")
    linked_user.roll_number = "23CSD1001"

    existing_profile = models.StudentProfile(id=10, user_id=1, roll_number="23CSD1001", resume_text="old text", is_verified=False)
    tnp_record = models.TnPMasterData(roll_number="23CSD1001", official_name="Alice", official_cgpa=8.5, branch="CSE")

    def query_router(model):
        q = MagicMock()
        if model == models.StudentProfile:
            q.filter.return_value.first.return_value = existing_profile
        elif model == models.TnPMasterData:
            q.filter.return_value.first.return_value = tnp_record
        return q

    mock_db.query.side_effect = query_router

    mock_page = MagicMock()
    mock_page.get_text.return_value = "Extracted resume content with Python CGPA 8.5"
    mock_doc = MagicMock()
    mock_doc.__len__.return_value = 1
    mock_doc.load_page.return_value = mock_page

    mock_model = MagicMock()
    mock_model.id = "llama3-8b-8192"
    mock_models_obj = MagicMock(data=[mock_model])

    mock_completion = MagicMock()
    mock_completion.choices = [MagicMock()]
    mock_completion.choices[0].message.content = json.dumps({
        "skills": ["Python", "SQL"],
        "projects": ["Web App"],
        "cgpa": 8.5
    })

    with patch("app.routers.student.fitz.open", return_value=mock_doc), \
         patch("app.routers.student.client.models.list", return_value=mock_models_obj), \
         patch("app.routers.student.client.chat.completions.create", return_value=mock_completion), \
         patch("app.routers.student.normalize_skills", return_value=(["Python", "SQL"], [])), \
         patch("app.routers.student.map_student_skills"):

        res = run_parse_resume_test(mock_db, linked_user, roll_number="23CSD1001")
        assert res.status_code == 200
        data = res.json()
        assert data["status"] == "success"
        assert data["is_verified"] is True
        assert existing_profile.is_verified is True
        assert "Extracted resume content" in existing_profile.resume_text
        assert mock_db.commit.called
        # Verify NO new profile was added via db.add
        added_profiles = [call[0][0] for call in mock_db.add.call_args_list if isinstance(call[0][0], models.StudentProfile)]
        assert len(added_profiles) == 0

# ============================================================================
# TNP ACCOUNT LINK PREVIEW TESTS (PHASE 2B)
# ============================================================================

def run_link_preview_test(mock_db, roll_number="23CSD1001", email="student@test.com"):
    def link_override_db():
        yield mock_db

    original_db = app.dependency_overrides.get(get_db)
    try:
        app.dependency_overrides[get_db] = link_override_db
        return client.get(f"/tnp/students/{roll_number}/link-preview", params={"email": email})
    finally:
        if original_db:
            app.dependency_overrides[get_db] = original_db
        else:
            app.dependency_overrides.pop(get_db, None)

def test_link_preview_unauthenticated():
    original_tnp = app.dependency_overrides.get(get_current_tnp_admin)
    try:
        app.dependency_overrides.pop(get_current_tnp_admin, None)
        res = client.get("/tnp/students/23CSD1001/link-preview", params={"email": "student@test.com"})
        assert res.status_code == 401
    finally:
        if original_tnp:
            app.dependency_overrides[get_current_tnp_admin] = original_tnp

def test_link_preview_student_role_forbidden():
    original_tnp = app.dependency_overrides.get(get_current_tnp_admin)
    try:
        def student_caller():
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized")
        app.dependency_overrides[get_current_tnp_admin] = student_caller
        res = client.get("/tnp/students/23CSD1001/link-preview", params={"email": "student@test.com"})
        assert res.status_code == 403
    finally:
        if original_tnp:
            app.dependency_overrides[get_current_tnp_admin] = original_tnp

def test_link_preview_missing_roll_number():
    mock_db = mock_db_for_link(tnp=None)
    res = run_link_preview_test(mock_db, roll_number="UNKNOWN_ROLL")
    assert res.status_code == 404
    assert "Roll number not found" in res.json()["detail"]

def test_link_preview_already_claimed_roll_number():
    tnp_record = models.TnPMasterData(roll_number="23CSD1001", official_name="Alice", official_cgpa=8.5, branch="CSE")
    existing_prof = models.StudentProfile(id=1, roll_number="23CSD1001", user_id=99)
    mock_db = mock_db_for_link(tnp=tnp_record, roll_prof=existing_prof)
    res = run_link_preview_test(mock_db, roll_number="23CSD1001")
    assert res.status_code == 409
    assert "roll number is already linked" in res.json()["detail"]

def test_link_preview_missing_user():
    tnp_record = models.TnPMasterData(roll_number="23CSD1001", official_name="Alice", official_cgpa=8.5, branch="CSE")
    mock_db = mock_db_for_link(tnp=tnp_record, roll_prof=None, user=None)
    res = run_link_preview_test(mock_db, roll_number="23CSD1001", email="missing@test.com")
    assert res.status_code == 404
    assert "Registered student user account not found" in res.json()["detail"]

def test_link_preview_non_student_target():
    tnp_record = models.TnPMasterData(roll_number="23CSD1001", official_name="Alice", official_cgpa=8.5, branch="CSE")
    staff_user = models.User(id=3, email="admin@test.com", role="tnp")
    mock_db = mock_db_for_link(tnp=tnp_record, roll_prof=None, user=staff_user)
    res = run_link_preview_test(mock_db, roll_number="23CSD1001", email="admin@test.com")
    assert res.status_code == 400
    assert "Target user does not have the student role" in res.json()["detail"]

def test_link_preview_already_linked_user():
    tnp_record = models.TnPMasterData(roll_number="23CSD1001", official_name="Alice", official_cgpa=8.5, branch="CSE")
    student_user = models.User(id=5, email="student@test.com", role="student")
    user_existing_prof = models.StudentProfile(id=2, roll_number="23CSD1002", user_id=5)
    mock_db = mock_db_for_link(tnp=tnp_record, roll_prof=None, user=student_user, user_prof=user_existing_prof)
    res = run_link_preview_test(mock_db, roll_number="23CSD1001", email="student@test.com")
    assert res.status_code == 409
    assert "student user is already linked to a roll number" in res.json()["detail"]

def test_link_preview_success_no_mutations_or_commits():
    tnp_record = models.TnPMasterData(roll_number="23CSD1001", official_name="Alice Smith", official_cgpa=8.5, branch="CSE")
    student_user = models.User(id=5, email="student@test.com", role="student")
    mock_db = mock_db_for_link(tnp=tnp_record, roll_prof=None, user=student_user, user_prof=None)

    res = run_link_preview_test(mock_db, roll_number="23CSD1001", email="student@test.com")
    assert res.status_code == 200
    data = res.json()
    assert data["roll_number"] == "23CSD1001"
    assert data["official_name"] == "Alice Smith"
    assert data["user_id"] == 5
    assert data["email"] == "student@test.com"

    # Proof that preview NEVER calls add, commit, flush, or rollback
    mock_db.add.assert_not_called()
    mock_db.commit.assert_not_called()
    mock_db.flush.assert_not_called()
    mock_db.rollback.assert_not_called()

def test_link_preview_success_null_official_name():
    tnp_record = models.TnPMasterData(roll_number="23CSD1001", official_name=None, official_cgpa=8.5, branch="CSE")
    student_user = models.User(id=5, email="student@test.com", role="student")
    mock_db = mock_db_for_link(tnp=tnp_record, roll_prof=None, user=student_user, user_prof=None)

    res = run_link_preview_test(mock_db, roll_number="23CSD1001", email="student@test.com")
    assert res.status_code == 200
    data = res.json()
    assert data["roll_number"] == "23CSD1001"
    assert data["official_name"] is None
    assert data["user_id"] == 5
    assert data["email"] == "student@test.com"

    mock_db.add.assert_not_called()
    mock_db.commit.assert_not_called()
    mock_db.flush.assert_not_called()
    mock_db.rollback.assert_not_called()

# ============================================================================
# TNP STUDENT ACCOUNT-LINK STATUS (is_linked) TESTS
# ============================================================================

def mock_db_for_student_details(tnp=None, profile=None, user=None):
    session = MagicMock()

    tnp_query = MagicMock()
    tnp_query.filter.return_value.first.return_value = tnp

    prof_query = MagicMock()
    prof_query.filter.return_value.first.return_value = profile

    user_query = MagicMock()
    user_query.filter.return_value.first.return_value = user

    def query_router(*entities):
        model = entities[0] if entities else None
        if model is models.TnPMasterData:
            return tnp_query
        elif model is models.StudentProfile:
            return prof_query
        elif model is models.User:
            return user_query
        q = MagicMock()
        q.all.return_value = []
        q.filter.return_value.all.return_value = []
        q.filter.return_value.order_by.return_value.all.return_value = []
        q.join.return_value.filter.return_value.all.return_value = []
        q.join.return_value.filter.return_value.order_by.return_value.all.return_value = []
        return q

    session.query.side_effect = query_router
    return session

def mock_db_for_dashboard(students=None, profiles=None, users=None):
    session = MagicMock()

    students_list = students or []
    profiles_list = profiles or []
    users_list = users or []

    tnp_query = MagicMock()
    tnp_query.all.return_value = students_list

    prof_query = MagicMock()
    prof_query.all.return_value = profiles_list

    user_query = MagicMock()
    user_query.filter.return_value.all.return_value = users_list

    def query_router(*entities):
        model = entities[0] if entities else None
        if model is models.TnPMasterData:
            return tnp_query
        elif model is models.StudentProfile:
            return prof_query
        elif model is models.User:
            return user_query
        q = MagicMock()
        q.all.return_value = []
        q.filter.return_value.all.return_value = []
        q.filter.return_value.order_by.return_value.all.return_value = []
        q.join.return_value.filter.return_value.all.return_value = []
        return q

    session.query.side_effect = query_router
    return session

def test_student_detail_unlinked_student_returns_is_linked_false():
    tnp_record = models.TnPMasterData(roll_number="23CSD1001", official_name="Alice", official_cgpa=8.5, branch="CSE")
    mock_db = mock_db_for_student_details(tnp=tnp_record, profile=None, user=None)

    def override_db():
        yield mock_db

    original_db = app.dependency_overrides.get(get_db)
    try:
        app.dependency_overrides[get_db] = override_db
        res = client.get("/tnp/students/23CSD1001")
        assert res.status_code == 200
        data = res.json()
        assert data["roll_number"] == "23CSD1001"
        assert data["is_linked"] is False
        assert data["is_verified"] is False
    finally:
        if original_db:
            app.dependency_overrides[get_db] = original_db
        else:
            app.dependency_overrides.pop(get_db, None)

def test_student_detail_linked_student_returns_is_linked_true():
    tnp_record = models.TnPMasterData(roll_number="23CSD1001", official_name="Alice", official_cgpa=8.5, branch="CSE")
    student_user = models.User(id=5, email="student@test.com", role="student")
    profile = models.StudentProfile(id=1, roll_number="23CSD1001", user_id=5, is_verified=False)
    profile.user = student_user
    mock_db = mock_db_for_student_details(tnp=tnp_record, profile=profile, user=student_user)

    def override_db():
        yield mock_db

    original_db = app.dependency_overrides.get(get_db)
    try:
        app.dependency_overrides[get_db] = override_db
        res = client.get("/tnp/students/23CSD1001")
        assert res.status_code == 200
        data = res.json()
        assert data["roll_number"] == "23CSD1001"
        assert data["is_linked"] is True
        assert data["is_verified"] is False
    finally:
        if original_db:
            app.dependency_overrides[get_db] = original_db
        else:
            app.dependency_overrides.pop(get_db, None)

def test_readiness_dashboard_is_linked_agrees_with_student_detail():
    student_a = models.TnPMasterData(roll_number="23CSD1001", official_name="Alice", official_cgpa=8.5, branch="CSE")
    student_b = models.TnPMasterData(roll_number="23CSD1002", official_name="Bob", official_cgpa=7.5, branch="ECE")

    user_a = models.User(id=5, email="alice@test.com", role="student")
    profile_a = models.StudentProfile(id=1, roll_number="23CSD1001", user_id=5, is_verified=False)
    profile_a.user = user_a

    mock_dashboard_db = mock_db_for_dashboard(
        students=[student_a, student_b],
        profiles=[profile_a],
        users=[user_a]
    )

    def override_db():
        yield mock_dashboard_db

    original_db = app.dependency_overrides.get(get_db)
    try:
        app.dependency_overrides[get_db] = override_db
        dash_res = client.get("/tnp/readiness-dashboard")
        assert dash_res.status_code == 200
        dash_data = dash_res.json()

        all_students_in_cohorts = []
        for cohort in dash_data["cohorts"].values():
            all_students_in_cohorts.extend(cohort["students"])

        dash_student_a = next(s for s in all_students_in_cohorts if s["roll_number"] == "23CSD1001")
        dash_student_b = next(s for s in all_students_in_cohorts if s["roll_number"] == "23CSD1002")

        assert dash_student_a["is_linked"] is True
        assert dash_student_a["verified"] is False

        assert dash_student_b["is_linked"] is False
        assert dash_student_b["verified"] is False
    finally:
        if original_db:
            app.dependency_overrides[get_db] = original_db
        else:
            app.dependency_overrides.pop(get_db, None)

    mock_detail_a_db = mock_db_for_student_details(tnp=student_a, profile=profile_a, user=user_a)
    mock_detail_b_db = mock_db_for_student_details(tnp=student_b, profile=None, user=None)

    def override_detail_a():
        yield mock_detail_a_db

    def override_detail_b():
        yield mock_detail_b_db

    try:
        app.dependency_overrides[get_db] = override_detail_a
        detail_a_res = client.get("/tnp/students/23CSD1001")
        assert detail_a_res.status_code == 200
        assert detail_a_res.json()["is_linked"] is True
        assert detail_a_res.json()["is_linked"] == dash_student_a["is_linked"]

        app.dependency_overrides[get_db] = override_detail_b
        detail_b_res = client.get("/tnp/students/23CSD1002")
        assert detail_b_res.status_code == 200
        assert detail_b_res.json()["is_linked"] is False
        assert detail_b_res.json()["is_linked"] == dash_student_b["is_linked"]
    finally:
        if original_db:
            app.dependency_overrides[get_db] = original_db
        else:
            app.dependency_overrides.pop(get_db, None)

def test_student_endpoints_unauthorized_non_tnp():
    original_tnp = app.dependency_overrides.get(get_current_tnp_admin)
    try:
        app.dependency_overrides.pop(get_current_tnp_admin, None)
        assert client.get("/tnp/students/23CSD1001").status_code == 401
        assert client.get("/tnp/readiness-dashboard").status_code == 401
    finally:
        if original_tnp:
            app.dependency_overrides[get_current_tnp_admin] = original_tnp

def test_student_link_profile_endpoint():
    mock_student = models.User(id=42, email="newstudent@example.com", role="student")
    mock_student.roll_number = None

    profile_obj = models.StudentProfile(id=1, user_id=42, roll_number="21CS999", is_verified=False, skills=[])
    tnp_obj = models.TnPMasterData(roll_number="21CS999", official_name="Test Student", official_cgpa=8.8, branch="CSE")

    orig_student = app.dependency_overrides.get(get_current_student)
    orig_db = app.dependency_overrides.get(get_db)

    test_db = MagicMock()
    # No conflict
    test_db.query.return_value.filter.return_value.first.side_effect = [
        None,         # existing profile for roll
        tnp_obj,      # tnp master data
        profile_obj,  # profile for user
    ]

    try:
        app.dependency_overrides[get_current_student] = lambda: mock_student
        app.dependency_overrides[get_db] = lambda: test_db

        res = client.post("/student/link-profile", json={
            "roll_number": "21CS999",
            "full_name": "Test Student",
            "branch": "CSE",
            "cgpa": 8.8
        })

        assert res.status_code == 200
        data = res.json()
        assert data["roll_number"] == "21CS999"
        assert data["official_name"] == "Test Student"
        assert test_db.commit.called
    finally:
        if orig_student:
            app.dependency_overrides[get_current_student] = orig_student
        else:
            app.dependency_overrides.pop(get_current_student, None)
        if orig_db:
            app.dependency_overrides[get_db] = orig_db
        else:
            app.dependency_overrides.pop(get_db, None)

def test_tnp_verify_student_endpoint():
    profile = models.StudentProfile(id=1, roll_number="21CS999", is_verified=False)
    test_db = MagicMock()
    test_db.query.return_value.filter.return_value.first.return_value = profile

    orig_db = app.dependency_overrides.get(get_db)
    try:
        app.dependency_overrides[get_db] = lambda: test_db

        res = client.put("/tnp/students/21CS999/verify?verified=true")
        assert res.status_code == 200
        assert res.json()["is_verified"] is True
        assert profile.is_verified is True
        assert test_db.commit.called
    finally:
        if orig_db:
            app.dependency_overrides[get_db] = orig_db
        else:
            app.dependency_overrides.pop(get_db, None)
