
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Query
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
import csv
import logging
import io
from sqlalchemy import func
from .. import models, database, schemas
from ..oauth2 import get_current_tnp_admin
from typing import List


def calculate_readiness_score(
    cgpa: float,
    avg_test_score: float,
    matched_skills: int,
    total_required_skills: int
):
    # -----------------------------
    # 1. CGPA Score - 30 points
    # -----------------------------
    if cgpa >= 9.0:
        cgpa_score = 30.0
    elif cgpa >= 6.0:
        cgpa_score = 18.0 + ((cgpa - 6.0) / 3.0) * 12.0
    else:
        cgpa_score = 0.0

    # -----------------------------
    # 2. Test Score - 30 points
    # -----------------------------
    test_score = max(0.0, min(avg_test_score, 100.0)) * 0.30

    # -----------------------------
    # 3. Skill Coverage - 40 points
    # -----------------------------
    if total_required_skills > 0:
        skill_coverage = (
            matched_skills / total_required_skills
        ) * 100.0
        skill_score = skill_coverage * 0.40
    else:
        skill_coverage = 0.0
        skill_score = 0.0

    # -----------------------------
    # Final Score
    # -----------------------------
    readiness_score = (
        cgpa_score +
        test_score +
        skill_score
    )

    if readiness_score >= 80:
        readiness_level = "Placement Ready"
    elif readiness_score >= 60:
        readiness_level = "Nearly Ready"
    elif readiness_score >= 40:
        readiness_level = "Needs Improvement"
    else:
        readiness_level = "At Risk"

    return {
        "readiness_score": round(readiness_score, 2),
        "readiness_level": readiness_level,
        "cgpa_score": round(cgpa_score, 2),
        "test_score": round(test_score, 2),
        "skill_score": round(skill_score, 2),
        "skill_coverage_percentage": round(skill_coverage, 2)
    }


router = APIRouter(
    prefix="/tnp",
    tags=["T&P Admin"]
)

@router.get("/jobs", response_model=List[schemas.JobResponse])
def get_tnp_jobs(db: Session = Depends(database.get_db), current_user: models.User = Depends(get_current_tnp_admin)):
    jobs = db.query(models.JobDrive).order_by(models.JobDrive.created_at.desc()).all()
    return jobs


@router.post("/upload-csv", status_code=status.HTTP_201_CREATED)
async def upload_tnp_data(
    file: UploadFile = File(...),
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_tnp_admin)
):

    # 1. Validate file type
    if not file.filename.endswith('.csv'):
        raise HTTPException(
            status_code=400,
            detail="Only CSV files are allowed"
        )

    # 2. Read and decode the file from memory with 2MB limit
    MAX_CSV_SIZE = 2 * 1024 * 1024
    contents = await file.read(MAX_CSV_SIZE + 1)
    if len(contents) > MAX_CSV_SIZE:
        raise HTTPException(
            status_code=413,
            detail="TNP CSV file is too large. Maximum allowed size is 2 MB."
        )

    try:
        decoded_content = contents.decode('utf-8')
        csv_reader = csv.DictReader(io.StringIO(decoded_content))

        # 3. Validate headers
        required_columns = ["roll_number", "official_name", "official_cgpa", "branch"]
        if csv_reader.fieldnames is None:
            raise HTTPException(status_code=400, detail="CSV file is empty or missing headers")

        for col in required_columns:
            if col not in csv_reader.fieldnames:
                raise HTTPException(status_code=400, detail=f"Missing required column: {col}")

        # 4. Parse rows and validate
        MAX_CSV_ROWS = 10000
        parsed_rows = []
        uploaded_rolls = set()

        for row in csv_reader:
            if len(parsed_rows) >= MAX_CSV_ROWS:
                raise HTTPException(status_code=413, detail="Too many rows in TNP CSV. Maximum allowed is 10000.")

            roll_number = str(row['roll_number']).strip()
            official_name = str(row['official_name']).strip()
            branch = str(row['branch']).strip()
            cgpa_str = str(row['official_cgpa']).strip()

            if len(roll_number) > 100:
                raise HTTPException(status_code=400, detail="Field 'roll_number' exceeds maximum length of 100 characters")
            if len(official_name) > 150:
                raise HTTPException(status_code=400, detail="Field 'official_name' exceeds maximum length of 150 characters")
            if len(branch) > 100:
                raise HTTPException(status_code=400, detail="Field 'branch' exceeds maximum length of 100 characters")

            try:
                official_cgpa = float(cgpa_str)
            except ValueError:
                raise HTTPException(status_code=400, detail="Invalid CGPA: must be a numeric value")

            if not (0.0 <= official_cgpa <= 10.0):
                raise HTTPException(status_code=400, detail="Invalid CGPA: must be between 0 and 10")

            parsed_rows.append({
                "roll_number": roll_number,
                "official_name": official_name,
                "official_cgpa": official_cgpa,
                "branch": branch
            })
            uploaded_rolls.add(roll_number)

        records_added = 0
        if parsed_rows:
            # 5. Bulk query existing records
            existing_records = db.query(models.TnPMasterData.roll_number).filter(
                models.TnPMasterData.roll_number.in_(uploaded_rolls)
            ).all()
            existing_rolls = {r[0] for r in existing_records}

            # 6. Bulk insert new records
            for row in parsed_rows:
                if row["roll_number"] not in existing_rolls:
                    new_record = models.TnPMasterData(
                        roll_number=row['roll_number'],
                        official_name=row['official_name'],
                        official_cgpa=row['official_cgpa'],
                        branch=row['branch']
                    )
                    db.add(new_record)
                    records_added += 1

            db.commit()

        return {
            "message": f"Successfully processed CSV. Added {records_added} new student records."
        }

    except HTTPException:
        db.rollback()
        raise
    except Exception as e:
        db.rollback()
        logging.exception("Error processing TNP data upload")
        raise HTTPException(
            status_code=500,
            detail="Unable to process TNP data at this time."
        )


@router.get("/readiness-dashboard", status_code=status.HTTP_200_OK)
def get_placement_readiness(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_tnp_admin)
):

    # Fetch all official students
    all_students = db.query(models.TnPMasterData).all()

    # Pre-fetch profiles and valid student user accounts to avoid N+1 queries in the loop
    all_profiles = db.query(models.StudentProfile).all()
    profile_by_roll = {p.roll_number: p for p in all_profiles if getattr(p, "roll_number", None)} if all_profiles else {}

    student_users = db.query(models.User).filter(models.User.role == "student").all()
    valid_student_ids = {u.id for u in student_users} if student_users else set()

    placement_ready = []
    at_risk_technical = []
    attention_required = []

    for student in all_students:
        profile = profile_by_roll.get(student.roll_number)
        if profile is None and not all_profiles:
            profile = db.query(models.StudentProfile).filter(
                models.StudentProfile.roll_number == student.roll_number
            ).first()

        is_linked = False
        if profile and profile.user_id:
            if valid_student_ids:
                is_linked = profile.user_id in valid_student_ids
            else:
                user = getattr(profile, "user", None) or db.query(models.User).filter(models.User.id == profile.user_id).first()
                is_linked = bool(user and getattr(user, "role", None) == "student")

        # Fetch student's canonical skills
        student_skill_ids = db.query(
            models.StudentSkillMap.skill_id
        ).filter(
            models.StudentSkillMap.roll_number == student.roll_number
        ).all()

        student_skill_ids = {
            skill_id[0]
            for skill_id in student_skill_ids
        }

        # Fetch skill requirements for all active jobs
        active_jobs = db.query(
            models.JobDrive.id
        ).filter(
            models.JobDrive.is_active == True
        ).all()

        best_matched_skills_count = 0
        best_total_required_skills = 0
        best_skill_coverage = 0.0

        for job in active_jobs:
            job_skill_ids = db.query(
                models.JobRequirement.skill_id
            ).filter(
                models.JobRequirement.job_id == job.id
            ).all()

            job_skill_ids = {
                skill_id[0]
                for skill_id in job_skill_ids
            }

            if not job_skill_ids:
                continue

            matched_count = len(
                student_skill_ids.intersection(job_skill_ids)
            )

            skill_coverage = (
                matched_count / len(job_skill_ids)
            ) * 100.0

            if skill_coverage > best_skill_coverage:
                best_skill_coverage = skill_coverage
                best_matched_skills_count = matched_count
                best_total_required_skills = len(job_skill_ids)

        matched_skills_count = best_matched_skills_count
        total_required_skills = best_total_required_skills

        # Calculate average mock test score
        test_scores = db.query(
            models.TestResult.score_percentage
        ).filter(
            models.TestResult.student_roll_number == student.roll_number
        ).all()

        avg_score = (
            sum(score[0] for score in test_scores) / len(test_scores)
            if test_scores else 0.0
        )

        # Calculate placement readiness score
        readiness = calculate_readiness_score(
            cgpa=student.official_cgpa,
            avg_test_score=avg_score,
            matched_skills=matched_skills_count,
            total_required_skills=total_required_skills
        )

        verified = profile.is_verified if profile else False

        student_data = {
            "roll_number": student.roll_number,
            "name": student.official_name,
            "cgpa": student.official_cgpa,
            "verified": verified,
            "is_linked": is_linked,
            "avg_test_score": round(avg_score, 2),
            "skills": profile.skills if profile else [],
            "readiness_score": readiness["readiness_score"],
            "readiness_level": readiness["readiness_level"],
            "score_breakdown": {
                "cgpa_score": readiness["cgpa_score"],
                "test_score": readiness["test_score"],
                "skill_score": readiness["skill_score"],
                "skill_coverage_percentage": readiness[
                    "skill_coverage_percentage"
                ]
            }
        }

        # Cohort categorization derived from verification status and readiness level
        if not verified:
            attention_required.append(student_data)
        elif readiness["readiness_level"] == "Placement Ready":
            placement_ready.append(student_data)
        elif readiness["readiness_level"] in ("Nearly Ready", "Needs Improvement"):
            at_risk_technical.append(student_data)
        else:
            # "At Risk"
            attention_required.append(student_data)

    return {
        "status": "success",
        "total_students": len(all_students),
        "cohorts": {
            "placement_ready": {
                "count": len(placement_ready),
                "students": placement_ready
            },
            "at_risk_technical": {
                "count": len(at_risk_technical),
                "students": at_risk_technical
            },
            "attention_required": {
                "count": len(attention_required),
                "students": attention_required
            }
        }
    }

from datetime import datetime, timezone

@router.get("/jobs/{job_id}/applicants", response_model=List[schemas.ApplicantResponse])
def get_job_applicants(job_id: int, db: Session = Depends(database.get_db), current_user: models.User = Depends(get_current_tnp_admin)):
    job = db.query(models.JobDrive).filter(models.JobDrive.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    applications = db.query(models.Application).filter(models.Application.job_id == job_id).all()
    results = []
    for app in applications:
        tnp_record = db.query(models.TnPMasterData).filter(models.TnPMasterData.roll_number == app.student_roll_number).first()
        profile = db.query(models.StudentProfile).filter(models.StudentProfile.roll_number == app.student_roll_number).first()
        results.append({
            "application_id": app.id,
            "roll_number": app.student_roll_number,
            "student_name": tnp_record.official_name if tnp_record else "Unknown",
            "cgpa": tnp_record.official_cgpa if tnp_record else 0.0,
            "branch": tnp_record.branch if tnp_record else "Unknown",
            "skills": profile.skills if profile else [],
            "applied_at": app.applied_at,
            "status": app.status,
            "updated_at": getattr(app, "updated_at", app.applied_at)
        })
    return results

@router.put("/applications/{application_id}/status", status_code=status.HTTP_200_OK)
def update_application_status(
    application_id: int, 
    update: schemas.ApplicationStatusUpdate, 
    db: Session = Depends(database.get_db), 
    current_user: models.User = Depends(get_current_tnp_admin)
):
    app = db.query(models.Application).filter(models.Application.id == application_id).first()
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")

    old_status = app.status
    new_status = update.status.value

    # Validate Transitions
    valid_transitions = {
        "Applied": ["Shortlisted", "Rejected", "Withdrawn"],
        "Shortlisted": ["Interview", "Rejected", "Withdrawn"],
        "Interview": ["Selected", "Rejected", "Withdrawn"],
        "Selected": ["Placed", "Rejected"],
        "Placed": ["Rejected"],
        "Rejected": [],
        "Withdrawn": []
    }

    if old_status not in valid_transitions or new_status not in valid_transitions[old_status]:
        raise HTTPException(status_code=400, detail=f"Invalid transition from {old_status} to {new_status}")

    app.status = new_status
    app.updated_at = datetime.now(timezone.utc)
    
    history_row = models.ApplicationStatusHistory(
        application_id=app.id,
        old_status=old_status,
        new_status=new_status,
        changed_by_user_id=current_user.id
    )
    db.add(history_row)
    db.commit()

    return {"message": "Status updated successfully", "status": new_status}

@router.get("/students/{roll_number}", response_model=schemas.StudentDetailResponse)
def get_tnp_student_detail(
    roll_number: str,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_tnp_admin)
):
    tnp_record = db.query(models.TnPMasterData).filter(models.TnPMasterData.roll_number == roll_number).first()
    if not tnp_record:
        raise HTTPException(status_code=404, detail="Student not found")

    profile = db.query(models.StudentProfile).filter(models.StudentProfile.roll_number == roll_number).first()
    is_verified = profile.is_verified if profile else False

    is_linked = False
    if profile and profile.user_id:
        user = getattr(profile, "user", None)
        if user is None:
            user = db.query(models.User).filter(models.User.id == profile.user_id).first()
        is_linked = bool(user and getattr(user, "role", None) == "student")

    # Canonical Skills
    canonical_skills = []
    skill_rows = db.query(models.CanonicalSkill.name).join(
        models.StudentSkillMap, models.CanonicalSkill.id == models.StudentSkillMap.skill_id
    ).filter(
        models.StudentSkillMap.roll_number == roll_number
    ).all()
    canonical_skills = [row[0] for row in skill_rows]

    # Test History
    test_rows = db.query(models.TestResult).filter(models.TestResult.student_roll_number == roll_number).order_by(models.TestResult.taken_at.desc()).all()
    test_history = [
        {
            "category": t.category,
            "score_percentage": t.score_percentage,
            "taken_at": t.taken_at
        } for t in test_rows
    ]

    # Applications
    app_rows = db.query(models.Application, models.JobDrive).join(
        models.JobDrive, models.Application.job_id == models.JobDrive.id
    ).filter(
        models.Application.student_roll_number == roll_number
    ).order_by(models.Application.applied_at.desc()).all()
    
    applications = [
        {
            "job_id": a.Application.job_id,
            "company_name": a.JobDrive.company_name,
            "role": a.JobDrive.role,
            "status": a.Application.status,
            "applied_at": a.Application.applied_at
        } for a in app_rows
    ]

    return {
        "roll_number": tnp_record.roll_number,
        "official_name": tnp_record.official_name,
        "branch": tnp_record.branch,
        "cgpa": tnp_record.official_cgpa,
        "is_verified": is_verified,
        "is_linked": is_linked,
        "canonical_skills": canonical_skills,
        "test_history": test_history,
        "applications": applications
    }

@router.post("/students/{roll_number}/link-user", response_model=schemas.StudentLinkResponse, status_code=status.HTTP_200_OK)
def link_student_user(
    roll_number: str,
    link_data: schemas.StudentLinkRequest,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_tnp_admin)
):
    target_email = link_data.email.strip()
    clean_roll = roll_number.strip()

    # 1. Master data check
    tnp_record = db.query(models.TnPMasterData).filter(models.TnPMasterData.roll_number == clean_roll).first()
    if not tnp_record:
        logging.warning("TNP admin %s attempted to link unknown roll number: %s", getattr(current_user, "id", None), clean_roll)
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Roll number not found in official T&P records.")

    # 2. Check if roll number is already claimed
    existing_profile_for_roll = db.query(models.StudentProfile).filter(models.StudentProfile.roll_number == clean_roll).first()
    if existing_profile_for_roll:
        logging.warning("TNP admin %s attempted to link already claimed roll number: %s", getattr(current_user, "id", None), clean_roll)
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="This roll number is already linked to a student account.")

    # 3. Target user existence check
    target_user = db.query(models.User).filter(models.User.email == target_email).first()
    if not target_user:
        logging.warning("TNP admin %s attempted to link nonexistent user email: %s", getattr(current_user, "id", None), target_email)
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Registered student user account not found.")

    # 4. Target user role check
    if target_user.role != "student":
        logging.warning("TNP admin %s attempted to link non-student user %s with role: %s", getattr(current_user, "id", None), target_email, target_user.role)
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Target user does not have the student role.")

    # 5. Check if target user is already linked
    existing_profile_for_user = db.query(models.StudentProfile).filter(models.StudentProfile.user_id == target_user.id).first()
    if existing_profile_for_user:
        logging.warning("TNP admin %s attempted to link already linked user: %s (ID %s)", getattr(current_user, "id", None), target_email, target_user.id)
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="This student user is already linked to a roll number.")

    # 6. Create link profile
    new_profile = models.StudentProfile(
        user_id=target_user.id,
        roll_number=clean_roll,
        is_verified=False
    )
    db.add(new_profile)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        logging.exception("Integrity conflict linking user %s to roll number %s", target_email, clean_roll)
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Concurrent linking conflict: user or roll number was already linked.")
    except Exception as e:
        db.rollback()
        logging.exception("Unexpected error linking user %s to roll number %s", target_email, clean_roll)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Unable to complete account linking at this time.")

    logging.info("TNP admin %s successfully linked user %s (ID %s) to roll number %s", getattr(current_user, "id", None), target_user.email, target_user.id, clean_roll)
    return schemas.StudentLinkResponse(
        message="Student account linked successfully.",
        roll_number=clean_roll,
        user_id=target_user.id,
        email=target_user.email
    )

@router.get("/students/{roll_number}/link-preview", response_model=schemas.StudentLinkPreviewResponse, status_code=status.HTTP_200_OK)
def preview_link_student_user(
    roll_number: str,
    email: str = Query(..., max_length=254),
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_tnp_admin)
):
    target_email = email.strip()
    clean_roll = roll_number.strip()

    if not target_email:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email parameter cannot be empty.")

    # 1. Master data check
    tnp_record = db.query(models.TnPMasterData).filter(models.TnPMasterData.roll_number == clean_roll).first()
    if not tnp_record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Roll number not found in official T&P records.")

    # 2. Check if roll number is already claimed
    existing_profile_for_roll = db.query(models.StudentProfile).filter(models.StudentProfile.roll_number == clean_roll).first()
    if existing_profile_for_roll:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="This roll number is already linked to a student account.")

    # 3. Target user existence check
    target_user = db.query(models.User).filter(models.User.email == target_email).first()
    if not target_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Registered student user account not found.")

    # 4. Target user role check
    if target_user.role != "student":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Target user does not have the student role.")

    # 5. Check if target user is already linked
    existing_profile_for_user = db.query(models.StudentProfile).filter(models.StudentProfile.user_id == target_user.id).first()
    if existing_profile_for_user:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="This student user is already linked to a roll number.")

    # 6. Return preview details (read-only, no mutations or commits)
    return schemas.StudentLinkPreviewResponse(
        roll_number=clean_roll,
        official_name=tnp_record.official_name,
        user_id=target_user.id,
        email=target_user.email
    )

@router.put("/students/{roll_number}/verify", status_code=status.HTTP_200_OK)
def verify_student_profile(
    roll_number: str,
    verified: bool = Query(True),
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_tnp_admin)
):
    clean_roll = roll_number.strip().upper()
    profile = db.query(models.StudentProfile).filter(models.StudentProfile.roll_number == clean_roll).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Student profile not found.")

    profile.is_verified = verified
    db.commit()
    db.refresh(profile)

    return {
        "message": f"Student verification status set to {verified}",
        "roll_number": clean_roll,
        "is_verified": profile.is_verified
    }
