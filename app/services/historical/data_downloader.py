import os
import hashlib
import json
import requests
from datetime import datetime, timezone

DATA_RAW_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))), "data", "raw")
MANIFESTS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))), "data", "manifests")

SOURCES_CONFIG = [
    {
        "source_id": "MANGALAM_2024_PDF",
        "title": "Mangalam College of Engineering - Placement Details 2024",
        "category": "INSTITUTIONAL_PLACEMENT_REPORT",
        "source_type": "PUBLIC_INSTITUTIONAL_REPORT",
        "url": "https://www.mangalam.ac.in/assets/placements/Placement_Details_2024.pdf",
        "filename": "Mangalam_Placement_Details_2024.pdf",
        "academic_year": "2023-24",
        "publisher": "Mangalam College of Engineering (Kottayam, Kerala)",
        "license": "Public institutional publication for student and stakeholder disclosure",
        "allowed_access": True,
        "requires_auth": False,
        "notes": "Lists student placement offers with employer names and engineering branches. PII (student names/reg numbers) must be redacted before benchmark aggregation."
    },
    {
        "source_id": "NIRF_ENG_2025_PDF",
        "title": "NIRF India Rankings 2025 - Engineering DCS Report (IIT Madras benchmark)",
        "category": "STATUTORY_AGGREGATE_REPORT",
        "source_type": "STATUTORY_AGGREGATE_REPORT",
        "url": "https://www.nirfindia.org/nirfpdfcdn/2025/pdf/Engineering/IR-E-U-0456.pdf",
        "filename": "NIRF_Engineering_2025_IITM.pdf",
        "academic_year": "2021-22 to 2023-24",
        "publisher": "National Institutional Ranking Framework, Ministry of Education, Govt. of India",
        "license": "Official government disclosure data for national ranking framework",
        "allowed_access": True,
        "requires_auth": False,
        "notes": "Contains institution-level aggregates: graduated count, placed count, median salary in INR, higher studies count. Does not contain company-level breakdowns."
    },
    {
        "source_id": "CAMPUS_RECRUITMENT_BENCHMARK_CSV",
        "title": "Campus Recruitment Placement Outcomes Dataset",
        "category": "EXTERNAL_STUDENT_OUTCOME_BENCHMARK",
        "source_type": "EXTERNAL_STUDENT_OUTCOME_BENCHMARK",
        "url": "https://raw.githubusercontent.com/shubham070696/Placement_Factor_Analysis/master/Placement_Data_Full_Class.csv",
        "mirror_of": "https://huggingface.co/datasets/Krooz/Campus_Recruitment_CSV / Kaggle Factors Affecting Campus Placement",
        "filename": "Placement_Data_Full_Class.csv",
        "academic_year": "Historical multi-cohort benchmark",
        "publisher": "Open Academic Dataset (Ben Roshan / Kaggle / HF)",
        "license": "CC0: Public Domain",
        "allowed_access": True,
        "requires_auth": False,
        "notes": "Individual student academic percentages (10th, 12th, degree, MBA), employability test, work experience, placement status and offered salary. Distinct from college recruitment visits."
    },
    {
        "source_id": "KAGGLE_COMPETITION_2024",
        "title": "Kaggle Playground Competition: Binary Classification of Student Placement Outcomes",
        "category": "MACHINE_LEARNING_COMPETITION",
        "source_type": "EXTERNAL_COMPETITION_DATA",
        "url": "https://www.kaggle.com/competitions/binary-classification-of-student-placement-outcomes/data",
        "filename": None,
        "academic_year": "2024",
        "publisher": "Kaggle / Kaggle Community Competitions",
        "license": "Competition rules require authenticated Kaggle user acceptance",
        "allowed_access": False,
        "requires_auth": True,
        "notes": "Direct programmatic download without user-specific API key credentials is restricted by Kaggle terms. Documented as inaccessible under automated audit."
    }
]

def compute_sha256(filepath: str) -> str:
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(8192):
            h.update(chunk)
    return h.hexdigest()

def download_public_sources():
    os.makedirs(DATA_RAW_DIR, exist_ok=True)
    os.makedirs(MANIFESTS_DIR, exist_ok=True)
    
    manifest_records = []
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Placement-Intelligence-Audit/1.0"}
    
    for cfg in SOURCES_CONFIG:
        record = dict(cfg)
        record["retrieval_timestamp"] = datetime.now(timezone.utc).isoformat()
        
        if not cfg["allowed_access"] or cfg["requires_auth"]:
            record["status"] = "INACCESSIBLE_REQUIRES_AUTH"
            record["file_size_bytes"] = None
            record["sha256_checksum"] = None
            manifest_records.append(record)
            continue
            
        dest_path = os.path.join(DATA_RAW_DIR, cfg["filename"])
        try:
            print(f"Downloading {cfg['title']}...")
            resp = requests.get(cfg["url"], headers=headers, timeout=25)
            if resp.status_code == 200:
                with open(dest_path, "wb") as f:
                    f.write(resp.content)
                file_size = os.path.getsize(dest_path)
                checksum = compute_sha256(dest_path)
                record["status"] = "ACQUIRED"
                record["file_size_bytes"] = file_size
                record["sha256_checksum"] = checksum
                record["local_path"] = dest_path
                print(f"  -> Saved {cfg['filename']} ({file_size} bytes, sha256: {checksum[:12]}...)")
            else:
                record["status"] = f"HTTP_ERROR_{resp.status_code}"
                record["file_size_bytes"] = None
                record["sha256_checksum"] = None
        except Exception as e:
            record["status"] = f"DOWNLOAD_FAILED: {str(e)}"
            record["file_size_bytes"] = None
            record["sha256_checksum"] = None
            print(f"  -> Failed to download {cfg['filename']}: {e}")
            
        manifest_records.append(record)
        
    manifest_path = os.path.join(MANIFESTS_DIR, "sources_manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest_records, f, indent=2)
        
    print(f"Manifest saved to {manifest_path}")
    return manifest_records

if __name__ == "__main__":
    download_public_sources()
