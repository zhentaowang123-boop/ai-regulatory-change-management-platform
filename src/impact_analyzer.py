from pathlib import Path
import csv
import json
import os

from dotenv import load_dotenv
from google import genai

from src.change_analyzer import analyze_change


LOG_DIR = Path("data/logs")
LOG_DIR.mkdir(parents=True, exist_ok=True)

IMPACT_LOG_FILE = LOG_DIR / "impact_analysis.csv"


def identify_impacts(changes):
    impacts = []

    for change in changes:
        text = (
            change.get("old_requirement", "") + " " +
            change.get("new_requirement", "")
        ).lower()

        if "sanctions screening" in text:
            impacts.append({
                "affected_process": "Customer Onboarding",
                "affected_control": "Sanctions Screening Control",
                "impact_level": "High",
                "impact_description": (
                    "Standard-risk customer onboarding must now include "
                    "sanctions screening before account approval."
                ),
                "recommended_action": (
                    "Update onboarding checklist and train advisors to complete "
                    "sanctions screening for standard-risk customers."
                ),
                "suggested_owner": "Compliance Officer"
            })

        if "compliance officer approval" in text or "high-risk" in text:
            impacts.append({
                "affected_process": "High-Risk Customer Approval",
                "affected_control": "Enhanced Due Diligence Approval Control",
                "impact_level": "High",
                "impact_description": (
                    "High-risk customers now require Compliance Officer approval "
                    "before account approval."
                ),
                "recommended_action": (
                    "Add a formal approval step for high-risk customer onboarding "
                    "and document approval evidence."
                ),
                "suggested_owner": "Compliance Officer"
            })

        if "6 months" in text or "annually" in text:
            impacts.append({
                "affected_process": "Periodic Customer Risk Review",
                "affected_control": "Customer Risk Rating Review Control",
                "impact_level": "Medium",
                "impact_description": (
                    "Customer risk ratings must be reviewed every 6 months "
                    "instead of annually."
                ),
                "recommended_action": (
                    "Update review calendar, compliance reminders, and monitoring "
                    "reports to support semiannual reviews."
                ),
                "suggested_owner": "Risk Management Team"
            })

        if "2 business days" in text or "5 business days" in text:
            impacts.append({
                "affected_process": "Suspicious Activity Escalation",
                "affected_control": "Suspicious Activity Reporting Timeline Control",
                "impact_level": "High",
                "impact_description": (
                    "Suspicious activity reporting timeline changed from "
                    "5 business days to 2 business days."
                ),
                "recommended_action": (
                    "Update escalation workflow and create faster internal alerts "
                    "for suspicious activity review."
                ),
                "suggested_owner": "Compliance Operations"
            })

        if "7 years" in text or "5 years" in text:
            impacts.append({
                "affected_process": "Record Retention",
                "affected_control": "Document Retention Control",
                "impact_level": "Medium",
                "impact_description": (
                    "Record retention period changed from 5 years to 7 years."
                ),
                "recommended_action": (
                    "Update record retention policy and storage rules to retain "
                    "CDD records for 7 years."
                ),
                "suggested_owner": "Records Management"
            })

        if "tracking system" in text or "logged" in text:
            impacts.append({
                "affected_process": "Compliance Documentation",
                "affected_control": "Compliance Tracking System Control",
                "impact_level": "High",
                "impact_description": (
                    "All customer due diligence reviews must be logged in the "
                    "compliance tracking system."
                ),
                "recommended_action": (
                    "Configure the tracking system and require staff to log each "
                    "CDD review."
                ),
                "suggested_owner": "Compliance Technology Team"
            })

        if "liquidity stress testing" in text or "quarterly" in text:
            impacts.append({
                "affected_process": "Liquidity Stress Testing",
                "affected_control": "Liquidity Stress Test Review Control",
                "impact_level": "High",
                "impact_description": (
                    "Liquidity stress testing frequency may need to increase."
                ),
                "recommended_action": (
                    "Update the liquidity stress testing calendar and assign "
                    "quarterly review owners."
                ),
                "suggested_owner": "Treasury Risk Team"
            })

        if "board risk committee" in text:
            impacts.append({
                "affected_process": "Board Risk Escalation",
                "affected_control": "Material Risk Escalation Control",
                "impact_level": "High",
                "impact_description": (
                    "Material liquidity risks must be escalated to the board "
                    "risk committee."
                ),
                "recommended_action": (
                    "Create an escalation workflow and board reporting template."
                ),
                "suggested_owner": "Chief Risk Office"
            })

    unique_impacts = []
    seen = set()

    for impact in impacts:
        key = (
            impact["affected_process"],
            impact["affected_control"],
            impact["impact_description"]
        )

        if key not in seen:
            unique_impacts.append(impact)
            seen.add(key)

    return unique_impacts


def build_ai_impact_prompt(changes, impacts):
    return f"""
You are an enterprise compliance and risk management analyst.

Based on the detected regulatory or policy changes, write an impact analysis for a financial institution.

Detected Changes:
{json.dumps(changes, indent=2)}

Rule-Based Impact Mapping:
{json.dumps(impacts, indent=2)}

Write a concise business impact summary with these sections:
- Overall Impact
- Affected Business Processes
- Affected Controls
- Key Risks
- Recommended Remediation Priorities
"""


def generate_ai_impact_summary(changes, impacts):
    load_dotenv()

    api_key = os.getenv("GOOGLE_API_KEY")
    model_name = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")

    if not api_key:
        return (
            "AI impact summary was not generated because GOOGLE_API_KEY "
            "was not found. Rule-based impact analysis completed successfully."
        )

    client = genai.Client(api_key=api_key)

    prompt = build_ai_impact_prompt(changes, impacts)

    response = client.models.generate_content(
        model=model_name,
        contents=prompt
    )

    return response.text


def save_impact_log(old_file, new_file, impacts, ai_impact_summary):
    file_exists = IMPACT_LOG_FILE.exists()

    with open(IMPACT_LOG_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "old_file",
                "new_file",
                "affected_process",
                "affected_control",
                "impact_level",
                "impact_description",
                "recommended_action",
                "suggested_owner",
                "ai_impact_summary"
            ]
        )

        if not file_exists:
            writer.writeheader()

        for impact in impacts:
            writer.writerow({
                "old_file": old_file,
                "new_file": new_file,
                "affected_process": impact["affected_process"],
                "affected_control": impact["affected_control"],
                "impact_level": impact["impact_level"],
                "impact_description": impact["impact_description"],
                "recommended_action": impact["recommended_action"],
                "suggested_owner": impact["suggested_owner"],
                "ai_impact_summary": ai_impact_summary
            })


def run_impact_analysis(old_file, new_file):
    change_result = analyze_change(
        old_file=old_file,
        new_file=new_file
    )

    changes = change_result["changes"]
    impacts = identify_impacts(changes)

    ai_impact_summary = generate_ai_impact_summary(
        changes=changes,
        impacts=impacts
    )

    save_impact_log(
        old_file=change_result["old_file"],
        new_file=change_result["new_file"],
        impacts=impacts,
        ai_impact_summary=ai_impact_summary
    )

    return {
        "old_file": change_result["old_file"],
        "new_file": change_result["new_file"],
        "change_count": change_result["change_count"],
        "impact_count": len(impacts),
        "changes": changes,
        "impacts": impacts,
        "ai_change_summary": change_result["ai_summary"],
        "ai_impact_summary": ai_impact_summary
    }


if __name__ == "__main__":
    result = run_impact_analysis(
        old_file="data/policies/customer_due_diligence_policy_v1.txt",
        new_file="data/policies/customer_due_diligence_policy_v2.txt"
    )

    print("Impact analysis completed.")
    print(f"Old file: {result['old_file']}")
    print(f"New file: {result['new_file']}")
    print(f"Number of changes: {result['change_count']}")
    print(f"Number of impacts: {result['impact_count']}")

    print("\nAffected Processes and Controls:")
    for impact in result["impacts"]:
        print("---")
        print(f"Process: {impact['affected_process']}")
        print(f"Control: {impact['affected_control']}")
        print(f"Impact level: {impact['impact_level']}")
        print(f"Description: {impact['impact_description']}")
        print(f"Recommended action: {impact['recommended_action']}")
        print(f"Suggested owner: {impact['suggested_owner']}")

    print("\nAI Impact Summary:")
    print(result["ai_impact_summary"])