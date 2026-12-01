from pydantic import BaseModel, ConfigDict
from typing import List, Optional, Dict, Any

class CompanySummaryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    company_name: str
    years_count: int
    years_active: List[str]
    roles_count: int
    roles_offered: List[str]
    total_selections: int
    source_types: List[str]
    is_verified: bool

class SalaryMetricsResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    sample_size: int
    min_ctc_lpa: Optional[float] = None
    max_ctc_lpa: Optional[float] = None
    avg_ctc_lpa: Optional[float] = None
    median_ctc_lpa: Optional[float] = None
    top_package_highlight_lpa: Optional[float] = None
    highlight_exclusion_applied: Optional[bool] = False
    unit: Optional[str] = "INR Lakhs Per Annum (LPA)"
    data_limitation: Optional[str] = None

class CompanyDetailResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    company_name: str
    tracked_academic_years: List[str]
    roles_offered: List[str]
    salary_analytics: SalaryMetricsResponse
    drives_history: List[Dict[str, Any]]

class YoYTrendResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    academic_year: str
    companies_count: int
    total_selections: int
    avg_ctc_lpa: Optional[float] = None
    median_ctc_lpa: Optional[float] = None
    sample_size: int

class SkillFrequencyItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    skill: str
    frequency_count: int
    frequency_percentage: float
    importance_tier: str

class RoleSkillFrequencyResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    company_name: str
    role_title: str
    total_observations: int
    skills: List[SkillFrequencyItem]

class BenchmarkFitRequest(BaseModel):
    company_name: str
    role_title: str
    # If not provided, will be fetched from current student session
    custom_cgpa: Optional[float] = None
    custom_skills: Optional[List[str]] = None
    custom_aptitude_pct: Optional[float] = None

class BenchmarkFitResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    company_name: str
    role_title: str
    readiness_index_percentage: float
    status_tier: str
    is_cgpa_eligible: bool
    total_students_placed: Optional[int] = 0
    package_stats: Optional[Dict[str, Any]] = None
    cgpa_comparison: Dict[str, Any]
    skills_comparison: Dict[str, Any]
    aptitude_comparison: Dict[str, Any]
    placed_profiles_analysis: Optional[Dict[str, Any]] = None
    career_optimization_roadmap: Optional[Dict[str, Any]] = None
    evidence_grounded_steps: List[str]
    benchmark_sample_size: int
    disclaimer: str

class PreviewImportRequest(BaseModel):
    csv_text: str
    academic_year: str
    source_type: str = "TPO_OFFICIAL_RECORD"
