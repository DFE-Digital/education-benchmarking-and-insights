import json
from pydantic import ValidationError
from schemas import Stage1Result

from dotenv import load_dotenv
import os

import requests

from prompt_builder import (
    build_stage1_user_prompt,
    load_stage1_system_prompt,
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


system_prompt = load_stage1_system_prompt()


sample_recommendation_id = "REC_TEST_001"

sample_recommendation_text = (
    "Where income from grants is low or absent, review "
    "opportunities to identify and apply for suitable "
    "external grants."
)

sample_metric_documentation = """
Source document: fbit-income.txt

I01: Funds delegated by the local authority
This is the major share of funding provided by the local
authority to the school.

I06: Other government grants
This records other government grants received by the school.

I07: Other grants and payments received
This records other grants and payments received by the school.

E01: Teaching staff
This records expenditure on teaching staff employed directly
by the school.
""".strip()


user_prompt = build_stage1_user_prompt(
    recommendation_id=sample_recommendation_id,
    recommendation_text=sample_recommendation_text,
    metric_documentation=sample_metric_documentation,
)


url = (
    f"{base_url.rstrip('/')}"
    f"/deployments/{deployment}"
    f"/chat/completions"
    f"?api-version={api_version}"
)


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


headers = {
    "api-key": api_key,
    "Content-Type": "application/json",
}


print("Running one synthetic Stage 1 API test")
print("=" * 80)
print("Deployment:", deployment)
print("Recommendation ID:", sample_recommendation_id)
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
        "The request timed out before the API returned a response."
    )
    raise

except requests.exceptions.RequestException as exc:
    print()
    print("The API request failed:", exc)

    if exc.response is not None:
        print("Response status:", exc.response.status_code)
        print("Response body:")
        print(exc.response.text[:5000])

    raise


response_data = response.json()


try:
    model_response = (
        response_data["choices"][0]["message"]["content"]
    )

except (KeyError, IndexError, TypeError) as exc:
    print()
    print("The API returned an unexpected response structure:")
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
    print("JSON parsing failed.")
    print("Error:", exc)
    print("Line:", exc.lineno)
    print("Column:", exc.colno)
    print("Position:", exc.pos)

    raise ValueError(
        "The model response was not valid JSON."
    ) from exc


try:
    validated_result = Stage1Result.model_validate(
        parsed_response
    )

except ValidationError as exc:
    print()
    print("Pydantic validation failed.")
    print(exc)

    raise


if (
    validated_result.recommendation_id
    != sample_recommendation_id
):
    raise ValueError(
        "The returned recommendation_id does not match "
        "the submitted recommendation_id. "
        f"Expected {sample_recommendation_id!r}, "
        f"received "
        f"{validated_result.recommendation_id!r}."
    )


print()
print("VALIDATED STAGE 1 RESULT")
print("=" * 80)
print(
    validated_result.model_dump_json(
        indent=2
    )
)

print()
print(
    "Recommended metrics:",
    len(validated_result.recommended_metrics),
)

print(
    "Limitations and gaps:",
    len(validated_result.limitations_and_gaps),
)

print()
print(
    "Stage 1 JSON parsing and validation passed."
)