import docx

doc = docx.Document('DATA_DRIVEN_PLACEMENT_INTELLIGENCE_AND_CAREER_OPTIMIZATION_PLATFORM_Major_Project_Report.docx')
for i, s in enumerate(doc.sections):
    print(f"Section {i+1}: Left={s.left_margin.inches:.2f}\", Right={s.right_margin.inches:.2f}\", Top={s.top_margin.inches:.2f}\", Bottom={s.bottom_margin.inches:.2f}\"")
