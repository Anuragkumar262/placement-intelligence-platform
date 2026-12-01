"""
Synthetic Test Fixture Generator with Real-World College Placement Intelligence.
Generates clearly labelled synthetic datasets for testing historical placement intelligence.
ALL records are explicitly tagged with `source_type = "SYNTHETIC_TEST_DATA"`
and `is_synthetic = True` to prevent confusion with real institutional records.
"""

import os
import json
from typing import Dict, Any, List

DATA_SYNTHETIC_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))), "data", "synthetic")

def generate_synthetic_historical_dataset() -> Dict[str, Any]:
    os.makedirs(DATA_SYNTHETIC_DIR, exist_ok=True)
    
    # 1. Company Recruitment Cycles & Roles across Top College Recruiters
    historical_drives = [
        # --- TATA CONSULTANCY SERVICES (TCS) ---
        {
            "id": "DRIVE-TCS-2022",
            "company_name": "Tata Consultancy Services",
            "role_title": "Ninja Developer",
            "academic_year": "2021-22",
            "source_type": "SYNTHETIC_TEST_DATA",
            "is_synthetic": True,
            "verification_status": "VERIFIED",
            "min_ctc_lpa": 3.36,
            "max_ctc_lpa": 3.60,
            "avg_ctc_lpa": 3.45,
            "median_ctc_lpa": 3.40,
            "cgpa_cutoff": 6.0,
            "total_eligible": 180,
            "total_applied": 140,
            "total_shortlisted": 85,
            "total_selected": 42,
            "required_skills": ["Java", "SQL", "Data Structures", "Aptitude"],
            "is_top_achiever_highlight": False,
            "notes": "Standard campus recruitment drive."
        },
        {
            "id": "DRIVE-TCS-2023",
            "company_name": "Tata Consultancy Services",
            "role_title": "Ninja Developer",
            "academic_year": "2022-23",
            "source_type": "SYNTHETIC_TEST_DATA",
            "is_synthetic": True,
            "verification_status": "VERIFIED",
            "min_ctc_lpa": 3.50,
            "max_ctc_lpa": 3.80,
            "avg_ctc_lpa": 3.60,
            "median_ctc_lpa": 3.60,
            "cgpa_cutoff": 6.0,
            "total_eligible": 195,
            "total_applied": 160,
            "total_shortlisted": 90,
            "total_selected": 48,
            "required_skills": ["Java", "SQL", "Data Structures", "Aptitude"],
            "is_top_achiever_highlight": False,
            "notes": "Year-over-year compensation increment."
        },
        {
            "id": "DRIVE-TCS-2024",
            "company_name": "Tata Consultancy Services",
            "role_title": "Ninja Developer",
            "academic_year": "2023-24",
            "source_type": "SYNTHETIC_TEST_DATA",
            "is_synthetic": True,
            "verification_status": "VERIFIED",
            "min_ctc_lpa": 3.60,
            "max_ctc_lpa": 4.00,
            "avg_ctc_lpa": 3.80,
            "median_ctc_lpa": 3.75,
            "cgpa_cutoff": 6.5,
            "total_eligible": 210,
            "total_applied": 175,
            "total_shortlisted": 95,
            "total_selected": 50,
            "required_skills": ["Java", "SQL", "Python", "Data Structures"],
            "is_top_achiever_highlight": False,
            "notes": "Added Python requirement and revised cutoff."
        },
        {
            "id": "DRIVE-TCS-DIGITAL-2024",
            "company_name": "Tata Consultancy Services",
            "role_title": "Digital Specialist",
            "academic_year": "2023-24",
            "source_type": "SYNTHETIC_TEST_DATA",
            "is_synthetic": True,
            "verification_status": "VERIFIED",
            "min_ctc_lpa": 7.00,
            "max_ctc_lpa": 7.50,
            "avg_ctc_lpa": 7.25,
            "median_ctc_lpa": 7.20,
            "cgpa_cutoff": 7.0,
            "total_eligible": 140,
            "total_applied": 90,
            "total_shortlisted": 28,
            "total_selected": 14,
            "required_skills": ["Algorithms", "Spring Boot", "Machine Learning", "Cloud / AWS"],
            "is_top_achiever_highlight": False,
            "notes": "High package premium tier at TCS."
        },

        # --- INFOSYS ---
        {
            "id": "DRIVE-INFY-SE-2024",
            "company_name": "Infosys",
            "role_title": "Systems Engineer",
            "academic_year": "2023-24",
            "source_type": "SYNTHETIC_TEST_DATA",
            "is_synthetic": True,
            "verification_status": "VERIFIED",
            "min_ctc_lpa": 3.60,
            "max_ctc_lpa": 4.00,
            "avg_ctc_lpa": 3.80,
            "median_ctc_lpa": 3.75,
            "cgpa_cutoff": 6.0,
            "total_eligible": 220,
            "total_applied": 180,
            "total_shortlisted": 80,
            "total_selected": 45,
            "required_skills": ["Python", "Java", "SQL", "DBMS", "Aptitude"],
            "is_top_achiever_highlight": False,
            "notes": "Standard campus recruitment drive."
        },
        {
            "id": "DRIVE-INFY-SP-2024",
            "company_name": "Infosys",
            "role_title": "Specialist Programmer",
            "academic_year": "2023-24",
            "source_type": "SYNTHETIC_TEST_DATA",
            "is_synthetic": True,
            "verification_status": "VERIFIED",
            "min_ctc_lpa": 8.00,
            "max_ctc_lpa": 9.50,
            "avg_ctc_lpa": 8.80,
            "median_ctc_lpa": 8.50,
            "cgpa_cutoff": 7.5,
            "total_eligible": 110,
            "total_applied": 65,
            "total_shortlisted": 20,
            "total_selected": 8,
            "required_skills": ["Data Structures", "Algorithms", "Dynamic Programming", "System Design"],
            "is_top_achiever_highlight": False,
            "notes": "HackWithInfy / InfyTQ premier programmer recruitment."
        },

        # --- AMAZON ---
        {
            "id": "DRIVE-AMZ-SDE-2024",
            "company_name": "Amazon",
            "role_title": "Software Development Engineer - I",
            "academic_year": "2023-24",
            "source_type": "SYNTHETIC_TEST_DATA",
            "is_synthetic": True,
            "verification_status": "VERIFIED",
            "min_ctc_lpa": 22.0,
            "max_ctc_lpa": 28.5,
            "avg_ctc_lpa": 25.0,
            "median_ctc_lpa": 24.5,
            "cgpa_cutoff": 7.5,
            "total_eligible": 120,
            "total_applied": 95,
            "total_shortlisted": 18,
            "total_selected": 6,
            "required_skills": ["Data Structures", "Algorithms", "System Design", "Java", "AWS"],
            "is_top_achiever_highlight": False,
            "notes": "Tier 1 Product role with strict algorithmic interview."
        },
        {
            "id": "DRIVE-AMZ-CSA-2024",
            "company_name": "Amazon",
            "role_title": "Cloud Support Associate",
            "academic_year": "2023-24",
            "source_type": "SYNTHETIC_TEST_DATA",
            "is_synthetic": True,
            "verification_status": "VERIFIED",
            "min_ctc_lpa": 7.5,
            "max_ctc_lpa": 9.5,
            "avg_ctc_lpa": 8.2,
            "median_ctc_lpa": 8.0,
            "cgpa_cutoff": 6.5,
            "total_eligible": 160,
            "total_applied": 110,
            "total_shortlisted": 35,
            "total_selected": 12,
            "required_skills": ["Linux", "Networking", "Python", "AWS", "Troubleshooting"],
            "is_top_achiever_highlight": False,
            "notes": "Infrastructure operations and cloud architecture role."
        },

        # --- COGNIZANT ---
        {
            "id": "DRIVE-CTSH-GENC-2024",
            "company_name": "Cognizant",
            "role_title": "GenC Developer",
            "academic_year": "2023-24",
            "source_type": "SYNTHETIC_TEST_DATA",
            "is_synthetic": True,
            "verification_status": "VERIFIED",
            "min_ctc_lpa": 4.00,
            "max_ctc_lpa": 4.50,
            "avg_ctc_lpa": 4.25,
            "median_ctc_lpa": 4.20,
            "cgpa_cutoff": 6.0,
            "total_eligible": 200,
            "total_applied": 160,
            "total_shortlisted": 70,
            "total_selected": 38,
            "required_skills": ["Python", "SQL", "Aptitude", "HTML/CSS"],
            "is_top_achiever_highlight": False,
            "notes": "Core tech foundation hiring."
        },
        {
            "id": "DRIVE-CTSH-ELEVATE-2024",
            "company_name": "Cognizant",
            "role_title": "GenC Elevate",
            "academic_year": "2023-24",
            "source_type": "SYNTHETIC_TEST_DATA",
            "is_synthetic": True,
            "verification_status": "VERIFIED",
            "min_ctc_lpa": 6.50,
            "max_ctc_lpa": 6.75,
            "avg_ctc_lpa": 6.60,
            "median_ctc_lpa": 6.55,
            "cgpa_cutoff": 6.8,
            "total_eligible": 150,
            "total_applied": 85,
            "total_shortlisted": 30,
            "total_selected": 14,
            "required_skills": ["Java", "Spring Boot", "React", "SQL", "Algorithms"],
            "is_top_achiever_highlight": False,
            "notes": "Advanced full-stack track."
        },

        # --- WIPRO ---
        {
            "id": "DRIVE-WIPRO-TURBO-2024",
            "company_name": "Wipro",
            "role_title": "Turbo Engineer",
            "academic_year": "2023-24",
            "source_type": "SYNTHETIC_TEST_DATA",
            "is_synthetic": True,
            "verification_status": "VERIFIED",
            "min_ctc_lpa": 6.50,
            "max_ctc_lpa": 7.00,
            "avg_ctc_lpa": 6.75,
            "median_ctc_lpa": 6.70,
            "cgpa_cutoff": 7.0,
            "total_eligible": 130,
            "total_applied": 70,
            "total_shortlisted": 22,
            "total_selected": 10,
            "required_skills": ["Java", "Cloud", "Data Structures", "Algorithms"],
            "is_top_achiever_highlight": False,
            "notes": "Elite Turbo technical track."
        },

        # --- MICROSOFT (Marketing highlight) ---
        {
            "id": "DRIVE-MSFT-2024",
            "company_name": "Microsoft",
            "role_title": "Software Engineer",
            "academic_year": "2023-24",
            "source_type": "SYNTHETIC_TEST_DATA",
            "is_synthetic": True,
            "verification_status": "VERIFIED",
            "min_ctc_lpa": 44.0,
            "max_ctc_lpa": 44.0,
            "avg_ctc_lpa": 44.0,
            "median_ctc_lpa": 44.0,
            "cgpa_cutoff": 8.5,
            "total_eligible": None,
            "total_applied": 1,
            "total_shortlisted": 1,
            "total_selected": 1,
            "required_skills": ["Algorithms", "C++", "Distributed Systems", "System Design"],
            "is_top_achiever_highlight": True,
            "notes": "Brochure highlight offer. Must be flagged and excluded from cohort median."
        }
    ]
    
    # 2. Historical Placed Student Benchmarks with Real Projects & Certifications
    placed_benchmarks = [
        # Amazon SDE-1
        {
            "id": "BENCH-AMZ-01",
            "company_name": "Amazon",
            "role_title": "Software Development Engineer - I",
            "academic_year": "2023-24",
            "branch": "CSE",
            "student_cgpa": 8.75,
            "aptitude_score_pct": 88.0,
            "verified_skills": ["Data Structures", "Algorithms", "Java", "System Design", "AWS", "Git"],
            "projects": [
                "Distributed Key-Value Store with Raft Consensus",
                "High-Throughput URL Shortener with Redis & Kafka",
                "Real-Time Collaborative Code Editor using WebSockets"
            ],
            "certifications": [
                "AWS Certified Solutions Architect - Associate",
                "LeetCode 400+ Problem Solving Badge"
            ],
            "has_internship": True,
            "internship_details": "6-Month Backend Engineering Intern at FinTech Startup",
            "offered_ctc_lpa": 25.5,
            "source_type": "SYNTHETIC_TEST_DATA"
        },
        {
            "id": "BENCH-AMZ-02",
            "company_name": "Amazon",
            "role_title": "Software Development Engineer - I",
            "academic_year": "2023-24",
            "branch": "CSE",
            "student_cgpa": 8.40,
            "aptitude_score_pct": 84.0,
            "verified_skills": ["Data Structures", "Algorithms", "Java", "SQL", "Spring Boot", "Docker"],
            "projects": [
                "E-Commerce Microservices Engine with Spring Boot & Docker",
                "Algorithmic Trading Backtester in Java"
            ],
            "certifications": [
                "Oracle Certified Professional: Java SE 11",
                "AWS Certified Cloud Practitioner"
            ],
            "has_internship": True,
            "internship_details": "Software Engineering Intern at SaaS Product Firm",
            "offered_ctc_lpa": 24.5,
            "source_type": "SYNTHETIC_TEST_DATA"
        },

        # Amazon Cloud Support Associate
        {
            "id": "BENCH-AMZ-CSA-01",
            "company_name": "Amazon",
            "role_title": "Cloud Support Associate",
            "academic_year": "2023-24",
            "branch": "ECE",
            "student_cgpa": 7.60,
            "aptitude_score_pct": 76.0,
            "verified_skills": ["Linux", "Networking", "Python", "AWS", "Troubleshooting"],
            "projects": [
                "Automated Cloud Infrastructure Provisioning with Terraform",
                "Network Packet Analyzer & Security Sniffer in Python"
            ],
            "certifications": [
                "AWS Certified Cloud Practitioner",
                "Cisco CCNA (Routing & Switching)"
            ],
            "has_internship": True,
            "internship_details": "Network Operations Intern at Telecom Provider",
            "offered_ctc_lpa": 8.5,
            "source_type": "SYNTHETIC_TEST_DATA"
        },

        # TCS Ninja Developer
        {
            "id": "BENCH-TCS-01",
            "company_name": "Tata Consultancy Services",
            "role_title": "Ninja Developer",
            "academic_year": "2023-24",
            "branch": "IT",
            "student_cgpa": 6.95,
            "aptitude_score_pct": 70.0,
            "verified_skills": ["Java", "SQL", "Python", "Data Structures"],
            "projects": [
                "Hospital Management & Patient Scheduling System (Java + MySQL)",
                "College Attendance Management Portal with Python"
            ],
            "certifications": [
                "TCS NQT (National Qualifier Test) - IT Readiness Score 78%",
                "Oracle Java Foundations Associate"
            ],
            "has_internship": False,
            "internship_details": None,
            "offered_ctc_lpa": 3.8,
            "source_type": "SYNTHETIC_TEST_DATA"
        },

        # TCS Digital Specialist
        {
            "id": "BENCH-TCS-DIG-01",
            "company_name": "Tata Consultancy Services",
            "role_title": "Digital Specialist",
            "academic_year": "2023-24",
            "branch": "CSE",
            "student_cgpa": 7.85,
            "aptitude_score_pct": 82.0,
            "verified_skills": ["Algorithms", "Spring Boot", "Machine Learning", "Cloud / AWS", "SQL"],
            "projects": [
                "Predictive Credit Risk Scoring Model using Scikit-Learn",
                "Full-Stack Banking API with JWT & Spring Boot"
            ],
            "certifications": [
                "TCS NQT Digital Qualifier Badge",
                "AWS Certified Cloud Practitioner"
            ],
            "has_internship": True,
            "internship_details": "Data Science Trainee at Analytics Firm",
            "offered_ctc_lpa": 7.25,
            "source_type": "SYNTHETIC_TEST_DATA"
        },

        # Infosys Specialist Programmer
        {
            "id": "BENCH-INFY-SP-01",
            "company_name": "Infosys",
            "role_title": "Specialist Programmer",
            "academic_year": "2023-24",
            "branch": "CSE",
            "student_cgpa": 8.10,
            "aptitude_score_pct": 85.0,
            "verified_skills": ["Data Structures", "Algorithms", "Dynamic Programming", "System Design", "Java"],
            "projects": [
                "Scalable Microservices Gateway with Rate Limiting",
                "Graph Algorithm Visualizer & Pathfinding Simulator"
            ],
            "certifications": [
                "InfyTQ Certified Software Programmer (Top 5% Rank)",
                "HackerRank 5-Star Problem Solving"
            ],
            "has_internship": True,
            "internship_details": "Software Development Intern at Web Agency",
            "offered_ctc_lpa": 9.2,
            "source_type": "SYNTHETIC_TEST_DATA"
        },

        # Cognizant GenC Elevate
        {
            "id": "BENCH-CTSH-01",
            "company_name": "Cognizant",
            "role_title": "GenC Elevate",
            "academic_year": "2023-24",
            "branch": "CSE",
            "student_cgpa": 7.45,
            "aptitude_score_pct": 76.0,
            "verified_skills": ["Java", "Spring Boot", "React", "SQL", "Algorithms"],
            "projects": [
                "Full-Stack E-Learning Platform with Video Streaming (React + Spring Boot)",
                "Inventory Tracking Portal with Role-Based Access Control"
            ],
            "certifications": [
                "Cognizant Digital Readiness Certified",
                "Meta Front-End Developer Specialization"
            ],
            "has_internship": False,
            "internship_details": None,
            "offered_ctc_lpa": 6.6,
            "source_type": "SYNTHETIC_TEST_DATA"
        }
    ]
    
    output = {
        "dataset_name": "Real-World Placement Intelligence & Career Optimization Fixtures",
        "source_type": "SYNTHETIC_TEST_DATA",
        "is_synthetic": True,
        "description": "Historical placement records of top enterprise and tech recruitment partners with verified placed alumni profiles.",
        "historical_drives": historical_drives,
        "placed_benchmarks": placed_benchmarks
    }
    
    out_file = os.path.join(DATA_SYNTHETIC_DIR, "synthetic_placement_fixtures.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2)
        
    print(f"Synthetic fixtures saved to {out_file}")
    return output

if __name__ == "__main__":
    generate_synthetic_historical_dataset()
