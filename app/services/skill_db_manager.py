from sqlalchemy.orm import Session
from sqlalchemy.sql import func
from typing import Set, Dict, List, Any
from fastapi import HTTPException, status
from app import models
from .skill_normalizer import normalize_skills, clean_skill_string

def sync_student_skills(db: Session, roll_number: str) -> Set[str]:
    """Ensures student profile skills are normalized and present in StudentSkillMap."""
    profile = db.query(models.StudentProfile).filter(models.StudentProfile.roll_number == roll_number).first()
    if not profile or not profile.skills:
        return set()

    recognized, unrecognized = normalize_skills(profile.skills)
    all_skills_to_map = set(recognized)
    for raw in unrecognized:
        cleaned = clean_skill_string(raw)
        if len(cleaned) > 1:
            all_skills_to_map.add(raw.strip())

    if all_skills_to_map:
        map_student_skills(db, roll_number, all_skills_to_map)
        db.flush()

    student_skills_query = db.query(models.CanonicalSkill.name).join(
        models.StudentSkillMap, models.CanonicalSkill.id == models.StudentSkillMap.skill_id
    ).filter(models.StudentSkillMap.roll_number == roll_number).all()
    return {s[0] for s in student_skills_query}

def get_or_create_canonical_skills(db: Session, canonical_names: Set[str]) -> Dict[str, int]:
    """Queries existing canonical skills and flushes new ones to the DB in one batch."""
    skill_id_map = {}
    
    existing_skills = db.query(models.CanonicalSkill).filter(
        models.CanonicalSkill.name.in_(canonical_names)
    ).all()
    
    for skill in existing_skills:
        skill_id_map[skill.name] = skill.id
        
    missing_names = canonical_names - set(skill_id_map.keys())
    
    if missing_names:
        new_skills = [models.CanonicalSkill(name=name) for name in missing_names]
        db.add_all(new_skills)
        db.flush() # Persist to get auto-generated IDs without committing yet
        for skill in new_skills:
            skill_id_map[skill.name] = skill.id
            
    return skill_id_map

def map_student_skills(db: Session, roll_number: str, canonical_names: Set[str]) -> None:
    if not canonical_names:
        return
        
    skill_id_map = get_or_create_canonical_skills(db, canonical_names)
    
    # Batch query existing mappings to prevent UNIQUE constraint violations
    existing_mappings = db.query(models.StudentSkillMap).filter(
        models.StudentSkillMap.roll_number == roll_number,
        models.StudentSkillMap.skill_id.in_(skill_id_map.values())
    ).all()
    existing_skill_ids = {m.skill_id for m in existing_mappings}
    
    new_mappings = []
    for name in canonical_names:
        skill_id = skill_id_map[name]
        if skill_id not in existing_skill_ids:
            new_mappings.append(
                models.StudentSkillMap(roll_number=roll_number, skill_id=skill_id)
            )
            
    if new_mappings:
        db.add_all(new_mappings)

def map_job_requirements(db: Session, job_id: int, canonical_names: Set[str]) -> None:
    if not canonical_names:
        return
        
    skill_id_map = get_or_create_canonical_skills(db, canonical_names)
    
    existing_mappings = db.query(models.JobRequirement).filter(
        models.JobRequirement.job_id == job_id,
        models.JobRequirement.skill_id.in_(skill_id_map.values())
    ).all()
    existing_skill_ids = {m.skill_id for m in existing_mappings}
    
    new_mappings = []
    for name in canonical_names:
        skill_id = skill_id_map[name]
        if skill_id not in existing_skill_ids:
            new_mappings.append(
                models.JobRequirement(job_id=job_id, skill_id=skill_id)
            )
            
    if new_mappings:
        db.add_all(new_mappings)

def perform_skill_gap_analysis(db: Session, roll_number: str, job_id: int) -> Dict[str, Any]:
    """
    Performs deterministic skill gap analysis between a student's canonical skills
    and a job drive's canonical skill requirements, persisting results to SkillGapAnalysis.
    """
    # 1. Validate student exists in T&P master data
    tnp_record = db.query(models.TnPMasterData).filter(
        models.TnPMasterData.roll_number == roll_number
    ).first()
    if not tnp_record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found in official T&P records."
        )

    # 2. Validate student profile exists and is verified
    profile = db.query(models.StudentProfile).filter(
        models.StudentProfile.roll_number == roll_number
    ).first()
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student profile not found. Please parse resume first."
        )

    if not profile.is_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Student profile is not verified. Official verification required."
        )

    # 3. Validate job exists and is active
    job = db.query(models.JobDrive).filter(
        models.JobDrive.id == job_id
    ).first()
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job drive not found."
        )

    if not job.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Job drive is inactive."
        )

    # 4. Retrieve canonical student skills (auto-synced from profile)
    student_skills = sync_student_skills(db, roll_number)

    # 5. Retrieve canonical job requirements
    job_skills_query = db.query(models.CanonicalSkill.name).join(
        models.JobRequirement, models.CanonicalSkill.id == models.JobRequirement.skill_id
    ).filter(models.JobRequirement.job_id == job_id).all()
    job_requirements = {s[0] for s in job_skills_query}

    # 6. Deterministic set calculations
    matched_skills = student_skills.intersection(job_requirements)
    missing_skills = job_requirements.difference(student_skills)

    if len(job_requirements) > 0:
        match_percentage = round((len(matched_skills) / len(job_requirements)) * 100.0, 2)
    else:
        match_percentage = 0.0

    sorted_matched = sorted(list(matched_skills))
    sorted_missing = sorted(list(missing_skills))

    # 7. Persist result into SkillGapAnalysis (UPSERT behavior)
    try:
        analysis = db.query(models.SkillGapAnalysis).filter(
            models.SkillGapAnalysis.student_roll_number == roll_number,
            models.SkillGapAnalysis.job_id == job_id
        ).first()

        if analysis:
            analysis.match_percentage = match_percentage
            analysis.matched_skills = sorted_matched
            analysis.missing_skills = sorted_missing
            analysis.analyzed_at = func.now()
        else:
            analysis = models.SkillGapAnalysis(
                student_roll_number=roll_number,
                job_id=job_id,
                match_percentage=match_percentage,
                matched_skills=sorted_matched,
                missing_skills=sorted_missing
            )
            db.add(analysis)

        db.commit()
        db.refresh(analysis)
    except Exception:
        db.rollback()
        raise

    return {
        "job_id": job_id,
        "roll_number": roll_number,
        "match_percentage": match_percentage,
        "matched_skills": sorted_matched,
        "missing_skills": sorted_missing
    }