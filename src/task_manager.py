from pathlib import Path
from datetime import datetime, timedelta
import pandas as pd

from src.impact_analyzer import run_impact_analysis


TASK_DIR = Path("data/tasks")
TASK_DIR.mkdir(parents=True, exist_ok=True)

TASK_FILE = TASK_DIR / "remediation_tasks.csv"


def get_due_date(impact_level):
    today = datetime.now()

    if impact_level == "High":
        return (today + timedelta(days=14)).date().isoformat()

    if impact_level == "Medium":
        return (today + timedelta(days=30)).date().isoformat()

    return (today + timedelta(days=45)).date().isoformat()


def get_priority(impact_level):
    if impact_level == "High":
        return "High Priority"

    if impact_level == "Medium":
        return "Medium Priority"

    return "Low Priority"


def create_tasks_from_impacts(impact_result):
    tasks = []

    for index, impact in enumerate(impact_result["impacts"], start=1):
        task_id = f"TASK-{index:03d}"

        task = {
            "task_id": task_id,
            "old_file": impact_result["old_file"],
            "new_file": impact_result["new_file"],
            "affected_process": impact["affected_process"],
            "affected_control": impact["affected_control"],
            "impact_level": impact["impact_level"],
            "priority": get_priority(impact["impact_level"]),
            "task_description": impact["recommended_action"],
            "assigned_owner": impact["suggested_owner"],
            "due_date": get_due_date(impact["impact_level"]),
            "status": "Pending",
            "approval_status": "Not Submitted",
            "approved_by": "",
            "approval_date": "",
            "created_at": datetime.now().isoformat(timespec="seconds")
        }

        tasks.append(task)

    return tasks


def save_tasks(tasks):
    df = pd.DataFrame(tasks)
    df.to_csv(TASK_FILE, index=False)
    return TASK_FILE


def load_tasks():
    if TASK_FILE.exists():
        df = pd.read_csv(TASK_FILE)

        text_columns = [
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

        for column in text_columns:
            if column in df.columns:
                df[column] = df[column].fillna("").astype(str)

        return df

    return pd.DataFrame(
        columns=[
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


def update_task_status(task_id, new_status):
    df = load_tasks()

    if df.empty:
        return False

    if task_id not in df["task_id"].values:
        return False

    df.loc[df["task_id"] == task_id, "status"] = new_status

    if new_status == "Submitted for Approval":
        df.loc[df["task_id"] == task_id, "approval_status"] = "Pending Approval"

    if new_status == "Completed":
        df.loc[df["task_id"] == task_id, "approval_status"] = "Ready for Review"

    df.to_csv(TASK_FILE, index=False)
    return True


def approve_task(task_id, approver_name):
    df = load_tasks()

    if df.empty:
        return False

    if task_id not in df["task_id"].values:
        return False

    df["approved_by"] = df["approved_by"].fillna("").astype(str)
    df["approval_date"] = df["approval_date"].fillna("").astype(str)
    df["status"] = df["status"].fillna("").astype(str)
    df["approval_status"] = df["approval_status"].fillna("").astype(str)

    df.loc[df["task_id"] == task_id, "status"] = "Approved"
    df.loc[df["task_id"] == task_id, "approval_status"] = "Approved"
    df.loc[df["task_id"] == task_id, "approved_by"] = str(approver_name)
    df.loc[df["task_id"] == task_id, "approval_date"] = datetime.now().date().isoformat()

    df.to_csv(TASK_FILE, index=False)
    return True


def generate_remediation_tasks(old_file, new_file):
    impact_result = run_impact_analysis(
        old_file=old_file,
        new_file=new_file
    )

    tasks = create_tasks_from_impacts(impact_result)
    save_tasks(tasks)

    return {
        "old_file": impact_result["old_file"],
        "new_file": impact_result["new_file"],
        "change_count": impact_result["change_count"],
        "impact_count": impact_result["impact_count"],
        "task_count": len(tasks),
        "changes": impact_result["changes"],
        "impacts": impact_result["impacts"],
        "tasks": tasks,
        "ai_change_summary": impact_result["ai_change_summary"],
        "ai_impact_summary": impact_result["ai_impact_summary"]
    }


if __name__ == "__main__":
    result = generate_remediation_tasks(
        old_file="data/policies/customer_due_diligence_policy_v1.txt",
        new_file="data/policies/customer_due_diligence_policy_v2.txt"
    )

    print("Remediation tasks generated.")
    print(f"Old file: {result['old_file']}")
    print(f"New file: {result['new_file']}")
    print(f"Number of changes: {result['change_count']}")
    print(f"Number of impacts: {result['impact_count']}")
    print(f"Number of tasks: {result['task_count']}")

    print("\nGenerated Tasks:")
    for task in result["tasks"]:
        print("---")
        print(f"Task ID: {task['task_id']}")
        print(f"Process: {task['affected_process']}")
        print(f"Control: {task['affected_control']}")
        print(f"Priority: {task['priority']}")
        print(f"Owner: {task['assigned_owner']}")
        print(f"Due date: {task['due_date']}")
        print(f"Status: {task['status']}")
        print(f"Approval status: {task['approval_status']}")
        print(f"Task: {task['task_description']}")