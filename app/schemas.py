from pydantic import BaseModel, field_validator, Field
from typing import List, Optional
from datetime import datetime
import math

# Input Schema for User Registration
class UserCreate(BaseModel):
    email: str = Field(..., max_length=254)
    password: str
    role: Optional[str] = "student"
    full_name: Optional[str] = None
    roll_number: Optional[str] = None
    branch: Optional[str] = None
    cgpa: Optional[float] = None
    employee_id: Optional[str] = None
    designation: Optional[str] = None
    college_name: Optional[str] = None

    @field_validator('password')
    @classmethod
    def validate_password_byte_length(cls, v: str) -> str:
        if len(v.encode('utf-8')) > 72:
            raise ValueError("Password must be 72 bytes or fewer.")
        return v

# Output Schema (Ensures we never accidentally send the password hash back)
class UserResponse(BaseModel):
    id: int
    email: str
    role: str
    created_at: datetime

    class Config:
        from_attributes = True

# Input Schema for T&P Bulk Upload
class StudentLinkProfileRequest(BaseModel):
    roll_number: str
    full_name: str
    branch: str
    cgpa: Optional[float] = None

class StudentSkillAddRequest(BaseModel):
    skill: str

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

class StudentProfileDetailResponse(BaseModel):
    id: int
    roll_number: str
    official_name: str
    official_cgpa: float
    branch: str
    resume_text: Optional[str] = None
    skills: List[str]
    is_verified: bool

class AuthMeResponse(BaseModel):
    user_id: int
    email: str
    role: str
    roll_number: Optional[str] = None
    
class JobCreate(BaseModel):
    company_name: str
    role: str
    jd_text: str
    cgpa_cutoff: float
    application_open_at: Optional[datetime] = None
    application_deadline: Optional[datetime] = None
    is_active: bool = True

    @field_validator('cgpa_cutoff')
    @classmethod
    def validate_cgpa_cutoff(cls, v: float) -> float:
        if math.isnan(v) or math.isinf(v):
            raise ValueError("CGPA must be a finite number.")
        if v < 0.0 or v > 10.0:
            raise ValueError("CGPA must be between 0 and 10.")
        return v

class JobResponse(JobCreate):
    id: int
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
    correct_option: Optional[str] = None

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

    @field_validator('answers')
    @classmethod
    def validate_answers_size(cls, v: dict[int, str]) -> dict[int, str]:
        if len(v) > 20:
            raise ValueError("Too many answers submitted. Maximum is 20.")
        for ans in v.values():
            if len(ans) > 5:
                raise ValueError("Answer string is too long.")
        return v

from enum import Enum

class ApplicationStatus(str, Enum):
    APPLIED = "Applied"
    SHORTLISTED = "Shortlisted"
    INTERVIEW = "Interview"
    SELECTED = "Selected"
    PLACED = "Placed"
    REJECTED = "Rejected"
    WITHDRAWN = "Withdrawn"

class ApplicationStatusUpdate(BaseModel):
    status: ApplicationStatus

class ApplicantResponse(BaseModel):
    application_id: int
    roll_number: str
    student_name: str
    cgpa: float
    branch: str
    skills: List[str]
    applied_at: datetime
    status: str
    updated_at: datetime

    class Config:
        from_attributes = True

class StudentApplicationResponse(BaseModel):
    application_id: int
    job_id: int
    company_name: str
    role: str
    status: str
    applied_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class TestHistoryResponse(BaseModel):
    category: str
    score_percentage: float
    taken_at: datetime

class TestHistoryListResponse(BaseModel):
    total_attempts: int
    best_score_by_category: dict[str, float]
    history: List[TestHistoryResponse]

class StudentDetailTestHistory(BaseModel):
    category: str
    score_percentage: float
    taken_at: datetime

class StudentDetailApplication(BaseModel):
    job_id: int
    company_name: str
    role: str
    status: str
    applied_at: datetime

class StudentDetailResponse(BaseModel):
    roll_number: str
    official_name: str
    branch: str
    cgpa: float
    is_verified: bool
    is_linked: bool = False
    canonical_skills: List[str]
    test_history: List[StudentDetailTestHistory]
    applications: List[StudentDetailApplication]

    class Config:
        from_attributes = True

class StudentLinkRequest(BaseModel):
    email: str = Field(..., max_length=254)

    @field_validator('email')
    @classmethod
    def validate_email(cls, v: str) -> str:
        clean = v.strip()
        if not clean:
            raise ValueError("Email cannot be empty.")
        if len(clean) > 254:
            raise ValueError("Email exceeds maximum length of 254 characters.")
        return clean

class StudentLinkResponse(BaseModel):
    message: str
    roll_number: str
    user_id: int
    email: str

class StudentLinkPreviewResponse(BaseModel):
    roll_number: str
    official_name: Optional[str] = None
    user_id: int
    email: str
