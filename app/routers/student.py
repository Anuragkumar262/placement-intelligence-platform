from typing import List
import os
import json
import fitz
import logging # NEW
from fastapi import APIRouter, HTTPException, status, UploadFile, File, Form, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from dotenv import load_dotenv
from .. import models, database, schemas
from ..oauth2 import get_current_student
from ..services.skill_normalizer import normalize_skills, clean_skill_string # NEW
from ..services.skill_db_manager import map_student_skills, perform_skill_gap_analysis, sync_student_skills # NEW
from ..services.groq_client import LazyGroqClient

load_dotenv()
client = LazyGroqClient()

router = APIRouter(prefix="/student", tags=["Student Features"])

@router.get("/profile", response_model=schemas.StudentProfileDetailResponse)
def get_student_profile(db: Session = Depends(database.get_db), current_user: models.User = Depends(get_current_student)):
    if not current_user.roll_number:
        raise HTTPException(status_code=404, detail="Student profile not found.")

    # Auto-sync skills to ensure student_skill_map matches profile.skills
    sync_student_skills(db, current_user.roll_number)
    db.commit()

    profile = db.query(models.StudentProfile).filter(models.StudentProfile.roll_number == current_user.roll_number).first()
    tnp_record = db.query(models.TnPMasterData).filter(models.TnPMasterData.roll_number == current_user.roll_number).first()

    if not profile or not tnp_record:
        raise HTTPException(status_code=404, detail="Student profile not found.")

    return schemas.StudentProfileDetailResponse(
        id=profile.id,
        roll_number=profile.roll_number,
        official_name=tnp_record.official_name,
        official_cgpa=tnp_record.official_cgpa,
        branch=tnp_record.branch,
        resume_text=profile.resume_text,
        skills=profile.skills or [],
        is_verified=profile.is_verified
    )

@router.post("/link-profile", response_model=schemas.StudentProfileDetailResponse, status_code=status.HTTP_200_OK)
def link_student_profile(
    payload: schemas.StudentLinkProfileRequest,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_student)
):
    clean_roll = payload.roll_number.strip().upper()
    if not clean_roll:
        raise HTTPException(status_code=400, detail="Roll number cannot be empty.")

    # Check if this roll number is already associated with another user
    existing_profile_for_roll = db.query(models.StudentProfile).filter(
        models.StudentProfile.roll_number == clean_roll
    ).first()
    if existing_profile_for_roll and existing_profile_for_roll.user_id and existing_profile_for_roll.user_id != current_user.id:
        raise HTTPException(status_code=400, detail="This roll number is already linked to another student account.")

    # Upsert TnPMasterData
    tnp_record = db.query(models.TnPMasterData).filter(models.TnPMasterData.roll_number == clean_roll).first()
    if not tnp_record:
        tnp_record = models.TnPMasterData(
            roll_number=clean_roll,
            official_name=payload.full_name.strip() if payload.full_name.strip() else "Student",
            official_cgpa=float(payload.cgpa) if payload.cgpa is not None else 0.0,
            branch=payload.branch.strip() if payload.branch.strip() else "General"
        )
        db.add(tnp_record)
        db.flush()
    else:
        if payload.full_name.strip():
            tnp_record.official_name = payload.full_name.strip()
        if payload.cgpa is not None:
            tnp_record.official_cgpa = float(payload.cgpa)
        if payload.branch.strip():
            tnp_record.branch = payload.branch.strip()

    # Upsert StudentProfile for current_user
    profile = db.query(models.StudentProfile).filter(models.StudentProfile.user_id == current_user.id).first()
    if not profile:
        if existing_profile_for_roll and not existing_profile_for_roll.user_id:
            profile = existing_profile_for_roll
            profile.user_id = current_user.id
        else:
            profile = models.StudentProfile(
                user_id=current_user.id,
                roll_number=clean_roll,
                resume_text=None,
                skills=[],
                is_verified=False
            )
            db.add(profile)
    else:
        profile.roll_number = clean_roll

    db.commit()
    db.refresh(profile)
    db.refresh(tnp_record)

    return schemas.StudentProfileDetailResponse(
        id=profile.id,
        roll_number=profile.roll_number,
        official_name=tnp_record.official_name,
        official_cgpa=tnp_record.official_cgpa,
        branch=tnp_record.branch,
        resume_text=profile.resume_text,
        skills=profile.skills or [],
        is_verified=profile.is_verified
    )

@router.post("/skills", response_model=schemas.StudentProfileDetailResponse, status_code=status.HTTP_200_OK)
def add_student_skill(
    payload: schemas.StudentSkillAddRequest,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_student)
):
    if not current_user.roll_number:
        raise HTTPException(status_code=400, detail="Student profile is not linked to a roll number.")

    profile = db.query(models.StudentProfile).filter(models.StudentProfile.roll_number == current_user.roll_number).first()
    tnp_record = db.query(models.TnPMasterData).filter(models.TnPMasterData.roll_number == current_user.roll_number).first()
    if not profile or not tnp_record:
        raise HTTPException(status_code=404, detail="Student profile not found.")

    new_skill = payload.skill.strip()
    if not new_skill:
        raise HTTPException(status_code=400, detail="Skill name cannot be empty.")

    current_skills = list(profile.skills or [])
    if not any(s.lower() == new_skill.lower() for s in current_skills):
        current_skills.append(new_skill)
        profile.skills = current_skills
        db.flush()

    sync_student_skills(db, current_user.roll_number)
    db.commit()
    db.refresh(profile)

    return schemas.StudentProfileDetailResponse(
        id=profile.id,
        roll_number=profile.roll_number,
        official_name=tnp_record.official_name,
        official_cgpa=tnp_record.official_cgpa,
        branch=tnp_record.branch,
        resume_text=profile.resume_text,
        skills=profile.skills or [],
        is_verified=profile.is_verified
    )

@router.delete("/skills/{skill_name}", response_model=schemas.StudentProfileDetailResponse, status_code=status.HTTP_200_OK)
def remove_student_skill(
    skill_name: str,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_student)
):
    if not current_user.roll_number:
        raise HTTPException(status_code=400, detail="Student profile is not linked to a roll number.")

    profile = db.query(models.StudentProfile).filter(models.StudentProfile.roll_number == current_user.roll_number).first()
    tnp_record = db.query(models.TnPMasterData).filter(models.TnPMasterData.roll_number == current_user.roll_number).first()
    if not profile or not tnp_record:
        raise HTTPException(status_code=404, detail="Student profile not found.")

    target = skill_name.strip().lower()
    current_skills = [s for s in (profile.skills or []) if s.lower() != target]
    profile.skills = current_skills
    db.flush()

    # Also remove from StudentSkillMap
    canonical = db.query(models.CanonicalSkill).filter(func.lower(models.CanonicalSkill.name) == target).first()
    if canonical:
        db.query(models.StudentSkillMap).filter(
            models.StudentSkillMap.roll_number == current_user.roll_number,
            models.StudentSkillMap.skill_id == canonical.id
        ).delete()

    db.commit()
    db.refresh(profile)

    return schemas.StudentProfileDetailResponse(
        id=profile.id,
        roll_number=profile.roll_number,
        official_name=tnp_record.official_name,
        official_cgpa=tnp_record.official_cgpa,
        branch=tnp_record.branch,
        resume_text=profile.resume_text,
        skills=profile.skills or [],
        is_verified=profile.is_verified
    )

@router.post("/parse-resume", status_code=status.HTTP_200_OK)
async def parse_student_resume(
    roll_number: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_student)
):
    if not current_user.roll_number or current_user.roll_number != roll_number:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to access another student's data")

    profile = db.query(models.StudentProfile).filter(models.StudentProfile.user_id == current_user.id).first()
    if not profile or profile.roll_number != roll_number:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Student profile not linked or roll number mismatch.")

    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF resumes are allowed")

    try:
        # 1. Read PDF with 5MB limit
        MAX_SIZE = 5 * 1024 * 1024
        contents = await file.read(MAX_SIZE + 1)
        if len(contents) > MAX_SIZE:
            raise HTTPException(status_code=413, detail="Resume file is too large. Maximum allowed size is 5 MB.")

        resume_text = ""
        pdf_document = fitz.open(stream=contents, filetype="pdf")
        for page_num in range(len(pdf_document)):
            page = pdf_document.load_page(page_num)
            resume_text += page.get_text()

        if not resume_text.strip():
            raise HTTPException(status_code=400, detail="The PDF contains no readable text.")

        ai_resume_text = resume_text[:15000]

        # 2. AI Prompt
        prompt = f"""
        Extract the following information from the resume text below.
        Return ONLY a valid JSON object. Do not include markdown formatting or explanations.

        Required JSON structure:
        {{
            "skills": ["List", "of", "skills"],
            "projects": ["List", "of", "projects"],
            "cgpa": 0.0
        }}

        Resume Text:
        {ai_resume_text}
        """

        # 3. Dynamic Model Selection (This defines selected_model)
        active_models = client.models.list().data

        selected_model = None
        for m in active_models:
            if "whisper" not in m.id.lower() and "canopylabs" not in m.id.lower() and "guard" not in m.id.lower():
                selected_model = m.id
                break

        if not selected_model:
            raise HTTPException(status_code=500, detail="No active text models found on this Groq account.")

        # 4. Call the API (using JSON mode to stop hallucinations)
        chat_completion = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model=selected_model,
            temperature=0,
            response_format={"type": "json_object"}
        )

        response_text = chat_completion.choices[0].message.content

        # 5. Parse JSON directly
        try:
            ai_data = json.loads(response_text.strip())
        except json.JSONDecodeError:
            raise HTTPException(status_code=500, detail="AI failed to return valid JSON.")

        # 6. DATABASE VERIFICATION & SAVE LOGIC
        tnp_record = db.query(models.TnPMasterData).filter(models.TnPMasterData.roll_number == roll_number).first()
        if not tnp_record:
            raise HTTPException(status_code=404, detail="Roll number not found in official T&P master data.")

        # Compare CGPA
        extracted_cgpa = float(ai_data.get("cgpa", 0.0))
        is_verified = abs(extracted_cgpa - tnp_record.official_cgpa) < 0.01

        # Keep skills as a Python list so it matches PostgreSQL varchar[] array
        skills_list = ai_data.get("skills", [])

        # Update the existing verified Student Profile
        profile.resume_text = resume_text
        profile.skills = skills_list
        profile.is_verified = is_verified

        db.flush()

        # --- DETERMINISTIC SKILL NORMALIZATION ---
        recognized, unrecognized = normalize_skills(skills_list)
        all_skills_to_map = set(recognized)
        for raw in unrecognized:
            cleaned = clean_skill_string(raw)
            if len(cleaned) > 1:
                all_skills_to_map.add(raw.strip())
        if all_skills_to_map:
            map_student_skills(db, roll_number, all_skills_to_map)
        # ------------------------------------------------------

        db.commit()

        return {
            "status": "success",
            "is_verified": is_verified,
            "message": "Profile auto-verified successfully!" if is_verified else "Profile saved. CGPA mismatch requires manual T&P verification.",
            "extracted_data": ai_data
        }

    except HTTPException as http_exc:
        raise http_exc
    except Exception as e:
        db.rollback()
        logging.exception("Error processing student resume")
        raise HTTPException(status_code=500, detail="Unable to process resume at this time.")


@router.get("/{roll_number}/recommended-jobs", status_code=status.HTTP_200_OK)
async def get_recommended_jobs(
    roll_number: str,
    db: Session = Depends(database.get_db)
,
    current_user: models.User = Depends(get_current_student)
):
    if current_user.roll_number != roll_number:
        raise HTTPException(status_code=403, detail="Not authorized to access another student\'s data")

    # 1. Validate student master data
    tnp_record = db.query(models.TnPMasterData).filter(models.TnPMasterData.roll_number == roll_number).first()
    if not tnp_record:
        raise HTTPException(status_code=404, detail="Student roll number not found in official T&P master data.")

    # 2. Validate student profile exists
    profile = db.query(models.StudentProfile).filter(models.StudentProfile.roll_number == roll_number).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Student profile not found. Please parse your resume first.")

    # 3. Enforce verification firewall
    if not profile.is_verified:
        raise HTTPException(status_code=403, detail="Student profile is not verified. CGPA match required.")

    official_cgpa = tnp_record.official_cgpa

    # 4. Get active jobs where student meets CGPA cutoff
    eligible_jobs = db.query(models.JobDrive).filter(
        models.JobDrive.is_active == True,
        models.JobDrive.cgpa_cutoff <= official_cgpa
    ).all()

    if not eligible_jobs:
        return {
            "status": "success",
            "roll_number": roll_number,
            "recommendations": []
        }

    eligible_job_ids = [job.id for job in eligible_jobs]

    # 5. Get canonical student skills (auto-synced)
    student_skills = sync_student_skills(db, roll_number)

    # 6. Get canonical requirements for all eligible jobs in a single batched query
    job_reqs_query = db.query(
        models.JobRequirement.job_id,
        models.CanonicalSkill.name
    ).join(
        models.CanonicalSkill, models.JobRequirement.skill_id == models.CanonicalSkill.id
    ).filter(
        models.JobRequirement.job_id.in_(eligible_job_ids)
    ).all()

    job_requirements_map = {}
    for job_id, skill_name in job_reqs_query:
        if job_id not in job_requirements_map:
            job_requirements_map[job_id] = set()
        job_requirements_map[job_id].add(skill_name)

    # 7. Perform deterministic set matching
    recommendations = []
    for job in eligible_jobs:
        job_reqs = job_requirements_map.get(job.id, set())
        if not job_reqs:
            continue  # Exclude jobs with zero mapped requirements

        matched = student_skills.intersection(job_reqs)
        missing = job_reqs.difference(student_skills)
        match_percentage = round((len(matched) / len(job_reqs)) * 100, 2)

        recommendations.append({
            "job_id": job.id,
            "company": job.company_name,
            "role": job.role,
            "cgpa_cutoff": job.cgpa_cutoff,
            "match_percentage": match_percentage,
            "matched_skills": sorted(list(matched)),
            "missing_skills": sorted(list(missing))
        })

    # 8. Deterministic multi-key sorting
    recommendations.sort(key=lambda x: (-x["match_percentage"], -x["cgpa_cutoff"], x["job_id"]))

    return {
        "status": "success",
        "roll_number": roll_number,
        "recommendations": recommendations
    }

@router.get("/{roll_number}/jobs/{job_id}/career-view", status_code=status.HTTP_200_OK)
def get_student_job_career_view(
    roll_number: str,
    job_id: int,
    db: Session = Depends(database.get_db)
,
    current_user: models.User = Depends(get_current_student)
):
    if current_user.roll_number != roll_number:
        raise HTTPException(status_code=403, detail="Not authorized to access another student\'s data")

    # 1. Deterministic Canonical Skill Gap Analysis (DB Source of Truth + Persistence)
    deterministic_analysis = perform_skill_gap_analysis(db, roll_number, job_id)
    match_percentage = deterministic_analysis["match_percentage"]
    matched_skills = deterministic_analysis["matched_skills"]
    missing_skills = deterministic_analysis["missing_skills"]

    # 2. Retrieve JobDrive details for company, role, and JD
    job = db.query(models.JobDrive).filter(models.JobDrive.id == job_id).first()

    # 3. Construct Qualitative Prompt for Groq (Learning Path & Resume Advice Only)
    prompt = f"""
    You are an expert technical placement mentor and career advisor.
    The student is preparing for the following role:
    Company: {job.company_name}
    Role: {job.role}
    Job Description: {job.jd_text}

    Student's Currently Matched Skills: {matched_skills if matched_skills else 'None'}
    Student's Missing Skills: {missing_skills if missing_skills else 'None (Fully Qualified)'}

    Create a structured, highly actionable career preparation roadmap and learning path.
    For missing skills, specify concrete topics, tools, and hands-on practice recommendations to master them.
    If there are no missing skills, provide advanced technical interview readiness and system design tips.

    Return ONLY a valid JSON object without markdown formatting.
    Format:
    {{
        "learning_path": [
            "Milestone 1: [Core Fundamentals & Practical Implementation for missing skills]",
            "Milestone 2: [End-to-end Project & Architecture Integration]",
            "Milestone 3: [Interview Readiness, Coding Patterns & Technical Optimization]"
        ],
        "resume_tailoring_tip": "Specific tip on projects, keywords, and quantifiable achievements to emphasize for {job.company_name}."
    }}
    """

    try:
        # Dynamic Model Selection using project pattern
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
            "career_view": {
                "match_percentage": match_percentage,
                "matched_skills": matched_skills,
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
        logging.exception("Error generating career view")
        raise HTTPException(status_code=500, detail="Unable to generate career view at this time.")

@router.get("/applications", response_model=List[schemas.StudentApplicationResponse])
def get_student_applications(db: Session = Depends(database.get_db), current_user: models.User = Depends(get_current_student)):
    applications = db.query(models.Application).filter(models.Application.student_roll_number == current_user.roll_number).order_by(models.Application.applied_at.desc()).all()
    
    results = []
    for app in applications:
        job = db.query(models.JobDrive).filter(models.JobDrive.id == app.job_id).first()
        results.append({
            "application_id": app.id,
            "job_id": app.job_id,
            "company_name": job.company_name if job else "Unknown",
            "role": job.role if job else "Unknown",
            "status": app.status,
            "applied_at": app.applied_at,
            "updated_at": getattr(app, "updated_at", app.applied_at)
        })
    return results
