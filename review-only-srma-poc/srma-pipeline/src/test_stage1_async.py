import asyncio
import json
import os

import httpx
from dotenv import load_dotenv
from pydantic import ValidationError

from prompt_builder import (
    build_stage1_user_prompt,
    load_stage1_system_prompt,
)
from schemas import Stage1Result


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


def parse_and_validate_stage1_response(
    model_response: str,
    expected_recommendation_id: str,
) -> Stage1Result:
    """
    Parse and validate one Stage 1 model response.
    """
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
        != expected_recommendation_id
    ):
        raise ValueError(
            "The returned recommendation_id does not match "
            "the submitted recommendation_id. "
            f"Expected {expected_recommendation_id!r}, "
            f"received "
            f"{validated_result.recommendation_id!r}."
        )

    return validated_result


async def run_single_stage1_test() -> None:
    """
    Send and validate one asynchronous Stage 1 request.
    """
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

    recommendation_id = "REC_TEST_001"

    recommendation_text = (
        "Where income from grants is low or absent, review "
        "opportunities to identify and apply for suitable "
        "external grants."
    )

    metric_documentation = """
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

    system_prompt = load_stage1_system_prompt()

    user_prompt = build_stage1_user_prompt(
        recommendation_id=recommendation_id,
        recommendation_text=recommendation_text,
        metric_documentation=metric_documentation,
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

    print("Running one asynchronous Stage 1 API test")
    print("=" * 80)
    print("Deployment:", deployment)
    print("Recommendation ID:", recommendation_id)
    print()

    timeout = httpx.Timeout(
        connect=30.0,
        read=120.0,
        write=30.0,
        pool=30.0,
    )

    try:
        async with httpx.AsyncClient(
            timeout=timeout
        ) as client:
            response = await client.post(
                url,
                headers=headers,
                json=payload,
            )

            print("Status:", response.status_code)

            if response.is_error:
                print()
                print("Error response body:")
                print(response.text[:5000])

            response.raise_for_status()

    except httpx.TimeoutException as exc:
        print()
        print(
            "The asynchronous request timed out before "
            "the API returned a response."
        )
        raise RuntimeError(
            "The Stage 1 API request timed out."
        ) from exc

    except httpx.HTTPStatusError as exc:
        print()
        print(
            "The API returned HTTP status:",
            exc.response.status_code,
        )
        print("Response body:")
        print(exc.response.text[:5000])

        raise

    except httpx.RequestError as exc:
        print()
        print("The API request could not be completed.")
        print("Error:", exc)

        raise

    try:
        response_data = response.json()

    except json.JSONDecodeError as exc:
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

    validated_result = parse_and_validate_stage1_response(
        model_response=model_response,
        expected_recommendation_id=recommendation_id,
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
        "Asynchronous Stage 1 test completed successfully."
    )


if __name__ == "__main__":
    asyncio.run(run_single_stage1_test())