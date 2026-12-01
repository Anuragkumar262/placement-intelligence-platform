import pytest
from fastapi.testclient import TestClient
from unittest.mock import MagicMock
import os
import json

from app.main import app
from app.oauth2 import get_current_student, get_current_tnp_admin, get_optional_current_user
from app import models
from app.database import get_db
from app.services.historical.analytics_engine import HistoricalPlacementAnalytics
from app.services.historical.parsers.pdf_parser import PDFPlacementParser
from app.services.historical.parsers.csv_cleaner import PlacementCSVCleaner

# Safety: Mock DB session to ensure zero DB calls
mock_session = MagicMock()

def override_get_db():
    try:
        yield mock_session
    finally:
        pass

def override_get_current_tnp():
    return models.User(id=2, role="tnp_admin")

def override_get_current_student():
    u = models.User(id=1, role="student")
    u.roll_number = "23CSD1002"
    return u

def override_get_optional_student():
    u = models.User(id=1, role="student")
    u.roll_number = "23CSD1002"
    return u

@pytest.fixture(autouse=True)
def setup_historical_overrides():
    old_overrides = dict(app.dependency_overrides)
    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_tnp_admin] = override_get_current_tnp
    app.dependency_overrides[get_optional_current_user] = override_get_optional_student
    yield
    app.dependency_overrides.clear()
    app.dependency_overrides.update(old_overrides)

client = TestClient(app)

def test_sources_manifest_provenance():
    manifest_path = os.path.join("data", "manifests", "sources_manifest.json")
    assert os.path.exists(manifest_path), "Sources manifest must exist"
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)
    
    assert len(manifest) >= 3
    source_ids = [m["source_id"] for m in manifest]
    assert "MANGALAM_2024_PDF" in source_ids
    assert "NIRF_ENG_2025_PDF" in source_ids
    assert "CAMPUS_RECRUITMENT_BENCHMARK_CSV" in source_ids
    assert "KAGGLE_COMPETITION_2024" in source_ids
    
    # Assert Kaggle has recorded restriction
    kaggle_entry = next(m for m in manifest if m["source_id"] == "KAGGLE_COMPETITION_2024")
    assert kaggle_entry["status"] == "INACCESSIBLE_REQUIRES_AUTH"
    assert kaggle_entry["requires_auth"] is True

def test_pdf_parser_pii_redaction():
    pdf_path = os.path.join("data", "raw", "Mangalam_Placement_Details_2024.pdf")
    if os.path.exists(pdf_path):
        res = PDFPlacementParser.parse_mangalam_placement_pdf(pdf_path)
        assert res["total_extracted_records"] > 0
        assert res["unique_companies_count"] > 0
        # Check PII redaction: record should not contain 'student_name' or 'university_reg_no'
        for rec in res["anonymized_records"][:10]:
            assert "student_name" not in rec
            assert "university_reg_no" not in rec
            assert rec["is_anonymized"] is True
            assert rec["branch"] in ["ME", "ECE", "CSE", "CE", "EEE", "UNKNOWN"]

def test_nirf_parser_median_extraction():
    nirf_path = os.path.join("data", "raw", "NIRF_Engineering_2025_IITM.pdf")
    if os.path.exists(nirf_path):
        res = PDFPlacementParser.parse_nirf_engineering_pdf(nirf_path)
        assert res["report_type"] == "NIRF_ENGINEERING_DCS"
        assert len(res["historical_cohorts"]) >= 3
        first_cohort = res["historical_cohorts"][0]
        assert "median_salary_lpa" in first_cohort
        assert first_cohort["median_salary_lpa"] > 0
        assert first_cohort["metric_type"] == "STATUTORY_INSTITUTIONAL_MEDIAN"

def test_csv_cleaner_null_preservation():
    csv_path = os.path.join("data", "raw", "Placement_Data_Full_Class.csv")
    if os.path.exists(csv_path):
        res = PlacementCSVCleaner.clean_campus_recruitment_csv(csv_path)
        assert res["valid_records_count"] == 215
        assert res["cohort_summary"]["placed_count"] == 148
        assert res["cohort_summary"]["unplaced_count"] == 67
        
        # Verify unplaced records have salary as None (never 0.0)
        unplaced_sample = [r for r in res["records"] if r["placement_status"] == "Not Placed"]
        assert len(unplaced_sample) == 67
        for u in unplaced_sample:
            assert u["offered_salary_inr"] is None
            assert u["offered_salary_lpa"] is None

def test_deduplication_of_historical_drives():
    engine = HistoricalPlacementAnalytics()
    # Ensure duplicate SYNTH-DRIVE-008-DUP was pruned
    matching_tcs_2024 = [
        d for d in engine.drives 
        if d.get("company_name") == "Tata Consultancy Services" 
        and d.get("academic_year") == "2023-24"
        and d.get("role_title") == "Ninja Developer"
    ]
    assert len(matching_tcs_2024) == 1

def test_highest_package_highlight_exclusion():
    engine = HistoricalPlacementAnalytics()
    # Microsoft has a 44 LPA highlight drive with is_top_achiever_highlight = True
    ms_metrics = engine.get_salary_metrics("Microsoft")
    assert ms_metrics["top_package_highlight_lpa"] == 44.0
    # Average and median must NOT be 44.0; they should be None since no regular cohort data exists
    assert ms_metrics["avg_ctc_lpa"] is None
    assert ms_metrics["median_ctc_lpa"] is None
    assert ms_metrics["sample_size"] == 0

def test_student_benchmark_evaluation_tiers():
    engine = HistoricalPlacementAnalytics()
    
    # 1. Highly prepared student
    res_ready = engine.evaluate_student_benchmark_fit(
        student_cgpa=8.65,
        student_skills=["Data Structures", "Algorithms", "Java", "System Design", "AWS", "Git"],
        aptitude_score_pct=85.0,
        company_name="Amazon",
        role_title="Software Development Engineer - I"
    )
    assert res_ready["status_tier"] == "BENCHMARK_COMPETITIVE"
    assert res_ready["readiness_index_percentage"] >= 80.0
    assert "does NOT guarantee" in res_ready["disclaimer"]
    
    # 2. Student with missing core skills
    res_gap = engine.evaluate_student_benchmark_fit(
        student_cgpa=7.80,
        student_skills=["Java", "SQL"],
        aptitude_score_pct=70.0,
        company_name="Amazon",
        role_title="Software Development Engineer - I"
    )
    assert res_gap["status_tier"] == "SIGNIFICANT_SKILL_GAP"
    assert "Data Structures" in res_gap["skills_comparison"]["missing_core_skills"]
    assert "Algorithms" in res_gap["skills_comparison"]["missing_core_skills"]
    
    # 3. CGPA cutoff blocked student
    res_blocked = engine.evaluate_student_benchmark_fit(
        student_cgpa=6.10,
        student_skills=["Python", "SQL"],
        aptitude_score_pct=60.0,
        company_name="Amazon",
        role_title="Software Development Engineer - I"
    )
    assert res_blocked["status_tier"] == "INELIGIBLE_CGPA_CUTOFF"
    assert res_blocked["is_cgpa_eligible"] is False
    assert res_blocked["readiness_index_percentage"] <= 40.0

def test_api_historical_companies():
    res = client.get("/historical/companies")
    assert res.status_code == 200
    data = res.json()
    assert len(data) >= 4
    company_names = [c["company_name"] for c in data]
    assert "Tata Consultancy Services" in company_names
    assert "Amazon" in company_names

def test_api_historical_company_detail():
    res = client.get("/historical/company/Amazon")
    assert res.status_code == 200
    data = res.json()
    assert data["company_name"] == "Amazon"
    assert "Software Development Engineer - I" in data["roles_offered"]
    assert data["salary_analytics"]["avg_ctc_lpa"] is not None

def test_api_historical_trends():
    res = client.get("/historical/trends")
    assert res.status_code == 200
    data = res.json()
    assert len(data) >= 3
    years = [t["academic_year"] for t in data]
    assert "2021-22" in years
    assert "2022-23" in years
    assert "2023-24" in years

def test_api_role_skills_frequency():
    res = client.get("/historical/role-skills?company_name=Amazon&role_title=Software%20Development%20Engineer%20-%20I")
    assert res.status_code == 200
    data = res.json()
    assert data["total_observations"] > 0
    skills = [s["skill"] for s in data["skills"]]
    assert "Data Structures" in skills
    assert "Algorithms" in skills

def test_api_benchmark_fit_endpoint():
    payload = {
        "company_name": "Amazon",
        "role_title": "Software Development Engineer - I",
        "custom_cgpa": 8.5,
        "custom_skills": ["Data Structures", "Algorithms", "Java", "System Design", "AWS"],
        "custom_aptitude_pct": 82.0
    }
    res = client.post("/historical/benchmark-fit", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert "readiness_index_percentage" in data
    assert "disclaimer" in data
    assert "cgpa_comparison" in data
    assert "skills_comparison" in data

def test_api_provenance_endpoint():
    res = client.get("/historical/provenance")
    assert res.status_code == 200
    data = res.json()
    assert len(data) >= 3

def test_api_tpo_preview_import():
    valid_csv = "company_name,role_title,min_ctc_lpa,max_ctc_lpa\nInfosys,Specialist Programmer,8.0,9.5\nWipro,Turbo Engineer,6.5,7.0"
    res = client.post(
        "/historical/tpo/preview-import", 
        json={"csv_text": valid_csv, "academic_year": "2023-24"}
    )
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "VALIDATED"
    assert data["valid_rows_count"] == 2
    assert data["errors_count"] == 0

def test_api_tpo_preview_import_bad_header():
    bad_csv = "firm,position\nInfosys,Specialist Programmer"
    res = client.post(
        "/historical/tpo/preview-import", 
        json={"csv_text": bad_csv, "academic_year": "2023-24"}
    )
    assert res.status_code == 400
    assert "missing required headers" in res.json()["detail"]
