# ====================================================
# FILE: scripts/pdf_parser.py
# PURPOSE: Extract structured academic sections from a PDF
# DEPENDENCY: PyMuPDF (fitz)
# AUTHOR: AxSK & Dr. Sunday (Team Build)
# ====================================================

import fitz  # PyMuPDF
import os
import re

def extract_sections(pdf_path: str) -> dict:
    """
    Extracts academic sections from a research PDF:
    Introduction, Methodology, Results, Conclusion.
    Returns a dictionary with section_name: content.
    """
    if not os.path.isfile(pdf_path):
        print("❌ Invalid PDF path.")
        return None

    section_keywords = ["introduction", "methodology", "materials", "results", "discussion", "conclusion"]
    extracted_text = ""

    try:
        with fitz.open(pdf_path) as doc:
            for page in doc:
                extracted_text += page.get_text()

    except Exception as e:
        print(f"⚠️ Error reading PDF: {e}")
        return None

    extracted_text = extracted_text.lower()
    section_map = {key: "" for key in section_keywords}

    # Use simple heading-based splitting
    pattern = r"(introduction|methodology|materials and methods|results|discussion|conclusion)s?:?\s*"
    sections = re.split(pattern, extracted_text)

    # Map identified sections
    for i in range(1, len(sections), 2):
        section_title = sections[i].strip().lower()
        content = sections[i + 1].strip()
        if "material" in section_title:
            section_map["methodology"] += "\n" + content
        elif section_title in section_map:
            section_map[section_title] += "\n" + content

    # Clean up aliases
    if not section_map["methodology"] and section_map["materials"]:
        section_map["methodology"] = section_map["materials"]

    return {
        "introduction": section_map["introduction"].strip(),
        "methodology": section_map["methodology"].strip(),
        "results": section_map["results"].strip(),
        "conclusion": section_map["conclusion"].strip()
    }
