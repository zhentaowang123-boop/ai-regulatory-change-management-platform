# AI Regulatory Change Management Platform

## Project Overview

This project is an AI-powered regulatory change management platform for financial institutions.

The platform helps compliance teams compare old and new regulatory or internal policy documents, identify key changes, analyze business impact, generate remediation tasks, track approvals, and monitor compliance readiness through an executive dashboard.

This project builds on enterprise AI governance concepts by moving beyond document retrieval into regulatory monitoring and compliance workflow management.

## Business Objective

Financial institutions need to stay current with changing regulations and internal policies. Manual policy review can be slow, inconsistent, and difficult to audit.

This platform is designed to help organizations:

- Reduce manual policy comparison work
- Identify important regulatory or policy changes faster
- Understand affected business processes and controls
- Assign remediation tasks to responsible teams
- Track task status and approval progress
- Improve regulatory readiness
- Strengthen audit support

## Key Features

### 1. Automated Document Ingestion

The platform supports ingestion of old and new regulatory or policy documents.

Supported file types include:

- TXT
- PDF
- Word `.docx`
- CSV
- Excel `.xlsx` / `.xls`

Sample documents are included for:

- Customer Due Diligence Policy
- Liquidity Risk Guidance

### 2. AI-Powered Change Comparison

The system compares old and new document versions and identifies changed requirements.

It highlights:

- Added requirements
- Modified requirements
- Removed requirements
- Changes in timelines
- Changes in review frequency
- Changes in approval requirements
- Changes in record retention requirements

The platform also generates an AI summary explaining the key policy or regulatory changes.

### 3. Impact Analysis

The platform maps detected changes to affected business processes and controls.

Example affected processes include:

- Customer Onboarding
- High-Risk Customer Approval
- Periodic Customer Risk Review
- Suspicious Activity Escalation
- Record Retention
- Compliance Documentation
- Liquidity Stress Testing
- Board Risk Escalation

For each impact, the system provides:

- Affected business process
- Affected control
- Impact level
- Impact description
- Recommended action
- Suggested owner

### 4. Remediation Task Assignment

The system automatically creates remediation tasks from the impact analysis.

Each task includes:

- Task ID
- Affected process
- Affected control
- Impact level
- Priority
- Task description
- Assigned owner
- Due date
- Status
- Approval status

### 5. Approval Workflow

The platform includes a simple approval workflow.

Task statuses include:

- Pending
- In Progress
- Submitted for Approval
- Completed
- Approved

The system also records:

- Approved by
- Approval date
- Approval status

This is a simplified prototype workflow. In a production system, approval should be connected to real user authentication and role-based permissions.

### 6. Executive Dashboard

The executive dashboard tracks:

- Detected changes
- Impacted controls
- Remediation tasks
- Completion rate
- Approval rate
- Compliance readiness
- Outstanding risks
- High-impact items
- Document coverage
- Task status distribution
- Tasks by assigned owner
- Risk and impact summary
- Full remediation task register

### 7. Validation and Testing Framework

The platform includes a validation layer to test how reliably the AI system performs regulatory change management.

The validation framework uses predetermined regulatory change test cases with expected results. It compares the system output against the expected answers and measures:

- Change detection accuracy
- Change classification accuracy
- Impact mapping accuracy
- Impact level accuracy
- Remediation recommendation accuracy
- Missed changes
- False positives
- Items requiring human review

This helps move the project from simply showing that the AI can perform regulatory change analysis to demonstrating how reliably it performs.

## Tech Stack

- Python
- Streamlit
- pandas
- Plotly
- Google Gemini API
- python-dotenv
- pypdf
- python-docx
- openpyxl
- difflib

## Project Structure

```bash
ai-regulatory-change-management-platform/
├── app.py
├── dashboard.py
├── validation_dashboard.py
├── src/
│   ├── document_loader.py
│   ├── change_analyzer.py
│   ├── impact_analyzer.py
│   └── task_manager.py
│   ├── validation_cases.py
│   ├── validation_framework.py
├── data/
│   ├── policies/
│   ├── regulations/
│   ├── tasks/
│   └── logs/
│   ├── validation/
├── reports/
│   └── Business_Case.md
│   └── Validation_Report.md
├── screenshots/
├── README.md
├── requirements.txt
├── .env.example
└── .gitignore

```

## Setup Instructions

Create or activate the conda environment:

```bash
conda activate ragassistant
```

Install required packages:

```bash
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```env
GOOGLE_API_KEY=your_google_ai_studio_api_key_here
GEMINI_MODEL=gemini-3.1-flash-lite
```

The `.env` file should not be uploaded to GitHub.

## Run the Main Application

Run:

```bash
streamlit run app.py
```

In the main application, users can:

1. Select sample documents or upload documents
2. Run change management analysis
3. View AI change summary
4. View detected requirement changes
5. View AI impact analysis
6. View affected processes and controls
7. View generated remediation tasks
8. Update task status
9. Approve selected tasks

## Run the Executive Dashboard

Run:

```bash
streamlit run dashboard.py
```

## Run the Validation Dashboard

Run:

```bash
streamlit run validation_dashboard.py
```

The dashboard shows implementation progress, outstanding risks, document coverage, task status, approval progress, and compliance readiness.

## Sample Use Case

The sample Customer Due Diligence Policy changes from version 1.0 to version 2.0.

The new version adds or changes requirements such as:

- Sanctions screening for standard-risk customers
- Compliance Officer approval for high-risk customers
- Risk rating review every 6 months instead of annually
- Suspicious activity reporting within 2 business days instead of 5 business days
- Record retention for 7 years instead of 5 years
- Logging all customer due diligence reviews in the compliance tracking system

The platform identifies these changes, maps them to affected controls, generates remediation tasks, and tracks implementation progress.

## Business Case

The business case is available at:

```bash
reports/Business_Case.md
```

It explains how the platform can reduce manual policy review effort, improve regulatory readiness, and enhance audit support.

## Validation Report

The validation report is available at:

```bash
reports/Validation_Report.md
```

## Limitations

This project is a prototype. It is not a production-ready compliance system.

Current limitations include:

- Approval workflow is simplified
- No real user login
- No company identity management integration
- Logs and tasks are stored locally as CSV files
- AI-generated summaries should be reviewed by compliance professionals
- The system uses sample documents
- It does not automatically monitor live regulatory websites yet
- The validation dataset is small and based on sample regulatory changes.
- Human review flags are based on rule-based validation logic and should be expanded in a produc

## Future Improvements

Future improvements could include:

- Real user authentication
- Role-based approval permissions
- Automated monitoring of regulatory websites
- Database storage for logs and tasks
- Email or Slack notifications
- Advanced risk scoring
- Formal approval chains
- Audit report export
- Integration with GRC platforms
- Cloud deployment