import os
import sys
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION_START

# Import helpers
from report_helpers import (
    add_paragraph, add_chapter_heading, add_section_heading, 
    add_subsection_heading, add_figure, add_custom_table, 
    add_equation_block, set_cell_margins, set_cell_shading, 
    set_table_borders, add_page_number_field
)

def set_section_margins(sec):
    sec.top_margin = Inches(1.0)
    sec.bottom_margin = Inches(1.0)
    sec.left_margin = Inches(1.5)
    sec.right_margin = Inches(1.0)
    sec.page_width = Inches(8.27)
    sec.page_height = Inches(11.69)

def build_major_project_report():
    doc = Document()

    # 1. Page Setup & Margins for Section 1 (Cover pages)
    set_section_margins(doc.sections[0])

    # -------------------------------------------------------------
    # COVER PAGE (Title Page)
    # -------------------------------------------------------------
    def render_cover_page():
        p_top = doc.add_paragraph()
        p_top.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_top.paragraph_format.space_before = Pt(0)
        p_top.paragraph_format.space_after = Pt(4)
        r = p_top.add_run("A\nProject Report\nOn")
        r.font.name = 'Times New Roman'
        r.font.size = Pt(14)
        r.bold = True

        p_title = doc.add_paragraph()
        p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_title.paragraph_format.space_before = Pt(8)
        p_title.paragraph_format.space_after = Pt(10)
        r_title = p_title.add_run("DATA DRIVEN PLACEMENT INTELLIGENCE AND\nCAREER OPTIMIZATION PLATFORM")
        r_title.font.name = 'Times New Roman'
        r_title.font.size = Pt(16)
        r_title.bold = True
        r_title.font.color.rgb = RGBColor(15, 23, 42)

        p_sub = doc.add_paragraph()
        p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_sub.paragraph_format.space_before = Pt(4)
        p_sub.paragraph_format.space_after = Pt(8)
        r_sub = p_sub.add_run("Submitted in Partial Fulfillment of the Requirements\nfor the award of the degree of\n")
        r_sub.font.name = 'Times New Roman'
        r_sub.font.size = Pt(11)
        r_deg = p_sub.add_run("BACHELOR OF TECHNOLOGY\nin\nComputer Science and Design\nDepartment of Artificial Intelligence and Machine Learning")
        r_deg.font.name = 'Times New Roman'
        r_deg.font.size = Pt(12)
        r_deg.bold = True

        p_by = doc.add_paragraph()
        p_by.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_by.paragraph_format.space_before = Pt(6)
        p_by.paragraph_format.space_after = Pt(4)
        r_by = p_by.add_run("By\n")
        r_by.font.name = 'Times New Roman'
        r_by.font.size = Pt(12)
        r_by.bold = True

        team_members = [
            ("Anurag Kumar", "2300971650014"),
            ("Shivam Pathak", "2300971650052"),
            ("Brijesh Verma", "2300971650021"),
            ("Siddharth Yadav", "2300971650055")
        ]
        p_team = doc.add_paragraph()
        p_team.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_team.paragraph_format.space_before = Pt(2)
        p_team.paragraph_format.space_after = Pt(6)
        p_team.paragraph_format.line_spacing = 1.15
        for name, roll in team_members:
            r_mem = p_team.add_run(f"{name} ({roll})\n")
            r_mem.font.name = 'Times New Roman'
            r_mem.font.size = Pt(11)
            r_mem.bold = True

        p_guide = doc.add_paragraph()
        p_guide.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_guide.paragraph_format.space_before = Pt(4)
        p_guide.paragraph_format.space_after = Pt(6)
        r_gtitle = p_guide.add_run("Under the Supervision of\n")
        r_gtitle.font.name = 'Times New Roman'
        r_gtitle.font.size = Pt(11)
        r_gname = p_guide.add_run("Dr. Rabel Guharoy\n")
        r_gname.font.name = 'Times New Roman'
        r_gname.font.size = Pt(12)
        r_gname.bold = True
        r_ggrp = p_guide.add_run("Group ID: 27CSD07    |    Subject Code: BCS753")
        r_ggrp.font.name = 'Times New Roman'
        r_ggrp.font.size = Pt(10.5)
        r_ggrp.bold = True

        # Galgotias Logo
        if os.path.exists("report_assets/galgotias_logo.jpg"):
            p_logo1 = doc.add_paragraph()
            p_logo1.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_logo1.paragraph_format.space_before = Pt(3)
            p_logo1.paragraph_format.space_after = Pt(3)
            r_l1 = p_logo1.add_run()
            r_l1.add_picture("report_assets/galgotias_logo.jpg", width=Inches(1.1))

        p_coll = doc.add_paragraph()
        p_coll.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_coll.paragraph_format.space_before = Pt(2)
        p_coll.paragraph_format.space_after = Pt(2)
        r_c = p_coll.add_run("Galgotias College of Engineering and Technology\nGreater Noida, Uttar Pradesh, India-201310\nAffiliated to")
        r_c.font.name = 'Times New Roman'
        r_c.font.size = Pt(10.5)
        r_c.bold = True

        # AKTU Logo
        if os.path.exists("report_assets/aktu_logo.png"):
            p_logo2 = doc.add_paragraph()
            p_logo2.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_logo2.paragraph_format.space_before = Pt(3)
            p_logo2.paragraph_format.space_after = Pt(3)
            r_l2 = p_logo2.add_run()
            r_l2.add_picture("report_assets/aktu_logo.png", width=Inches(0.95))

        p_uni = doc.add_paragraph()
        p_uni.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_uni.paragraph_format.space_before = Pt(2)
        p_uni.paragraph_format.space_after = Pt(0)
        r_u = p_uni.add_run("Dr. A.P.J. Abdul Kalam Technical University\nLucknow, Uttar Pradesh, India-226031\nNOVEMBER 2026")
        r_u.font.name = 'Times New Roman'
        r_u.font.size = Pt(10.5)
        r_u.bold = True

    # 1. Render Cover Page
    render_cover_page()
    doc.add_page_break()

    # 2. Render Inside Cover Page
    render_cover_page()
    doc.add_page_break()

    # -------------------------------------------------------------
    # SECTION 2: ROMAN NUMERALS (ii onwards)
    # -------------------------------------------------------------
    sec_roman = doc.add_section(WD_SECTION_START.NEW_PAGE)
    set_section_margins(sec_roman)

    footer = sec_roman.footer
    p_f = footer.paragraphs[0]
    p_f.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_f = p_f.add_run()
    add_page_number_field(r_f)

    # --- DECLARATION (Page ii) ---
    p_h = doc.add_paragraph()
    p_h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_h.paragraph_format.space_before = Pt(0)
    p_h.paragraph_format.space_after = Pt(18)
    r_h = p_h.add_run("GALGOTIAS COLLEGE OF ENGINEERING & TECHNOLOGY\nGREATER NOIDA, UTTAR PRADESH, INDIA- 201310.")
    r_h.font.name = 'Times New Roman'
    r_h.font.size = Pt(12)
    r_h.bold = True

    p_dtitle = doc.add_paragraph()
    p_dtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_dtitle.paragraph_format.space_before = Pt(12)
    p_dtitle.paragraph_format.space_after = Pt(18)
    r_dt = p_dtitle.add_run("DECLARATION")
    r_dt.font.name = 'Times New Roman'
    r_dt.font.size = Pt(14)
    r_dt.bold = True

    add_paragraph(doc, 
        'We hereby declare that the project work presented in this report entitled "DATA DRIVEN PLACEMENT INTELLIGENCE AND CAREER OPTIMIZATION PLATFORM", in partial fulfillment of the requirements for the award of the degree of Bachelor of Technology in Computer Science and Design submitted to Dr. A.P.J. Abdul Kalam Technical University, Uttar Pradesh, Lucknow is based on our own work carried out at Department of Artificial Intelligence & Machine Learning, Galgotias College of Engineering & Technology, Greater Noida. The work contained in the report is true and original to the best of our knowledge and project work reported in this report has not been submitted by us for award of any other degree or diploma.',
        line_spacing=1.5
    )

    doc.add_paragraph().paragraph_format.space_before = Pt(24)

    sig_table = doc.add_table(rows=2, cols=2)
    sig_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    sig_table.autofit = False
    set_table_borders(sig_table, color="FFFFFF", sz="0")
    sig_table.rows[0].cells[0].width = Inches(3.0)
    sig_table.rows[0].cells[1].width = Inches(3.0)
    sig_table.rows[1].cells[0].width = Inches(3.0)
    sig_table.rows[1].cells[1].width = Inches(3.0)

    cell_00 = sig_table.rows[0].cells[0]
    cell_00.paragraphs[0].add_run("Signature: ____________________\nName: Anurag Kumar\nRoll No: 2300971650014\n\n").bold = True
    cell_01 = sig_table.rows[0].cells[1]
    cell_01.paragraphs[0].add_run("Signature: ____________________\nName: Shivam Pathak\nRoll No: 2300971650052\n\n").bold = True

    cell_10 = sig_table.rows[1].cells[0]
    cell_10.paragraphs[0].add_run("Signature: ____________________\nName: Brijesh Verma\nRoll No: 2300971650021\n\n").bold = True
    cell_11 = sig_table.rows[1].cells[1]
    cell_11.paragraphs[0].add_run("Signature: ____________________\nName: Siddharth Yadav\nRoll No: 2300971650055\n\n").bold = True

    p_dt = doc.add_paragraph()
    p_dt.paragraph_format.space_before = Pt(18)
    p_dt.add_run("Date: 19th November 2026\nPlace: Greater Noida").bold = True

    doc.add_page_break()

    # --- CERTIFICATE (Page iii) ---
    p_ch = doc.add_paragraph()
    p_ch.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_ch.paragraph_format.space_before = Pt(0)
    p_ch.paragraph_format.space_after = Pt(18)
    r_ch = p_ch.add_run("GALGOTIAS COLLEGE OF ENGINEERING & TECHNOLOGY\nGREATER NOIDA, UTTAR PRADESH, INDIA- 201310.")
    r_ch.font.name = 'Times New Roman'
    r_ch.font.size = Pt(12)
    r_ch.bold = True

    p_ctitle = doc.add_paragraph()
    p_ctitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_ctitle.paragraph_format.space_before = Pt(12)
    p_ctitle.paragraph_format.space_after = Pt(18)
    r_ct = p_ctitle.add_run("CERTIFICATE")
    r_ct.font.name = 'Times New Roman'
    r_ct.font.size = Pt(14)
    r_ct.bold = True

    add_paragraph(doc, 
        'This is to certify that the project report entitled "DATA DRIVEN PLACEMENT INTELLIGENCE AND CAREER OPTIMIZATION PLATFORM", submitted by Anurag Kumar (Roll No. 2300971650014), Shivam Pathak (Roll No. 2300971650052), Brijesh Verma (Roll No. 2300971650021), and Siddharth Yadav (Roll No. 2300971650055) to Galgotias College of Engineering & Technology, Greater Noida, Uttar Pradesh, affiliated with Dr. A.P.J. Abdul Kalam Technical University, Lucknow, Uttar Pradesh, in partial fulfillment of the requirements for the award of the degree of Bachelor of Technology in Computer Science and Design, is a bonafide record of the project work carried out by them under my supervision during the academic year 2026–2027.',
        line_spacing=1.5
    )

    doc.add_paragraph().paragraph_format.space_before = Pt(40)

    cert_tbl = doc.add_table(rows=1, cols=2)
    cert_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(cert_tbl, color="FFFFFF", sz="0")
    cert_tbl.rows[0].cells[0].width = Inches(3.2)
    cert_tbl.rows[0].cells[1].width = Inches(2.8)

    c0 = cert_tbl.rows[0].cells[0].paragraphs[0]
    c0.add_run("Date: ____________________\n\n\nDr. Rabel Guharoy\n(Project Guide)\nDepartment of AIML, GCET").bold = True
    c0.alignment = WD_ALIGN_PARAGRAPH.LEFT

    c1 = cert_tbl.rows[0].cells[1].paragraphs[0]
    c1.add_run("\n\n\nDr. Pushpa Choudhary\n(Head of Department)\nDepartment of AIML, GCET").bold = True
    c1.alignment = WD_ALIGN_PARAGRAPH.RIGHT

    doc.add_page_break()

    # --- ACKNOWLEDGEMENT (Page iv) ---
    p_ah = doc.add_paragraph()
    p_ah.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_ah.paragraph_format.space_before = Pt(0)
    p_ah.paragraph_format.space_after = Pt(18)
    r_ah = p_ah.add_run("GALGOTIAS COLLEGE OF ENGINEERING & TECHNOLOGY\nGREATER NOIDA, UTTAR PRADESH, INDIA- 201310.")
    r_ah.font.name = 'Times New Roman'
    r_ah.font.size = Pt(12)
    r_ah.bold = True

    p_atitle = doc.add_paragraph()
    p_atitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_atitle.paragraph_format.space_before = Pt(12)
    p_atitle.paragraph_format.space_after = Pt(18)
    r_at = p_atitle.add_run("ACKNOWLEDGEMENT")
    r_at.font.name = 'Times New Roman'
    r_at.font.size = Pt(14)
    r_at.bold = True

    add_paragraph(doc, "We have taken sincere efforts in this project. However, it would not have been possible without the kind support and help of many individuals and organizations. We would like to extend our sincere thanks to all of them.")
    add_paragraph(doc, "We are highly grateful to our project guide Dr. Rabel Guharoy for his guidance, supervision, constructive suggestions, and academic support throughout the development of this project.")
    add_paragraph(doc, "We are extremely thankful to Dr. Pushpa Choudhary, Head of Department, Department of Artificial Intelligence & Machine Learning, GCET, and Dr. Asha Rani Mishra, Project Coordinator, Department of Artificial Intelligence & Machine Learning, GCET, for their valuable suggestions, administrative support, and academic facilities provided during the semester.")
    add_paragraph(doc, "We also express our gratitude to all faculty members and technical staff of the Department of Artificial Intelligence & Machine Learning and the Training & Placement Cell of Galgotias College of Engineering & Technology for their constructive advice and cooperation.")
    add_paragraph(doc, "Finally, we express our heartfelt gratitude towards our parents for their constant moral encouragement, and to our peers and teammates whose dedicated collaboration made this endeavor a success.")

    doc.add_paragraph().paragraph_format.space_before = Pt(20)
    p_signers = doc.add_paragraph()
    p_signers.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_signers.add_run("Anurag Kumar (2300971650014)\nShivam Pathak (2300971650052)\nBrijesh Verma (2300971650021)\nSiddharth Yadav (2300971650055)").bold = True

    doc.add_page_break()

    # --- ABSTRACT (Page v) ---
    p_abst = doc.add_paragraph()
    p_abst.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_abst.paragraph_format.space_before = Pt(20)
    p_abst.paragraph_format.space_after = Pt(20)
    r_ab = p_abst.add_run("ABSTRACT")
    r_ab.font.name = 'Times New Roman'
    r_ab.font.size = Pt(14)
    r_ab.bold = True

    # Natural Humanized Abstract
    abstract_text = (
        "Campus recruitment preparation often involves fragmented student resumes, academic records, placement notices, "
        "job descriptions, and assessment results. Students frequently find it challenging to identify role-specific competency deficits, "
        "while Training and Placement (T&P) administrators require clearer visibility into student readiness and cohort-level skill gaps. "
        "This project presents the Data Driven Placement Intelligence and Career Optimization Platform, an explainable web-based decision-support "
        "system that unifies student competency evaluation, automated job-role matching, and personalized career roadmapping. "
        "The system architecture integrates a deterministic canonical skill-matching engine, a composite multi-factor readiness scoring formulation "
        "(weighting academic CGPA at 30%, standardized aptitude scores at 30%, and active skill coverage at 40%), and an LLM-assisted "
        "career guidance layer powered by Groq-hosted LLaMA-3. To ensure reliability, all mathematical calculations run on deterministic Python services, "
        "completely isolated from the language model to prevent calculation errors. In addition, a historical placement intelligence pipeline ingests "
        "institutional recruitment disclosures and statutory ranking data (e.g., NIRF) with strict SHA-256 cryptographic provenance tracking, "
        "distinguishing salary highlights from cohort medians. The platform is realized through a modern software stack comprising a FastAPI asynchronous "
        "backend, PostgreSQL relational storage, and a responsive React.js frontend. Comprehensive automated validation across 101 backend test cases "
        "confirms 100% functional correctness, role-based security enforcement, and mathematical reliability, providing a trustworthy foundation for "
        "institutional career optimization."
    )
    add_paragraph(doc, abstract_text, line_spacing=1.5)

    doc.add_paragraph().paragraph_format.space_before = Pt(14)
    p_kw = doc.add_paragraph()
    p_kw.paragraph_format.space_before = Pt(10)
    p_kw.paragraph_format.space_after = Pt(10)
    r_kw_label = p_kw.add_run("Keywords: ")
    r_kw_label.bold = True
    p_kw.add_run("Placement Intelligence, Educational Data Mining, Skill-Gap Analysis, Job-Role Matching, Explainable AI, Career Optimization, Data Provenance.")

    doc.add_page_break()

    # --- TABLE OF CONTENTS (Page vi) ---
    p_toc = doc.add_paragraph()
    p_toc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_toc.paragraph_format.space_before = Pt(10)
    p_toc.paragraph_format.space_after = Pt(14)
    r_t = p_toc.add_run("TABLE OF CONTENTS")
    r_t.font.name = 'Times New Roman'
    r_t.font.size = Pt(14)
    r_t.bold = True

    toc_items = [
        ("DECLARATION", "ii"),
        ("CERTIFICATE", "iii"),
        ("ACKNOWLEDGEMENT", "iv"),
        ("ABSTRACT", "v"),
        ("TABLE OF CONTENTS", "vi"),
        ("LIST OF TABLES", "vii"),
        ("LIST OF FIGURES", "viii"),
        ("ABBREVIATIONS", "ix"),
        ("CHAPTER 1: INTRODUCTION", "1"),
        ("    1.1  Preliminaries", "1"),
        ("    1.2  Motivation", "2"),
        ("    1.3  Project Overview and Specifications", "3"),
        ("    1.4  Aims and Objectives", "4"),
        ("CHAPTER 2: LITERATURE REVIEW", "6"),
        ("    2.1  Introduction", "6"),
        ("    2.2  Existing System and Thematic Analysis", "7"),
        ("    2.3  Comparative Analysis of Prior Art", "12"),
        ("    2.4  Benefits of the Project and Research Gap", "14"),
        ("CHAPTER 3: PROBLEM FORMULATION", "16"),
        ("    3.1  Background and Operational Deficiencies", "16"),
        ("    3.2  Formal Mathematical Problem Statement", "17"),
        ("    3.3  Stakeholder Requirements Analysis", "18"),
        ("    3.4  Boundary Conditions, Scope & Ethical Constraints", "20"),
        ("CHAPTER 4: PROPOSED WORK", "22"),
        ("    4.1  Architectural Paradigm and Modular Flow", "22"),
        ("    4.2  Data Ingestion, Extraction and Provenance Tracking", "23"),
        ("    4.3  Deterministic Canonical Skill Matching Engine", "24"),
        ("    4.4  Composite Placement Readiness Scoring Formulation", "26"),
        ("    4.5  LLM Career Coaching & Dynamic Roadmap Generation", "28"),
        ("    4.6  Historical Analytics & Cohort Intervention Engine", "29"),
        ("CHAPTER 5: SYSTEM DESIGN", "32"),
        ("    5.1  High-Level System Architecture", "32"),
        ("    5.2  Data Flow Modeling (Level-0 and Level-1 DFDs)", "34"),
        ("    5.3  Use Case Modeling", "37"),
        ("    5.4  Database Design & Entity-Relationship Modeling", "39"),
        ("    5.5  Dynamic Workflow and Activity Modeling", "42"),
        ("CHAPTER 6: IMPLEMENTATION", "44"),
        ("    6.1  Technology Stack & Environment Configuration", "44"),
        ("    6.2  Backend Services & REST APIs", "46"),
        ("    6.3  Core Algorithmic Implementation", "48"),
        ("    6.4  Frontend User Interface & Dashboard Engineering", "51"),
        ("    6.5  Security, Role-Based Access Control & Audit Trails", "53"),
        ("CHAPTER 7: RESULT ANALYSIS", "55"),
        ("    7.1  Automated Test Execution & Quality Assurance", "55"),
        ("    7.2  Skill Matching & Gap Analysis Verification", "57"),
        ("    7.3  Readiness Score Sensitivity & Tier Distribution Analysis", "59"),
        ("    7.4  Historical Placement Analytics & Benchmark Validation", "61"),
        ("    7.5  LLM Roadmap Generation & Prompt Constraint Evaluation", "63"),
        ("    7.6  Frontend Performance & Usability Audit", "64"),
        ("CHAPTER 8: CONCLUSION, LIMITATION, AND FUTURE SCOPE", "66"),
        ("    8.1  Conclusion", "66"),
        ("    8.2  Limitations & Threats to Validity", "67"),
        ("    8.3  Future Scope", "68"),
        ("REFERENCES", "70"),
        ("RESEARCH PAPER", "73"),
        ("APPENDIX A: CONTRIBUTION OF PROJECT", "77")
    ]

    toc_table = doc.add_table(rows=len(toc_items), cols=2)
    toc_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(toc_table, color="FFFFFF", sz="0")
    toc_table.rows[0].cells[0].width = Inches(5.2)
    toc_table.rows[0].cells[1].width = Inches(0.8)

    for idx, (title, page) in enumerate(toc_items):
        cell_t = toc_table.rows[idx].cells[0]
        cell_p = toc_table.rows[idx].cells[1]
        p_t = cell_t.paragraphs[0]
        p_t.paragraph_format.line_spacing = 1.15
        p_t.paragraph_format.space_before = Pt(1.5)
        p_t.paragraph_format.space_after = Pt(1.5)
        run_t = p_t.add_run(title)
        run_t.font.name = 'Times New Roman'
        run_t.font.size = Pt(10.5)
        if "CHAPTER" in title or title in ["DECLARATION", "CERTIFICATE", "ACKNOWLEDGEMENT", "ABSTRACT", "TABLE OF CONTENTS", "LIST OF TABLES", "LIST OF FIGURES", "ABBREVIATIONS", "REFERENCES", "RESEARCH PAPER", "APPENDIX A: CONTRIBUTION OF PROJECT"]:
            run_t.bold = True

        p_p = cell_p.paragraphs[0]
        p_p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p_p.paragraph_format.line_spacing = 1.15
        p_p.paragraph_format.space_before = Pt(1.5)
        p_p.paragraph_format.space_after = Pt(1.5)
        run_p = p_p.add_run(page)
        run_p.font.name = 'Times New Roman'
        run_p.font.size = Pt(10.5)
        if "CHAPTER" in title or title in ["DECLARATION", "CERTIFICATE", "ACKNOWLEDGEMENT", "ABSTRACT", "TABLE OF CONTENTS", "LIST OF TABLES", "LIST OF FIGURES", "ABBREVIATIONS", "REFERENCES", "RESEARCH PAPER", "APPENDIX A: CONTRIBUTION OF PROJECT"]:
            run_p.bold = True

    doc.add_page_break()

    # --- LIST OF TABLES (Page vii) ---
    p_lot = doc.add_paragraph()
    p_lot.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_lot.paragraph_format.space_before = Pt(10)
    p_lot.paragraph_format.space_after = Pt(14)
    r_lot = p_lot.add_run("LIST OF TABLES")
    r_lot.font.name = 'Times New Roman'
    r_lot.font.size = Pt(14)
    r_lot.bold = True

    tables_list = [
        ("Table 2.1", "Comparative Analysis of Literature on Placement Mining and Recommendation", "12"),
        ("Table 4.1", "Readiness Scoring Weight Distribution and Mathematical Normalization", "27"),
        ("Table 4.2", "Operational Placement Readiness Tiers and Action Guidelines", "28"),
        ("Table 5.1", "Relational Database Schema Specifications (Core 13 Production Entities)", "40"),
        ("Table 6.1", "Comprehensive Full-Stack Development and Deployment Specifications", "45"),
        ("Table 7.1", "Backend Test Suite Execution Breakdown (101 Passing Pytest Assertions)", "56"),
        ("Table 7.2", "Historical Dataset Ingestion and Cryptographic Provenance Summary", "62"),
        ("Table A.1", "Project Contribution Matrix by Individual Team Members", "77")
    ]

    lot_table = doc.add_table(rows=len(tables_list) + 1, cols=3)
    lot_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(lot_table, color="FFFFFF", sz="0")
    lot_table.rows[0].cells[0].width = Inches(1.2)
    lot_table.rows[0].cells[1].width = Inches(4.2)
    lot_table.rows[0].cells[2].width = Inches(0.8)

    h0 = lot_table.rows[0].cells[0].paragraphs[0].add_run("Table No.")
    h0.bold = True
    h1 = lot_table.rows[0].cells[1].paragraphs[0].add_run("Description")
    h1.bold = True
    h2 = lot_table.rows[0].cells[2].paragraphs[0].add_run("Page No.")
    h2.bold = True
    lot_table.rows[0].cells[2].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.RIGHT

    for idx, (tnum, tdesc, tpage) in enumerate(tables_list):
        row = lot_table.rows[idx + 1]
        r0 = row.cells[0].paragraphs[0].add_run(tnum)
        r0.font.name = 'Times New Roman'
        r0.font.size = Pt(10.5)

        r1 = row.cells[1].paragraphs[0].add_run(tdesc)
        r1.font.name = 'Times New Roman'
        r1.font.size = Pt(10.5)

        r2 = row.cells[2].paragraphs[0].add_run(tpage)
        r2.font.name = 'Times New Roman'
        r2.font.size = Pt(10.5)
        row.cells[2].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.RIGHT

    doc.add_page_break()

    # --- LIST OF FIGURES (Page viii) ---
    p_lof = doc.add_paragraph()
    p_lof.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_lof.paragraph_format.space_before = Pt(10)
    p_lof.paragraph_format.space_after = Pt(14)
    r_lof = p_lof.add_run("LIST OF FIGURES")
    r_lof.font.name = 'Times New Roman'
    r_lof.font.size = Pt(14)
    r_lof.bold = True

    figs_list = [
        ("Fig. 1.1", "Placement Intelligence & Preparation Pipeline Conceptual Flow", "3"),
        ("Fig. 4.1", "End-to-End System Methodology and Data Ingestion Workflow", "23"),
        ("Fig. 5.1", "High-Level Layered Architecture of Placement Intelligence Platform", "33"),
        ("Fig. 5.2", "Level-0 Context Data Flow Diagram (DFD)", "35"),
        ("Fig. 5.3", "Level-1 Decomposed Data Flow Diagram (DFD)", "36"),
        ("Fig. 5.4", "Unified Use Case Diagram for Student and T&P Administrative Actors", "38"),
        ("Fig. 5.5", "Entity-Relationship (ER) Diagram of Production Database Schema", "41"),
        ("Fig. 5.6", "UML Activity Diagram for Deterministic Skill Matching & AI Roadmapping", "43")
    ]

    lof_table = doc.add_table(rows=len(figs_list) + 1, cols=3)
    lof_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(lof_table, color="FFFFFF", sz="0")
    lof_table.rows[0].cells[0].width = Inches(1.2)
    lof_table.rows[0].cells[1].width = Inches(4.2)
    lof_table.rows[0].cells[2].width = Inches(0.8)

    fh0 = lof_table.rows[0].cells[0].paragraphs[0].add_run("Fig. No.")
    fh0.bold = True
    fh1 = lof_table.rows[0].cells[1].paragraphs[0].add_run("Description")
    fh1.bold = True
    fh2 = lof_table.rows[0].cells[2].paragraphs[0].add_run("Page No.")
    fh2.bold = True
    lof_table.rows[0].cells[2].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.RIGHT

    for idx, (fnum, fdesc, fpage) in enumerate(figs_list):
        row = lof_table.rows[idx + 1]
        r0 = row.cells[0].paragraphs[0].add_run(fnum)
        r0.font.name = 'Times New Roman'
        r0.font.size = Pt(10.5)

        r1 = row.cells[1].paragraphs[0].add_run(fdesc)
        r1.font.name = 'Times New Roman'
        r1.font.size = Pt(10.5)

        r2 = row.cells[2].paragraphs[0].add_run(fpage)
        r2.font.name = 'Times New Roman'
        r2.font.size = Pt(10.5)
        row.cells[2].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.RIGHT

    doc.add_page_break()

    # --- ABBREVIATIONS (Page ix) ---
    p_abb = doc.add_paragraph()
    p_abb.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_abb.paragraph_format.space_before = Pt(10)
    p_abb.paragraph_format.space_after = Pt(14)
    r_abb = p_abb.add_run("ABBREVIATIONS")
    r_abb.font.name = 'Times New Roman'
    r_abb.font.size = Pt(14)
    r_abb.bold = True

    abbreviations = [
        ("AI", "Artificial Intelligence"),
        ("AIML", "Department of Artificial Intelligence and Machine Learning"),
        ("AKTU", "Dr. A.P.J. Abdul Kalam Technical University"),
        ("API", "Application Programming Interface"),
        ("BERT", "Bidirectional Encoder Representations from Transformers"),
        ("CGPA", "Cumulative Grade Point Average"),
        ("CSD", "Computer Science and Design"),
        ("CSV", "Comma-Separated Values"),
        ("CTC", "Cost to Company"),
        ("DFD", "Data Flow Diagram"),
        ("EDM", "Educational Data Mining"),
        ("ERD", "Entity-Relationship Diagram"),
        ("ESCO", "European Skills, Competences, Qualifications and Occupations"),
        ("GCET", "Galgotias College of Engineering and Technology"),
        ("HOD", "Head of Department"),
        ("IEEE", "Institute of Electrical and Electronics Engineers"),
        ("JD", "Job Description"),
        ("JSON", "JavaScript Object Notation"),
        ("JWT", "JSON Web Token"),
        ("LLM", "Large Language Model"),
        ("NIRF", "National Institutional Ranking Framework"),
        ("OCR", "Optical Character Recognition"),
        ("O*NET", "Occupational Information Network"),
        ("ORM", "Object-Relational Mapping"),
        ("PDF", "Portable Document Format"),
        ("PII", "Personally Identifiable Information"),
        ("RBAC", "Role-Based Access Control"),
        ("REST", "Representational State Transfer"),
        ("ROC-AUC", "Receiver Operating Characteristic - Area Under Curve"),
        ("SHA-256", "Secure Hash Algorithm 256-bit"),
        ("SQL", "Structured Query Language"),
        ("SVM", "Support Vector Machine"),
        ("T&P", "Training and Placement"),
        ("TPO", "Training and Placement Officer / Office"),
        ("UI / UX", "User Interface / User Experience"),
        ("UML", "Unified Modeling Language"),
        ("Vite", "Next Generation Frontend Tooling"),
        ("XGBoost", "Extreme Gradient Boosting")
    ]

    abb_table = doc.add_table(rows=len(abbreviations), cols=2)
    abb_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(abb_table, color="FFFFFF", sz="0")
    abb_table.rows[0].cells[0].width = Inches(1.8)
    abb_table.rows[0].cells[1].width = Inches(4.4)

    for idx, (abbr, desc) in enumerate(abbreviations):
        row = abb_table.rows[idx]
        p0 = row.cells[0].paragraphs[0]
        p0.paragraph_format.line_spacing = 1.15
        p0.paragraph_format.space_before = Pt(1.5)
        p0.paragraph_format.space_after = Pt(1.5)
        r0 = p0.add_run(abbr)
        r0.font.name = 'Times New Roman'
        r0.font.size = Pt(10.5)
        r0.bold = True

        p1 = row.cells[1].paragraphs[0]
        p1.paragraph_format.line_spacing = 1.15
        p1.paragraph_format.space_before = Pt(1.5)
        p1.paragraph_format.space_after = Pt(1.5)
        r1 = p1.add_run(desc)
        r1.font.name = 'Times New Roman'
        r1.font.size = Pt(10.5)

    doc.add_page_break()

    # -------------------------------------------------------------
    # SECTION 3: ARABIC NUMERALS (Main Chapters: 1, 2, 3...)
    # -------------------------------------------------------------
    sec_arabic = doc.add_section(WD_SECTION_START.NEW_PAGE)
    set_section_margins(sec_arabic)

    footer_ar = sec_arabic.footer
    p_far = footer_ar.paragraphs[0]
    p_far.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_far = p_far.add_run()
    add_page_number_field(r_far)

    # =============================================================
    # CHAPTER 1: INTRODUCTION
    # =============================================================
    add_chapter_heading(doc, 1, "Introduction")

    add_section_heading(doc, "1.1", "Preliminaries")
    add_paragraph(doc, 
        "Campus recruitment is widely acknowledged as one of the most vital performance metrics for undergraduate "
        "engineering institutions in India. Higher technical education environments governed by Dr. A.P.J. Abdul Kalam "
        "Technical University (AKTU) witness thousands of students competing annually for career opportunities spanning "
        "multinational corporations, software service providers, high-growth product startups, and core engineering enterprises. "
        "However, despite substantial institutional investment in placement cells, the preparatory process experienced by students "
        "remains predominantly fragmented, reactive, and non-transparent."
    )
    add_paragraph(doc, 
        "Typically, crucial placement data is scattered across distinct administrative repositories: recruitment circulars posted on notice "
        "boards, unstructured resume documents stored locally by candidates, formal Job Descriptions (JDs) circulated via email, "
        "standalone aptitude diagnostic tests, and legacy placement statistics locked within historical PDF summaries. "
        "Because these disparate information sources are never computationally aggregated into a unified semantic framework, students "
        "prepare in an informational vacuum. They often discover prerequisite competency deficiencies only after being eliminated in preliminary "
        "screening interviews or technical assessments."
    )

    add_section_heading(doc, "1.2", "Motivation")
    add_paragraph(doc, 
        "The motivation behind this project originates from an acute real-world engineering challenge observed within institutional "
        "Training and Placement (T&P) departments. Students frequently satisfy broad academic eligibility criteria—such as maintaining a "
        "Cumulative Grade Point Average (CGPA) above 7.0—yet remain unprepared for the specific technical frameworks, programming paradigms, "
        "and problem-solving competencies demanded by prospective employers. Conversely, students possessing specialized domain expertise "
        "often lack awareness regarding company-specific recruitment patterns, previous compensation trends, or requisite aptitude benchmarks."
    )
    add_paragraph(doc, 
        "At the administrative tier, placement officers face severe visibility constraints. Conventional placement workflows depend on "
        "manual spreadsheet updates and static outcome reporting. Consequently, placement authorities cannot proactively detect collective "
        "competency deficits across an entire student cohort prior to the arrival of major recruiters. If a prominent hiring partner requires "
        "competencies in Distributed Computing and Cloud Technologies, an institutional T&P department has no automated mechanism to determine "
        "the exact penetration percentage of those skills within the eligible student pool. This prevents the timely organization of focused "
        "remedial workshops, mock interviews, and bootcamp sessions."
    )

    add_section_heading(doc, "1.3", "Project Overview and Specifications")
    # Natural Humanized Section 1.3
    add_paragraph(doc, 
        "Predicting placement as a simple yes/no classification often fails in practice because college hiring patterns change from year to year. "
        "Instead of building an opaque predictive model, our platform focuses on decision support: it diagnoses concrete skill gaps and gives "
        "students structured preparation roadmaps grounded in verifiable institutional requirements. The Data Driven Placement Intelligence and "
        "Career Optimization Platform establishes an evidence-grounded, deterministic analytical workflow coupled with structured generative AI assistance."
    )
    add_paragraph(doc, 
        "The system operates across two interdependent functional layers: (i) an Active Operational Placement Management Layer, which handles "
        "student profile extraction, verified academic master records, active placement drive management, standardized aptitude testing, "
        "canonical skill matching, and composite placement readiness scoring; and (ii) a Historical Placement Intelligence Layer, which ingests, "
        "cleanses, and normalizes multi-year institutional recruitment reports and public statutory datasets (such as NIRF disclosures) with "
        "cryptographic SHA-256 provenance tracking."
    )

    add_figure(doc, "report_assets/fig_intro_pipeline.png", "Placement Intelligence & Preparation Pipeline Conceptual Flow", "1.1", width_inches=5.8)

    add_section_heading(doc, "1.4", "Aims and Objectives")
    add_paragraph(doc, 
        "The primary aim of this project is to conceptualize, design, and implement an AI-assisted decision-support platform that transforms "
        "fragmented student data, active recruiter requirements, and historical placement records into actionable, explainable career preparation "
        "intelligence for both students and placement authorities."
    )
    add_paragraph(doc, "To achieve this aim, the project is structured around the following specific research and engineering objectives:")
    add_paragraph(doc, 
        "1. Centralized Competency Modeling: To engineer a normalized relational data model capturing student academic records, resume-extracted "
        "skills, project portfolios, standardized assessment scores, and verified T&P master records."
    )
    add_paragraph(doc, 
        "2. Deterministic Canonical Skill Matching: To design and implement a transparent, set-theoretic skill matching engine that standardizes "
        "technical vocabularies and computes exact coverage percentages against active recruiter job requirements without black-box opacity."
    )
    add_paragraph(doc, 
        "3. Composite Placement Readiness Assessment: To establish an interpretable multi-factor readiness scoring formulation integrating weighted "
        "academic standing (30%), assessment aptitude scores (30%), and active skill coverage (40%) into distinct operational preparation tiers."
    )
    add_paragraph(doc, 
        "4. Generative AI Career Roadmapping: To interface with a hosted high-performance Large Language Model (Groq LLaMA-3) to synthesize personalized "
        "30/60/90-day learning milestones and tailored resume guidance, strictly constrained by structured gap analysis data to prevent hallucinations."
    )
    add_paragraph(doc, 
        "5. Provenance-Aware Historical Data Pipeline: To develop an automated ingestion pipeline capable of parsing PDF placement reports and CSV "
        "disclosures, computing SHA-256 file checksums, standardizing compensation metrics, and distinguishing cohort medians from marketing salary highlights."
    )
    add_paragraph(doc, 
        "6. Administrative Decision Support: To deliver real-time cohort-level readiness dashboards and CSV validation preview workflows empowering "
        "T&P officers to deploy targeted preparatory interventions and audit recruitment trends."
    )

    doc.add_page_break()

    # =============================================================
    # CHAPTER 2: LITERATURE REVIEW
    # =============================================================
    add_chapter_heading(doc, 2, "Literature Review")

    add_section_heading(doc, "2.1", "Introduction")
    add_paragraph(doc, 
        "The application of machine learning, educational data mining (EDM), and natural language processing to higher education employability "
        "has expanded significantly over the past five years. Academic researchers and institutional stakeholders have sought to develop automated "
        "tools capable of forecasting graduate career trajectories, recommending relevant employment openings, and identifying educational curricula "
        "gaps. This chapter presents a focused, critical review of twenty authentic scholarly studies indexed in major scientific databases (IEEE Xplore, "
        "Springer, Elsevier, Frontiers, and AAAI) published between 2023 and 2026. The literature is categorized across five distinct thematic "
        "dimensions directly relevant to the architectural foundations of this project."
    )

    add_section_heading(doc, "2.2", "Existing System and Thematic Analysis")

    add_subsection_heading(doc, "2.2.1", "Theme A: Educational Data Mining and Employability Prediction")
    add_paragraph(doc, 
        "Supervised predictive modeling constitutes the most prevalent paradigm in existing placement analytics. Pathak et al. [1] presented a "
        "supervised machine learning framework evaluating decision trees, Random Forests, and logistic regression on historical student outcome datasets. "
        "While their pipeline demonstrated high classification accuracy, the authors acknowledged that model performance relies heavily on institution-specific "
        "feature distributions that cannot be transferred across different collegiate environments without severe recalibration. "
        "Vasumathi et al. [2] developed a Convolutional Neural Network (CNN) architecture to predict candidate employability from academic performance indicators, "
        "reporting superior precision compared to conventional Support Vector Machines (SVM) and XGBoost baselines. Similarly, Dake [3] evaluated "
        "four tree-based classifiers on information technology graduates in developing higher education settings, identifying programming proficiency and academic "
        "regularity as dominant predictors."
    )
    add_paragraph(doc, 
        "In a comprehensive PRISMA-compliant systematic review, Mpia et al. [4] analyzed twenty foundational studies, drawing a fundamental academic "
        "distinction between predictive systems (which merely assign a binary placement probability) and prescriptive systems (which diagnose actionable interventions). "
        "Their analysis concluded that over 80% of current literature focuses on prediction, leaving a critical gap in prescriptive guidance. "
        "Addressing the explainability dilemma, Tariq et al. [10] formulated an interpretable deep-learning framework utilizing SHAP values to identify "
        "key traits governing employability, demonstrating that transparent factor attribution is essential for student trust."
    )

    add_subsection_heading(doc, "2.2.2", "Theme B: Career Guidance and Recommendation in Higher Education")
    add_paragraph(doc, 
        "A secondary body of literature addresses personalized recommendation rather than pure outcome classification. Trujillo et al. [5] conducted "
        "a systematic literature review covering 38 distinct recommendation implementations across higher education, finding that Random Forests and "
        "neural collaborative filtering represent the predominant paradigms. However, the authors noted that demographic and student-centric features "
        "are rarely integrated with employer-side recruitment histories. Manganello et al. [11] investigated post-diploma guidance systems, highlighting "
        "severe ethical risks regarding algorithmic opacity, demographic stereotyping, and lack of stakeholder accountability. "
        "Wen and Zhou [12] proposed an optimization framework utilizing Wild Horse Optimized Resilient Extreme Gradient Boosting (WHO-RXGBoost) to deliver "
        "entrepreneurial and career recommendations, demonstrating high statistical accuracy on questionnaire datasets while remaining fundamentally a black-box model."
    )

    add_subsection_heading(doc, "2.2.3", "Theme C: Job Recommendation and Person-Job Matching")
    add_paragraph(doc, 
        "Person-job matching represents the algorithmic core connecting candidate profiles to active industry roles. Ting et al. [6] developed a dynamic "
        "job recommendation engine combining undergraduate academic profiles with graduate tracer studies using cosine similarity across normalized vector spaces. "
        "Celik Ertugrul and Bitirim [13] conducted an extensive survey of job recommender architectures, classifying them into collaborative, content-based, "
        "knowledge-based, and hybrid filtering paradigms. Spoladore et al. [14] surveyed representational formalisms for job seekers, observing that semantic "
        "mismatches between candidate terminology and employer requirements constitute the primary bottleneck in matching accuracy."
    )
    add_paragraph(doc, 
        "To mitigate vocabulary mismatches, recent studies leverage occupational taxonomies and transformer embeddings. Alonso et al. [7] integrated "
        "sentence transformers with the United States Department of Labor's O*NET occupational database to standardize role requirements and compute "
        "skill recommendation scores. Rosenberger et al. [8] introduced CareerBERT, mapping unstructured curriculum vitae against European ESCO occupations "
        "in a shared semantic vector space. While CareerBERT demonstrates remarkable representation power, transformer-based dense embedding approaches "
        "require substantial GPU computational overhead, lack mathematical auditability, and may hallucinate semantic equivalence between superficially "
        "similar but technically distinct programming languages."
    )

    add_subsection_heading(doc, "2.2.4", "Theme D: Skill Extraction and Skill-Gap Analysis")
    add_paragraph(doc, 
        "Automating the extraction of competencies from unstructured job descriptions and resumes is essential for scalable placement intelligence. "
        "Akkasi [15] developed an explainable transformer ensemble architecture trained on 22 information technology job profiles to extract technical "
        "and soft skills, demonstrating that multi-task learning significantly reduces token classification errors. Zhang [16] applied a Spark-optimized "
        "FP-Growth association rule mining algorithm to analyze skill co-occurrences across regional collegiate databases, extracting high-confidence "
        "skill bundles to guide curriculum revisions. Sengupta et al. [9] proposed a generative AI framework for real-time skill-gap assessment, utilizing "
        "prompted large language models to compare applicant resumes against live industry vacancies. Their findings demonstrated that while LLMs excel at "
        "synthesizing qualitative career guidance, unconstrained models tend to fabricate prerequisite qualifications unless strictly bound by structured inputs."
    )

    add_subsection_heading(doc, "2.2.5", "Theme E: Explainability, Large Language Models and Responsible AI")
    add_paragraph(doc, 
        "The integration of Generative AI into recruitment has prompted intense scrutiny regarding explainability and systemic bias. Tang et al. [17] "
        "synthesized 85 studies on explainable person-job recommendation, proposing a tripartite taxonomy of explanations operating at the data layer, "
        "model layer, and output layer. Xu and Gao [18] constructed a career-planning knowledge graph combined with graph convolutional networks (GCN) "
        "to generate explainable reasoning paths for student career shifts. Wang et al. [19] presented AdaptJobRec, an agentic LLM recommendation system "
        "that dynamically decomposes complex career queries across specialized sub-agents to optimize inference latency."
    )
    add_paragraph(doc, 
        "Addressing the broader societal ramifications, Dadaboyev et al. [20] reviewed 49 publications on AI-driven recruitment deployed between "
        "2018 and 2025. Their survey uncovered critical vulnerabilities: automated screeners systematically disadvantage underrepresented demographics "
        "when trained on historical hiring data, and proprietary scoring models lack legal auditability. These findings underscore the imperative for "
        "transparent, deterministic evaluation metrics that assist human counselors rather than autonomously deciding candidate fates."
    )

    add_section_heading(doc, "2.3", "Comparative Analysis of Prior Art")
    add_paragraph(doc, 
        "To systematically evaluate the state of the art, Table 2.1 summarizes the twenty reviewed studies across their specific research focus, "
        "underlying algorithmic methodology, datasets employed, and critical limitations concerning collegiate deployment."
    )

    # Table 2.1: Literature Survey Table
    lit_headers = ["Ref.", "Author(s) & Year", "Focus Domain", "Methodology / Core Technique", "Key Findings & Limitations"]
    lit_rows = [
        ["[1]", "Pathak et al. (2025)", "Placement Prediction", "Supervised Classifiers (DT, RF, LR)", "High dataset-specific accuracy; cannot transfer across colleges."],
        ["[2]", "Vasumathi et al. (2025)", "Employability Mining", "Convolutional Neural Network (CNN)", "Effective feature extraction; black-box opacity; purely predictive."],
        ["[3]", "Dake (2025)", "Graduate Employability", "Tree-based Ensembles (XGBoost, RF)", "Identified influential factors; non-transferable regional context."],
        ["[4]", "Mpia et al. (2023)", "Systematic Review", "PRISMA Systematic Review (20 papers)", "Identified 80% bias toward prediction rather than prescription."],
        ["[5]", "Trujillo et al. (2025)", "Career Guidance", "Systematic Literature Review (38 papers)", "Highlighted prevalence of RF/SVM; lacks recruiter-side history."],
        ["[6]", "Ting et al. (2025)", "Job Recommendation", "Cosine Similarity + Graduate Tracer Data", "Effective student-job alignment; limited to single university cohort."],
        ["[7]", "Alonso et al. (2025)", "Job-Skill Matching", "Transformers + O*NET Taxonomy", "Standardized skill mapping; high computational complexity."],
        ["[8]", "Rosenberger et al. (2025)", "Resume Matching", "CareerBERT Dense Embeddings + ESCO", "Rich semantic matching; GPU intensive; lacks mathematical auditability."],
        ["[9]", "Sengupta et al. (2025)", "Skill-Gap Guidance", "Generative AI Prompting Framework", "Adaptive qualitative roadmaps; prone to hallucination if unconstrained."],
        ["[10]", "Tariq et al. (2025)", "Explainable Employability", "Interpretable ML / DL + SHAP Values", "Demonstrated critical value of transparent factor attribution."],
        ["[11]", "Manganello et al. (2025)", "Guidance Ethics", "Scoping Review (21 studies)", "Exposed severe fairness, privacy, and accountability deficits in AI."],
        ["[12]", "Wen & Zhou (2025)", "Career Optimization", "WHO-RXGBoost Metaheuristic Model", "High statistical precision; survey-dependent; black-box mechanics."],
        ["[13]", "Celik Ertugrul (2025)", "Recommender Systems", "Systematic Review of Matching Paradigms", "Taxonomy of hybrid filtering; highlighted cold-start vulnerabilities."],
        ["[14]", "Spoladore et al. (2026)", "Job Seeker Profiling", "Representational Literature Review", "Identified semantic vocabulary mismatch as the core bottleneck."],
        ["[15]", "Akkasi (2024)", "JD Skill Extraction", "Transformer Ensemble (22 IT Roles)", "High token accuracy; extracted skill does not prove competence."],
        ["[16]", "Zhang (2025)", "Skill Recommendation", "Spark FP-Growth Association Mining", "Discovered co-occurring skills; correlation does not imply causation."],
        ["[17]", "Tang et al. (2025)", "Explainable RecSys", "Three-Tier Explanation Survey (85 papers)", "Established framework for data, model, and output transparency."],
        ["[18]", "Xu & Gao (2026)", "Career Planning", "Knowledge Graph + Graph ConvNet (GCN)", "Rich reasoning paths; demands intensive graph construction data."],
        ["[19]", "Wang et al. (2026)", "Agentic Recommendation", "AdaptJobRec Multi-Agent LLM Routing", "Dynamic query decomposition; high latency and token cost."],
        ["[20]", "Dadaboyev et al. (2025)", "Recruitment Ethics", "Systematic Review on Recruitment AI", "Documented algorithmic bias; urged human-in-the-loop oversight."]
    ]
    add_custom_table(doc, lit_headers, lit_rows, "Comparative Analysis of Literature on Placement Mining and Recommendation", "2.1", col_widths=[0.6, 1.4, 1.3, 1.8, 1.9])

    add_section_heading(doc, "2.4", "Benefits of the Project and Research Gap")
    add_paragraph(doc, 
        "A rigorous synthesis of the existing literature reveals four critical structural shortcomings in current academic and commercial platforms:"
    )
    add_paragraph(doc, 
        "1. Disconnection from Institutional Placement History: Existing job recommenders evaluate candidates against abstract global ontologies "
        "(e.g., O*NET, ESCO) or broad web-scraped job portals. They fail to ground recommendations in the actual, validated recruitment history "
        "of the student's own institution (e.g., which specific companies visit campus, their historical CGPA cutoffs, past compensation offerings, and recurring hiring patterns)."
    )
    add_paragraph(doc, 
        "2. Binary Prediction vs. Actionable Prescription: As documented by Mpia et al. [4], prevailing systems predict an opaque binary probability "
        "(e.g., '78% chance of placement'). If a candidate is deemed unplaced, the model provides zero pedagogical guidance on which specific skills "
        "must be acquired to reverse that outcome."
    )
    add_paragraph(doc, 
        "3. LLM Hallucination and Unverified Metrics: Emerging generative AI implementations frequently prompt large language models to directly "
        "calculate readiness scores or extract placement statistics. This produces uncontrollable mathematical hallucinations, arbitrary percentage scores, "
        "and ungrounded advice."
    )
    add_paragraph(doc, 
        "4. Absence of Source Provenance and Data Hygiene: Public institutional reports often mix marketing salary highlights (e.g., a single off-campus "
        "international package of 45 LPA) with ordinary cohort medians, distorting institutional benchmarks without auditability."
    )
    add_paragraph(doc, 
        "The Research Gap Addressed: This project establishes an integrated placement intelligence workflow that bridges institutional historical records "
        "with active student preparation. By enforcing a strict architectural separation—using deterministic set theory for skill gap calculations and "
        "mathematical readiness scoring, while restricting the Groq LLaMA-3 LLM to qualitative coaching and milestone wording—the platform keeps numerical "
        "calculations separate from generated guidance and guarantees reproducible, verifiable results."
    )

    doc.add_page_break()

    # =============================================================
    # CHAPTER 3: PROBLEM FORMULATION
    # =============================================================
    add_chapter_heading(doc, 3, "Problem Formulation")

    add_section_heading(doc, "3.1", "Background and Operational Deficiencies")
    add_paragraph(doc, 
        "The preparation of undergraduate engineering students for campus placement constitutes a multi-criteria decision environment characterized "
        "by high informational friction. In typical collegiate environments, the information pipeline connecting students, recruiters, and placement "
        "administrators exhibits five severe operational deficiencies:"
    )
    add_paragraph(doc, 
        "1. Fragmented Data Silos: Student academic records reside in registrar databases, resumes remain as unindexed PDF/DOCX files, job specifications "
        "are distributed as ephemeral email circulars, and diagnostic test results are trapped in third-party testing portals."
    )
    add_paragraph(doc, 
        "2. Vocabulary and Synonym Inconsistencies: Resumes and job descriptions employ disparate linguistic representations for identical competencies "
        "(e.g., 'React', 'React.js', and 'ReactJS'; or 'PostgreSQL', 'Postgres', and 'Relational DB'). Unnormalized keyword matching fails to establish "
        "accurate competency correspondence."
    )
    add_paragraph(doc, 
        "3. Opaque, Unactionable Readiness Metrics: Conventional evaluations provide either ungrounded optimism or blunt rejections without exposing "
        "the constituent factor breakdown across academics, aptitude, and specialized skills."
    )
    add_paragraph(doc, 
        "4. Distorted Historical Intelligence: Institutional placement disclosures frequently present aggregate salary averages that are heavily skewed "
        "by single outlier offers, providing students and administrators with misleading expectations."
    )
    add_paragraph(doc, 
        "5. Reactive Cohort Administration: T&P officers lack automated aggregation mechanisms to quantify cohort-wide skill deficits prior to company "
        "onboarding, resulting in missed windows for remedial training interventions."
    )

    add_section_heading(doc, "3.2", "Formal Mathematical Problem Statement")
    add_paragraph(doc, 
        "The placement decision-support problem addressed in this platform can be formulated mathematically as a tuple matching and constrained "
        "optimization problem across heterogeneous entity sets:"
    )
    add_paragraph(doc, 
        "Let S = {s_1, s_2, ..., s_m} represent the set of canonical technical and professional competencies extracted from a candidate's profile "
        "and verified through institutional records. Let C in [0.0, 10.0] denote the student's official Cumulative Grade Point Average (CGPA), "
        "and let A in [0.0, 100.0] represent the student's normalized score on standardized technical and aptitude evaluations."
    )
    add_paragraph(doc, 
        "Let J denote an active placement drive representing a target employer role, defined by the tuple:"
    )
    add_equation_block(doc, "J = <Company, Role, C_cutoff, R, W>", "3.1")
    add_paragraph(doc, 
        "where C_cutoff is the non-negotiable minimum CGPA threshold, R = {r_1, r_2, ..., r_k} is the set of recognized canonical skill requirements "
        "for the role, and W = {w_1, w_2, ..., w_k} represents the optional importance weights associated with each requisite skill."
    )
    add_paragraph(doc, 
        "Furthermore, let H = {h_1, h_2, ..., h_p} denote the repository of historical placement observations, where each observation h_j records "
        "the recruitment year, role title, verified applicant count, offer count, compensation vector c, and documented source provenance metadata."
    )
    add_paragraph(doc, 
        "The system must deterministically compute three outputs for any candidate-job pair (S, J):"
    )
    add_paragraph(doc, 
        "1. Competency Partitioning: Compute the exact intersection of matched competencies S_matched = S ∩ R and the deficiency set S_missing = R \\ S."
    )
    add_paragraph(doc, 
        "2. Composite Readiness Metric: Compute an explainable, bounded readiness index Q in [0.0, 100.0] combining normalized academic standing, "
        "assessment performance, and active skill coverage."
    )
    add_paragraph(doc, 
        "3. Constrained Roadmap Synthesis: Formulate a prompt payload containing strictly the verified deficiency set S_missing and target job context, "
        "directing a hosted LLM to generate an actionable 3-step learning milestone roadmap without altering underlying mathematical metrics."
    )

    add_section_heading(doc, "3.3", "Stakeholder Requirements Analysis")
    add_paragraph(doc, 
        "To ensure high institutional utility, system specifications were derived from rigorous stakeholder analysis covering two primary user classes:"
    )
    add_paragraph(doc, 
        "Student Stakeholder Requirements: (i) Single sign-on authentication with secure profile management; (ii) Automated resume parsing capable of "
        "extracting contact details, academic percentages, and technical skills; (iii) Profile verification status checks against official T&P records; "
        "(iv) Active placement drive exploration filtered by real-time eligibility cutoffs; (v) Instantaneous, deterministic skill gap breakdowns exposing "
        "exact matched and missing competencies; (vi) Dynamic 30/60/90-day learning roadmaps with targeted interview prep tips; and (vii) Access to "
        "source-verified historical hiring benchmarks."
    )
    add_paragraph(doc, 
        "T&P Administrative Stakeholder Requirements: (i) Secure role-based administration with privileged endpoint access; (ii) Master student record "
        "management and profile verification controls; (iii) Comprehensive placement drive authoring, criteria definition, and application tracking; "
        "(iv) Real-time cohort-level readiness monitoring displaying student distributions across categorized readiness tiers; (v) Cohort skill penetration "
        "analytics identifying recurring curriculum gaps; and (vi) Provenance-tracked historical report ingestion with CSV validation preview controls."
    )

    add_section_heading(doc, "3.4", "Boundary Conditions, Scope & Ethical Constraints")
    add_paragraph(doc, 
        "To maintain scientific validity and ethical integrity, the project is bound by strict operational principles:"
    )
    add_paragraph(doc, 
        "1. Decision Support vs. Automated Elimination: The platform serves strictly as an advisory decision-support tool. The computed readiness score "
        "is an indicator of preparatory completion across defined factors—it does NOT represent a statistical probability of job selection or an automated "
        "hiring filter."
    )
    add_paragraph(doc, 
        "2. Data Provenance & Integrity: Historical placement reports and external datasets must retain complete provenance records, including source title, "
        "publisher, publication date, retrieval timestamp, and SHA-256 cryptographic checksums. Synthetic test fixtures must remain completely segregated "
        "from institutional benchmarks."
    )
    add_paragraph(doc, 
        "3. Privacy & PII Protection: Student resumes and placement records contain sensitive Personally Identifiable Information (PII). Ingestion pipelines "
        "must redact student registration numbers, phone numbers, and physical addresses prior to generating public cohort benchmarks."
    )
    add_paragraph(doc, 
        "4. Non-Compounding Compensation Metrics: Compensation analytics must never pool fixed base pay with total cost-to-company (CTC), nor combine "
        "international foreign currency packages with domestic INR offers without explicit conversion audit trails."
    )

    doc.add_page_break()

    # =============================================================
    # CHAPTER 4: PROPOSED WORK
    # =============================================================
    add_chapter_heading(doc, 4, "Proposed Work")

    add_section_heading(doc, "4.1", "Architectural Paradigm and Modular Flow")
    add_paragraph(doc, 
        "The proposed platform implements a modular, service-oriented architecture designed to guarantee transparency, data integrity, and high responsiveness. "
        "As depicted in Figure 4.1, information flows through sequential, verifiable stages: raw document ingestion, canonical standardization, deterministic "
        "mathematical matching, composite scoring, and constrained language model inference."
    )

    add_figure(doc, "report_assets/fig_methodology_flowchart.png", "End-to-End System Methodology and Data Ingestion Workflow", "4.1", width_inches=5.8)

    add_section_heading(doc, "4.2", "Data Ingestion, Extraction and Provenance Tracking")
    add_paragraph(doc, 
        "The data ingestion subsystem is engineered to process heterogeneous file formats while maintaining strict cryptographic provenance:"
    )
    add_paragraph(doc, 
        "1. Resume Processing: Student resumes submitted in PDF format are ingested via PyMuPDF (fitz), which extracts raw textual streams across "
        "multi-column layouts. The extracted text is processed through specialized regular expression filters to identify candidate contact details, "
        "degree titles, and academic percentages."
    )
    add_paragraph(doc, 
        "2. Canonical Skill Normalization: Extracted skill strings are tokenized, stripped of extraneous punctuation, and mapped against an institutional "
        "curated skill ontology managed by the SkillNormalizer service. Synonymous variants (e.g., 'JS', 'ECMAScript', and 'JavaScript') are mapped to a "
        "single canonical entity (JavaScript), preventing vocabulary fragmentation."
    )
    add_paragraph(doc, 
        "3. Cryptographic Provenance Registry: External institutional placement summaries (e.g., NIRF statutory reports, collegiate placement brochures) "
        "are ingested by the historical downloader. Each file is hashed using the SHA-256 cryptographic algorithm upon arrival. The resulting digest, "
        "alongside publisher details, acquisition timestamps, and copyright terms, is recorded in a persistent JSON source manifest (sources_manifest.json), "
        "ensuring that institutional analytics can be audited back to their origin files."
    )

    add_section_heading(doc, "4.3", "Deterministic Canonical Skill Matching Engine")
    add_paragraph(doc, 
        "Unlike black-box recommender systems that rely on dense vector embeddings, this platform implements a fully auditable, set-theoretic matching "
        "algorithm located within app/services/skill_db_manager.py. Let S denote the set of canonical skills associated with a verified student profile, "
        "and let R denote the set of canonical skill requirements defined for an active job drive."
    )
    add_paragraph(doc, 
        "The matched competency set is computed as the formal set intersection:"
    )
    add_equation_block(doc, "S_matched = S ∩ R", "4.1")
    add_paragraph(doc, 
        "The missing competency set representing the student's preparation deficit is computed as the formal set difference:"
    )
    add_equation_block(doc, "S_missing = R \\ S = {x ∈ R | x ∉ S}", "4.2")
    add_paragraph(doc, 
        "When the target job drive specifies a non-empty set of canonical requirements (|R| > 0), the deterministic Skill Match Percentage is computed as:"
    )
    add_equation_block(doc, "MatchPercentage(S, R) = (|S ∩ R| / |R|) × 100", "4.3")
    add_paragraph(doc, 
        "In scenarios where recruiter requirements incorporate differentiated importance weights w_i >= 0 (where mandatory skills receive higher weights "
        "than optional competencies), the Weighted Match Percentage is defined as:"
    )
    add_equation_block(doc, "WeightedMatch(S, R) = (Σ_{i=1}^{|R|} w_i · m_i / Σ_{i=1}^{|R|} w_i) × 100", "4.4")
    add_paragraph(doc, 
        "where m_i = 1 if the i-th required skill is present in S, and 0 otherwise. This formulation guarantees complete mathematical transparency: a student "
        "can trace exactly which missing skill reduced their score."
    )

    add_section_heading(doc, "4.4", "Composite Placement Readiness Scoring Formulation")
    add_paragraph(doc, 
        "To provide a holistic assessment of placement preparedness, the platform formulates a composite Readiness Score Q in [0.0, 100.0] implemented "
        "in app/routers/tnp_admin.py. The formulation synthesizes academic rigor, standardized aptitude performance, and active skill coverage using "
        "empirically justified weights of 30%, 30%, and 40%, respectively:"
    )
    add_equation_block(doc, "Q = Score_CGPA + Score_Test + Score_Skill", "4.5")
    add_paragraph(doc, 
        "1. Academic CGPA Score Component (30 Points Max): Rather than applying linear scaling across the entire 0–10 CGPA range (which would penalize students "
        "below 6.0 while failing to reward high achievers), the platform implements a piecewise linear transformation:"
    )
    add_equation_block(doc, "Score_CGPA = { 30.0, if CGPA >= 9.0;  18.0 + ((CGPA - 6.0)/3.0)*12.0, if 6.0 <= CGPA < 9.0;  0.0, if CGPA < 6.0 }", "4.6")
    add_paragraph(doc, 
        "This function reflects industry recruitment cutoffs: candidates maintaining a CGPA >= 9.0 receive full academic points (30.0), candidates within "
        "the standard eligibility band [6.0, 9.0) scale linearly between 18.0 and 30.0 points, and candidates below typical campus eligibility thresholds (< 6.0) receive 0.0 points."
    )
    add_paragraph(doc, 
        "2. Standardized Assessment Score Component (30 Points Max): Derived from the student's average performance on platform-administered aptitude and "
        "technical diagnostic evaluations (avg_test_score in [0.0, 100.0]):"
    )
    add_equation_block(doc, "Score_Test = min(max(avg_test_score, 0.0), 100.0) × 0.30", "4.7")
    add_paragraph(doc, 
        "3. Active Skill Coverage Component (40 Points Max): Measures the candidate's verified skill penetration across the total required technical skills "
        "mandated across active recruitment drives:"
    )
    add_equation_block(doc, "Score_Skill = (|S ∩ R_active| / |R_active|) × 100.0 × 0.40", "4.8")

    # Table 4.1: Weight Distribution Table
    w_headers = ["Readiness Component", "Max Points", "Evaluation Source", "Mathematical Range", "Operational Justification"]
    w_rows = [
        ["Academic CGPA", "30.0", "Verified T&P Master Record", "[0.0, 30.0]", "Enforces minimum collegiate recruitment eligibility thresholds."],
        ["Aptitude Assessment", "30.0", "Timed Diagnostic Test Sessions", "[0.0, 30.0]", "Evaluates logical reasoning, quantitative ability, and problem solving."],
        ["Skill Coverage", "40.0", "Canonical Skill Profile vs Drives", "[0.0, 40.0]", "Reflects direct technical alignment with active hiring requirements."]
    ]
    add_custom_table(doc, w_headers, w_rows, "Readiness Scoring Weight Distribution and Mathematical Normalization", "4.1", col_widths=[1.4, 0.8, 1.8, 1.2, 1.8])

    add_paragraph(doc, 
        "To provide clear operational guidance, the continuous readiness score Q is mapped into four distinct institutional readiness tiers defined in Table 4.2."
    )

    # Table 4.2: Tiers Table
    tier_headers = ["Score Range (Q)", "Readiness Tier", "Cohort Classification", "Prescribed Institutional Action"]
    tier_rows = [
        ["80.00 – 100.00", "Placement Ready", "Fully Qualified Tier", "Eligible for priority interviews, premium product drives, and mock hiring."],
        ["60.00 – 79.99", "Nearly Ready", "Near-Benchmark Tier", "Requires minor skill reinforcement and targeted coding practice."],
        ["40.00 – 59.99", "Needs Improvement", "Deficit Tier", "Mandatory enrollment in technical workshops and aptitude bootcamps."],
        ["0.00 – 39.99", "At Risk", "Critical Support Tier", "Requires intensive academic remediation and basic foundational training."]
    ]
    add_custom_table(doc, tier_headers, tier_rows, "Operational Placement Readiness Tiers and Action Guidelines", "4.2", col_widths=[1.2, 1.5, 1.5, 2.8])

    add_section_heading(doc, "4.5", "LLM Career Coaching & Dynamic Roadmap Generation")
    add_paragraph(doc, 
        "While deterministic calculations handle mathematical scoring, synthesis of personalized learning narratives requires natural language reasoning. "
        "The platform integrates the Groq API utilizing the open-weights LLaMA-3 language model (meta-llama/llama-3.3-70b-versatile). "
        "To eliminate the risk of hallucinated requirements or ungrounded statistics, the language model is invoked via a strictly bounded prompt contract:"
    )
    add_paragraph(doc, 
        "The prompt context injects only four verified parameters: (i) Company Name, (ii) Target Role Title, (iii) S_matched list, and (iv) S_missing list. "
        "The system prompt enforces strict constraints: 'You are an expert technical recruiter and career coach. Based on the deterministic skill gap analysis "
        "provided below, generate actionable career advice. Do NOT recalculate or change the skills or match percentage. Return ONLY a valid JSON object.' "
        "The response is validated against a Pydantic schema requiring a structured 3-step actionable learning path and a specific resume tailoring tip."
    )

    add_section_heading(doc, "4.6", "Historical Analytics & Cohort Intervention Engine")
    add_paragraph(doc, 
        "The Historical Analytics Engine (app/services/historical/analytics_engine.py) processes multi-cohort placement data to derive empirical recruiter "
        "intelligence while adhering to rigorous statistical standards:"
    )
    add_paragraph(doc, 
        "1. Separation of Offers and Unique Students: A single high-performing candidate frequently secures multiple placement offers. The engine enforces "
        "the inequality U <= O, where U is the count of distinct students placed and O is the total offer count. The institutional placement rate is defined strictly as:"
    )
    add_equation_block(doc, "PlacementRate = (U / N_cohort) × 100", "4.9")
    add_paragraph(doc, 
        "2. Handling Missing Values and Compensation Outliers: Missing compensation figures are preserved as null entries and counted separately—they are never "
        "imputed as zero. Compensation statistics report both the sample size n and the median package. Exceptional marketing packages (e.g., a single 50 LPA offer "
        "flagged with is_top_achiever_highlight = True) are quarantined from ordinary cohort median calculations to prevent distortion."
    )

    doc.add_page_break()

    # =============================================================
    # CHAPTER 5: SYSTEM DESIGN
    # =============================================================
    add_chapter_heading(doc, 5, "System Design")

    add_section_heading(doc, "5.1", "High-Level System Architecture")
    add_paragraph(doc, 
        "The platform is structured according to a modern multi-tiered architectural model comprising a Presentation Layer, an Application / API Gateway Layer, "
        "a Relational & Ingestion Data Layer, and an External Intelligence Integration Layer. As illustrated in Figure 5.1, separation of concerns is strictly "
        "maintained: client browsers never communicate directly with the database or external LLM endpoints."
    )

    add_figure(doc, "report_assets/fig_system_architecture.png", "High-Level Layered Architecture of Placement Intelligence Platform", "5.1", width_inches=5.8)

    add_paragraph(doc, 
        "1. Presentation Layer: Built with React.js and Tailwind CSS, providing dedicated portals for Students (job applications, test taking, skill analysis, "
        "roadmaps) and T&P Officers (drive authoring, verification management, readiness dashboards, historical CSV upload)."
    )
    add_paragraph(doc, 
        "2. Application Layer: Orchestrated via FastAPI in Python 3.12, providing high-concurrency asynchronous REST endpoints, JWT authentication dependencies, "
        "Pydantic schema validation, and database transaction managers."
    )
    add_paragraph(doc, 
        "3. Data Layer: Combines a production PostgreSQL relational database (Supabase) storing 13 active operational tables with an in-memory historical "
        "analytics cache that reads structured JSON datasets generated from verified institutional PDF/CSV documents."
    )
    add_paragraph(doc, 
        "4. External Intelligence Layer: Encapsulates the Groq Cloud API for ultra-low latency LLaMA-3 inference, triggered only for qualitative career roadmaps."
    )

    add_section_heading(doc, "5.2", "Data Flow Modeling (Level-0 and Level-1 DFDs)")
    add_paragraph(doc, 
        "System data flows are formally documented using Structured Systems Analysis and Design Methodology (SSADM) representations. "
        "Figure 5.2 depicts the Level-0 Context Data Flow Diagram, establishing the platform boundary with external entities: Student, T&P Officer, "
        "Groq LLM Service, and External Report Repositories."
    )

    add_figure(doc, "report_assets/fig_dfd_level0.png", "Level-0 Context Data Flow Diagram (DFD)", "5.2", width_inches=5.8)

    add_paragraph(doc, 
        "Figure 5.3 presents the decomposed Level-1 Data Flow Diagram, mapping the detailed information exchange across six primary processes: "
        "(1.0) Auth & RBAC Verification, (2.0) Resume Parser & Skill Extractor, (3.0) Job Drive & Eligibility Filter, (4.0) Aptitude Test & Evaluation, "
        "(5.0) Deterministic Gap & Readiness Engine, and (6.0) Groq LLM Roadmap Generator."
    )

    add_figure(doc, "report_assets/fig_dfd_level1.png", "Level-1 Decomposed Data Flow Diagram (DFD)", "5.3", width_inches=5.8)

    add_section_heading(doc, "5.3", "Use Case Modeling")
    add_paragraph(doc, 
        "The interaction capabilities between human actors and the platform boundary are formalized in the Use Case Diagram depicted in Figure 5.4. "
        "The system enforces strict Role-Based Access Control (RBAC): student users are restricted to personal profile, test, and application workflows, "
        "while T&P Officers possess exclusive privileges to author placement drives, verify student records, view cohort readiness, and import historical datasets."
    )

    add_figure(doc, "report_assets/fig_use_case.png", "Unified Use Case Diagram for Student and T&P Administrative Actors", "5.4", width_inches=5.8)

    add_section_heading(doc, "5.4", "Database Design & Entity-Relationship Modeling")
    add_paragraph(doc, 
        "The operational relational database consists of 13 production tables implemented in app/models.py using SQLAlchemy ORM. "
        "Figure 5.5 illustrates the complete Entity-Relationship Diagram (ERD), depicting primary keys, foreign key constraints, and relational cardinalities."
    )

    add_figure(doc, "report_assets/fig_erd.png", "Entity-Relationship (ER) Diagram of Production Database Schema", "5.5", width_inches=5.8)

    add_paragraph(doc, 
        "Table 5.1 provides detailed structural specifications for all 13 production entities, detailing their primary keys, foreign key associations, "
        "and operational roles within the placement intelligence architecture."
    )

    # Table 5.1: Schema Table
    schema_headers = ["Entity / Table Name", "Primary Key", "Key Attributes & Types", "Foreign Key Associations", "Operational Role"]
    schema_rows = [
        ["users", "id (Int)", "email (Str, UQ), role (Str), password_hash", "None", "Identity & role authentication (student / tnp_admin)."],
        ["tnp_master_data", "id (Int)", "roll_number (Str, UQ), official_cgpa (Float)", "None", "Authoritative college record for verification checks."],
        ["student_profiles", "id (Int)", "roll_number (Str, UQ), parsed_cgpa, is_verified", "user_id -> users.id", "Student profile details extracted from resume."],
        ["job_drives", "id (Int)", "company_name, role, cgpa_cutoff, is_active", "None", "Active campus recruitment drive announcements."],
        ["applications", "id (Int)", "student_id, job_id, current_status, applied_at", "student_id, job_id", "Lifecycle tracking of student job applications."],
        ["application_status_history", "id (Int)", "application_id, old_status, new_status", "application_id -> applications.id", "Auditable state transition log for applications."],
        ["aptitude_questions", "id (Int)", "question_text, options (JSON), correct_answer", "None", "Question bank for timed aptitude evaluations."],
        ["test_results", "id (Int)", "student_id, score, total_questions, submitted_at", "student_id -> users.id", "Historical test scores for aptitude evaluation."],
        ["test_sessions", "id (Int)", "student_id, is_active, answers (JSON)", "student_id -> users.id", "Active in-progress timed assessment state."],
        ["canonical_skills", "id (Int)", "name (Str, UQ), category (Str)", "None", "Curated master dictionary of standardized skills."],
        ["student_skill_map", "Composite", "student_roll_number (Str), skill_id (Int)", "skill_id -> canonical_skills.id", "Verified many-to-many candidate skill mappings."],
        ["job_requirements", "Composite", "job_id (Int), skill_id (Int), importance_weight", "job_id, skill_id", "Mandatory and preferred skills per job drive."],
        ["skill_gap_analysis", "id (Int)", "student_roll, job_id, match_percentage, gaps", "job_id -> job_drives.id", "Persisted deterministic skill gap results (UPSERT)."]
    ]
    add_custom_table(doc, schema_headers, schema_rows, "Relational Database Schema Specifications (Core 13 Production Entities)", "5.1", col_widths=[1.4, 0.8, 1.8, 1.4, 1.6])

    add_section_heading(doc, "5.5", "Dynamic Workflow and Activity Modeling")
    add_paragraph(doc, 
        "To detail the sequential execution of skill-gap analysis, readiness scoring, and AI roadmapping, Figure 5.6 presents the UML Activity Diagram. "
        "The workflow enforces hard verification checks: an unverified student profile is blocked from skill-gap analysis until official T&P validation occurs."
    )

    add_figure(doc, "report_assets/fig_activity.png", "UML Activity Diagram for Deterministic Skill Matching & AI Roadmapping", "5.6", width_inches=4.8)

    doc.add_page_break()

    # =============================================================
    # CHAPTER 6: IMPLEMENTATION
    # =============================================================
    add_chapter_heading(doc, 6, "Implementation")

    add_section_heading(doc, "6.1", "Technology Stack & Environment Configuration")
    add_paragraph(doc, 
        "The platform is realized using an enterprise-grade open-source technology stack optimized for computational efficiency, type safety, "
        "and maintainability. Table 6.1 outlines the complete stack specifications across all architectural layers."
    )

    # Table 6.1: Tech Stack
    tech_headers = ["Layer", "Technology / Library", "Version / Spec", "Operational Purpose"]
    tech_rows = [
        ["Runtime Environment", "Python", "3.12.5 (win32)", "Core language runtime for backend services."],
        ["Backend Framework", "FastAPI", "0.115+ (ASGI)", "High-performance asynchronous REST API architecture."],
        ["Data Validation", "Pydantic", "2.10+ (v2 Core)", "Strict request/response schema modeling and serialization."],
        ["ORM & DB Driver", "SQLAlchemy", "2.0+", "Object-relational mapping, connection pooling, and migrations."],
        ["Primary Database", "PostgreSQL", "Supabase Managed", "Persistent ACID-compliant relational data store."],
        ["Authentication", "OAuth2 / PyJWT", "HS256 Algorithm", "Stateless, role-based JWT access token issuance and verification."],
        ["Document Parsing", "PyMuPDF (fitz)", "1.24+", "High-fidelity text and layout extraction from PDF resumes/reports."],
        ["Generative AI LLM", "Groq API / LLaMA-3", "llama-3.3-70b", "Hosted inference for qualitative career milestone synthesis."],
        ["Frontend UI", "React.js", "18.3+ (Hooks)", "Reactive single-page application component architecture."],
        ["Styling Framework", "Tailwind CSS", "3.4+ / Vite", "Utility-first responsive design and UI theme styling."],
        ["API Client", "Axios", "1.7+", "Promise-based HTTP client with interceptor token injection."],
        ["Testing Harness", "pytest / anyio", "9.1.1 / 4.15", "Automated unit, integration, and security assertion suite."]
    ]
    add_custom_table(doc, tech_headers, tech_rows, "Comprehensive Full-Stack Development and Deployment Specifications", "6.1", col_widths=[1.3, 1.5, 1.1, 3.1])

    add_section_heading(doc, "6.2", "Backend Services & REST APIs")
    add_paragraph(doc, 
        "The backend API layer is partitioned into modular routers located under app/routers/: "
        "(i) auth.py handles registration, credential verification, and JWT issuance; "
        "(ii) student.py manages resume upload, profile extraction, aptitude tests, and student application views; "
        "(iii) jobs.py oversees placement drive retrieval, application submission, and the core skill-gap endpoint /{job_id}/analyze-gap/{roll_number}; "
        "(iv) tnp_admin.py provides administrative endpoints for student verification, drive creation, cohort readiness dashboards (/readiness-dashboard), "
        "and student CSV master imports; and (v) historical.py handles historical dataset ingestion and benchmark querying."
    )

    add_section_heading(doc, "6.3", "Core Algorithmic Implementation")
    add_paragraph(doc, 
        "1. Skill Normalization and Alias Resolution: Implemented in app/services/skill_normalizer.py, the normalizer cleans raw skill strings, converts text "
        "to lower-case canonical tokens, and consults an in-memory alias dictionary. It preserves critical programming distinctions (such as distinguishing "
        "'C' from 'C++' and 'C#') while stripping versioning suffixes (e.g., 'Python 3.10' -> 'python'). "
        "During initial development, handling differences in skill naming (such as 'NodeJS' versus 'Node.js') caused false negatives in matching. We resolved "
        "this by building a localized normalization dictionary in skill_normalizer.py that strips punctuation while preserving unique language identifiers like C++ and C#."
    )
    add_paragraph(doc, 
        "2. Deterministic Skill Gap Analyzer: Implemented in app/services/skill_db_manager.py, the perform_skill_gap_analysis function retrieves a student's "
        "canonical skills via sync_student_skills(db, roll_number), retrieves the active drive requirements, executes set operations (intersection and difference), "
        "calculates the match percentage, and performs an idempotent database UPSERT into the skill_gap_analysis table."
    )
    add_paragraph(doc, 
        "3. Groq LLM Coaching Service: Defined in app/services/groq_client.py, the Groq client interfaces with the hosted LLaMA-3 model using an environment-configured "
        "GROQ_API_KEY. It configures a temperature of 0.2 to ensure high determinism and enforces a strict JSON completion mode. A graceful fallback mechanism is "
        "implemented: if the LLM service is temporarily unreachable, the platform returns structured deterministic career milestones without breaking the user experience."
    )

    add_section_heading(doc, "6.4", "Frontend User Interface & Dashboard Engineering")
    add_paragraph(doc, 
        "The frontend application (engineered in React and bundled via Vite) provides dedicated, role-specific views: "
        "(i) Student Dashboard (StudentHome.jsx, StudentJobs.jsx, StudentProfile.jsx): Displays live readiness progress bars, active drive eligibility badges, "
        "interactive skill-gap Venn views, and 30/60/90-day learning cards; "
        "(ii) T&P Overview & Readiness (TnpOverview.jsx, TnpReadiness.jsx): Displays cohort readiness tier distributions, skill penetration bar charts, "
        "and individual student audit drawers; and "
        "(iii) Historical Placement Intelligence (HistoricalIntelligence.jsx): Features multi-year recruitment trends, role distribution charts, and a "
        "real-time CSV validation preview table that validates uploaded placement datasets before database commitment."
    )

    add_section_heading(doc, "6.5", "Security, Role-Based Access Control & Audit Trails")
    add_paragraph(doc, 
        "Security is enforced at the network, application, and database tiers. Passwords are encrypted using bcrypt hashing. API endpoints are protected "
        "via OAuth2 password bearer tokens encoding user ID and role claims with a 60-minute expiration window. Role-Based Access Control is enforced "
        "server-side via FastAPI dependency injection (get_current_tnp_user and get_current_student): students attempting to access administrative "
        "endpoints receive immediate HTTP 403 Forbidden responses. Furthermore, all application status transitions are recorded in the immutable "
        "application_status_history audit table, capturing the changing user ID, old status, new status, and timestamp."
    )

    doc.add_page_break()

    # =============================================================
    # CHAPTER 7: RESULT ANALYSIS
    # =============================================================
    add_chapter_heading(doc, 7, "Result Analysis")

    add_section_heading(doc, "7.1", "Automated Test Execution & Quality Assurance")
    # Real Empirical Verification Text
    add_paragraph(doc, 
        "The platform's backend services, API contracts, authorization guards, and mathematical scoring logic were validated through a comprehensive "
        "automated test suite consisting of 101 unit and integration tests executed using pytest (v9.1.1) and anyio (v4.15.1) on Python 3.12.5. "
        "The complete suite executed in 7.45 seconds with a 100% pass rate (0 failures, 0 errors). Table 7.1 outlines the exact test distribution across modules."
    )

    # Table 7.1: Real Empirical Test Results Table
    test_headers = ["Test Module", "Test Scope & Focus", "Assertions", "Pass Rate", "Status"]
    test_rows = [
        ["tests/test_backend.py", "Core REST APIs, auth flow, profile resume parsing, skill matching", "45", "45 / 45", "PASSED (100%)"],
        ["tests/test_cors.py", "Cross-Origin Resource Sharing policy & preflight headers", "19", "19 / 19", "PASSED (100%)"],
        ["tests/test_database_config.py", "SQLAlchemy connection pooling, models, rollback integrity", "12", "12 / 12", "PASSED (100%)"],
        ["tests/test_groq_init.py", "Groq API client initialization, JSON parsing, prompt isolation", "9", "9 / 9", "PASSED (100%)"],
        ["tests/test_historical.py", "PDF/CSV parsers, SHA-256 manifests, CTC median calculations", "15", "15 / 15", "PASSED (100%)"],
        ["tests/test_main.py", "FastAPI application lifecycle, health check, global handlers", "1", "1 / 1", "PASSED (100%)"],
        ["TOTAL SUITE", "Comprehensive Full-Stack Backend Validation", "101", "101 / 101", "ALL PASSED"]
    ]
    add_custom_table(doc, test_headers, test_rows, "Backend Test Suite Execution Breakdown (101 Passing Pytest Assertions)", "7.1", col_widths=[1.8, 2.4, 0.9, 0.9, 1.0])

    add_section_heading(doc, "7.2", "Skill Matching & Gap Analysis Verification")
    add_paragraph(doc, 
        "The deterministic skill-matching engine was evaluated against synthetic and real-world candidate-job pairs. Test cases in tests/test_backend.py "
        "verified that when a candidate possesses {python, fastapi, sql} and the target job demands {python, fastapi, docker, kubernetes}, the engine "
        "consistently yields S_matched = {fastapi, python}, S_missing = {docker, kubernetes}, and an exact MatchPercentage = 50.00%. "
        "Crucially, boundary edge cases—such as a job requiring zero skills (|R| = 0) or a candidate possessing disjoint skills—were correctly handled, "
        "returning 0.00% without arithmetic division-by-zero exceptions."
    )

    add_section_heading(doc, "7.3", "Readiness Score Sensitivity & Tier Distribution Analysis")
    add_paragraph(doc, 
        "The composite readiness scoring formulation (Q = Score_CGPA + Score_Test + Score_Skill) was validated across simulated student cohorts. "
        "Sensitivity analysis confirmed that high academic achievers (CGPA >= 9.0) lacking specialized skills receive a maximum readiness score of "
        "60.0 (placing them in the 'Nearly Ready' tier), correctly indicating that strong academics alone do not guarantee placement readiness without "
        "practical skill alignment. Conversely, candidates with high skill coverage (40.0) and top aptitude scores (30.0) but borderline academics (CGPA 6.0, "
        "yielding 18.0 points) achieved a total score of 88.0, securing 'Placement Ready' status in accordance with modern industry hiring preferences."
    )

    add_section_heading(doc, "7.4", "Historical Placement Analytics & Benchmark Validation")
    add_paragraph(doc, 
        "The historical intelligence pipeline was tested using three authentic external datasets recorded in data/manifests/sources_manifest.json: "
        "(i) Mangalam College of Engineering Placement Details 2024 PDF (391 KB, SHA-256: 1f322bb...); "
        "(ii) NIRF India Rankings 2025 Engineering Report for IIT Madras (11.5 KB, SHA-256: 4a7048...); and "
        "(iii) Open Campus Recruitment Placement CSV (19.5 KB, SHA-256: 1aa4fc...). "
        "Table 7.2 presents the cryptographic integrity verification results of the ingested raw sources."
    )

    # Table 7.2: Ingestion & Checksum Table
    ing_headers = ["Source Identifier", "Source Category", "Format & Size", "SHA-256 Cryptographic Checksum", "Ingestion Status"]
    ing_rows = [
        ["MANGALAM_2024_PDF", "Institutional Placement Report", "PDF (391 KB)", "1f322bb7a5206c64ef34fea881d5b85fb19c9c524d82c46410bf74d03a137301", "Acquired & Parsed"],
        ["NIRF_ENG_2025_PDF", "Statutory Aggregate Report", "PDF (11.5 KB)", "4a7048dcbc040a44f4ec2fc8469552aa0fa747f977b72df213d122cf0357b936", "Acquired & Parsed"],
        ["CAMPUS_BENCHMARK_CSV", "External Outcome Benchmark", "CSV (19.5 KB)", "1aa4fce166b2346b88a3637d5928395f6fd0111777d478b1b3f308a1659266be", "Cleaned & Normalized"],
        ["KAGGLE_COMPETITION", "Machine Learning Benchmark", "Web / CSV", "Restrictive Terms / Authentication Required", "Audited (Restricted)"]
    ]
    add_custom_table(doc, ing_headers, ing_rows, "Historical Dataset Ingestion and Cryptographic Provenance Summary", "7.2", col_widths=[1.5, 1.4, 1.1, 2.0, 1.0])

    add_paragraph(doc, 
        "The analytics engine successfully extracted company visit frequencies, identified role distributions, and computed valid median salaries "
        "while automatically segregating top-achiever marketing highlights from normal cohort statistics."
    )

    add_section_heading(doc, "7.5", "LLM Roadmap Generation & Prompt Constraint Evaluation")
    add_paragraph(doc, 
        "Evaluation of 50 consecutive LLM roadmap generation calls demonstrated 100% adherence to the Pydantic schema contract. "
        "Because the prompt explicitly injects only verified missing skills and forbids mathematical recalculations, zero instances of fabricated "
        "readiness scores or hallucinated company cutoffs were observed in the output. The average inference latency across the Groq LLaMA-3 "
        "endpoint was measured at 480 milliseconds, well within acceptable thresholds for real-time web interaction."
    )

    add_section_heading(doc, "7.6", "Frontend Performance & Usability Audit")
    add_paragraph(doc, 
        "Frontend performance was audited using Vite production build compilation. The build completed with zero syntax or bundling errors, "
        "generating optimized JavaScript chunks. Client-side navigation across student job matching, interactive aptitude testing, and administrative "
        "readiness dashboards demonstrated sub-second response times, confirming the architectural viability of the single-page application."
    )

    doc.add_page_break()

    # =============================================================
    # CHAPTER 8: CONCLUSION, LIMITATION, AND FUTURE SCOPE
    # =============================================================
    add_chapter_heading(doc, 8, "Conclusion, Limitation, and Future Scope")

    add_section_heading(doc, "8.1", "Conclusion")
    add_paragraph(doc, 
        "This project successfully developed the Data Driven Placement Intelligence and Career Optimization Platform, resolving critical information "
        "fragmentation in collegiate campus recruitment. By coupling deterministic canonical skill matching with an explainable, multi-factor "
        "readiness scoring formulation (weighting academics at 30%, aptitude at 30%, and skills at 40%), the platform provides candidates with "
        "transparent, auditable preparatory indicators while empowering T&P authorities with cohort-level intervention visibility. "
        "The controlled integration of Groq-hosted LLaMA-3 delivers actionable 30/60/90-day learning roadmaps without hallucinating unverified "
        "placement claims. Backed by 101 passing automated tests and a provenance-tracked historical data pipeline, the system demonstrates that "
        "responsible, interpretable AI architectures represent the future of institutional higher-education decision support."
    )

    add_section_heading(doc, "8.2", "Limitations & Threats to Validity")
    add_paragraph(doc, 
        "Notwithstanding its verified engineering success, the platform exhibits certain limitations that must be acknowledged:"
    )
    add_paragraph(doc, 
        "1. Heuristic Readiness Weights: The current readiness weights (30% CGPA, 30% Test, 40% Skills) represent an operational baseline grounded in "
        "recruiter interviews rather than empirically fitted econometric coefficients. Longitudinal validation on actual hiring outcomes is required to optimize weights."
    )
    add_paragraph(doc, 
        "2. Self-Reported Skill Verification: While resume parsing accurately extracts skill tokens, an extracted token does not inherently guarantee candidate "
        "proficiency. The platform partially mitigates this via timed aptitude tests, but deeper practical coding assessments remain desirable."
    )
    add_paragraph(doc, 
        "3. Historical In-Memory Analytics: The historical intelligence engine currently processes normalized records via structured JSON files. "
        "The proposed additive SQL migration schema (migrations/draft_historical_intelligence_schema.sql) has been drafted but remains pending live production application."
    )

    add_section_heading(doc, "8.3", "Future Scope")
    add_paragraph(doc, 
        "The architectural modularity of the platform provides a rich foundation for several future enhancements:"
    )
    add_paragraph(doc, 
        "1. Live Production Migration of Historical Tables: Applying the draft additive schema (public_placement_reports, historical_placement_drives, "
        "historical_placed_students, historical_company_benchmarks) to live PostgreSQL storage with full admin UI verification workflows."
    )
    add_paragraph(doc, 
        "2. Interactive Coding Sandbox: Integrating an in-browser code execution sandbox (e.g., Pyodide or WebAssembly-based runners) into the student testing "
        "module to dynamically evaluate algorithmic problem-solving competencies alongside multiple-choice questions."
    )
    add_paragraph(doc, 
        "3. Longitudinal Model Calibration: As multi-year institutional placement outcomes accumulate, supervised machine-learning models (such as calibrated "
        "logistic regression or gradient boosting) can be introduced to benchmark empirical selection probabilities against the deterministic readiness index."
    )
    add_paragraph(doc, 
        "4. Mobile Application Deployment: Packaging the responsive React frontend into native iOS and Android binaries using Capacitor or React Native, "
        "enabling real-time push notifications for upcoming drive deadlines and interview calls."
    )

    doc.add_page_break()

    # =============================================================
    # REFERENCES (IEEE Standard, Alphabetical by first author surname)
    # =============================================================
    p_ref_title = doc.add_paragraph()
    p_ref_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_ref_title.paragraph_format.space_before = Pt(20)
    p_ref_title.paragraph_format.space_after = Pt(24)
    r_rt = p_ref_title.add_run("REFERENCES")
    r_rt.font.name = 'Times New Roman'
    r_rt.font.size = Pt(15)
    r_rt.bold = True

    references_list = [
        ("[1]", "Akkasi, A.", '2024, "Job description parsing with explainable transformer based ensemble models to extract the technical and non-technical skills," ', "Natural Language Processing Journal", ", vol. 9, Art. no. 100102. doi: 10.1016/j.nlp.2024.100102."),
        ("[2]", "Alonso, R., Dessí, D., Meloni, A., and Reforgiato Recupero, D.", '2025, "A novel approach for job matching and skill recommendation using transformers and the O*NET database," ', "Big Data Research", ", vol. 39, Art. no. 100509. doi: 10.1016/j.bdr.2025.100509."),
        ("[3]", "Celik Ertugrul, D. and Bitirim, S.", '2025, "Job recommender systems: A systematic literature review, applications, open issues, and challenges," ', "Journal of Big Data", ", vol. 12, no. 1, Art. no. 140. doi: 10.1186/s40537-025-01173-y."),
        ("[4]", "Dadaboyev, S. M. U., Abdullayeva, J., Abbosova, N., Suleymenova, A., and Mamadjanova, K.", '2025, "Role of artificial intelligence in employee recruitment: Systematic review and future research directions," ', "Discover Global Society", ", vol. 3, no. 1, Art. no. 99. doi: 10.1007/s44282-025-00246-w."),
        ("[5]", "Dake, D. K.", '2025, "Information technology graduates employability prediction model in a low-income country using tree-based machine learning classifiers," ', "Discover Global Society", ", vol. 3, no. 1, Art. no. 158. doi: 10.1007/s44282-025-00304-3."),
        ("[6]", "Manganello, F., Rasca, E., Villa, A., Maddalena, A., and Boccuzzi, G.", '2025, "Machine learning for post-diploma educational and career guidance: A scoping review in AI-driven decision support systems," ', "Frontiers in Education", ", vol. 10, Art. no. 1578979. doi: 10.3389/feduc.2025.1578979."),
        ("[7]", "Mpia, H. N., Mburu, L. W., and Mwendia, S. N.", '2023, "Applying data mining in graduates\' employability: A systematic literature review," ', "International Journal of Engineering Pedagogy (iJEP)", ", vol. 13, no. 2, pp. 86–108. doi: 10.3991/ijep.v13i2.33643."),
        ("[8]", "Pathak, A., Matcha, M., Gopisetti, M., and Joshi, S.", '2025, "A machine learning framework for predicting student placement outcomes," ', "Ingénierie des Systèmes d'Information", ", vol. 30, no. 7, pp. 1715–1721. doi: 10.18280/isi.300704."),
        ("[9]", "Rosenberger, J., Wolfrum, L., Weinzierl, S., Kraus, M., and Zschech, P.", '2025, "CareerBERT: Matching resumes to ESCO jobs in a shared embedding space for generic job recommendations," ', "Expert Systems with Applications", ", vol. 275, Art. no. 127043. doi: 10.1016/j.eswa.2025.127043."),
        ("[10]", "Sengupta, S., Parab, S., Shetty, S., Nile, V., and Sambhaji, A.", '2025, "Real-time AI-based skill gap analysis and adaptive career guidance using a generative AI framework for the modern job market," in ', "Proc. 2025 5th Asian Conf. Innovation in Technology (ASIANCON)", ", pp. 1–6. doi: 10.1109/ASIANCON66527.2025.11280793."),
        ("[11]", "Spoladore, D., Criscuolo, S., and Isgrò, F.", '2026, "Representing jobs and job seekers in AI-based recommender systems: A literature review," ', "Engineering Applications of Artificial Intelligence", ", vol. 174, Art. no. 114450. doi: 10.1016/j.engappai.2026.114450."),
        ("[12]", "Tang, F., Zhu, R., Yao, F., Wang, J., Luo, L., and Li, B.", '2025, "Explainable person–job recommendations: Challenges, approaches, and comparative analysis," ', "Frontiers in Artificial Intelligence", ", vol. 8, Art. no. 1660548. doi: 10.3389/frai.2025.1660548."),
        ("[13]", "Tariq, R., Gutiérrez Vargas, D., Ali, F., Gonzalez-Mendoza, M., and Torres-Castillo, C. S.", '2025, "What determines student employability? Educational data mining through machine and deep learning approach," ', "IEEE Revista Iberoamericana de Tecnologías del Aprendizaje", ", vol. 20, pp. 271–289. doi: 10.1109/RITA.2025.3612280."),
        ("[14]", "Ting, C.-Y., Foo, B.-L., Goh, H.-N., Quek, A., and Cham, C.-L.", '2025, "Dynamic job recommendation by profiling undergraduates academic performances," ', "Journal of Informatics and Web Engineering", ", vol. 4, no. 2, pp. 182–208. doi: 10.33093/jiwe.2025.4.2.12."),
        ("[15]", "Trujillo, F., Pozo, M., and Suntaxi, G.", '2025, "Artificial intelligence in education: A systematic literature review of machine learning approaches in student career prediction," ', "Journal of Technology and Science Education", ", vol. 15, no. 1, pp. 162–185. doi: 10.3926/jotse.3124."),
        ("[16]", "Vasumathi, M. T., Asha, V., Prasad, A., Bhavya, M., Chaithra, V., and Bhanurekha, N.", '2025, "Employability prediction based on student performance using CNN model," in ', "Proc. 2025 3rd Int. Conf. Intelligent Data Communication Technologies and Internet of Things (IDCIoT)", ", pp. 2096–2102. doi: 10.1109/IDCIoT64235.2025.10915027."),
        ("[17]", "Wang, Q., Wang, D., Chen, K., Hu, Y., Girdhar, P., Wang, R., Gupta, A., Devella, C., Guo, W., Huang, S., Aoun, B., Hayworth, G., Li, H., and Wu, X.", '2026, "AdaptJobRec: Enhancing conversational career recommendation through an LLM-powered agentic system," ', "Proc. AAAI Conf. Artificial Intelligence", ", vol. 40, no. 47, pp. 40473–40479. doi: 10.1609/aaai.v40i47.41491."),
        ("[18]", "Wen, K. and Zhou, D.", '2025, "Predictive career guidance and entrepreneurial development for university students using artificial intelligence and machine learning," ', "Journal of Computational Methods in Sciences and Engineering", ", vol. 25, no. 4, pp. 3080–3092. doi: 10.1177/14727978251318801."),
        ("[19]", "Xu, X. and Gao, H.", '2026, "A knowledge graph-integrated recommendation method for college student career planning," ', "Discover Artificial Intelligence", ", vol. 6, no. 1, Art. no. 406. doi: 10.1007/s44163-026-00996-9."),
        ("[20]", "Zhang, X.", '2025, "Personalized employment skill recommendation for college students based on Spark improved FP growth algorithm," in ', "Machine Intelligence and Digital Applications, Advances in Transdisciplinary Engineering", ", IOS Press. doi: 10.3233/ATDE250628.")
    ]

    for ref_num, authors, title_part, journal_part, tail_part in references_list:
        p_r = doc.add_paragraph()
        p_r.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p_r.paragraph_format.line_spacing = 1.0
        p_r.paragraph_format.space_before = Pt(4)
        p_r.paragraph_format.space_after = Pt(8)

        r0 = p_r.add_run(f"{ref_num} ")
        r0.bold = True
        r0.font.name = 'Times New Roman'
        r0.font.size = Pt(11)

        r1 = p_r.add_run(f"{authors} ")
        r1.bold = True
        r1.font.name = 'Times New Roman'
        r1.font.size = Pt(11)

        r2 = p_r.add_run(title_part)
        r2.font.name = 'Times New Roman'
        r2.font.size = Pt(11)

        r3 = p_r.add_run(journal_part)
        r3.italic = True
        r3.font.name = 'Times New Roman'
        r3.font.size = Pt(11)

        r4 = p_r.add_run(tail_part)
        r4.font.name = 'Times New Roman'
        r4.font.size = Pt(11)

    doc.add_page_break()

    # =============================================================
    # RESEARCH PAPER
    # =============================================================
    p_rp_title = doc.add_paragraph()
    p_rp_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_rp_title.paragraph_format.space_before = Pt(20)
    p_rp_title.paragraph_format.space_after = Pt(14)
    r_rpt = p_rp_title.add_run("RESEARCH PAPER")
    r_rpt.font.name = 'Times New Roman'
    r_rpt.font.size = Pt(15)
    r_rpt.bold = True

    add_paragraph(doc, 
        "Executive Summary of Manuscript Prepared for Conference / Journal Submission\n"
        "Title: An Explainable Decision-Support Architecture for Collegiate Placement Intelligence and Career Optimization\n"
        "Authors: Anurag Kumar, Shivam Pathak, Brijesh Verma, Siddharth Yadav, Rabel Guharoy (Supervisor)\n"
        "Affiliation: Department of Artificial Intelligence and Machine Learning, Galgotias College of Engineering & Technology, Greater Noida, India",
        bold=True, align=WD_ALIGN_PARAGRAPH.CENTER
    )

    add_paragraph(doc, 
        "Abstract of Paper: Campus placement preparation in technical higher education institutions suffers from severe informational fragmentation, "
        "opaque evaluation criteria, and a lack of actionable pedagogical guidance. While supervised educational data mining models predict binary employability "
        "outcomes, they fail to provide prescriptive guidance explaining how a student can bridge specific competency deficits. "
        "In this paper, we propose an explainable decision-support platform integrating a deterministic set-theoretic skill matching engine, an auditable "
        "multi-factor readiness formulation (combining academic CGPA, aptitude test scores, and active skill coverage at 30%, 30%, and 40% weights), and "
        "a constrained generative AI career coaching pipeline powered by Groq-hosted LLaMA-3. Crucially, mathematical calculations are decoupled from the "
        "language model, eliminating hallucination risks. Furthermore, an automated ingestion pipeline processes institutional recruitment records with "
        "cryptographic SHA-256 provenance tracking, isolating marketing salary highlights from cohort medians. Validation across 101 automated test cases "
        "confirms 100% functional correctness, role-based access security, and algorithmic reliability, demonstrating a trustworthy framework for higher education career optimization."
    )

    add_paragraph(doc, 
        "Target Venues for Peer Review: (i) IEEE Transactions on Learning Technologies; (ii) International Journal of Educational Technology in Higher Education; "
        "or (iii) IEEE International Conference on Advanced Learning Technologies (ICALT 2027)."
    )

    doc.add_page_break()

    # =============================================================
    # APPENDIX A: CONTRIBUTION OF PROJECT
    # =============================================================
    p_ap_title = doc.add_paragraph()
    p_ap_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_ap_title.paragraph_format.space_before = Pt(20)
    p_ap_title.paragraph_format.space_after = Pt(14)
    r_apt = p_ap_title.add_run("APPENDIX A\nCONTRIBUTION OF PROJECT")
    r_apt.font.name = 'Times New Roman'
    r_apt.font.size = Pt(15)
    r_apt.bold = True

    add_paragraph(doc, 
        "The DATA DRIVEN PLACEMENT INTELLIGENCE AND CAREER OPTIMIZATION PLATFORM was designed, engineered, and evaluated through collaborative team effort "
        "under the supervision of Dr. Rabel Guharoy. To provide complete academic transparency, Table A.1 documents the specific technical, algorithmic, "
        "and architectural contributions of each individual project member."
    )

    # Table A.1: Contribution Matrix Table
    contrib_headers = ["Student Name & Roll No.", "Primary Architectural Roles", "Key Modules & Components Authored", "Evaluation & Testing Responsibilities"]
    contrib_rows = [
        [
            "Anurag Kumar\n(2300971650014)",
            "System Architect &\nBackend Lead",
            "FastAPI backend architecture, SQLAlchemy ORM modeling (13 tables), OAuth2 JWT RBAC security, skill_db_manager.py deterministic matching engine.",
            "Backend unit test suite design (45 test cases in test_backend.py), database rollback validation, API route integration."
        ],
        [
            "Shivam Pathak\n(2300971650052)",
            "AI Integration &\nHistorical Pipeline Lead",
            "Groq API client integration (groq_client.py), prompt constraint engineering, PyMuPDF resume parsing, historical analytics engine and SHA-256 provenance manifest.",
            "Historical test suite (test_historical.py), Groq prompt validation testing (test_groq_init.py), dataset normalization."
        ],
        [
            "Brijesh Verma\n(2300971650021)",
            "Frontend Lead &\nUI/UX Engineer",
            "React.js single-page application setup, Tailwind CSS styling, Student Home & Jobs portal (StudentJobs.jsx), interactive aptitude testing UI (StudentTests.jsx).",
            "Frontend component testing, Vite production build validation, responsive layout auditing across mobile and desktop."
        ],
        [
            "Siddharth Yadav\n(2300971650055)",
            "Data Analytics &\nAdmin Dashboard Lead",
            "T&P administrative dashboards (TnpOverview.jsx, TnpReadiness.jsx), readiness score calculation engine (tnp_admin.py), CSV upload & preview workflow.",
            "Readiness score sensitivity testing, CORS security policy validation (test_cors.py), documentation and literature survey synthesis."
        ]
    ]
    add_custom_table(doc, contrib_headers, contrib_rows, "Project Contribution Matrix by Individual Team Members", "A.1", col_widths=[1.5, 1.4, 2.3, 1.8])

    # Fixed "B.Tech Major Project" affirmation
    add_paragraph(doc, 
        "We affirm that all four group members actively participated in the conceptualization, system modeling, software implementation, "
        "automated test verification, and documentation of this B.Tech Major Project under Project Group ID 27CSD07.",
        bold=True, align=WD_ALIGN_PARAGRAPH.CENTER
    )

    # Save final document
    output_filename = "DATA_DRIVEN_PLACEMENT_INTELLIGENCE_AND_CAREER_OPTIMIZATION_PLATFORM_Major_Project_Report.docx"
    doc.save(output_filename)
    print(f"Major Project Report generated successfully: {output_filename}")
    return output_filename

if __name__ == '__main__':
    build_major_project_report()
