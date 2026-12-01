import os
import json
import random
import logging
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from dotenv import load_dotenv
from .. import models, schemas, database
from ..oauth2 import get_current_student
from ..services.groq_client import LazyGroqClient

load_dotenv()
client = LazyGroqClient()

router = APIRouter(prefix="/tests", tags=["Mock Tests"])

from datetime import datetime, timedelta, timezone

@router.get("/generate/{category}", response_model=schemas.TestSessionResponse, status_code=status.HTTP_200_OK)
def generate_ai_test(category: str, limit: int = Query(5, ge=1, le=20), db: Session = Depends(database.get_db), current_user: models.User = Depends(get_current_student)):
    """Fetches questions from DB. If empty, AI generates company-specific questions on the fly."""
    if not current_user.roll_number:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please complete your student profile and link your roll number before taking mock tests."
        )

    # 0. Check for an existing active session
    existing_session = db.query(models.TestSession).filter(
        models.TestSession.student_roll_number == current_user.roll_number,
        models.TestSession.category == category,
        models.TestSession.status == "active"
    ).first()

    if existing_session:
        # Load questions for the existing session
        selected_questions = db.query(models.AptitudeQuestion).filter(
            models.AptitudeQuestion.id.in_(existing_session.question_ids)
        ).all()

        if len(selected_questions) != len(existing_session.question_ids):
            raise HTTPException(status_code=500, detail="Database integrity error: some questions for this active session no longer exist.")

        # Reorder them to match the original array order if needed, but not strictly necessary for this assignment unless specified.
        # Just return them directly.

        return schemas.TestSessionResponse(
            session_id=existing_session.id,
            category=existing_session.category,
            questions=selected_questions,
            expires_at=existing_session.expires_at
        )

    # 1. Check if we already have enough questions for this company
    existing_questions = db.query(models.AptitudeQuestion).filter(models.AptitudeQuestion.category == category).all()

    # 2. If we lack questions, use Groq to generate them
    if len(existing_questions) < limit:
        prompt = f"""
        You are an expert technical recruiter. Generate exactly {limit} multiple-choice questions
        that are commonly asked in {category} campus placement drives. Include a mix of OOPs,
        DBMS, and logical reasoning.

        Return ONLY a valid JSON object with a single key 'questions' containing a list of objects. No markdown, no explanations.

        Required JSON format:
        {{
            "questions": [
                {{
                    "question_text": "Question here",
                    "option_a": "First option",
                    "option_b": "Second option",
                    "option_c": "Third option",
                    "option_d": "Fourth option",
                    "correct_option": "A"
                }}
            ]
        }}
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
                new_questions_data = ai_data.get("questions", list(ai_data.values())[0] if ai_data else [])
            else:
                new_questions_data = json.loads(response_text)

            if not isinstance(new_questions_data, list):
                raise ValueError("Expected a list of questions.")

            if len(new_questions_data) == 0:
                raise ValueError("Generated questions list is empty.")

            validated_questions = []
            # Validate structure safely before inserting
            for q in new_questions_data:
                if not isinstance(q, dict):
                    raise ValueError("Each question must be an object.")

                for k in ["question_text", "option_a", "option_b", "option_c", "option_d", "correct_option"]:
                    if k not in q:
                        raise ValueError(f"Missing required field {k} in generated question.")
                    val = q[k]
                    if not isinstance(val, str):
                        raise ValueError(f"Field {k} must be a string.")
                    if not val.strip():
                        raise ValueError(f"Field {k} cannot be empty.")

                raw_ans = q["correct_option"].strip().upper()
                if raw_ans not in ["A", "B", "C", "D", "OPTION A", "OPTION B", "OPTION C", "OPTION D"]:
                    raise ValueError(f"Invalid correct_option format: {q['correct_option']}")
                norm_ans = raw_ans[-1]

                validated_questions.append({
                    "question_text": q["question_text"].strip(),
                    "option_a": q["option_a"].strip(),
                    "option_b": q["option_b"].strip(),
                    "option_c": q["option_c"].strip(),
                    "option_d": q["option_d"].strip(),
                    "correct_option": norm_ans
                })

            # 3. Save new AI-generated questions to the database permanently
            for q_data in validated_questions:
                new_q = models.AptitudeQuestion(
                    category=category,
                    question_text=q_data["question_text"],
                    option_a=q_data["option_a"],
                    option_b=q_data["option_b"],
                    option_c=q_data["option_c"],
                    option_d=q_data["option_d"],
                    correct_option=q_data["correct_option"]
                )
                db.add(new_q)

            db.commit()

            # Re-fetch the newly populated questions
            existing_questions = db.query(models.AptitudeQuestion).filter(models.AptitudeQuestion.category == category).all()

        except HTTPException:
            db.rollback()
            raise
        except Exception as e:
            db.rollback()
            logging.exception("AI test generation failed")
            raise HTTPException(status_code=500, detail="Unable to generate assessment at this time.")

    # 4. Return a random batch to the student
    selected_questions = random.sample(existing_questions, min(len(existing_questions), limit))

    # Create the session
    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(minutes=30)

    new_session = models.TestSession(
        student_roll_number=current_user.roll_number,
        category=category,
        question_ids=[q.id for q in selected_questions],
        started_at=now,
        expires_at=expires_at,
        status="active"
    )
    try:
        db.add(new_session)
        db.commit()
        db.refresh(new_session)
    except Exception as e:
        db.rollback()
        logging.exception("Failed to create test session")
        raise HTTPException(status_code=500, detail="Unable to start assessment at this time.")

    return schemas.TestSessionResponse(
        session_id=new_session.id,
        category=new_session.category,
        questions=selected_questions,
        expires_at=new_session.expires_at
    )

@router.post("/submit", status_code=status.HTTP_200_OK)
def submit_test(submission: schemas.TestSubmission, db: Session = Depends(database.get_db), current_user: models.User = Depends(get_current_student)):
    """Grades the test securely on the backend using the TestSession as the source of truth."""
    if not current_user.roll_number:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Please complete your student profile and link your roll number.")

    # 1. Fetch session and lock it to prevent double-submit
    session = db.query(models.TestSession).filter(models.TestSession.id == submission.session_id).with_for_update().first()

    if not session:
        raise HTTPException(status_code=404, detail="Test session not found.")

    # 2. Check ownership
    if session.student_roll_number != current_user.roll_number:
        raise HTTPException(status_code=403, detail="Not authorized to access another student's test session.")

    # 3. Check status
    if session.status == "submitted":
        raise HTTPException(status_code=409, detail="Test session has already been submitted.")
    if session.status == "expired":
        raise HTTPException(status_code=409, detail="Test session has expired.")

    # 4. Check expiration
    now = datetime.now(timezone.utc)
    if session.expires_at and session.expires_at < now:
        session.status = "expired"
        db.commit()
        raise HTTPException(status_code=409, detail="Test session has expired.")

    # 5. Exact question set validation
    submitted_ids = set(submission.answers.keys())
    expected_ids = set(session.question_ids)

    if submitted_ids != expected_ids:
        raise HTTPException(status_code=400, detail="Submitted answers do not match the assigned test questions.")

    # 6 & 7. Answer validation and scoring
    allowed_options = {"A", "B", "C", "D"}
    correct_count = 0
    results_breakdown = []

    for q_id in session.question_ids:
        raw_ans = submission.answers.get(q_id)
        if raw_ans is None:
            raise HTTPException(status_code=400, detail="Missing answer for an assigned question.")

        clean_ans = raw_ans.strip().upper()
        if clean_ans not in allowed_options:
            raise HTTPException(status_code=400, detail=f"Invalid answer option. Must be one of A, B, C, D.")

        question = db.query(models.AptitudeQuestion).filter(models.AptitudeQuestion.id == q_id).first()
        if not question:
            # DB integrity error: question assigned to session no longer exists
            db.rollback()
            raise HTTPException(status_code=500, detail="Database integrity error: assigned question missing.")

        correct_key = question.correct_option.strip().upper()
        is_correct = (correct_key == clean_ans)
        if is_correct:
            correct_count += 1

        opt_dict = {
            "A": question.option_a,
            "B": question.option_b,
            "C": question.option_c,
            "D": question.option_d,
        }

        correct_text = opt_dict.get(correct_key, "")
        user_text = opt_dict.get(clean_ans, "")
        
        if is_correct:
            explanation = f"Option {correct_key} ('{correct_text}') is correct. Great job!"
        else:
            explanation = f"Option {correct_key} ('{correct_text}') is the correct choice. You selected Option {clean_ans} ('{user_text}')."

        results_breakdown.append({
            "question_id": q_id,
            "question_text": question.question_text,
            "user_answer": clean_ans,
            "correct_answer": correct_key,
            "is_correct": is_correct,
            "user_answer_text": user_text,
            "correct_answer_text": correct_text,
            "options": opt_dict,
            "explanation": explanation
        })

    # 8. Server-side scoring
    total_questions = len(session.question_ids)
    score_percentage = (correct_count / total_questions) * 100

    # 9. TestResult creation
    test_result = models.TestResult(
        student_roll_number=session.student_roll_number,
        category=session.category,
        score_percentage=score_percentage
    )
    db.add(test_result)

    # 10. Update session
    session.status = "submitted"
    session.submitted_at = now

    # Commit atomically
    db.commit()

    # 11. Response
    return {
        "status": "success",
        "score_percentage": score_percentage,
        "category": session.category,
        "message": "Test submitted successfully.",
        "results_breakdown": results_breakdown,
        "total_questions": total_questions,
        "correct_count": correct_count
    }
@router.get("/history", response_model=schemas.TestHistoryListResponse, status_code=status.HTTP_200_OK)
def get_test_history(db: Session = Depends(database.get_db), current_user: models.User = Depends(get_current_student)):
    results = db.query(models.TestResult).filter(models.TestResult.student_roll_number == current_user.roll_number).order_by(models.TestResult.taken_at.desc()).all()

    history = []
    best_scores = {}

    for r in results:
        history.append({
            "category": r.category,
            "score_percentage": r.score_percentage,
            "taken_at": r.taken_at
        })
        if r.category not in best_scores or r.score_percentage > best_scores[r.category]:
            best_scores[r.category] = r.score_percentage

    return {
        "total_attempts": len(results),
        "best_score_by_category": best_scores,
        "history": history
    }
