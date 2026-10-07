import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal
from app import models
from sqlalchemy import func

def verify_backfill():
    db = SessionLocal()
    try:
        print("\n=== DATABASE VERIFICATION REPORT ===")
        
        canonical_count = db.query(models.CanonicalSkill).count()
        map_count = db.query(models.StudentSkillMap).count()
        print(f"Total canonical skills present: {canonical_count}")
        print(f"Total student_skill_map rows present: {map_count}")

        # FK Check 1: Ensure all mappings reference valid official records
        invalid_rolls = db.query(models.StudentSkillMap.roll_number).filter(
            ~models.StudentSkillMap.roll_number.in_(
                db.query(models.TnPMasterData.roll_number)
            )
        ).count()
        print(f"Mappings with invalid tnp_master_data.roll_number: {invalid_rolls}")

        # FK Check 2: Ensure all mappings reference valid canonical skills
        invalid_skills = db.query(models.StudentSkillMap.skill_id).filter(
            ~models.StudentSkillMap.skill_id.in_(
                db.query(models.CanonicalSkill.id)
            )
        ).count()
        print(f"Mappings with invalid canonical_skills.id: {invalid_skills}")

        # Duplicate Check: Group by roll_number & skill_id and flag any counts > 1
        duplicates = db.query(
            models.StudentSkillMap.roll_number, 
            models.StudentSkillMap.skill_id, 
            func.count('*')
        ).group_by(
            models.StudentSkillMap.roll_number, 
            models.StudentSkillMap.skill_id
        ).having(func.count('*') > 1).count()
        print(f"Duplicate (roll_number, skill_id) mappings: {duplicates}")

        # Unverified Profile Check: Ensure no mappings exist for unverified profiles
        unverified_mapped = db.query(models.StudentSkillMap).join(
            models.StudentProfile, 
            models.StudentSkillMap.roll_number == models.StudentProfile.roll_number
        ).filter(models.StudentProfile.is_verified == False).count()
        print(f"Mappings created for is_verified=False profiles: {unverified_mapped}")

        print("\n=== SAMPLE VERIFICATION ===")
        profiles = db.query(models.StudentProfile).filter(
            models.StudentProfile.is_verified == True
        ).limit(3).all()
        
        for p in profiles:
            print(f"\nRoll Number: {p.roll_number}")
            print(f"Raw student_profiles.skills: {p.skills}")
            
            mapped = db.query(models.CanonicalSkill.name).join(
                models.StudentSkillMap, 
                models.StudentSkillMap.skill_id == models.CanonicalSkill.id
            ).filter(models.StudentSkillMap.roll_number == p.roll_number).all()
            
            canonical_names = [m[0] for m in mapped]
            print(f"Normalized student_skill_map entries: {canonical_names}")
            
    finally:
        db.close()

if __name__ == "__main__":
    verify_backfill()