import json

from prompt_builder import (
    build_stage2_user_prompt,
    load_stage2_system_prompt,
)


# Mandatory dry-run protection
SAMPLE_SIZE = 3


sample_recommendation_id = "REC_TEST_001"

sample_recommendation_text = (
    "Where income from grants is low or absent, review "
    "opportunities to identify and apply for suitable "
    "external grants."
)


sample_matched_metrics = [
    {
        "metric_id": "I06",
        "metric_name": "Other government grants",
        "source_document": "fbit-income.txt",
        "confidence": "HIGH",
        "rationale": (
            "The metric directly records government grant "
            "income and can identify low or absent income."
        ),
    },
    {
        "metric_id": "I07",
        "metric_name": (
            "Other grants and payments received"
        ),
        "source_document": "fbit-income.txt",
        "confidence": "HIGH",
        "rationale": (
            "The metric records other grant income and can "
            "identify low or absent receipts."
        ),
    },
]


sample_supporting_documentation = """
Source document: fbit-income.txt

I06: Other government grants
This records other government grants received by the school.

I07: Other grants and payments received
This records other grants and payments received by the school.

Benchmark methodology

Schools may compare grant income with suitable statistical
neighbours. Low or zero grant income may indicate that
available grant opportunities require further review.
""".strip()


matched_metrics_json = json.dumps(
    sample_matched_metrics,
    indent=2,
    ensure_ascii=False,
)


system_prompt = load_stage2_system_prompt()

user_prompt = build_stage2_user_prompt(
    recommendation_id=sample_recommendation_id,
    recommendation_text=sample_recommendation_text,
    matched_metrics_json=matched_metrics_json,
    supporting_documentation=(
        sample_supporting_documentation
    ),
)


assert system_prompt
assert user_prompt

assert "SINGLE_METRIC" in system_prompt
assert "COMBINED" in system_prompt
assert "trigger_logic_summary" in system_prompt
assert "metric_role" in system_prompt
assert "trigger_direction" in system_prompt

assert "PRIMARY_TRIGGER" in system_prompt
assert "COMBINED_CONDITION" in system_prompt
assert "SUPPORTING_CONTEXT" in system_prompt
assert "CORROBORATING_INDICATOR" in system_prompt

assert "HIGHER_THAN_BENCHMARK" in system_prompt
assert "LOWER_THAN_BENCHMARK" in system_prompt
assert "RATIO_MISMATCH" in system_prompt

assert sample_recommendation_id in user_prompt
assert sample_recommendation_text in user_prompt
assert matched_metrics_json in user_prompt
assert sample_supporting_documentation in user_prompt

assert "<recommendation>" in user_prompt
assert "<matched_metrics>" in user_prompt
assert "<supporting_documentation>" in user_prompt

for metric in sample_matched_metrics:
    assert metric["metric_id"] in user_prompt
    assert metric["metric_name"] in user_prompt


print("STAGE 2 SYSTEM PROMPT")
print("=" * 80)
print(system_prompt[:1200])
print()
print(
    "[Stage 2 system prompt preview truncated "
    "by test script]"
)

print()
print("STAGE 2 USER PROMPT")
print("=" * 80)
print(user_prompt)

print()
print(
    "System prompt characters:",
    len(system_prompt),
)
print(
    "User prompt characters:",
    len(user_prompt),
)
print(
    "Matched metrics:",
    len(sample_matched_metrics),
)

print()
print(
    "Stage 2 prompt rendering test passed."
)