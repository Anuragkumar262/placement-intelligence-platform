import sys
import os
import logging
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
from groq import Groq
from app.database import SessionLocal
from app import models
from app.services.skill_normalizer import normalize_skills
from app.services.skill_db_manager import map_job_requirements

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def backfill_job_requirements():
    db = SessionLocal()
    try:
        jobs = db.query(models.JobDrive).all()
        print(f"Found {len(jobs)} job drives to process.")
        
        # Dynamically select active model using the project pattern
        active_models = client.models.list().data
        selected_model = None
        for m in active_models:
            if "whisper" not in m.id.lower() and "canopylabs" not in m.id.lower() and "guard" not in m.id.lower():
                selected_model = m.id
                break
                
        if not selected_model:
            print("❌ No active text models found on this Groq account.")
            return

        success_count = 0
        for job in jobs:
            try:
                if not job.jd_text:
                    continue
                
                prompt = f"""
                Extract all technical skills required from the job description below.
                Return ONLY a valid JSON object with a single key 'skills' containing a list of strings.
                
                Job Description:
                {job.jd_text}
                """
                
                chat_completion = client.chat.completions.create(
                    messages=[{"role": "user", "content": prompt}],
                    model=selected_model,
                    temperature=0,
                    response_format={"type": "json_object"}
                )
                
                response_text = chat_completion.choices[0].message.content
                import json
                ai_data = json.loads(response_text.strip())
                extracted_skills = ai_data.get("skills", [])
                
                recognized, unrecognized = normalize_skills(extracted_skills)
                
                if recognized:
                    map_job_requirements(db, job.id, recognized)
                    db.commit()
                    success_count += 1
                    print(f"✅ Mapped {len(recognized)} skills for Job ID {job.id} ({job.role})")
                else:
                    print(f"⚠️ No recognized skills found for Job ID {job.id}")
                    
            except Exception as e:
                db.rollback()
                logging.exception(f"Failed to backfill requirements for Job ID {job.id}")
                print(f"❌ Error processing Job ID {job.id}: {e}")
                
        print(f"\n✨ Backfill complete. Successfully processed {success_count}/{len(jobs)} jobs.")
        
    finally:
        db.close()

if __name__ == "__main__":
    backfill_job_requirements()