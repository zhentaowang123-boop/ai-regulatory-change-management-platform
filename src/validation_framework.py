from pathlib import Path
from datetime import datetime
import csv

import pandas as pd

from src.validation_cases import get_validation_cases
from src.impact_analyzer import run_impact_analysis


VALIDATION_DIR = Path("data/validation")
VALIDATION_DIR.mkdir(parents=True, exist_ok=True)

RESULTS_FILE = VALIDATION_DIR / "validation_results.csv"
SUMMARY_FILE = VALIDATION_DIR / "validation_summary.csv"
REPORT_FILE = Path("reports/Validation_Report.md")


def text_contains_keywords(text, keywords):
    text = str(text).lower()

    for keyword in keywords:
        if str(keyword).lower() not in text:
            return False

    return True


def find_matching_change(changes, expected_keywords):
    for change in changes:
        combined_text = (
            str(change.get("old_requirement", "")) + " " +
            str(change.get("new_requirement", ""))
        )

        if text_contains_keywords(combined_text, expected_keywords):
            return change

    return None


def find_matching_impact(impacts, expected_process, expected_control):
    for impact in impacts:
        process_match = (
            str(impact.get("affected_process", "")).lower()
            == expected_process.lower()
        )

        control_match = (
            str(impact.get("affected_control", "")).lower()
            == expected_control.lower()
        )

        if process_match and control_match:
            return impact

    return None


def recommendation_matches(impact, expected_keywords):
    if not impact:
        return False

    recommendation_text = impact.get("recommended_action", "")

    return text_contains_keywords(
        recommendation_text,
        expected_keywords
    )


def needs_human_review(
    change_detected,
    change_type_correct,
    impact_mapping_correct,
    impact_level_correct,
    recommendation_correct
):
    failed_items = [
        change_detected,
        change_type_correct,
        impact_mapping_correct,
        impact_level_correct,
        recommendation_correct
    ].count(False)

    if failed_items >= 2:
        return True

    if not change_detected:
        return True

    if not impact_mapping_correct:
        return True

    return False


def get_unique_file_pairs(validation_cases):
    pairs = []

    for case in validation_cases:
        pair = (case["old_file"], case["new_file"])

        if pair not in pairs:
            pairs.append(pair)

    return pairs


def get_expected_cases_for_pair(validation_cases, old_file, new_file):
    return [
        case for case in validation_cases
        if case["old_file"] == old_file and case["new_file"] == new_file
    ]


def calculate_false_positives(changes, expected_cases):
    false_positive_count = 0

    for change in changes:
        combined_text = (
            str(change.get("old_requirement", "")) + " " +
            str(change.get("new_requirement", ""))
        )

        matched_any_expected_case = False

        for case in expected_cases:
            if text_contains_keywords(
                combined_text,
                case["expected_change_keywords"]
            ):
                matched_any_expected_case = True
                break

        if not matched_any_expected_case:
            false_positive_count += 1

    return false_positive_count


def run_validation():
    validation_cases = get_validation_cases()
    file_pairs = get_unique_file_pairs(validation_cases)

    all_results = []
    pair_analysis_cache = {}

    total_cases = len(validation_cases)

    for old_file, new_file in file_pairs:
        print(f"Running analysis for: {old_file} -> {new_file}")

        analysis_result = run_impact_analysis(
            old_file=old_file,
            new_file=new_file
        )

        pair_analysis_cache[(old_file, new_file)] = analysis_result

    for case in validation_cases:
        old_file = case["old_file"]
        new_file = case["new_file"]

        analysis_result = pair_analysis_cache[(old_file, new_file)]

        changes = analysis_result["changes"]
        impacts = analysis_result["impacts"]

        matching_change = find_matching_change(
            changes=changes,
            expected_keywords=case["expected_change_keywords"]
        )

        change_detected = matching_change is not None

        if matching_change:
            actual_change_type = matching_change.get("change_type", "")
        else:
            actual_change_type = ""

        change_type_correct = (
            actual_change_type == case["expected_change_type"]
        )

        matching_impact = find_matching_impact(
            impacts=impacts,
            expected_process=case["expected_process"],
            expected_control=case["expected_control"]
        )

        impact_mapping_correct = matching_impact is not None

        if matching_impact:
            actual_impact_level = matching_impact.get("impact_level", "")
            actual_recommendation = matching_impact.get("recommended_action", "")
        else:
            actual_impact_level = ""
            actual_recommendation = ""

        impact_level_correct = (
            actual_impact_level == case["expected_impact_level"]
        )

        recommendation_correct = recommendation_matches(
            impact=matching_impact,
            expected_keywords=case["expected_recommendation_keywords"]
        )

        human_review_required = needs_human_review(
            change_detected=change_detected,
            change_type_correct=change_type_correct,
            impact_mapping_correct=impact_mapping_correct,
            impact_level_correct=impact_level_correct,
            recommendation_correct=recommendation_correct
        )

        all_results.append({
            "case_id": case["case_id"],
            "case_name": case["case_name"],
            "old_file": old_file,
            "new_file": new_file,
            "expected_change_type": case["expected_change_type"],
            "actual_change_type": actual_change_type,
            "change_detected": change_detected,
            "change_type_correct": change_type_correct,
            "expected_process": case["expected_process"],
            "expected_control": case["expected_control"],
            "impact_mapping_correct": impact_mapping_correct,
            "expected_impact_level": case["expected_impact_level"],
            "actual_impact_level": actual_impact_level,
            "impact_level_correct": impact_level_correct,
            "expected_recommendation_keywords": ", ".join(
                case["expected_recommendation_keywords"]
            ),
            "actual_recommendation": actual_recommendation,
            "recommendation_correct": recommendation_correct,
            "human_review_required": human_review_required
        })

    results_df = pd.DataFrame(all_results)
    results_df.to_csv(RESULTS_FILE, index=False)

    change_detection_accuracy = round(
        results_df["change_detected"].mean() * 100,
        2
    )

    change_classification_accuracy = round(
        results_df["change_type_correct"].mean() * 100,
        2
    )

    impact_mapping_accuracy = round(
        results_df["impact_mapping_correct"].mean() * 100,
        2
    )

    impact_level_accuracy = round(
        results_df["impact_level_correct"].mean() * 100,
        2
    )

    recommendation_accuracy = round(
        results_df["recommendation_correct"].mean() * 100,
        2
    )

    missed_changes = int((results_df["change_detected"] == False).sum())

    human_review_count = int(
        (results_df["human_review_required"] == True).sum()
    )

    false_positive_total = 0

    for old_file, new_file in file_pairs:
        analysis_result = pair_analysis_cache[(old_file, new_file)]
        expected_cases_for_pair = get_expected_cases_for_pair(
            validation_cases,
            old_file,
            new_file
        )

        false_positive_total += calculate_false_positives(
            changes=analysis_result["changes"],
            expected_cases=expected_cases_for_pair
        )

    summary = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "total_validation_cases": total_cases,
        "change_detection_accuracy": change_detection_accuracy,
        "change_classification_accuracy": change_classification_accuracy,
        "impact_mapping_accuracy": impact_mapping_accuracy,
        "impact_level_accuracy": impact_level_accuracy,
        "recommendation_accuracy": recommendation_accuracy,
        "missed_changes": missed_changes,
        "false_positives": false_positive_total,
        "human_review_required": human_review_count
    }

    pd.DataFrame([summary]).to_csv(SUMMARY_FILE, index=False)

    write_validation_report(summary, results_df)

    print("Validation completed.")
    print(f"Results saved to: {RESULTS_FILE}")
    print(f"Summary saved to: {SUMMARY_FILE}")
    print(f"Report saved to: {REPORT_FILE}")

    return {
        "summary": summary,
        "results": all_results
    }


def write_validation_report(summary, results_df):
    missed_df = results_df[results_df["change_detected"] == False]
    review_df = results_df[results_df["human_review_required"] == True]

    report = f"""# Regulatory Change Validation Report

## Overview

This report evaluates how reliably the AI Regulatory Change Management Platform identifies regulatory or policy changes, classifies them, maps them to business processes and controls, assigns impact levels, and generates remediation recommendations.

The validation framework uses predetermined test cases with expected results. The system output is compared against these expected results to measure performance.

## Summary Metrics

| Metric | Result |
|---|---:|
| Total Validation Cases | {summary["total_validation_cases"]} |
| Change Detection Accuracy | {summary["change_detection_accuracy"]}% |
| Change Classification Accuracy | {summary["change_classification_accuracy"]}% |
| Impact Mapping Accuracy | {summary["impact_mapping_accuracy"]}% |
| Impact Level Accuracy | {summary["impact_level_accuracy"]}% |
| Recommendation Accuracy | {summary["recommendation_accuracy"]}% |
| Missed Changes | {summary["missed_changes"]} |
| False Positives | {summary["false_positives"]} |
| Items Requiring Human Review | {summary["human_review_required"]} |

## Missed Changes

"""

    if missed_df.empty:
        report += "No missed changes were detected in this validation run.\n"
    else:
        for _, row in missed_df.iterrows():
            report += (
                f"- {row['case_id']}: {row['case_name']} "
                f"was not detected by the system.\n"
            )

    report += """

## Human Review Items

"""

    if review_df.empty:
        report += "No items were flagged for human review.\n"
    else:
        for _, row in review_df.iterrows():
            report += (
                f"- {row['case_id']}: {row['case_name']} requires human review. "
                f"Change detected: {row['change_detected']}, "
                f"Impact mapping correct: {row['impact_mapping_correct']}, "
                f"Impact level correct: {row['impact_level_correct']}.\n"
            )

    report += """

## Interpretation

The validation framework helps demonstrate whether the AI system is reliable enough to support regulatory change management. Strong performance means the platform can correctly detect changes, classify them, map them to processes and controls, and recommend remediation actions.

Items requiring human review show where the AI output may be uncertain or incomplete. These items should be reviewed by a compliance analyst before being used for business decisions.

## Recommendations

Future improvements should include larger validation datasets, more regulatory document types, stronger false positive detection, human feedback loops, and automated regression testing after each platform update.
"""

    REPORT_FILE.write_text(report, encoding="utf-8")


if __name__ == "__main__":
    run_validation()