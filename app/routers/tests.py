import os
import json
import random
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from groq import Groq
from dotenv import load_dotenv
from .. import models, schemas, database
from ..oauth2 import get_current_student

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

router = APIRouter(prefix="/tests", tags=["Mock Tests"])

@router.get("/generate/{category}", response_model=list[schemas.QuestionResponse], status_code=status.HTTP_200_OK)
def generate_ai_test(category: str, limit: int = 5, db: Session = Depends(database.get_db), current_user: models.User = Depends(get_current_student)):
    """Fetches questions from DB. If empty, AI generates company-specific questions on the fly."""
    
    # 1. Check if we already have enough questions for this company
    existing_questions = db.query(models.AptitudeQuestion).filter(models.AptitudeQuestion.category == category).all()
    
    # 2. If we lack questions, use Groq to generate them
    if len(existing_questions) < limit:
        prompt = f"""
        You are an expert technical recruiter. Generate exactly {limit} multiple-choice questions 
        that are commonly asked in {category} campus placement drives. Include a mix of OOPs, 
        DBMS, and logical reasoning.
        
        Return ONLY a valid JSON list of objects. No markdown, no explanations.
        
        Required JSON format:
        [
            {{
                "question_text": "Question here",
                "option_a": "First option",
                "option_b": "Second option",
                "option_c": "Third option",
                "option_d": "Fourth option",
                "correct_option": "A" 
            }}
        ]
        """
        try:
            # Dynamic Model Selection
            active_models = client.models.list().data
            selected_model = next((m.id for m in active_models if "whisper" not in m.id.lower() and "guard" not in m.id.lower() and "canopylabs" not in m.id.lower()), None)
            
            if not selected_model:
                raise HTTPException(status_code=500, detail="No active text models found.")

            chat_completion = client.chat.completions.create(
                messages=[{"role": "user", "content": prompt}],
                model=selected_model,
                temperature=0.3,
                response_format={"type": "json_object"} # Force JSON mode (wrap list in a dict if needed, Groq handles lists well but we parse carefully)
            )
            
            response_text = chat_completion.choices[0].message.content
            
            # Groq JSON mode requires an object root, so if it returns a list, we parse it
            # To be safe against strict JSON object requirements, parse the string
            if response_text.strip().startswith("{"):
                # If wrapped in a dict
                ai_data = json.loads(response_text)
                new_questions_data = ai_data.get("questions", list(ai_data.values())[0])
            else:
                new_questions_data = json.loads(response_text)

            # 3. Save new AI-generated questions to the database permanently
            for q_data in new_questions_data:
                new_q = models.AptitudeQuestion(
                    category=category,
                    question_text=q_data["question_text"],
                    option_a=q_data["option_a"],
                    option_b=q_data["option_b"],
                    option_c=q_data["option_c"],
                    option_d=q_data["option_d"],
                    correct_option=q_data["correct_option"][-1].upper() # Ensure it's just 'A', 'B', 'C', 'D'
                )
                db.add(new_q)
            
            db.commit()
            
            # Re-fetch the newly populated questions
            existing_questions = db.query(models.AptitudeQuestion).filter(models.AptitudeQuestion.category == category).all()

        except Exception as e:
            raise HTTPException(status_code=500, detail=f"AI failed to generate questions: {str(e)}")

    # 4. Return a random batch to the student
    selected_questions = random.sample(existing_questions, min(len(existing_questions), limit))
    return selected_questions

@router.post("/submit", status_code=status.HTTP_200_OK)
def submit_test(submission: schemas.TestSubmission, db: Session = Depends(database.get_db), current_user: models.User = Depends(get_current_student)):
    if current_user.roll_number != submission.roll_number:
        raise HTTPException(status_code=403, detail="Not authorized to access another student's data")
    """Grades the test securely on the backend and saves the result."""
    student = db.query(models.TnPMasterData).filter(models.TnPMasterData.roll_number == submission.roll_number).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found.")

    total_questions = len(submission.answers)
    if total_questions == 0:
        raise HTTPException(status_code=400, detail="No answers submitted.")

    # Grade the test
    correct_count = 0
    for q_id, chosen_option in submission.answers.items():
        question = db.query(models.AptitudeQuestion).filter(models.AptitudeQuestion.id == q_id).first()
        if question and question.correct_option.upper() == chosen_option.upper():
            correct_count += 1
            
    score_percentage = (correct_count / total_questions) * 100
    
    # Save the result
    test_result = models.TestResult(
        student_roll_number=submission.roll_number,
        category=submission.category,
        score_percentage=score_percentage
    )
    db.add(test_result)
    db.commit()
    
    return {
        "status": "success",
        "score_percentage": score_percentage,
        "correct_answers": correct_count,
        "total_questions": total_questions
    }