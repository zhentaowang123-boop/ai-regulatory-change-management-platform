from pathlib import Path
from difflib import SequenceMatcher
import csv
import json
import os

from dotenv import load_dotenv
from google import genai

from src.document_loader import load_document


LOG_DIR = Path("data/logs")
LOG_DIR.mkdir(parents=True, exist_ok=True)

CHANGE_LOG_FILE = LOG_DIR / "change_analysis.csv"


def split_requirements(text):
    requirements = []

    for line in text.splitlines():
        clean_line = line.strip()

        if not clean_line:
            continue

        lower_line = clean_line.lower()

        if lower_line.startswith("effective date"):
            continue

        if "policy v" in lower_line:
            continue

        if "guidance v" in lower_line:
            continue

        requirements.append(clean_line)

    return requirements


def similarity(a, b):
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()


def compare_requirements(old_requirements, new_requirements):
    changes = []
    matched_new_indexes = set()

    for old_req in old_requirements:
        best_match = None
        best_score = 0
        best_index = None

        for i, new_req in enumerate(new_requirements):
            if i in matched_new_indexes:
                continue

            score = similarity(old_req, new_req)

            if score > best_score:
                best_score = score
                best_match = new_req
                best_index = i

        if best_match is None:
            changes.append({
                "change_type": "Removed",
                "old_requirement": old_req,
                "new_requirement": "",
                "similarity_score": 0
            })
            continue

        matched_new_indexes.add(best_index)

        if old_req.strip().lower() == best_match.strip().lower():
            continue

        if best_score >= 0.45:
            changes.append({
                "change_type": "Modified",
                "old_requirement": old_req,
                "new_requirement": best_match,
                "similarity_score": round(best_score, 3)
            })
        else:
            changes.append({
                "change_type": "Removed",
                "old_requirement": old_req,
                "new_requirement": "",
                "similarity_score": round(best_score, 3)
            })

    for i, new_req in enumerate(new_requirements):
        if i not in matched_new_indexes:
            changes.append({
                "change_type": "Added",
                "old_requirement": "",
                "new_requirement": new_req,
                "similarity_score": 0
            })

    return changes


def build_ai_prompt(old_text, new_text, changes):
    return f"""
You are an AI compliance analyst for a financial institution.

Compare the old requirement document and the new requirement document.

Focus on:
1. Key regulatory or policy changes
2. New obligations
3. Removed or relaxed obligations
4. Changes in frequency, timeline, approval, escalation, or record retention
5. Compliance risk level

Old Document:
{old_text}

New Document:
{new_text}

Detected Changes:
{json.dumps(changes, indent=2)}

Write a clear business summary with these sections:
- Executive Summary
- Key Changes
- Compliance Risk Level
- Why These Changes Matter
"""


def generate_ai_summary(old_text, new_text, changes):
    load_dotenv()

    api_key = os.getenv("GOOGLE_API_KEY")
    model_name = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")

    if not api_key:
        return (
            "AI summary was not generated because GOOGLE_API_KEY was not found. "
            "The rule-based change comparison still completed successfully."
        )

    client = genai.Client(api_key=api_key)

    prompt = build_ai_prompt(old_text, new_text, changes)

    response = client.models.generate_content(
        model=model_name,
        contents=prompt
    )

    return response.text


def save_change_log(old_file, new_file, changes, ai_summary):
    file_exists = CHANGE_LOG_FILE.exists()

    with open(CHANGE_LOG_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "old_file",
                "new_file",
                "change_type",
                "old_requirement",
                "new_requirement",
                "similarity_score",
                "ai_summary"
            ]
        )

        if not file_exists:
            writer.writeheader()

        for change in changes:
            writer.writerow({
                "old_file": Path(old_file).name,
                "new_file": Path(new_file).name,
                "change_type": change["change_type"],
                "old_requirement": change["old_requirement"],
                "new_requirement": change["new_requirement"],
                "similarity_score": change["similarity_score"],
                "ai_summary": ai_summary
            })


def analyze_change(old_file, new_file):
    old_doc = load_document(old_file)
    new_doc = load_document(new_file)

    old_text = old_doc["text"]
    new_text = new_doc["text"]

    old_requirements = split_requirements(old_text)
    new_requirements = split_requirements(new_text)

    changes = compare_requirements(old_requirements, new_requirements)

    ai_summary = generate_ai_summary(
        old_text=old_text,
        new_text=new_text,
        changes=changes
    )

    save_change_log(
        old_file=old_file,
        new_file=new_file,
        changes=changes,
        ai_summary=ai_summary
    )

    return {
        "old_file": Path(old_file).name,
        "new_file": Path(new_file).name,
        "change_count": len(changes),
        "changes": changes,
        "ai_summary": ai_summary
    }


if __name__ == "__main__":
    result = analyze_change(
        old_file="data/policies/customer_due_diligence_policy_v1.txt",
        new_file="data/policies/customer_due_diligence_policy_v2.txt"
    )

    print("Change analysis completed.")
    print(f"Old file: {result['old_file']}")
    print(f"New file: {result['new_file']}")
    print(f"Number of changes: {result['change_count']}")

    print("\nDetected Changes:")
    for change in result["changes"]:
        print("---")
        print(f"Type: {change['change_type']}")
        print(f"Old: {change['old_requirement']}")
        print(f"New: {change['new_requirement']}")
        print(f"Similarity: {change['similarity_score']}")

    print("\nAI Summary:")
    print(result["ai_summary"])