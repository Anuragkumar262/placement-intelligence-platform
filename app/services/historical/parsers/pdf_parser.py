"""
PDF Parser for Institutional Placement Reports.
Extracts tabular placement data and aggregate statistics from public PDF documents.
Ensures PII (Student Name, University Registration Number) is REDACTED before storage.
"""

import os
import re
import pymupdf
from typing import List, Dict, Any, Optional

class PDFPlacementParser:
    
    @staticmethod
    def parse_mangalam_placement_pdf(pdf_path: str) -> Dict[str, Any]:
        """
        Parses Mangalam College of Engineering Placement Details PDF.
        Extracts company-wise placement counts, branch breakdowns, and on/off campus flags.
        REDACTS student names and university register numbers for privacy.
        """
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"File not found: {pdf_path}")
            
        doc = pymupdf.open(pdf_path)
        total_pages = len(doc)
        
        records = []
        company_counts = {}
        branch_counts = {}
        on_campus_count = 0
        off_campus_count = 0
        
        # Regex patterns for tabular row extraction
        # Sample table columns: SL NO | STUDENT NAME | UNIVERSITY REG NO | BRANCH | YEAR | ON/OFF CAMPUS | EMPLOYER
        for page_idx in range(1, total_pages): # Page 0 is title page
            page = doc[page_idx]
            text = page.get_text("text")
            lines = [line.strip() for line in text.splitlines() if line.strip()]
            
            # Identify numbered rows
            i = 0
            while i < len(lines):
                line = lines[i]
                if line.isdigit() and int(line) < 1000:
                    sl_no = int(line)
                    # Look ahead for student name, reg_no, branch, year, mode, employer
                    # Typically 6 fields follow: Name, RegNo, Branch, Year, Mode, Employer
                    # Let's collect items up to next digit or header
                    chunk = []
                    j = i + 1
                    while j < len(lines) and not (lines[j].isdigit() and int(lines[j]) == sl_no + 1) and len(chunk) < 8:
                        if lines[j].upper() in ["SL NO:", "STUDENT NAME", "BRANCH", "YEAR OF PASSING", "NAME OF THE EMPLOYER"]:
                            j += 1
                            continue
                        chunk.append(lines[j])
                        j += 1
                    
                    if len(chunk) >= 4:
                        # Extract branch, year, mode, employer safely
                        branch = None
                        year = "2024"
                        mode = "ON CAMPUS"
                        employer = "Unknown"
                        
                        # Look for known branches
                        for c in chunk:
                            if c.upper() in ["ME", "CSE", "ECE", "CE", "EEE", "MBA", "MCA", "IT"]:
                                branch = c.upper()
                            elif "202" in c:
                                year = c
                            elif "OFF CAMPUS" in c.upper():
                                mode = "OFF CAMPUS"
                            elif "ON CAMPUS" in c.upper():
                                mode = "ON CAMPUS"
                        
                        # The employer is usually the last 1 or 2 strings in the chunk
                        possible_employer = chunk[-1]
                        if possible_employer.upper() in ["ON CAMPUS", "OFF CAMPUS", "ME", "CSE", "ECE", "CE", "2024"]:
                            if len(chunk) >= 2:
                                possible_employer = chunk[-2]
                        if possible_employer:
                            employer = possible_employer.strip()
                            
                        # Anonymized record - NO student name, NO university reg no
                        rec = {
                            "source_document": os.path.basename(pdf_path),
                            "page_number": page_idx + 1,
                            "academic_year": "2023-24",
                            "branch": branch or "UNKNOWN",
                            "recruitment_mode": mode,
                            "company_name": employer,
                            "role_title": "Graduate Engineer Trainee / Associate", # Default generalized role
                            "offered_ctc_lpa": None, # Package not published in this specific table
                            "is_anonymized": True,
                            "source_type": "PUBLIC_INSTITUTIONAL_REPORT",
                            "extraction_confidence": 0.88
                        }
                        records.append(rec)
                        
                        # Update aggregates
                        company_counts[employer] = company_counts.get(employer, 0) + 1
                        if branch:
                            branch_counts[branch] = branch_counts.get(branch, 0) + 1
                        if mode == "ON CAMPUS":
                            on_campus_count += 1
                        else:
                            off_campus_count += 1
                            
                    i = j
                else:
                    i += 1
                    
        return {
            "source_document": os.path.basename(pdf_path),
            "institution_name": "Mangalam College of Engineering",
            "academic_year": "2023-24",
            "total_extracted_records": len(records),
            "unique_companies_count": len(company_counts),
            "branch_distribution": branch_counts,
            "recruitment_mode_counts": {
                "on_campus": on_campus_count,
                "off_campus": off_campus_count
            },
            "top_recruiting_companies": sorted(company_counts.items(), key=lambda x: x[1], reverse=True)[:10],
            "anonymized_records": records
        }

    @staticmethod
    def parse_nirf_engineering_pdf(pdf_path: str) -> Dict[str, Any]:
        """
        Parses NIRF Engineering DCS Report (India Rankings).
        Extracts 3-year statutory cohort placement figures: graduating count, placed count, median salary.
        """
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"File not found: {pdf_path}")
            
        doc = pymupdf.open(pdf_path)
        
        # NIRF reports place UG 4-year placement tables on Page 2
        page_2_text = doc[1].get_text("text") if len(doc) > 1 else ""
        
        # Extract institution name from Page 1
        page_1_text = doc[0].get_text("text")
        inst_match = re.search(r"Institute Name:\s*([^\n\r]+)", page_1_text)
        institution_name = inst_match.group(1).strip() if inst_match else "NIRF Reporting Institution"
        
        yearly_stats = []
        # Pattern for NIRF UG table lines:
        # e.g., 2021-22 \n 426 \n 352 \n 1896000(Eighteen Lakhs Ninety Six Thousand)
        year_blocks = re.findall(r"(202\d-\d\d)\s+(\d+)\s+(\d+)\s+(\d+)\s*\(([^)]+)\)", page_2_text)
        
        for y, graduating, placed, salary_rs, salary_words in year_blocks:
            salary_num = float(salary_rs)
            salary_lpa = round(salary_num / 100000.0, 2)
            yearly_stats.append({
                "academic_year": y,
                "graduating_students": int(graduating),
                "placed_students": int(placed),
                "placement_rate_pct": round((int(placed) / int(graduating)) * 100, 2) if int(graduating) > 0 else None,
                "median_salary_inr": salary_num,
                "median_salary_lpa": salary_lpa,
                "salary_in_words": salary_words.strip(),
                "metric_type": "STATUTORY_INSTITUTIONAL_MEDIAN"
            })
            
        return {
            "source_document": os.path.basename(pdf_path),
            "institution_name": institution_name,
            "report_type": "NIRF_ENGINEERING_DCS",
            "source_type": "STATUTORY_AGGREGATE_REPORT",
            "program": "UG [4 Years Program(s)]",
            "historical_cohorts": yearly_stats,
            "extraction_confidence": 0.98,
            "data_limitation": "Statutory institutional-level aggregate only. Does not contain company-wise or skill-wise breakdowns."
        }
