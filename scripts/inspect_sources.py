import requests
import re
import os
import json

headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}

print("=== 1. Mangalam College ===")
try:
    r = requests.get('https://www.mangalam.ac.in/placements/reports', headers=headers, timeout=15)
    print("Mangalam status:", r.status_code)
    links = re.findall(r'href=[\'"]([^\'"]+\.pdf)[\'"]', r.text, re.I)
    print(f"PDF links found: {len(links)}")
    for l in links[:10]:
        print("  PDF:", l)
    # Check for text or table mentions
    keywords = ['2023', '2024', 'package', 'company', 'salary', 'lpa', 'recruit']
    found = [k for k in keywords if k in r.text.lower()]
    print("Keywords in text:", found)
except Exception as e:
    print("Mangalam error:", e)

print("\n=== 2. NIRF Engineering 2025 ===")
try:
    r = requests.get('https://www.nirfindia.org/Rankings/2025/EngineeringRanking.html', headers=headers, timeout=15)
    print("NIRF status:", r.status_code)
    # Check if there are tables or PDF links
    pdf_links = re.findall(r'href=[\'"]([^\'"]+\.pdf)[\'"]', r.text, re.I)
    print(f"NIRF PDF links found: {len(pdf_links)}")
    for l in pdf_links[:5]:
        print("  PDF:", l)
    # Check college rows
    colleges = re.findall(r'<td[^>]*>([A-Za-z\s,.\-()]+)</td>', r.text)
    print(f"Table cells found: {len(colleges)}")
except Exception as e:
    print("NIRF error:", e)

print("\n=== 3. Kaggle Placement Competition ===")
try:
    r = requests.get('https://www.kaggle.com/competitions/binary-classification-of-student-placement-outcomes/data', headers=headers, timeout=15)
    print("Kaggle status:", r.status_code)
    print("Contains login requirement?", "sign in" in r.text.lower() or "login" in r.text.lower())
    print("Mentions dataset files?", "train.csv" in r.text.lower() or "test.csv" in r.text.lower())
except Exception as e:
    print("Kaggle error:", e)

print("\n=== 4. Hugging Face Krooz/Campus_Recruitment_CSV ===")
try:
    r = requests.get('https://huggingface.co/datasets/Krooz/Campus_Recruitment_CSV', headers=headers, timeout=15)
    print("HF status:", r.status_code)
    csv_links = re.findall(r'href=[\'"]([^\'"]+\.csv[^\'"]*)[\'"]', r.text, re.I)
    print("CSV links in HF HTML:", csv_links)
    # Look for raw links or download links
    raw_matches = re.findall(r'/datasets/Krooz/Campus_Recruitment_CSV/[^\'"]+', r.text)
    print("HF dataset paths:", raw_matches[:5])
except Exception as e:
    print("HF error:", e)
