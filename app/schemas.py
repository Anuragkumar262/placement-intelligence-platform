from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

# Input Schema for User Registration
class UserCreate(BaseModel):
    email: str
    password: str

# Output Schema (Ensures we never accidentally send the password hash back)
class UserResponse(BaseModel):
    id: int
    email: str
    role: str
    created_at: datetime

    class Config:
        from_attributes = True

# Input Schema for T&P Bulk Upload
class TnPMasterCreate(BaseModel):
    roll_number: str
    official_name: str
    official_cgpa: float
    branch: str

# Schema for returning a Student Profile
class StudentProfileResponse(BaseModel):
    id: int
    roll_number: Optional[str] = None
    skills: List[str]
    is_verified: bool

    class Config:
        from_attributes = True
    
class JobCreate(BaseModel):
    company_name: str
    role: str
    jd_text: str
    cgpa_cutoff: float

class JobResponse(JobCreate):
    id: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

class ApplicationRequest(BaseModel):
    job_id: int

    class Config:
        extra = "forbid"

class QuestionCreate(BaseModel):
    category: str
    question_text: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    correct_option: str

class QuestionResponse(BaseModel):
    id: int
    question_text: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str

    class Config:
        from_attributes = True

from uuid import UUID as PyUUID

class TestSessionResponse(BaseModel):
    session_id: PyUUID
    category: str
    questions: List[QuestionResponse]
    expires_at: Optional[datetime] = None

class TestSubmission(BaseModel):
    session_id: PyUUID
    answers: dict[int, str]