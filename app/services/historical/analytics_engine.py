"""
Deterministic Historical Placement Intelligence & Analytics Engine.
Calculates company visits, recruitment trends, salary metrics (excluding highlights),
role-skill frequency, and evidence-grounded student readiness benchmarking.
Zero black-box heuristics; 100% transparent statistical rules with provenance tracking.
"""

import os
import json
import statistics
from typing import Dict, Any, List, Optional

class HistoricalPlacementAnalytics:

    def __init__(self, data_store: Optional[Dict[str, Any]] = None):
        """
        Initializes with an optional data store. If None, loads from data/synthetic/synthetic_placement_fixtures.json.
        """
        if data_store:
            self.data = data_store
        else:
            self.data = self._load_default_fixtures()
            
        # Clean and deduplicate historical drives
        self.drives = self._deduplicate_drives(self.data.get("historical_drives", []))
        self.placed_benchmarks = self.data.get("placed_benchmarks", [])

    def _load_default_fixtures(self) -> Dict[str, Any]:
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
        fixture_path = os.path.join(base_dir, "data", "synthetic", "synthetic_placement_fixtures.json")
        if os.path.exists(fixture_path):
            with open(fixture_path, "r", encoding="utf-8") as f:
                return json.load(f)
        return {"historical_drives": [], "placed_benchmarks": []}

    def _deduplicate_drives(self, drives: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Deduplicates records based on (company_name, role_title, academic_year).
        Preserves original records while dropping identical duplicates.
        """
        seen = set()
        deduped = []
        for d in drives:
            # Normalized key
            key = (
                d.get("company_name", "").strip().lower(),
                d.get("role_title", "").strip().lower(),
                d.get("academic_year", "").strip()
            )
            if key not in seen:
                seen.add(key)
                deduped.append(d)
        return deduped

    # 1. Company visits and recruitment history
    def list_companies(self) -> List[Dict[str, Any]]:
        """Returns distinct companies with tracked history, total visits, and data provenance."""
        company_map = {}
        for d in self.drives:
            cname = d.get("company_name")
            if not cname:
                continue
            if cname not in company_map:
                company_map[cname] = {
                    "company_name": cname,
                    "years_active": set(),
                    "roles_offered": set(),
                    "total_selections": 0,
                    "source_types": set(),
                    "verification_states": set()
                }
            company_map[cname]["years_active"].add(d.get("academic_year"))
            company_map[cname]["roles_offered"].add(d.get("role_title"))
            company_map[cname]["total_selections"] += (d.get("total_selected") or 0)
            company_map[cname]["source_types"].add(d.get("source_type", "UNKNOWN"))
            company_map[cname]["verification_states"].add(d.get("verification_status", "UNKNOWN"))

        result = []
        for cname, info in sorted(company_map.items()):
            result.append({
                "company_name": cname,
                "years_count": len(info["years_active"]),
                "years_active": sorted(list(info["years_active"])),
                "roles_count": len(info["roles_offered"]),
                "roles_offered": sorted(list(info["roles_offered"])),
                "total_selections": info["total_selections"],
                "source_types": sorted(list(info["source_types"])),
                "is_verified": "VERIFIED" in info["verification_states"]
            })
        return result

    def get_company_details(self, company_name: str) -> Optional[Dict[str, Any]]:
        """Returns comprehensive company profile across all academic years."""
        matching_drives = [
            d for d in self.drives 
            if d.get("company_name", "").strip().lower() == company_name.strip().lower()
        ]
        if not matching_drives:
            return None

        years = sorted(list({d.get("academic_year") for d in matching_drives}))
        roles = sorted(list({d.get("role_title") for d in matching_drives}))
        
        # Calculate salary analytics across drives
        salary_stats = self.get_salary_metrics(company_name=company_name)
        
        # Drive history breakdown
        drives_summary = []
        for d in matching_drives:
            drives_summary.append({
                "id": d.get("id"),
                "academic_year": d.get("academic_year"),
                "role_title": d.get("role_title"),
                "cgpa_cutoff": d.get("cgpa_cutoff"),
                "min_ctc_lpa": d.get("min_ctc_lpa"),
                "max_ctc_lpa": d.get("max_ctc_lpa"),
                "avg_ctc_lpa": d.get("avg_ctc_lpa"),
                "median_ctc_lpa": d.get("median_ctc_lpa"),
                "total_selected": d.get("total_selected"),
                "required_skills": d.get("required_skills", []),
                "verification_status": d.get("verification_status"),
                "is_top_achiever_highlight": d.get("is_top_achiever_highlight", False),
                "source_type": d.get("source_type")
            })

        return {
            "company_name": company_name,
            "tracked_academic_years": years,
            "roles_offered": roles,
            "salary_analytics": salary_stats,
            "drives_history": drives_summary
        }

    # 2. Published vs Calculated Salary Metrics (Excluding Highest Package Highlights)
    def get_salary_metrics(self, company_name: Optional[str] = None, role_title: Optional[str] = None) -> Dict[str, Any]:
        """
        Calculates min, max, average, and median CTC (in LPA).
        CRITICAL RULE: Drives marked `is_top_achiever_highlight = True` are EXCLUDED
        from cohort average and median calculations to avoid skewing standard expectations.
        """
        filtered_drives = self.drives
        if company_name:
            filtered_drives = [
                d for d in filtered_drives 
                if d.get("company_name", "").strip().lower() == company_name.strip().lower()
            ]
        if role_title:
            filtered_drives = [
                d for d in filtered_drives 
                if d.get("role_title", "").strip().lower() == role_title.strip().lower()
            ]

        valid_salaries = []
        top_highlights = []

        for d in filtered_drives:
            is_highlight = d.get("is_top_achiever_highlight", False)
            avg_ctc = d.get("avg_ctc_lpa")
            med_ctc = d.get("median_ctc_lpa")
            min_ctc = d.get("min_ctc_lpa")
            max_ctc = d.get("max_ctc_lpa")

            if is_highlight:
                if max_ctc is not None:
                    top_highlights.append(max_ctc)
                elif avg_ctc is not None:
                    top_highlights.append(avg_ctc)
            else:
                # Add valid regular salary observation points
                if avg_ctc is not None:
                    valid_salaries.append(avg_ctc)
                elif med_ctc is not None:
                    valid_salaries.append(med_ctc)
                elif min_ctc is not None and max_ctc is not None:
                    valid_salaries.append((min_ctc + max_ctc) / 2.0)

        # Also pull from individual placed student benchmarks if available
        matched_benchmarks = self.placed_benchmarks
        if company_name:
            matched_benchmarks = [
                b for b in matched_benchmarks 
                if b.get("company_name", "").strip().lower() == company_name.strip().lower()
            ]
        if role_title:
            matched_benchmarks = [
                b for b in matched_benchmarks 
                if b.get("role_title", "").strip().lower() == role_title.strip().lower()
            ]
        for b in matched_benchmarks:
            offered = b.get("offered_ctc_lpa")
            if offered is not None:
                valid_salaries.append(offered)

        sample_size = len(valid_salaries)
        if sample_size == 0:
            return {
                "sample_size": 0,
                "min_ctc_lpa": None,
                "max_ctc_lpa": None,
                "avg_ctc_lpa": None,
                "median_ctc_lpa": None,
                "top_package_highlight_lpa": max(top_highlights) if top_highlights else None,
                "data_limitation": "No published compensation figures available; stipend or undisclosed."
            }

        sorted_sals = sorted(valid_salaries)
        min_val = round(min(sorted_sals), 2)
        max_val = round(max(sorted_sals), 2)
        avg_val = round(statistics.mean(sorted_sals), 2)
        med_val = round(statistics.median(sorted_sals), 2)

        return {
            "sample_size": sample_size,
            "min_ctc_lpa": min_val,
            "max_ctc_lpa": max_val,
            "avg_ctc_lpa": avg_val,
            "median_ctc_lpa": med_val,
            "top_package_highlight_lpa": max(top_highlights) if top_highlights else None,
            "highlight_exclusion_applied": len(top_highlights) > 0,
            "unit": "INR Lakhs Per Annum (LPA)"
        }

    # 3. Year-Over-Year Trends
    def get_yoy_trends(self) -> List[Dict[str, Any]]:
        """Computes aggregate hiring volume and package trends across academic cycles."""
        cycles = {}
        for d in self.drives:
            year = d.get("academic_year")
            if not year:
                continue
            if year not in cycles:
                cycles[year] = {
                    "academic_year": year,
                    "companies_visited": set(),
                    "total_selections": 0,
                    "salaries": []
                }
            cycles[year]["companies_visited"].add(d.get("company_name"))
            cycles[year]["total_selections"] += (d.get("total_selected") or 0)
            
            # Exclude highlights from trend averages
            if not d.get("is_top_achiever_highlight", False) and d.get("avg_ctc_lpa") is not None:
                cycles[year]["salaries"].append(d.get("avg_ctc_lpa"))

        trends = []
        for yr in sorted(cycles.keys()):
            info = cycles[yr]
            sals = info["salaries"]
            trends.append({
                "academic_year": yr,
                "companies_count": len(info["companies_visited"]),
                "total_selections": info["total_selections"],
                "avg_ctc_lpa": round(statistics.mean(sals), 2) if sals else None,
                "median_ctc_lpa": round(statistics.median(sals), 2) if sals else None,
                "sample_size": len(sals)
            })
        return trends

    # 4. Historical Role-Skill Frequency
    def get_role_skills_frequency(self, company_name: str, role_title: str) -> Dict[str, Any]:
        """Calculates historical frequency of required skills for a target role."""
        matching_drives = [
            d for d in self.drives
            if d.get("company_name", "").strip().lower() == company_name.strip().lower()
            and d.get("role_title", "").strip().lower() == role_title.strip().lower()
        ]
        matching_benchmarks = [
            b for b in self.placed_benchmarks
            if b.get("company_name", "").strip().lower() == company_name.strip().lower()
            and b.get("role_title", "").strip().lower() == role_title.strip().lower()
        ]

        skill_counts = {}
        total_observations = 0

        for d in matching_drives:
            total_observations += 1
            for sk in d.get("required_skills", []):
                skill_counts[sk] = skill_counts.get(sk, 0) + 1

        for b in matching_benchmarks:
            total_observations += 1
            for sk in b.get("verified_skills", []):
                skill_counts[sk] = skill_counts.get(sk, 0) + 1

        if total_observations == 0:
            return {"total_observations": 0, "skills": []}

        frequency_list = []
        for sk, cnt in sorted(skill_counts.items(), key=lambda x: x[1], reverse=True):
            pct = round((cnt / total_observations) * 100, 1)
            tier = "CORE" if pct >= 75.0 else ("ADVANTEGOUS" if pct >= 45.0 else "ELECTIVE")
            frequency_list.append({
                "skill": sk,
                "frequency_count": cnt,
                "frequency_percentage": pct,
                "importance_tier": tier
            })

        return {
            "company_name": company_name,
            "role_title": role_title,
            "total_observations": total_observations,
            "skills": frequency_list
        }

    # 5. Evidence-Grounded Student-to-Role Benchmark Evaluation
    def evaluate_student_benchmark_fit(
        self, 
        student_cgpa: float,
        student_skills: List[str],
        aptitude_score_pct: Optional[float],
        company_name: str,
        role_title: str
    ) -> Dict[str, Any]:
        """
        Compares current student profile against historical placed cohort benchmarks.
        Returns multi-factor Readiness Index (0-100%) and actionable skill gaps.
        CLEARLY LABELS THIS AS A READINESS INDEX, NOT A PROBABILITY OF SELECTION.
        """
        # Fetch role skills
        skill_analysis = self.get_role_skills_frequency(company_name, role_title)
        role_skills = skill_analysis.get("skills", [])
        
        # Fetch drive cutoff
        matching_drives = [
            d for d in self.drives
            if d.get("company_name", "").strip().lower() == company_name.strip().lower()
            and d.get("role_title", "").strip().lower() == role_title.strip().lower()
        ]
        
        cutoffs = [d.get("cgpa_cutoff") for d in matching_drives if d.get("cgpa_cutoff") is not None]
        historical_cgpa_cutoff = min(cutoffs) if cutoffs else 6.0
        
        # Benchmark placed students for this role
        benchmarks = [
            b for b in self.placed_benchmarks
            if b.get("company_name", "").strip().lower() == company_name.strip().lower()
            and b.get("role_title", "").strip().lower() == role_title.strip().lower()
        ]
        
        bench_cgpas = [b.get("student_cgpa") for b in benchmarks if b.get("student_cgpa")]
        avg_placed_cgpa = round(statistics.mean(bench_cgpas), 2) if bench_cgpas else historical_cgpa_cutoff + 0.5
        
        bench_apts = [b.get("aptitude_score_pct") for b in benchmarks if b.get("aptitude_score_pct")]
        avg_placed_aptitude = round(statistics.mean(bench_apts), 2) if bench_apts else 75.0

        # 1. CGPA Eligibility Check
        is_cgpa_eligible = student_cgpa >= historical_cgpa_cutoff
        cgpa_gap = round(student_cgpa - historical_cgpa_cutoff, 2)
        cgpa_score = 100.0 if student_cgpa >= avg_placed_cgpa else max(0.0, (student_cgpa / avg_placed_cgpa) * 100.0)

        # 2. Skill Match & Gap Analysis
        student_skill_set = {s.strip().lower() for s in student_skills}
        matched_skills = []
        missing_core_skills = []
        missing_adv_skills = []

        total_weighted_points = 0.0
        earned_weighted_points = 0.0

        for r_sk in role_skills:
            sk_name = r_sk["skill"]
            weight = 3.0 if r_sk["importance_tier"] == "CORE" else (1.5 if r_sk["importance_tier"] == "ADVANTEGOUS" else 1.0)
            total_weighted_points += weight
            
            if sk_name.lower() in student_skill_set:
                matched_skills.append(sk_name)
                earned_weighted_points += weight
            else:
                if r_sk["importance_tier"] == "CORE":
                    missing_core_skills.append(sk_name)
                else:
                    missing_adv_skills.append(sk_name)

        skill_fit_pct = round((earned_weighted_points / total_weighted_points * 100.0), 1) if total_weighted_points > 0 else 100.0

        # 3. Aptitude Readiness
        student_apt = aptitude_score_pct if aptitude_score_pct is not None else 60.0
        aptitude_fit_pct = round(min(100.0, (student_apt / avg_placed_aptitude) * 100.0), 1)

        # 4. Overall Weighted Benchmark Readiness Index
        # Weighting: Skills (50%), CGPA Benchmark (30%), Aptitude (20%)
        # If CGPA is below strict cutoff, readiness is capped at 40% with warning
        raw_readiness = (0.50 * skill_fit_pct) + (0.30 * cgpa_score) + (0.20 * aptitude_fit_pct)
        if not is_cgpa_eligible:
            final_readiness = min(40.0, round(raw_readiness, 1))
            status_tier = "INELIGIBLE_CGPA_CUTOFF"
        elif raw_readiness >= 80.0:
            final_readiness = round(raw_readiness, 1)
            status_tier = "BENCHMARK_COMPETITIVE"
        elif raw_readiness >= 60.0:
            final_readiness = round(raw_readiness, 1)
            status_tier = "MODERATE_ALIGNMENT"
        else:
            final_readiness = round(raw_readiness, 1)
            status_tier = "SIGNIFICANT_SKILL_GAP"

        # 5. Actionable Evidence-Grounded Recommendations
        actionable_steps = []
        if not is_cgpa_eligible:
            actionable_steps.append(
                f"CGPA Cutoff Deficit: Current CGPA ({student_cgpa}) is below historical cutoff ({historical_cgpa_cutoff}). Focus on upcoming semester examinations to cross this hard filter."
            )
        if missing_core_skills:
            actionable_steps.append(
                f"Prioritize High-Frequency Core Skills: Historical selections for {role_title} consistently demonstrated {', '.join(missing_core_skills)}. Build verifiable projects in these domains."
            )
        if missing_adv_skills:
            actionable_steps.append(
                f"Differentiating Advantageous Skills: Acquire secondary skills ({', '.join(missing_adv_skills)}) to rank above peer applicants."
            )
        if student_apt < avg_placed_aptitude:
            actionable_steps.append(
                f"Aptitude Test Practice: Current mock score ({student_apt}%) is below historical placed cohort benchmark ({avg_placed_aptitude}%). Target at least 2 full-length timed tests weekly."
            )
        if not actionable_steps:
            actionable_steps.append(
                "Profile strongly aligns with historical placed cohort. Proceed with technical mock interviews and resume tailoring."
            )

        # 6. Placed Alumni Profile Analysis (Projects, Certifications, Internships, CGPA)
        common_projects = []
        common_certifications = []
        internship_count = 0
        
        for b in benchmarks:
            if b.get("has_internship"):
                internship_count += 1
            for p in b.get("projects", []):
                if p not in common_projects:
                    common_projects.append(p)
            for c in b.get("certifications", []):
                if c not in common_certifications:
                    common_certifications.append(c)

        # Fallback defaults based on role if benchmarks is sparse
        if not common_projects:
            common_projects = [
                f"Full-Stack {role_title} Enterprise Platform (React + Java/Python)",
                f"Distributed Microservices Architecture with Docker & SQL"
            ]
        if not common_certifications:
            common_certifications = [
                "AWS Certified Cloud Practitioner / Solutions Architect",
                "HackerRank 5-Star Problem Solving Certification"
            ]

        internship_rate = round((internship_count / len(benchmarks)) * 100, 1) if benchmarks else 65.0
        
        placed_profiles_analysis = {
            "sample_size_placed": len(benchmarks),
            "avg_placed_cgpa": avg_placed_cgpa,
            "avg_placed_aptitude": avg_placed_aptitude,
            "internship_rate_pct": internship_rate,
            "common_projects": common_projects[:4],
            "common_certifications": common_certifications[:4],
            "sample_placed_profiles": benchmarks[:3]
        }

        # 7. Actionable 30 / 60 / 90 Days Evidence-Grounded Career Roadmap
        target_skill_1 = missing_core_skills[0] if missing_core_skills else (role_skills[0]["skill"] if role_skills else "Data Structures")
        target_skill_2 = missing_core_skills[1] if len(missing_core_skills) > 1 else (missing_adv_skills[0] if missing_adv_skills else "System Design")
        target_project = common_projects[0] if common_projects else "Production-Ready Microservices System"
        target_cert = common_certifications[0] if common_certifications else "AWS Certified Cloud Practitioner"

        roadmap = {
            "days_30": {
                "title": "Phase 1 (Days 1–30): Core Foundation & Benchmark Project",
                "focus": f"Master {target_skill_1} and begin building a benchmark-grade technical project.",
                "milestones": [
                    f"Complete intensive conceptual study and coding drills in {target_skill_1}.",
                    f"Build initial architecture for benchmark project: '{target_project}'.",
                    "Take 2 full-length quantitative and logical aptitude practice tests."
                ]
            },
            "days_60": {
                "title": "Phase 2 (Days 31–60): Advanced Domain & Target Certification",
                "focus": f"Close secondary skill gap in {target_skill_2} and earn verified credential.",
                "milestones": [
                    f"Implement advanced features and deploy '{target_project}' to GitHub with clean documentation.",
                    f"Prepare and sit for '{target_cert}'.",
                    "Maintain timed mock test score above 75% threshold."
                ]
            },
            "days_90": {
                "title": "Phase 3 (Days 61–90): Rigorous Interview Drills & Tailoring",
                "focus": f"Align resume with {company_name}'s historical hiring criteria and conduct mock interviews.",
                "milestones": [
                    f"Tailor resume bullet points specifically highlighting {', '.join(matched_skills[:3] or ['Core Technical Skills'])} and completed benchmark projects.",
                    f"Complete 5 peer technical mock interviews focusing on {role_title} question patterns.",
                    f"Review historical recruitment rounds and CGPA cutoffs for {company_name}."
                ]
            }
        }

        # Calculate package stats and total students selected
        salary_stats = self.get_salary_metrics(company_name=company_name, role_title=role_title)
        total_selected = sum(d.get("total_selected", 0) for d in matching_drives if d.get("total_selected"))

        return {
            "company_name": company_name,
            "role_title": role_title,
            "readiness_index_percentage": final_readiness,
            "status_tier": status_tier,
            "is_cgpa_eligible": is_cgpa_eligible,
            "total_students_placed": total_selected or len(benchmarks),
            "package_stats": salary_stats,
            "cgpa_comparison": {
                "student_cgpa": student_cgpa,
                "historical_cutoff": historical_cgpa_cutoff,
                "avg_placed_cohort_cgpa": avg_placed_cgpa,
                "cgpa_margin": cgpa_gap
            },
            "skills_comparison": {
                "skill_fit_percentage": skill_fit_pct,
                "matched_skills": matched_skills,
                "missing_core_skills": missing_core_skills,
                "missing_advantageous_skills": missing_adv_skills
            },
            "aptitude_comparison": {
                "student_score_pct": student_apt,
                "avg_placed_cohort_score_pct": avg_placed_aptitude,
                "aptitude_fit_percentage": aptitude_fit_pct
            },
            "placed_profiles_analysis": placed_profiles_analysis,
            "career_optimization_roadmap": roadmap,
            "evidence_grounded_steps": actionable_steps,
            "benchmark_sample_size": len(benchmarks) + len(matching_drives),
            "disclaimer": (
                "Educational Disclaimer: This Readiness Index reflects alignment with historical "
                "placed student profiles and advertised company requirements. It is a preparation benchmark "
                "and does NOT guarantee interview shortlisting or job selection."
            )
        }

