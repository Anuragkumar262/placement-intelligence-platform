from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from .. import models, schemas, database
from ..oauth2 import get_current_user, get_current_student, get_current_tnp_admin
import os
import json
from dotenv import load_dotenv


import logging
from ..services.skill_normalizer import normalize_skills
from ..services.skill_db_manager import map_job_requirements, perform_skill_gap_analysis
from ..services.groq_client import LazyGroqClient

load_dotenv()
client = LazyGroqClient()

router = APIRouter(prefix="/jobs", tags=["Job Drives & Applications"])

@router.get("/{job_id}", response_model=schemas.JobResponse)
def get_job(job_id: int, db: Session = Depends(database.get_db), current_user: models.User = Depends(get_current_user)):
    job = db.query(models.JobDrive).filter(models.JobDrive.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found.")

    if current_user.role == "student" and not job.is_active:
        raise HTTPException(status_code=404, detail="Job not found.")

    return job

@router.post("/create", response_model=schemas.JobResponse, status_code=status.HTTP_201_CREATED)
def create_job_drive(job: schemas.JobCreate, db: Session = Depends(database.get_db), current_user: models.User = Depends(get_current_tnp_admin)):
    # In a real app, you'd verify the user is a T&P admin here via JWT
    new_job = models.JobDrive(**job.model_dump())
    db.add(new_job)
    db.flush()
    db.refresh(new_job)

    # Secondary Pipeline: Extract, normalize, and map JD skills into canonical requirements
    if new_job.jd_text and new_job.jd_text.strip():
        prompt = f"""
        Extract all technical skills required from the job description below.
        Return ONLY a valid JSON object with a single key 'skills' containing a list of strings.

        Job Description:
        {new_job.jd_text}
        """

        try:
            # Dynamic Model Selection using project pattern
            active_models = client.models.list().data
            selected_model = None
            for m in active_models:
                if "whisper" not in m.id.lower() and "canopylabs" not in m.id.lower() and "guard" not in m.id.lower():
                    selected_model = m.id
                    break

            if selected_model:
                chat_completion = client.chat.completions.create(
                    messages=[{"role": "user", "content": prompt}],
                    model=selected_model,
                    temperature=0,
                    response_format={"type": "json_object"}
                )

                response_text = chat_completion.choices[0].message.content
                ai_data = json.loads(response_text.strip())
                extracted_skills = ai_data.get("skills", [])
            else:
                logging.warning(f"No active text model found on Groq account for Job ID {new_job.id} skill extraction.")
                extracted_skills = []
        except HTTPException:
            db.rollback()
            raise
        except Exception:
            db.rollback()
            logging.exception("Failed to extract skills during job creation")
            raise HTTPException(status_code=500, detail="Internal server error during job creation.")

        try:
            recognized, unrecognized = normalize_skills(extracted_skills)
            if unrecognized:
                logging.warning(f"Unrecognized skills for Job ID {new_job.id} ({new_job.role}): {unrecognized}")

            if recognized:
                map_job_requirements(db, new_job.id, recognized)
        except Exception:
            db.rollback()
            logging.exception("Failed to map skills during job creation")
            raise HTTPException(status_code=500, detail="Internal server error during skill mapping.")

    db.commit()
    db.refresh(new_job)
    return new_job

@router.get("/list/{roll_number}", status_code=status.HTTP_200_OK)
def get_active_jobs_with_eligibility(roll_number: str, db: Session = Depends(database.get_db), current_user: models.User = Depends(get_current_student)):
    if current_user.roll_number != roll_number:
        raise HTTPException(status_code=403, detail="Not authorized to access another student's data")
    active_jobs = db.query(models.JobDrive).filter(models.JobDrive.is_active == True).all()

    # Fetch student data for eligibility calculation
    tnp_record = db.query(models.TnPMasterData).filter(models.TnPMasterData.roll_number == roll_number).first()
    profile = db.query(models.StudentProfile).filter(models.StudentProfile.roll_number == roll_number).first()

    if not tnp_record:
        raise HTTPException(status_code=404, detail="Student not found in official T&P records.")

    student_cgpa = tnp_record.official_cgpa
    is_verified = profile.is_verified if profile else False

    job_list = []
    for job in active_jobs:
        # Determine Eligibility
        eligible = True
        reason = "Eligible to apply."

        if not is_verified:
            eligible = False
            reason = "Ineligible: Resume profile not verified by T&P."
        elif student_cgpa < job.cgpa_cutoff:
            eligible = False
            reason = f"Ineligible: Minimum CGPA of {job.cgpa_cutoff} required. Your CGPA is {student_cgpa}."

        # Check if already applied
        already_applied = db.query(models.Application).filter(
            models.Application.student_roll_number == roll_number,
            models.Application.job_id == job.id
        ).first()

        if already_applied:
            eligible = False
            reason = f"Already applied. Current status: {already_applied.status}"

        job_list.append({
            "job_id": job.id,
            "company_name": job.company_name,
            "role": job.role,
            "cgpa_cutoff": job.cgpa_cutoff,
            "is_eligible": eligible,
            "eligibility_message": reason
        })

    return {"roll_number": roll_number, "available_drives": job_list}

from datetime import datetime, timezone

@router.post("/apply", status_code=status.HTTP_201_CREATED)
def apply_to_job(application: schemas.ApplicationRequest, db: Session = Depends(database.get_db), current_user: models.User = Depends(get_current_student)):
    student_roll_number = current_user.roll_number

    job = db.query(models.JobDrive).filter(models.JobDrive.id == application.job_id).first()
    if not job or not job.is_active:
        raise HTTPException(status_code=404, detail="Job drive not found or inactive.")

    now = datetime.now(timezone.utc)
    # Postgres returns datetime timezone aware if we use TIMESTAMP WITH TIME ZONE
    # We must make sure it's compared properly
    if job.application_open_at:
        if now < job.application_open_at:
            raise HTTPException(status_code=403, detail="Application window has not opened yet.")
    if job.application_deadline:
        if now > job.application_deadline:
            raise HTTPException(status_code=403, detail="Application deadline has passed.")

    tnp_record = db.query(models.TnPMasterData).filter(models.TnPMasterData.roll_number == student_roll_number).first()
    profile = db.query(models.StudentProfile).filter(models.StudentProfile.roll_number == student_roll_number).first()

    if not profile or not profile.is_verified:
        raise HTTPException(status_code=403, detail="Application blocked: You must upload and verify your resume first.")

    if tnp_record.official_cgpa < job.cgpa_cutoff:
        raise HTTPException(status_code=403, detail=f"Application blocked: Your CGPA ({tnp_record.official_cgpa}) does not meet the {job.cgpa_cutoff} cutoff.")

    existing_app = db.query(models.Application).filter(
        models.Application.student_roll_number == student_roll_number,
        models.Application.job_id == application.job_id
    ).first()
    if existing_app:
        raise HTTPException(status_code=400, detail="You have already applied for this role.")

    new_app = models.Application(
        student_roll_number=student_roll_number,
        job_id=application.job_id,
        status="Applied"
    )
    db.add(new_app)
    db.flush()

    history_row = models.ApplicationStatusHistory(
        application_id=new_app.id,
        old_status=None,
        new_status="Applied",
        changed_by_user_id=current_user.id
    )
    db.add(history_row)
    
    try:
        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Already applied to this job"
        )

    return {"message": "Application submitted successfully"}
@router.get("/{job_id}/analyze-gap/{roll_number}", status_code=status.HTTP_200_OK)
def analyze_skill_gap(job_id: int, roll_number: str, db: Session = Depends(database.get_db), current_user: models.User = Depends(get_current_user)):
    if current_user.role == "student":
        profile = db.query(models.StudentProfile).filter(models.StudentProfile.user_id == current_user.id).first()
        if not profile or profile.roll_number != roll_number:
            raise HTTPException(status_code=403, detail="Not authorized to access another student's data")
    # 1. Fetch JobDrive for company and role details
    job = db.query(models.JobDrive).filter(models.JobDrive.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job drive not found.")

    # 2. Deterministic Canonical Skill Gap Analysis (DB Source of Truth + Persistence)
    deterministic_analysis = perform_skill_gap_analysis(db, roll_number, job_id)
    match_percentage = deterministic_analysis["match_percentage"]
    matched_skills = deterministic_analysis["matched_skills"]
    missing_skills = deterministic_analysis["missing_skills"]

    # 3. Construct Qualitative Prompt for Groq (Learning Path & Resume Advice Only)
    prompt = f"""
    You are an expert technical recruiter and career coach.
    Based on the deterministic skill gap analysis provided below, generate actionable career advice.
    Do NOT recalculate or change the skills or match percentage.

    Company: {job.company_name}
    Role: {job.role}
    Job Description: {job.jd_text}

    Student's Matched Skills: {matched_skills}
    Student's Missing Skills: {missing_skills}

    Return ONLY a valid JSON object. Do not include markdown formatting.

    Required JSON structure:
    {{
        "learning_path": ["Step 1 to bridge the gap", "Step 2", "Step 3"],
        "resume_tailoring_tip": "One specific tip on how to reword their resume for this company."
    }}
    """

    try:
        # Dynamic Model Selection
        active_models = client.models.list().data
        selected_model = None
        for m in active_models:
            if "whisper" not in m.id.lower() and "canopylabs" not in m.id.lower() and "guard" not in m.id.lower():
                selected_model = m.id
                break

        if not selected_model:
            raise HTTPException(status_code=500, detail="No active text models found on this Groq account.")

        # Call Groq with JSON Mode
        chat_completion = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model=selected_model,
            temperature=0.2,
            response_format={"type": "json_object"}
        )

        response_text = chat_completion.choices[0].message.content
        ai_advice = json.loads(response_text.strip())

        return {
            "status": "success",
            "company": job.company_name,
            "role": job.role,
            "analysis": {
                "match_percentage": match_percentage,
                "missing_skills": missing_skills,
                "learning_path": ai_advice.get("learning_path", []),
                "resume_tailoring_tip": ai_advice.get("resume_tailoring_tip", "")
            }
        }

    except json.JSONDecodeError:
        raise HTTPException(status_code=500, detail="AI failed to return valid JSON.")
    except HTTPException:
        raise
    except Exception as e:
        logging.exception("Error analyzing skill gap")
        raise HTTPException(status_code=500, detail="Unable to analyze skill gap at this time.")
