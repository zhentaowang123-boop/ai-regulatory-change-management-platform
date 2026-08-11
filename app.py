from pathlib import Path
import shutil

import pandas as pd
import streamlit as st

from src.task_manager import (
    generate_remediation_tasks,
    load_tasks,
    update_task_status,
    approve_task
)


UPLOAD_DIR = Path("data/policies")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


st.set_page_config(
    page_title="AI Regulatory Change Management Platform",
    layout="wide"
)


st.title("AI Regulatory Change Management Platform")

st.write(
    "This platform helps financial institutions compare old and new "
    "regulatory or policy documents, identify key changes, analyze business "
    "impact, generate remediation tasks, and track approval workflows."
)


if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None


# -----------------------------
# Sidebar: Document Selection
# -----------------------------
st.sidebar.header("Document Input")

input_method = st.sidebar.radio(
    "Choose input method",
    ["Use sample documents", "Upload documents"]
)


old_file_path = None
new_file_path = None


if input_method == "Use sample documents":
    sample_type = st.sidebar.selectbox(
        "Choose sample document pair",
        [
            "Customer Due Diligence Policy",
            "Liquidity Risk Guidance"
        ]
    )

    if sample_type == "Customer Due Diligence Policy":
        old_file_path = "data/policies/customer_due_diligence_policy_v1.txt"
        new_file_path = "data/policies/customer_due_diligence_policy_v2.txt"

    if sample_type == "Liquidity Risk Guidance":
        old_file_path = "data/regulations/liquidity_risk_guidance_v1.txt"
        new_file_path = "data/regulations/liquidity_risk_guidance_v2.txt"

    st.sidebar.info(f"Old file: {Path(old_file_path).name}")
    st.sidebar.info(f"New file: {Path(new_file_path).name}")


if input_method == "Upload documents":
    old_uploaded_file = st.sidebar.file_uploader(
        "Upload old policy / regulation",
        type=["txt", "pdf", "docx", "csv", "xlsx", "xls"],
        key="old_file"
    )

    new_uploaded_file = st.sidebar.file_uploader(
        "Upload new policy / regulation",
        type=["txt", "pdf", "docx", "csv", "xlsx", "xls"],
        key="new_file"
    )

    if old_uploaded_file and new_uploaded_file:
        old_file_path = UPLOAD_DIR / old_uploaded_file.name
        new_file_path = UPLOAD_DIR / new_uploaded_file.name

        with open(old_file_path, "wb") as f:
            shutil.copyfileobj(old_uploaded_file, f)

        with open(new_file_path, "wb") as f:
            shutil.copyfileobj(new_uploaded_file, f)

        st.sidebar.success("Files uploaded successfully.")


# -----------------------------
# Run Analysis
# -----------------------------
st.subheader("Regulatory Change Analysis")

if old_file_path and new_file_path:
    if st.button("Run Change Management Analysis"):
        with st.spinner("Analyzing document changes and generating tasks..."):
            result = generate_remediation_tasks(
                old_file=str(old_file_path),
                new_file=str(new_file_path)
            )

            st.session_state.analysis_result = result

        st.success("Analysis completed.")
else:
    st.warning("Please select or upload both an old and new document.")


# -----------------------------
# Display Analysis Result
# -----------------------------
if st.session_state.analysis_result:
    result = st.session_state.analysis_result

    st.markdown("---")
    st.subheader("Analysis Summary")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Detected Changes", result["change_count"])

    with col2:
        st.metric("Affected Processes / Controls", result["impact_count"])

    with col3:
        st.metric("Generated Tasks", result["task_count"])

    st.write(f"**Old Document:** {result['old_file']}")
    st.write(f"**New Document:** {result['new_file']}")

    st.markdown("---")

    # -----------------------------
    # AI Change Summary
    # -----------------------------
    st.subheader("AI Change Summary")

    st.markdown(result["ai_change_summary"])

    # -----------------------------
    # Detected Changes
    # -----------------------------
    st.subheader("Detected Requirement Changes")

    changes_df = pd.DataFrame(result["changes"])

    if not changes_df.empty:
        st.dataframe(changes_df, use_container_width=True)
    else:
        st.info("No changes detected.")

    # -----------------------------
    # AI Impact Summary
    # -----------------------------
    st.subheader("AI Impact Analysis")

    st.markdown(result["ai_impact_summary"])

    # -----------------------------
    # Impact Table
    # -----------------------------
    st.subheader("Affected Business Processes and Controls")

    impacts_df = pd.DataFrame(result["impacts"])

    if not impacts_df.empty:
        st.dataframe(impacts_df, use_container_width=True)
    else:
        st.info("No impacts detected.")

    # -----------------------------
    # Generated Tasks
    # -----------------------------
    st.subheader("Generated Remediation Tasks")

    tasks_df = load_tasks()

    if not tasks_df.empty:
        st.dataframe(tasks_df, use_container_width=True)
    else:
        st.info("No remediation tasks generated yet.")


# -----------------------------
# Task Workflow
# -----------------------------
st.markdown("---")
st.subheader("Task Assignment and Approval Workflow")

tasks_df = load_tasks()

if not tasks_df.empty:
    task_ids = tasks_df["task_id"].tolist()

    selected_task_id = st.selectbox(
        "Select a task to update",
        task_ids
    )

    selected_task = tasks_df[tasks_df["task_id"] == selected_task_id].iloc[0]

    st.write("### Selected Task Details")
    st.write(f"**Task ID:** {selected_task['task_id']}")
    st.write(f"**Affected Process:** {selected_task['affected_process']}")
    st.write(f"**Affected Control:** {selected_task['affected_control']}")
    st.write(f"**Priority:** {selected_task['priority']}")
    st.write(f"**Assigned Owner:** {selected_task['assigned_owner']}")
    st.write(f"**Due Date:** {selected_task['due_date']}")
    st.write(f"**Current Status:** {selected_task['status']}")
    st.write(f"**Approval Status:** {selected_task['approval_status']}")
    st.write(f"**Approved By:** {selected_task.get('approved_by', '')}")
    st.write(f"**Approval Date:** {selected_task.get('approval_date', '')}")
    st.write(f"**Task Description:** {selected_task['task_description']}")

    new_status = st.selectbox(
        "Update task status",
        [
            "Pending",
            "In Progress",
            "Submitted for Approval",
            "Completed"
        ]
    )

    if st.button("Update Task Status"):
        updated = update_task_status(
            task_id=selected_task_id,
            new_status=new_status
        )

        if updated:
            st.success(f"Task {selected_task_id} updated to {new_status}.")
            st.rerun()
        else:
            st.error("Failed to update task.")

    st.markdown("### Approval Action")

    approver_name = st.text_input(
        "Approver name",
        placeholder="Example: Compliance Manager"
    )

    if st.button("Approve Selected Task"):
        if not approver_name:
            st.warning("Please enter approver name.")
        else:
            approved = approve_task(
                task_id=selected_task_id,
                approver_name=approver_name
            )

            if approved:
                st.success(f"Task {selected_task_id} approved.")
                st.rerun()
            else:
                st.error("Failed to approve task.")

else:
    st.info(
        "No task file found yet. Run change management analysis first "
        "to generate remediation tasks."
    )