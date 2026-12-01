-- ==============================================================================
-- DRAFT SCHEMA MIGRATION: HISTORICAL PLACEMENT INTELLIGENCE & BENCHMARKING
-- STATUS: DRAFT ONLY - DO NOT EXECUTE DIRECTLY WITHOUT EXPLICIT TPO REVIEW
-- SAFETY: 100% ADDITIVE - LEAVES ALL 13 EXISTING PRODUCTION TABLES COMPLETELY INTACT
-- ==============================================================================

-- 1. Provenance and Source Report Registry
CREATE TABLE IF NOT EXISTS public_placement_reports (
    id SERIAL PRIMARY KEY,
    report_title VARCHAR(255) NOT NULL,
    source_filename VARCHAR(255) NOT NULL,
    academic_year VARCHAR(20) NOT NULL,
    source_type VARCHAR(50) NOT NULL, -- 'PUBLIC_INSTITUTIONAL_REPORT', 'STATUTORY_AGGREGATE_REPORT', 'TPO_OFFICIAL_RECORD', 'SYNTHETIC_TEST_DATA'
    publisher VARCHAR(255),
    license VARCHAR(255),
    sha256_checksum VARCHAR(64),
    verification_status VARCHAR(50) DEFAULT 'PENDING_TPO_VERIFICATION', -- 'PENDING_TPO_VERIFICATION', 'VERIFIED', 'REJECTED'
    verified_by_user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 2. Historical Recruitment Drives (Multi-year company visit records)
CREATE TABLE IF NOT EXISTS historical_placement_drives (
    id SERIAL PRIMARY KEY,
    report_id INTEGER REFERENCES public_placement_reports(id) ON DELETE SET NULL,
    company_name VARCHAR(255) NOT NULL,
    role_title VARCHAR(255) NOT NULL,
    academic_year VARCHAR(20) NOT NULL,
    cgpa_cutoff FLOAT DEFAULT 6.0,
    min_ctc_lpa FLOAT,
    max_ctc_lpa FLOAT,
    avg_ctc_lpa FLOAT,
    median_ctc_lpa FLOAT,
    total_eligible INTEGER,
    total_applied INTEGER,
    total_shortlisted INTEGER,
    total_selected INTEGER,
    required_skills VARCHAR(100)[] DEFAULT '{}',
    is_top_achiever_highlight BOOLEAN DEFAULT FALSE, -- Flagged true if single marketing highlight; excluded from cohort median
    source_type VARCHAR(50) NOT NULL,
    verification_status VARCHAR(50) DEFAULT 'VERIFIED',
    notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    CONSTRAINT uix_historical_drive UNIQUE (company_name, role_title, academic_year)
);

-- 3. Historical Placed Student Benchmarks (Anonymized alumni profile observations)
CREATE TABLE IF NOT EXISTS historical_placed_students (
    id SERIAL PRIMARY KEY,
    historical_drive_id INTEGER REFERENCES historical_placement_drives(id) ON DELETE CASCADE,
    company_name VARCHAR(255) NOT NULL,
    role_title VARCHAR(255) NOT NULL,
    academic_year VARCHAR(20) NOT NULL,
    branch VARCHAR(50),
    student_cgpa FLOAT NOT NULL,
    aptitude_score_pct FLOAT,
    verified_skills VARCHAR(100)[] DEFAULT '{}',
    project_count INTEGER DEFAULT 1,
    certifications_count INTEGER DEFAULT 0,
    has_internship BOOLEAN DEFAULT FALSE,
    offered_ctc_lpa FLOAT,
    is_anonymized BOOLEAN DEFAULT TRUE,
    source_type VARCHAR(50) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 4. Materialized/Aggregated Company Intelligence Benchmarks
CREATE TABLE IF NOT EXISTS historical_company_benchmarks (
    id SERIAL PRIMARY KEY,
    company_name VARCHAR(255) NOT NULL,
    role_title VARCHAR(255) NOT NULL,
    total_years_tracked INTEGER DEFAULT 1,
    total_students_placed INTEGER DEFAULT 0,
    overall_avg_ctc_lpa FLOAT,
    overall_median_ctc_lpa FLOAT,
    avg_placed_cgpa FLOAT,
    top_placed_skills VARCHAR(100)[] DEFAULT '{}',
    package_distribution JSONB DEFAULT '{}'::jsonb,
    last_updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    CONSTRAINT uix_company_role_benchmark UNIQUE (company_name, role_title)
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_hist_drives_company ON historical_placement_drives(company_name);
CREATE INDEX IF NOT EXISTS idx_hist_drives_year ON historical_placement_drives(academic_year);
CREATE INDEX IF NOT EXISTS idx_hist_placed_company ON historical_placed_students(company_name);
CREATE INDEX IF NOT EXISTS idx_hist_placed_skills ON historical_placed_students USING GIN(verified_skills);
