from prompt_builder import (
    build_stage1_user_prompt,
    load_stage1_system_prompt,
)


# Mandatory dry-run protection
SAMPLE_SIZE = 3


sample_recommendation_id = "REC001"

sample_recommendation_text = (
    "Where self-generated income falls below similar "
    "schools, review opportunities to increase income."
)

sample_metric_documentation = """
Source document: fbit-income.txt

I01: Funds delegated by the local authority
This is the major share of funding provided by the local
authority to the school.

I07: Other grants and payments received
This records other grants and payments received by the school.
""".strip()


system_prompt = load_stage1_system_prompt()

user_prompt = build_stage1_user_prompt(
    recommendation_id=sample_recommendation_id,
    recommendation_text=sample_recommendation_text,
    metric_documentation=sample_metric_documentation,
)


assert system_prompt
assert user_prompt

assert "recommended_metrics" in system_prompt
assert "limitations_and_gaps" in system_prompt
assert "recommendation_id" in system_prompt

assert sample_recommendation_id in user_prompt
assert sample_recommendation_text in user_prompt
assert sample_metric_documentation in user_prompt

assert "<recommendation>" in user_prompt
assert "<metric_documentation>" in user_prompt


print("SYSTEM PROMPT")
print("=" * 80)
print(system_prompt[:1000])
print("\n[System prompt preview truncated by test script]")

print()
print("USER PROMPT")
print("=" * 80)
print(user_prompt)

print()
print("System prompt characters:", len(system_prompt))
print("User prompt characters:", len(user_prompt))
print()
print("Prompt rendering test passed.")