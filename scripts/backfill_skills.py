import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal
from app import models
from app.services.skill_normalizer import normalize_skills
from app.services.skill_db_manager import map_student_skills

def backfill_existing_data():
    db = SessionLocal()
    try:
        # STRICT CONSTRAINT: Only process students who passed the T&P verification firewall
        verified_profiles = db.query(models.StudentProfile).filter(models.StudentProfile.is_verified == True).all()
        unverified_count = db.query(models.StudentProfile).filter(models.StudentProfile.is_verified == False).count()
        
        global_unrecognized = set()
        mapped_count = 0

        for profile in verified_profiles:
            try:
                if not profile.skills:
                    continue
                    
                recognized, unrecognized = normalize_skills(profile.skills)
                global_unrecognized.update(unrecognized)
                
                if recognized:
                    map_student_skills(db, profile.roll_number, recognized)
                    db.commit()
                    mapped_count += 1
            except Exception as e:
                db.rollback()
                print(f"Error processing {profile.roll_number}: {e}")
                
        print(f"✅ Backfill complete. Mapped verified skills for {mapped_count} students.")
        print(f"⏭️  Skipped {unverified_count} unverified profiles.")
        
        if global_unrecognized:
            print("\n⚠️  Unrecognized skills requiring manual alias additions:")
            for u in sorted(global_unrecognized):
                print(f" - {u}")
                
    except Exception as e:
        db.rollback()
        print(f"❌ Backfill failed: {e}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    backfill_existing_data()