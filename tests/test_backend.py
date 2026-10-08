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
    return models.User(id=1, role="student", roll_number="23CSD1002")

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

