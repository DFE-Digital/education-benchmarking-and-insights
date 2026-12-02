from schemas import Stage2Result

SAMPLE_SIZE = 3

sample_data = {
    "recommendation_id": "REC_001",
    "trigger_structure": "COMBINED",
    "trigger_logic_summary": (
        "Recommendation is surfaced when multiple metrics "
        "indicate worsening financial performance."
    ),
    "results": [
        {
            "metric_id": "METRIC_001",
            "metric_role": "PRIMARY_TRIGGER",
            "trigger_direction": "ADVERSE_TREND",
            "rationale": (
                "Sustained deterioration across years."
            )
        },
        {
            "metric_id": "METRIC_002",
            "metric_role": "COMBINED_CONDITION",
            "trigger_direction": "ZERO_OR_MISSING",
            "rationale": (
                "Acts as part of a combined trigger."
            )
        }
    ]
}

result = Stage2Result.model_validate(sample_data)

print(result)
print()
print("Validation passed")
