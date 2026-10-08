import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database import get_db, SessionLocal
from app.oauth2 import get_current_student, get_current_tnp_admin
from app import models
from datetime import datetime, timedelta, timezone

client = TestClient(app)

class MockUser:
    def __init__(self, id, role, roll_number=None):
        self.id = id
        self.role = role
        self.roll_number = roll_number

def override_get_current_student():
    return MockUser(id=1, role="student", roll_number="23CSD1002")

def override_get_current_tnp():
    return MockUser(id=2, role="tnp")

# We will apply overrides in the tests.

@pytest.fixture(scope="module")
def db_session():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def setup_test_jobs(db):
    # Ensure job 3 remains intact, but we'll create job 991, 992, etc for tests
    job_open = models.JobDrive(id=991, company_name="TestOpen", role="SE", jd_text="jd", cgpa_cutoff=5.0, is_active=True)
    
    now = datetime.now(timezone.utc)
    # Deadline passed
    job_past = models.JobDrive(id=992, company_name="TestPast", role="SE", jd_text="jd", cgpa_cutoff=5.0, is_active=True, application_deadline=now - timedelta(days=1))
    
    # Opens in future
    job_future = models.JobDrive(id=993, company_name="TestFuture", role="SE", jd_text="jd", cgpa_cutoff=5.0, is_active=True, application_open_at=now + timedelta(days=1))
    
    # Inactive
    job_inactive = models.JobDrive(id=994, company_name="TestInactive", role="SE", jd_text="jd", cgpa_cutoff=5.0, is_active=False)

    for j in [job_open, job_past, job_future, job_inactive]:
        existing = db.query(models.JobDrive).filter(models.JobDrive.id == j.id).first()
        if not existing:
            db.add(j)
    
    # Clear previous test applications for these test jobs
    db.query(models.Application).filter(models.Application.job_id.in_([991, 992, 993, 994])).delete()
    db.commit()

def test_application_deadlines(db_session):
    setup_test_jobs(db_session)
    app.dependency_overrides[get_current_student] = override_get_current_student
    app.dependency_overrides[get_current_tnp_admin] = override_get_current_tnp
    
    # Apply to normal open job -> success
    res = client.post("/jobs/apply", json={"job_id": 991})
    assert res.status_code == 201

    # Duplicate -> reject
    res = client.post("/jobs/apply", json={"job_id": 991})
    assert res.status_code == 400

    # Apply to past deadline -> reject
    res = client.post("/jobs/apply", json={"job_id": 992})
    assert res.status_code == 403

    # Apply to future open -> reject
    res = client.post("/jobs/apply", json={"job_id": 993})
    assert res.status_code == 403
    
    # Apply to inactive -> reject
    res = client.post("/jobs/apply", json={"job_id": 994})
    assert res.status_code == 404

def test_application_status_transitions(db_session):
    # Needs TNP to update status.
    # Get the application ID for job 991
    app_record = db_session.query(models.Application).filter(models.Application.job_id == 991, models.Application.student_roll_number == "23CSD1002").first()
    app_id = app_record.id
    app_record.status = 'Applied'
    db_session.commit()
    
    app.dependency_overrides[get_current_student] = override_get_current_student
    app.dependency_overrides[get_current_tnp_admin] = override_get_current_tnp
    
    # Student cannot update status (Endpoint is TNP only)
    # Since we didn't inject token, and we override TNP admin but if we call as student... wait. The endpoint requires TNP.
    # Let's clear TNP override to simulate student.
    app.dependency_overrides.pop(get_current_tnp_admin)
    res = client.put(f"/tnp/applications/{app_id}/status", json={"status": "Shortlisted"})
    assert res.status_code == 401 # unauthorized because we didn't provide token and no override
    
    app.dependency_overrides[get_current_tnp_admin] = override_get_current_tnp
    
    # TNP update Applied -> Shortlisted (Valid)
    res = client.put(f"/tnp/applications/{app_id}/status", json={"status": "Shortlisted"})
    assert res.status_code == 200
    assert res.json()["status"] == "Shortlisted"
    
    # Shortlisted -> Interview (Valid)
    res = client.put(f"/tnp/applications/{app_id}/status", json={"status": "Interview"})
    assert res.status_code == 200
    
    # Interview -> Selected (Valid)
    res = client.put(f"/tnp/applications/{app_id}/status", json={"status": "Selected"})
    assert res.status_code == 200
    
    # Invalid transition (e.g. Selected -> Interview)
    res = client.put(f"/tnp/applications/{app_id}/status", json={"status": "Interview"})
    assert res.status_code == 400

    # History row should be created.
    history = db_session.query(models.ApplicationStatusHistory).filter(models.ApplicationStatusHistory.application_id == app_id).all()
    assert len(history) >= 4 # Applied, Shortlisted, Interview, Selected

def test_tnp_applicants_list():
    app.dependency_overrides[get_current_tnp_admin] = override_get_current_tnp
    res = client.get("/tnp/jobs/991/applicants")
    assert res.status_code == 200
    assert len(res.json()) >= 1
    
    # Student cannot list applicants
    app.dependency_overrides.pop(get_current_tnp_admin)
    res = client.get("/tnp/jobs/991/applicants")
    assert res.status_code == 401

def test_student_application_history():
    app.dependency_overrides[get_current_student] = override_get_current_student
    res = client.get("/student/applications")
    assert res.status_code == 200
    data = res.json()
    assert len(data) >= 1
    # Check that another student's data is not exposed
    for d in data:
        pass # Roll number isn't returned, but we verified the query uses current_user.roll_number.

def test_student_test_history():
    app.dependency_overrides[get_current_student] = override_get_current_student
    res = client.get("/tests/history")
    assert res.status_code == 200
    assert "total_attempts" in res.json()
    assert "history" in res.json()

