VALIDATION_CASES = [
    {
        "case_id": "CDD-001",
        "case_name": "Sanctions screening added for standard-risk customers",
        "old_file": "data/policies/customer_due_diligence_policy_v1.txt",
        "new_file": "data/policies/customer_due_diligence_policy_v2.txt",
        "expected_change_type": "Modified",
        "expected_change_keywords": [
            "standard-risk",
            "sanctions screening"
        ],
        "expected_process": "Customer Onboarding",
        "expected_control": "Sanctions Screening Control",
        "expected_impact_level": "High",
        "expected_recommendation_keywords": [
            "onboarding",
            "sanctions screening"
        ]
    },
    {
        "case_id": "CDD-002",
        "case_name": "Compliance Officer approval required for high-risk customers",
        "old_file": "data/policies/customer_due_diligence_policy_v1.txt",
        "new_file": "data/policies/customer_due_diligence_policy_v2.txt",
        "expected_change_type": "Modified",
        "expected_change_keywords": [
            "high-risk",
            "Compliance Officer approval"
        ],
        "expected_process": "High-Risk Customer Approval",
        "expected_control": "Enhanced Due Diligence Approval Control",
        "expected_impact_level": "High",
        "expected_recommendation_keywords": [
            "approval",
            "high-risk"
        ]
    },
    {
        "case_id": "CDD-003",
        "case_name": "Customer risk review frequency changed",
        "old_file": "data/policies/customer_due_diligence_policy_v1.txt",
        "new_file": "data/policies/customer_due_diligence_policy_v2.txt",
        "expected_change_type": "Modified",
        "expected_change_keywords": [
            "annually",
            "6 months"
        ],
        "expected_process": "Periodic Customer Risk Review",
        "expected_control": "Customer Risk Rating Review Control",
        "expected_impact_level": "Medium",
        "expected_recommendation_keywords": [
            "review calendar",
            "semiannual"
        ]
    },
    {
        "case_id": "CDD-004",
        "case_name": "Suspicious activity reporting timeline shortened",
        "old_file": "data/policies/customer_due_diligence_policy_v1.txt",
        "new_file": "data/policies/customer_due_diligence_policy_v2.txt",
        "expected_change_type": "Modified",
        "expected_change_keywords": [
            "5 business days",
            "2 business days"
        ],
        "expected_process": "Suspicious Activity Escalation",
        "expected_control": "Suspicious Activity Reporting Timeline Control",
        "expected_impact_level": "High",
        "expected_recommendation_keywords": [
            "escalation",
            "alerts"
        ]
    },
    {
        "case_id": "CDD-005",
        "case_name": "Record retention period extended",
        "old_file": "data/policies/customer_due_diligence_policy_v1.txt",
        "new_file": "data/policies/customer_due_diligence_policy_v2.txt",
        "expected_change_type": "Modified",
        "expected_change_keywords": [
            "5 years",
            "7 years"
        ],
        "expected_process": "Record Retention",
        "expected_control": "Document Retention Control",
        "expected_impact_level": "Medium",
        "expected_recommendation_keywords": [
            "retention",
            "7 years"
        ]
    },
    {
        "case_id": "CDD-006",
        "case_name": "CDD reviews must be logged in tracking system",
        "old_file": "data/policies/customer_due_diligence_policy_v1.txt",
        "new_file": "data/policies/customer_due_diligence_policy_v2.txt",
        "expected_change_type": "Added",
        "expected_change_keywords": [
            "logged",
            "compliance tracking system"
        ],
        "expected_process": "Compliance Documentation",
        "expected_control": "Compliance Tracking System Control",
        "expected_impact_level": "High",
        "expected_recommendation_keywords": [
            "tracking system",
            "log"
        ]
    },
    {
        "case_id": "LIQ-001",
        "case_name": "Liquidity stress testing frequency increased",
        "old_file": "data/regulations/liquidity_risk_guidance_v1.txt",
        "new_file": "data/regulations/liquidity_risk_guidance_v2.txt",
        "expected_change_type": "Modified",
        "expected_change_keywords": [
            "annually",
            "quarterly"
        ],
        "expected_process": "Liquidity Stress Testing",
        "expected_control": "Liquidity Stress Test Review Control",
        "expected_impact_level": "High",
        "expected_recommendation_keywords": [
            "quarterly",
            "stress testing"
        ]
    },
    {
        "case_id": "LIQ-002",
        "case_name": "Liquidity risk report review frequency increased",
        "old_file": "data/regulations/liquidity_risk_guidance_v1.txt",
        "new_file": "data/regulations/liquidity_risk_guidance_v2.txt",
        "expected_change_type": "Modified",
        "expected_change_keywords": [
            "quarter",
            "month"
        ],
        "expected_process": "Liquidity Risk Reporting",
        "expected_control": "Senior Management Review Control",
        "expected_impact_level": "High",
        "expected_recommendation_keywords": [
            "monthly",
            "senior management"
        ]
    },
    {
        "case_id": "LIQ-003",
        "case_name": "Emergency liquidity procedures added",
        "old_file": "data/regulations/liquidity_risk_guidance_v1.txt",
        "new_file": "data/regulations/liquidity_risk_guidance_v2.txt",
        "expected_change_type": "Modified",
        "expected_change_keywords": [
            "contingency funding plans",
            "emergency liquidity procedures"
        ],
        "expected_process": "Liquidity Contingency Planning",
        "expected_control": "Emergency Liquidity Procedure Control",
        "expected_impact_level": "Medium",
        "expected_recommendation_keywords": [
            "emergency liquidity",
            "procedures"
        ]
    },
    {
        "case_id": "LIQ-004",
        "case_name": "Board risk committee escalation added",
        "old_file": "data/regulations/liquidity_risk_guidance_v1.txt",
        "new_file": "data/regulations/liquidity_risk_guidance_v2.txt",
        "expected_change_type": "Added",
        "expected_change_keywords": [
            "board risk committee",
            "10 business days"
        ],
        "expected_process": "Board Risk Escalation",
        "expected_control": "Material Risk Escalation Control",
        "expected_impact_level": "High",
        "expected_recommendation_keywords": [
            "escalation",
            "board"
        ]
    }
]


def get_validation_cases():
    return VALIDATION_CASES


def get_validation_case_count():
    return len(VALIDATION_CASES)


if __name__ == "__main__":
    print(f"Loaded validation cases: {get_validation_case_count()}")

    for case in VALIDATION_CASES:
        print("---")
        print(f"Case ID: {case['case_id']}")
        print(f"Case Name: {case['case_name']}")
        print(f"Expected Process: {case['expected_process']}")
        print(f"Expected Control: {case['expected_control']}")
        print(f"Expected Impact Level: {case['expected_impact_level']}")