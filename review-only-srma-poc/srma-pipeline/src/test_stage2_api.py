import json
import os
import requests
from dotenv import load_dotenv
from pydantic import ValidationError
from schemas import Stage2Result

from prompt_builder import (
    build_stage2_user_prompt,
    load_stage2_system_prompt,
)


# Mandatory dry-run protection
SAMPLE_SIZE = 3


load_dotenv()


def get_required_environment_variable(name: str) -> str:
    """
    Read and validate one required environment variable.
    """
    value = os.getenv(name)

    if not value or not value.strip():
        raise ValueError(
            f"Required environment variable is missing: {name}"
        )

    return value.strip()


api_key = get_required_environment_variable(
    "AZURE_OPENAI_API_KEY"
)

base_url = get_required_environment_variable(
    "AZURE_OPENAI_BASE_URL"
)

api_version = get_required_environment_variable(
    "AZURE_OPENAI_API_VERSION"
)

deployment = get_required_environment_variable(
    "AZURE_OPENAI_DEPLOYMENT"
)


recommendation_id = "REC_STAGE2_TEST_001"

recommendation_text = (
    "Where income from grants is low or absent, review "
    "opportunities to identify and apply for suitable "
    "external grants."
)


matched_metrics = [
    {
        "metric_id": "I06",
        "metric_name": "Other government grants",
        "metric_description": (
            "This records other government grants received "
            "by the school."
        ),
        "match_rationale": (
            "A low or zero value directly indicates limited "
            "income from government grant sources."
        ),
    },
    {
        "metric_id": "I07",
        "metric_name": "Other grants and payments received",
        "metric_description": (
            "This records other grants and payments received "
            "by the school."
        ),
        "match_rationale": (
            "A low or zero value indicates limited income "
            "from other external grant sources."
        ),
    },
]


matched_metrics_json = json.dumps(
    matched_metrics,
    indent=2,
    ensure_ascii=False,
)


supporting_documentation = """
Source document: fbit-income.txt

I06: Other government grants
This records other government grants received by the school.
A nil or unusually low value may indicate that government
grant income is absent or limited.

I07: Other grants and payments received
This records other grants and payments received by the school.
A nil or unusually low value may indicate that income from
other external grants and payments is absent or limited.

Business rule:
The recommendation should be considered where either relevant
grant-income category is zero or materially lower than the
appropriate benchmark. Each metric can independently provide
evidence that grant income is low or absent.
""".strip()


system_prompt = load_stage2_system_prompt()

user_prompt = build_stage2_user_prompt(
    recommendation_id=recommendation_id,
    recommendation_text=recommendation_text,
    matched_metrics_json=matched_metrics_json,
    supporting_documentation=supporting_documentation,
)


url = (
    f"{base_url.rstrip('/')}"
    f"/deployments/{deployment}"
    f"/chat/completions"
    f"?api-version={api_version}"
)


headers = {
    "api-key": api_key,
    "Content-Type": "application/json",
}


payload = {
    "messages": [
        {
            "role": "system",
            "content": system_prompt,
        },
        {
            "role": "user",
            "content": user_prompt,
        },
    ],
    "max_completion_tokens": 2000,
}


print("Running one synthetic Stage 2 API test")
print("=" * 80)
print("Deployment:", deployment)
print("Recommendation ID:", recommendation_id)
print("Pre-selected metrics:", len(matched_metrics))
print()


try:
    response = requests.post(
        url,
        headers=headers,
        json=payload,
        timeout=120,
    )

    print("Status:", response.status_code)

    if not response.ok:
        print()
        print("Error response body:")
        print(response.text[:5000])

    response.raise_for_status()

except requests.exceptions.Timeout:
    print()
    print(
        "The request timed out before the API returned "
        "a response."
    )
    raise

except requests.exceptions.RequestException as exc:
    print()
    print("The API request failed:", exc)

    if exc.response is not None:
        print(
            "Response status:",
            exc.response.status_code,
        )
        print("Response body:")
        print(exc.response.text[:5000])

    raise


try:
    response_data = response.json()

except requests.exceptions.JSONDecodeError as exc:
    print()
    print("The API response envelope was not valid JSON.")
    print("Response body:")
    print(response.text[:5000])

    raise ValueError(
        "The API response envelope was not valid JSON."
    ) from exc


try:
    model_response = (
        response_data["choices"][0]["message"]["content"]
    )

except (KeyError, IndexError, TypeError) as exc:
    print()
    print("The API returned an unexpected structure:")
    print(response.text[:5000])

    raise ValueError(
        "Could not extract the model response from "
        "choices[0].message.content."
    ) from exc


print()
print("RAW MODEL RESPONSE")
print("=" * 80)
print(model_response)

try:
    parsed_response = json.loads(model_response)

except json.JSONDecodeError as exc:
    print()
    print("Stage 2 JSON parsing failed.")
    print("Error:", exc.msg)
    print("Line:", exc.lineno)
    print("Column:", exc.colno)
    print("Position:", exc.pos)

    raise ValueError(
        "The Stage 2 model response was not valid JSON."
    ) from exc


try:
    validated_result = Stage2Result.model_validate(
        parsed_response
    )

except ValidationError as exc:
    print()
    print("Stage 2 Pydantic validation failed.")
    print(exc)

    raise


if (
    validated_result.recommendation_id
    != recommendation_id
):
    raise ValueError(
        "The returned recommendation_id does not match "
        "the submitted recommendation_id. "
        f"Expected {recommendation_id!r}, "
        f"received "
        f"{validated_result.recommendation_id!r}."
    )


print()
print("VALIDATED STAGE 2 RESULT")
print("=" * 80)
print(
    validated_result.model_dump_json(
        indent=2
    )
)

print()
print(
    "Trigger structure:",
    validated_result.trigger_structure.value,
)

print(
    "Trigger logic summary:",
    validated_result.trigger_logic_summary,
)

print(
    "Metric trigger results:",
    len(validated_result.results),
)

for metric_result in validated_result.results:
    print()
    print("Metric ID:", metric_result.metric_id)
    print(
        "Metric role:",
        metric_result.metric_role.value,
    )
    print(
        "Trigger direction:",
        metric_result.trigger_direction.value,
    )
    print(
        "Rationale:",
        metric_result.rationale,
    )

print()
print(
    "Stage 2 JSON parsing and validation passed."
)
