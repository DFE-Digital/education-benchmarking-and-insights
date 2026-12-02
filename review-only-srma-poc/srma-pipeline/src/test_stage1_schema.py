from schemas import Stage1Result

SAMPLE_SIZE = 3

sample_data = {
    "recommendation_id": "REC_001",
    "recommended_metrics": [
        {
            "metric_id": "I07",
            "metric_name": "Other grants and payments received",
            "source_document": "fbit-income.docx",
            "confidence": "HIGH",
            "rationale": (
                "Low grant income directly supports the recommendation."
            )
        }
    ],
    "limitations_and_gaps": [
        {
            "missing_data_item": (
                "Local grant application history"
            ),
            "reason": (
                "FBIT shows income received but not whether "
                "applications were submitted."
            )
        }
    ]
}

result = Stage1Result.model_validate(sample_data)

print(result)
print()
print("Validation passed")