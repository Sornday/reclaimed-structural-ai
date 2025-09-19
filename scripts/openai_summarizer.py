
# ==========================================================
# FILE: scripts/openai_summarizer.py
# PURPOSE: Summarize academic paper sections or fallback to abstract
# DEPENDENCY: config.py (for secure API key loading)
# MODEL: GPT-4-turbo
# AUTHOR: AxSK & Dr. Sunday (Team Build)
# ==========================================================

import openai
from scripts.config import OPENAI_API_KEY

openai.api_key = OPENAI_API_KEY

def summarize_section(title: str, section_text: str, section_name: str, style: str = "bullet", model: str = "gpt-4") -> str:
    if not section_text.strip():
        return f"⚠️ No {section_name} section found."

    instructions = {
        "bullet": "Summarize in 3–5 concise bullet points.",
        "paragraph": "Summarize in one academic paragraph.",
        "design-code-focus": "Highlight findings relevant to structural design codes such as EC3 or AISI."
    }

    prompt = f"""
You are an expert structural engineer undertaking a PhD-level research.

Summarize the following section of a research paper.

Title: {title}
Section: {section_name}

Content:
{section_text}

{instructions.get(style, instructions['bullet'])}
"""

    try:
        response = openai.ChatCompletion.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"⚠️ OpenAI API error while summarizing {section_name}: {e}"

def summarize_full_paper(title: str, abstract: str, model: str = "gpt-4") -> str:
    if not abstract.strip():
        return "⚠️ No abstract provided."

    prompt = f"""
You are an expert structural engineer undertaking a PhD-level research.

Summarize the following paper abstract into 4 bullet-pointed sections:
1. Research Objective
2. Methodology
3. Key Results
4. Conclusions and Engineering Relevance

Title: {title}
Abstract: {abstract}
"""

    try:
        response = openai.ChatCompletion.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"⚠️ OpenAI API error while summarizing abstract: {e}"
