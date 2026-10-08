from sqlalchemy import text
from sqlalchemy import Column, Integer, String, Boolean, Float, Text, ForeignKey, DateTime, TIMESTAMP, UniqueConstraint
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.sql import func
import uuid
from .database import Base
from sqlalchemy.dialects.postgresql import UUID

class TestSession(Base):
    __tablename__ = "test_sessions"
    __table_args__ = {'extend_existing': True}

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    student_roll_number = Column(String, ForeignKey("tnp_master_data.roll_number", ondelete="CASCADE"), nullable=False, index=True)
    category = Column(String, nullable=False, index=True)
    question_ids = Column(ARRAY(Integer), nullable=False)
    started_at = Column(TIMESTAMP(timezone=True), server_default=text('now()'), nullable=False)
    expires_at = Column(TIMESTAMP(timezone=True), nullable=True)
    submitted_at = Column(TIMESTAMP(timezone=True), nullable=True)
    status = Column(String, nullable=False, server_default='active', index=True)

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(String, nullable=False) # 'student', 'tnp', 'recruiter'
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    profile = relationship("StudentProfile", back_populates="user", uselist=False)

class TnPMasterData(Base):
    __tablename__ = "tnp_master_data"
    
    roll_number = Column(String, primary_key=True, index=True)
    official_name = Column(String, nullable=False)
    official_cgpa = Column(Float, nullable=False)
    branch = Column(String, nullable=False)

class StudentProfile(Base):
    __tablename__ = "student_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    roll_number = Column(String, ForeignKey("tnp_master_data.roll_number"), unique=True)
    resume_text = Column(Text, nullable=True)
    skills = Column(ARRAY(String), default=[])
    is_verified = Column(Boolean, default=False)

    user = relationship("User", back_populates="profile")




class JobDrive(Base):
    __tablename__ = "job_drives"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, nullable=False)
    company_name = Column(String, nullable=False)
    role = Column(String, nullable=False)
    jd_text = Column(Text, nullable=False)
    cgpa_cutoff = Column(Float, nullable=False)
    is_active = Column(Boolean, server_default='TRUE', nullable=False)
    created_at = Column(TIMESTAMP(timezone=True), server_default=text('now()'), nullable=False)
    application_open_at = Column(TIMESTAMP(timezone=True), nullable=True)
    application_deadline = Column(TIMESTAMP(timezone=True), nullable=True)

class Application(Base):
    __tablename__ = "applications"
    __table_args__ = (
        UniqueConstraint(
            'student_roll_number',
            'job_id',
            name='uix_student_job_application'
        ),
        {'extend_existing': True}
    )

    id = Column(Integer, primary_key=True, nullable=False)
    student_roll_number = Column(String, ForeignKey("tnp_master_data.roll_number", ondelete="CASCADE"), nullable=False)
    job_id = Column(Integer, ForeignKey("job_drives.id", ondelete="CASCADE"), nullable=False)
    status = Column(String, server_default='Applied', nullable=False) # e.g., Applied, Shortlisted, Rejected
    applied_at = Column(TIMESTAMP(timezone=True), server_default=text('now()'), nullable=False)
    updated_at = Column(TIMESTAMP(timezone=True), server_default=text('now()'), nullable=False)

class ApplicationStatusHistory(Base):
    __tablename__ = "application_status_history"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, nullable=False)
    application_id = Column(Integer, ForeignKey("applications.id", ondelete="CASCADE"), nullable=False)
    old_status = Column(String, nullable=True)
    new_status = Column(String, nullable=False)
    changed_by_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    changed_at = Column(TIMESTAMP(timezone=True), server_default=text('now()'), nullable=False)

class AptitudeQuestion(Base):
    __tablename__ = "aptitude_questions"
    __table_args__ = {'extend_existing': True} # Tells SQLAlchemy to safely merge with the existing table

    id = Column(Integer, primary_key=True, nullable=False)
    category = Column(String, nullable=False, index=True) # Matches the existing column in your database
    question_text = Column(Text, nullable=False)
    option_a = Column(String, nullable=False)
    option_b = Column(String, nullable=False)
    option_c = Column(String, nullable=False)
    option_d = Column(String, nullable=False)
    correct_option = Column(String, nullable=False)
    # Removed created_at to perfectly match your Supabase schema

class TestResult(Base):
    __tablename__ = "test_results"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, nullable=False)
    student_roll_number = Column(String, ForeignKey("tnp_master_data.roll_number", ondelete="CASCADE"), nullable=False)
    category = Column(String, nullable=False)
    score_percentage = Column(Float, nullable=False)
    taken_at = Column(TIMESTAMP(timezone=True), server_default=text('now()'), nullable=False)


class CanonicalSkill(Base):
    __tablename__ = "canonical_skills"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, nullable=False)
    name = Column(String, unique=True, index=True, nullable=False)

class StudentSkillMap(Base):
    __tablename__ = "student_skill_map"
    __table_args__ = (
        UniqueConstraint('roll_number', 'skill_id', name='uix_student_skill'),
        {'extend_existing': True}
    )

    id = Column(Integer, primary_key=True, nullable=False)
    roll_number = Column(String, ForeignKey("tnp_master_data.roll_number", ondelete="CASCADE"), nullable=False, index=True)
    skill_id = Column(Integer, ForeignKey("canonical_skills.id", ondelete="CASCADE"), nullable=False, index=True)

class JobRequirement(Base):
    __tablename__ = "job_requirements"
    __table_args__ = (
        UniqueConstraint('job_id', 'skill_id', name='uix_job_skill'),
        {'extend_existing': True}
    )

    id = Column(Integer, primary_key=True, nullable=False)
    job_id = Column(Integer, ForeignKey("job_drives.id", ondelete="CASCADE"), nullable=False, index=True)
    skill_id = Column(Integer, ForeignKey("canonical_skills.id", ondelete="CASCADE"), nullable=False, index=True)

class SkillGapAnalysis(Base):
    __tablename__ = "skill_gap_analyses"
    __table_args__ = (
        UniqueConstraint('student_roll_number', 'job_id', name='uix_student_job_analysis'),
        {'extend_existing': True}
    )

    id = Column(Integer, primary_key=True, nullable=False)
    student_roll_number = Column(String, ForeignKey("tnp_master_data.roll_number", ondelete="CASCADE"), nullable=False)
    job_id = Column(Integer, ForeignKey("job_drives.id", ondelete="CASCADE"), nullable=False)
    
    match_percentage = Column(Float, nullable=False)
    matched_skills = Column(ARRAY(String), nullable=False) 
    missing_skills = Column(ARRAY(String), nullable=False) 
    
    analyzed_at = Column(TIMESTAMP(timezone=True), server_default=text('now()'), nullable=False)