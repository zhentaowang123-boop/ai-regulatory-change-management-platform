from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


TASK_FILE = Path("data/tasks/remediation_tasks.csv")
CHANGE_LOG_FILE = Path("data/logs/change_analysis.csv")
IMPACT_LOG_FILE = Path("data/logs/impact_analysis.csv")

POLICY_DIR = Path("data/policies")
REGULATION_DIR = Path("data/regulations")


st.set_page_config(
    page_title="Regulatory Change Executive Dashboard",
    layout="wide"
)


def load_csv(file_path, columns):
    if file_path.exists():
        df = pd.read_csv(file_path)

        for column in df.columns:
            df[column] = df[column].fillna("").astype(str)

        return df

    return pd.DataFrame(columns=columns)


def load_tasks():
    return load_csv(
        TASK_FILE,
        [
            "task_id",
            "old_file",
            "new_file",
            "affected_process",
            "affected_control",
            "impact_level",
            "priority",
            "task_description",
            "assigned_owner",
            "due_date",
            "status",
            "approval_status",
            "approved_by",
            "approval_date",
            "created_at"
        ]
    )


def load_changes():
    return load_csv(
        CHANGE_LOG_FILE,
        [
            "old_file",
            "new_file",
            "change_type",
            "old_requirement",
            "new_requirement",
            "similarity_score",
            "ai_summary"
        ]
    )


def load_impacts():
    return load_csv(
        IMPACT_LOG_FILE,
        [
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


def count_documents(folder):
    if not folder.exists():
        return 0

    return len([
        file for file in folder.iterdir()
        if file.suffix.lower() in [".txt", ".pdf", ".docx", ".csv", ".xlsx", ".xls"]
    ])


def calculate_completion_rate(tasks_df):
    if tasks_df.empty:
        return 0

    completed_statuses = ["Completed", "Approved"]
    completed = tasks_df[tasks_df["status"].isin(completed_statuses)]

    return round(len(completed) / len(tasks_df) * 100, 1)


def calculate_approval_rate(tasks_df):
    if tasks_df.empty:
        return 0

    approved = tasks_df[tasks_df["approval_status"] == "Approved"]

    return round(len(approved) / len(tasks_df) * 100, 1)


def calculate_compliance_readiness(tasks_df):
    if tasks_df.empty:
        return 0

    completion_rate = calculate_completion_rate(tasks_df)
    approval_rate = calculate_approval_rate(tasks_df)

    readiness = (completion_rate * 0.6) + (approval_rate * 0.4)

    return round(readiness, 1)


def get_readiness_status(score):
    if score >= 80:
        return "Ready"
    if score >= 50:
        return "Partially Ready"
    return "Not Ready"


def get_outstanding_risks(tasks_df):
    if tasks_df.empty:
        return tasks_df

    unresolved_statuses = ["Pending", "In Progress", "Submitted for Approval"]

    outstanding = tasks_df[
        tasks_df["status"].isin(unresolved_statuses)
    ]

    return outstanding


# -----------------------------
# Load Data
# -----------------------------
tasks_df = load_tasks()
changes_df = load_changes()
impacts_df = load_impacts()

policy_count = count_documents(POLICY_DIR)
regulation_count = count_documents(REGULATION_DIR)

total_tasks = len(tasks_df)
completion_rate = calculate_completion_rate(tasks_df)
approval_rate = calculate_approval_rate(tasks_df)
readiness_score = calculate_compliance_readiness(tasks_df)
readiness_status = get_readiness_status(readiness_score)

outstanding_risks_df = get_outstanding_risks(tasks_df)

high_risk_count = 0
if not impacts_df.empty and "impact_level" in impacts_df.columns:
    high_risk_count = len(impacts_df[impacts_df["impact_level"] == "High"])


# -----------------------------
# Page Header
# -----------------------------
st.title("Regulatory Change Executive Dashboard")

st.write(
    "This dashboard tracks regulatory change implementation progress, "
    "outstanding remediation risks, approval status, document coverage, "
    "and compliance readiness."
)


# -----------------------------
# Executive Metrics
# -----------------------------
st.subheader("Executive Overview")

col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric("Detected Changes", len(changes_df))

with col2:
    st.metric("Impacted Controls", len(impacts_df))

with col3:
    st.metric("Remediation Tasks", total_tasks)

with col4:
    st.metric("Completion Rate", f"{completion_rate}%")

with col5:
    st.metric("Compliance Readiness", f"{readiness_score}%")


col6, col7, col8, col9 = st.columns(4)

with col6:
    st.metric("Readiness Status", readiness_status)

with col7:
    st.metric("Approval Rate", f"{approval_rate}%")

with col8:
    st.metric("Outstanding Risks", len(outstanding_risks_df))

with col9:
    st.metric("High Impact Items", high_risk_count)


st.markdown("---")


# -----------------------------
# Document Coverage
# -----------------------------
st.subheader("Document Coverage")

doc_df = pd.DataFrame(
    {
        "document_type": ["Internal Policies", "Regulatory Guidance"],
        "document_count": [policy_count, regulation_count]
    }
)

col_doc1, col_doc2 = st.columns(2)

with col_doc1:
    st.dataframe(doc_df, use_container_width=True)

with col_doc2:
    fig = px.bar(
        doc_df,
        x="document_type",
        y="document_count",
        title="Document Coverage"
    )
    st.plotly_chart(fig, use_container_width=True)


st.markdown("---")


# -----------------------------
# Implementation Progress
# -----------------------------
st.subheader("Implementation Progress")

if not tasks_df.empty:
    col_progress1, col_progress2 = st.columns(2)

    with col_progress1:
        status_counts = (
            tasks_df["status"]
            .value_counts()
            .reset_index()
        )
        status_counts.columns = ["status", "count"]

        fig = px.pie(
            status_counts,
            names="status",
            values="count",
            title="Task Status Distribution"
        )
        st.plotly_chart(fig, use_container_width=True)

    with col_progress2:
        owner_counts = (
            tasks_df["assigned_owner"]
            .value_counts()
            .reset_index()
        )
        owner_counts.columns = ["assigned_owner", "count"]

        fig = px.bar(
            owner_counts,
            x="assigned_owner",
            y="count",
            title="Tasks by Assigned Owner"
        )
        st.plotly_chart(fig, use_container_width=True)
else:
    st.info("No remediation tasks found. Run the main app analysis first.")


st.markdown("---")


# -----------------------------
# Outstanding Risks
# -----------------------------
st.subheader("Outstanding Risks")

if not outstanding_risks_df.empty:
    st.dataframe(
        outstanding_risks_df[
            [
                "task_id",
                "affected_process",
                "affected_control",
                "impact_level",
                "priority",
                "assigned_owner",
                "due_date",
                "status",
                "approval_status"
            ]
        ],
        use_container_width=True
    )
else:
    st.success("No outstanding remediation risks found.")


st.markdown("---")


# -----------------------------
# Impact Level Summary
# -----------------------------
st.subheader("Risk and Impact Summary")

if not impacts_df.empty:
    impact_counts = (
        impacts_df["impact_level"]
        .value_counts()
        .reset_index()
    )
    impact_counts.columns = ["impact_level", "count"]

    fig = px.bar(
        impact_counts,
        x="impact_level",
        y="count",
        title="Impact Level Distribution"
    )
    st.plotly_chart(fig, use_container_width=True)

    st.dataframe(
        impacts_df[
            [
                "affected_process",
                "affected_control",
                "impact_level",
                "impact_description",
                "recommended_action",
                "suggested_owner"
            ]
        ],
        use_container_width=True
    )
else:
    st.info("No impact analysis data found.")


st.markdown("---")


# -----------------------------
# Change Log
# -----------------------------
st.subheader("Regulatory / Policy Change Log")

if not changes_df.empty:
    st.dataframe(
        changes_df[
            [
                "old_file",
                "new_file",
                "change_type",
                "old_requirement",
                "new_requirement",
                "similarity_score"
            ]
        ],
        use_container_width=True
    )
else:
    st.info("No change analysis data found.")


st.markdown("---")


# -----------------------------
# Full Task Table
# -----------------------------
st.subheader("Full Remediation Task Register")

if not tasks_df.empty:
    st.dataframe(tasks_df, use_container_width=True)
else:
    st.info("No remediation task register found.")