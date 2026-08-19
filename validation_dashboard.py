from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from src.validation_framework import run_validation


RESULTS_FILE = Path("data/validation/validation_results.csv")
SUMMARY_FILE = Path("data/validation/validation_summary.csv")
REPORT_FILE = Path("reports/Validation_Report.md")


st.set_page_config(
    page_title="Regulatory Change Validation Dashboard",
    layout="wide"
)


def load_results():
    if RESULTS_FILE.exists():
        return pd.read_csv(RESULTS_FILE)

    return pd.DataFrame()


def load_summary():
    if SUMMARY_FILE.exists():
        return pd.read_csv(SUMMARY_FILE)

    return pd.DataFrame()


st.title("Regulatory Change Validation Dashboard")

st.write(
    "This dashboard evaluates how reliably the AI Regulatory Change Management "
    "Platform detects changes, classifies them, maps them to controls, assigns "
    "impact levels, and recommends remediation actions."
)


if st.button("Run Validation Tests"):
    with st.spinner("Running validation test cases..."):
        run_validation()
    st.success("Validation completed.")
    st.rerun()


summary_df = load_summary()
results_df = load_results()


if summary_df.empty or results_df.empty:
    st.info(
        "No validation results found yet. Click 'Run Validation Tests' "
        "to generate validation metrics."
    )
else:
    summary = summary_df.iloc[-1]

    st.markdown("---")
    st.subheader("Validation Summary Metrics")

    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        st.metric(
            "Change Detection Accuracy",
            f"{summary['change_detection_accuracy']}%"
        )

    with col2:
        st.metric(
            "Change Classification Accuracy",
            f"{summary['change_classification_accuracy']}%"
        )

    with col3:
        st.metric(
            "Impact Mapping Accuracy",
            f"{summary['impact_mapping_accuracy']}%"
        )

    with col4:
        st.metric(
            "Impact Level Accuracy",
            f"{summary['impact_level_accuracy']}%"
        )

    with col5:
        st.metric(
            "Recommendation Accuracy",
            f"{summary['recommendation_accuracy']}%"
        )

    col6, col7, col8, col9 = st.columns(4)

    with col6:
        st.metric("Total Test Cases", int(summary["total_validation_cases"]))

    with col7:
        st.metric("Missed Changes", int(summary["missed_changes"]))

    with col8:
        st.metric("False Positives", int(summary["false_positives"]))

    with col9:
        st.metric(
            "Human Review Required",
            int(summary["human_review_required"])
        )

    st.markdown("---")

    st.subheader("Accuracy Breakdown")

    accuracy_df = pd.DataFrame(
        {
            "Metric": [
                "Change Detection",
                "Change Classification",
                "Impact Mapping",
                "Impact Level",
                "Recommendation"
            ],
            "Accuracy": [
                float(summary["change_detection_accuracy"]),
                float(summary["change_classification_accuracy"]),
                float(summary["impact_mapping_accuracy"]),
                float(summary["impact_level_accuracy"]),
                float(summary["recommendation_accuracy"])
            ]
        }
    )

    fig = px.bar(
        accuracy_df,
        x="Metric",
        y="Accuracy",
        title="Validation Accuracy by Category",
        range_y=[0, 100]
    )

    st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")

    st.subheader("Human Review Items")

    review_df = results_df[
        results_df["human_review_required"] == True
    ]

    if not review_df.empty:
        st.dataframe(
            review_df[
                [
                    "case_id",
                    "case_name",
                    "change_detected",
                    "change_type_correct",
                    "impact_mapping_correct",
                    "impact_level_correct",
                    "recommendation_correct"
                ]
            ],
            use_container_width=True
        )
    else:
        st.success("No validation cases require human review.")

    st.markdown("---")

    st.subheader("Missed Changes")

    missed_df = results_df[
        results_df["change_detected"] == False
    ]

    if not missed_df.empty:
        st.dataframe(
            missed_df[
                [
                    "case_id",
                    "case_name",
                    "expected_change_type",
                    "expected_process",
                    "expected_control"
                ]
            ],
            use_container_width=True
        )
    else:
        st.success("No missed changes detected.")

    st.markdown("---")

    st.subheader("False Positive Summary")

    st.write(
        "False positives represent detected changes that did not match any "
        "expected validation case for the same document pair."
    )

    st.metric("False Positives", int(summary["false_positives"]))

    st.markdown("---")

    st.subheader("Detailed Validation Results")

    st.dataframe(results_df, use_container_width=True)

    st.markdown("---")

    st.subheader("Validation Report Preview")

    if REPORT_FILE.exists():
        report_text = REPORT_FILE.read_text(encoding="utf-8")
        st.markdown(report_text)
    else:
        st.info("Validation report not found.")