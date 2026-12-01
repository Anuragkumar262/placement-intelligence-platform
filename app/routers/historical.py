from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
import io
import csv

from .. import database, models, oauth2
from ..schemas_historical import (
    CompanySummaryResponse,
    CompanyDetailResponse,
    SalaryMetricsResponse,
    YoYTrendResponse,
    RoleSkillFrequencyResponse,
    BenchmarkFitRequest,
    BenchmarkFitResponse,
    PreviewImportRequest
)
from ..services.historical.analytics_engine import HistoricalPlacementAnalytics
import os
import json

router = APIRouter()
analytics_engine = HistoricalPlacementAnalytics()

@router.get("/companies", response_model=List[CompanySummaryResponse])
def get_historical_companies():
    """Returns list of distinct companies with historical recruitment records."""
    return analytics_engine.list_companies()

@router.get("/company/{company_name}", response_model=CompanyDetailResponse)
def get_company_historical_detail(company_name: str):
    """Returns detailed historical profile for a target company."""
    details = analytics_engine.get_company_details(company_name)
    if not details:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail=f"No historical records found for company '{company_name}'"
        )
    return details

@router.get("/trends", response_model=List[YoYTrendResponse])
def get_recruitment_trends():
    """Returns year-over-year institutional hiring trends and package averages."""
    return analytics_engine.get_yoy_trends()

@router.get("/role-skills", response_model=RoleSkillFrequencyResponse)
def get_role_skills_frequency(company_name: str, role_title: str):
    """Returns historical skill frequency and importance tiers for a specific role."""
    analysis = analytics_engine.get_role_skills_frequency(company_name, role_title)
    if analysis.get("total_observations", 0) == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No skill evidence found for '{company_name} - {role_title}'"
        )
    return analysis

@router.post("/benchmark-fit", response_model=BenchmarkFitResponse)
def evaluate_student_benchmark(
    request: BenchmarkFitRequest,
    db: Session = Depends(database.get_db),
    current_user: Optional[models.User] = Depends(oauth2.get_optional_current_user)
):
    """
    Evaluates student readiness against historical placed cohorts for a target company & role.
    If authenticated student, utilizes their verified CGPA, skills, and aptitude mock test score.
    Otherwise, uses provided custom values (for exploratory evaluation).
    """
    student_cgpa = request.custom_cgpa
    student_skills = request.custom_skills or []
    student_aptitude = request.custom_aptitude_pct

    # If student is authenticated and custom fields not fully specified, pull from DB
    if current_user and current_user.role == "student":
        roll_number = getattr(current_user, "roll_number", None)
        if not roll_number:
            profile = db.query(models.StudentProfile).filter(models.StudentProfile.user_id == current_user.id).first()
            if profile:
                roll_number = profile.roll_number

        if roll_number:
            if student_cgpa is None:
                tnp_rec = db.query(models.TnPMasterData).filter(models.TnPMasterData.roll_number == roll_number).first()
                if tnp_rec:
                    student_cgpa = tnp_rec.official_cgpa

            if not student_skills:
                skills_map = db.query(models.StudentSkillMap).filter(models.StudentSkillMap.roll_number == roll_number).all()
                if skills_map:
                    skill_ids = [s.skill_id for s in skills_map]
                    c_skills = db.query(models.CanonicalSkill).filter(models.CanonicalSkill.id.in_(skill_ids)).all()
                    student_skills = [cs.name for cs in c_skills]

            if student_aptitude is None:
                test_res = db.query(models.TestResult).filter(models.TestResult.student_roll_number == roll_number).order_by(models.TestResult.taken_at.desc()).first()
                if test_res:
                    student_aptitude = test_res.score_percentage

    # Defaults for exploratory testing
    if student_cgpa is None:
        student_cgpa = 7.5
    if student_aptitude is None:
        student_aptitude = 70.0

    result = analytics_engine.evaluate_student_benchmark_fit(
        student_cgpa=student_cgpa,
        student_skills=student_skills,
        aptitude_score_pct=student_aptitude,
        company_name=request.company_name,
        role_title=request.role_title
    )
    return result

@router.get("/provenance")
def get_sources_provenance_manifest():
    """Returns provenance tracking manifest for all registered public and synthetic datasets."""
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    manifest_path = os.path.join(base_dir, "data", "manifests", "sources_manifest.json")
    if os.path.exists(manifest_path):
        with open(manifest_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

@router.post("/tpo/preview-import")
def preview_tpo_historical_import(
    request: PreviewImportRequest,
    current_user: models.User = Depends(oauth2.get_current_tnp_admin)
):
    """
    Allows TPO admins to preview and validate a CSV of historical placement records.
    SAFE & READ-ONLY: Never writes to database. Returns validation errors and summary statistics.
    """
    f = io.StringIO(request.csv_text)
    reader = csv.DictReader(f)
    
    required_cols = {"company_name", "role_title"}
    headers = set(reader.fieldnames or [])
    missing = required_cols - headers
    if missing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"CSV is missing required headers: {list(missing)}"
        )
        
    valid_rows = []
    errors = []
    
    for idx, row in enumerate(reader, start=2):
        cname = row.get("company_name", "").strip()
        role = row.get("role_title", "").strip()
        if not cname or not role:
            errors.append(f"Row {idx}: company_name or role_title is empty.")
            continue
            
        # Parse salary
        min_ctc = None
        max_ctc = None
        try:
            if row.get("min_ctc_lpa"):
                min_ctc = float(row["min_ctc_lpa"])
            if row.get("max_ctc_lpa"):
                max_ctc = float(row["max_ctc_lpa"])
        except ValueError:
            errors.append(f"Row {idx}: Invalid non-numeric CTC value.")
            continue
            
        valid_rows.append({
            "row": idx,
            "company_name": cname,
            "role_title": role,
            "academic_year": request.academic_year,
            "min_ctc_lpa": min_ctc,
            "max_ctc_lpa": max_ctc,
            "status": "VALID"
        })
        
    return {
        "status": "VALIDATED" if not errors else "VALIDATION_WARNINGS",
        "total_rows_processed": len(valid_rows) + len(errors),
        "valid_rows_count": len(valid_rows),
        "errors_count": len(errors),
        "errors": errors[:20],
        "preview_data": valid_rows[:10]
    }
