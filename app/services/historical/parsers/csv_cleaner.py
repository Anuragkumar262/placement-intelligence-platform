"""
CSV Cleaner & Normalizer for Third-Party Placement Datasets.
Cleans raw CSV benchmark datasets, normalizes units (INR -> LPA),
preserves NULL values without zeroing, and creates data/processed copies.
"""

import os
import csv
import json
from typing import Dict, Any, List, Optional

class PlacementCSVCleaner:
    
    @staticmethod
    def clean_campus_recruitment_csv(raw_csv_path: str, output_json_path: Optional[str] = None) -> Dict[str, Any]:
        """
        Cleans and normalizes the open Campus Recruitment dataset (Ben Roshan / Kaggle / HF mirror).
        - Validates expected headers.
        - Casts percentage values (ssc_p, hsc_p, degree_p, etest_p, mba_p) to floats.
        - Normalizes salary: if unplaced, salary is None (NULL, never 0.0).
        - Computes salary_lpa = round(salary / 100000.0, 2).
        - Strips PII / index duplicates.
        """
        if not os.path.exists(raw_csv_path):
            raise FileNotFoundError(f"Raw CSV file not found: {raw_csv_path}")
            
        expected_cols = {
            "sl_no", "gender", "ssc_p", "ssc_b", "hsc_p", "hsc_b", 
            "hsc_s", "degree_p", "degree_t", "workex", "etest_p", 
            "specialisation", "mba_p", "status", "salary"
        }
        
        valid_records = []
        rejected_rows = []
        placed_salaries_lpa = []
        placed_count = 0
        unplaced_count = 0
        
        with open(raw_csv_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            headers = set(reader.fieldnames or [])
            
            missing_headers = expected_cols - headers
            if missing_headers:
                raise ValueError(f"CSV schema mismatch. Missing required columns: {missing_headers}")
                
            for row_idx, row in enumerate(reader, start=2): # 1-indexed, header is line 1
                try:
                    # Academic percentages
                    ssc_p = float(row["ssc_p"]) if row["ssc_p"] else None
                    hsc_p = float(row["hsc_p"]) if row["hsc_p"] else None
                    degree_p = float(row["degree_p"]) if row["degree_p"] else None
                    etest_p = float(row["etest_p"]) if row["etest_p"] else None
                    mba_p = float(row["mba_p"]) if row["mba_p"] else None
                    
                    status = row["status"].strip()
                    is_placed = (status.lower() == "placed")
                    
                    # Handle salary - unplaced students must have salary = None, NEVER 0.0
                    raw_salary = row.get("salary", "").strip()
                    salary_inr = None
                    salary_lpa = None
                    
                    if is_placed:
                        placed_count += 1
                        if raw_salary and raw_salary.lower() not in ["na", "nan", "none", "null", ""]:
                            salary_inr = float(raw_salary)
                            salary_lpa = round(salary_inr / 100000.0, 2)
                            placed_salaries_lpa.append(salary_lpa)
                    else:
                        unplaced_count += 1
                        salary_inr = None
                        salary_lpa = None
                        
                    cleaned_record = {
                        "source_row": row_idx,
                        "source_dataset": os.path.basename(raw_csv_path),
                        "degree_type": row["degree_t"].strip(),
                        "hsc_stream": row["hsc_s"].strip(),
                        "mba_specialisation": row["specialisation"].strip(),
                        "has_work_experience": (row["workex"].strip().lower() == "yes"),
                        "academic_percentages": {
                            "secondary_10th": ssc_p,
                            "higher_secondary_12th": hsc_p,
                            "undergraduate_degree": degree_p,
                            "employability_test": etest_p,
                            "postgraduate_mba": mba_p
                        },
                        "placement_status": "Placed" if is_placed else "Not Placed",
                        "offered_salary_inr": salary_inr,
                        "offered_salary_lpa": salary_lpa,
                        "dataset_category": "EXTERNAL_STUDENT_OUTCOME_BENCHMARK",
                        "data_limitation": "External benchmarking sample only; does not reflect host college's recruitment partners."
                    }
                    valid_records.append(cleaned_record)
                except Exception as ex:
                    rejected_rows.append({"row": row_idx, "error": str(ex), "data": row})
                    
        # Summary statistics
        avg_placed_salary = round(sum(placed_salaries_lpa) / len(placed_salaries_lpa), 2) if placed_salaries_lpa else None
        sorted_salaries = sorted(placed_salaries_lpa)
        median_placed_salary = sorted_salaries[len(sorted_salaries) // 2] if sorted_salaries else None
        
        result = {
            "source_file": os.path.basename(raw_csv_path),
            "total_rows_processed": len(valid_records) + len(rejected_rows),
            "valid_records_count": len(valid_records),
            "rejected_rows_count": len(rejected_rows),
            "cohort_summary": {
                "total_students": len(valid_records),
                "placed_count": placed_count,
                "unplaced_count": unplaced_count,
                "placement_rate_pct": round((placed_count / len(valid_records)) * 100, 2) if valid_records else 0,
                "placed_salary_metrics_lpa": {
                    "sample_size": len(placed_salaries_lpa),
                    "min_lpa": min(placed_salaries_lpa) if placed_salaries_lpa else None,
                    "max_lpa": max(placed_salaries_lpa) if placed_salaries_lpa else None,
                    "avg_lpa": avg_placed_salary,
                    "median_lpa": median_placed_salary
                }
            },
            "records": valid_records
        }
        
        if output_json_path:
            os.makedirs(os.path.dirname(output_json_path), exist_ok=True)
            with open(output_json_path, "w", encoding="utf-8") as out_f:
                json.dump(result, out_f, indent=2)
                
        return result
