import asyncio
import json
import os
import random
from typing import Any

import httpx
from dotenv import load_dotenv
from pydantic import ValidationError

from prompt_builder import (
    build_stage2_user_prompt,
    load_stage2_system_prompt,
)
from schemas import Stage2Result


# Mandatory dry-run protection
SAMPLE_SIZE = 3
CONCURRENCY_LIMIT = 1

MAX_ATTEMPTS = 3
INITIAL_RETRY_DELAY_SECONDS = 2.0
MAX_RETRY_DELAY_SECONDS = 30.0
MAX_JITTER_SECONDS = 1.0

RETRYABLE_STATUS_CODES = {
    408,
    429,
    500,
    502,
    503,
    504,
}


load_dotenv()


def get_required_environment_variable(name: str) -> str:
    value = os.getenv(name)

    if not value or not value.strip():
        raise ValueError(
            f"Required environment variable is missing: {name}"
        )

    return value.strip()


def calculate_retry_delay(attempt: int) -> float:
    exponential_delay = (
        INITIAL_RETRY_DELAY_SECONDS
        * (2 ** (attempt - 1))
    )

    jitter = random.uniform(
        0.0,
        MAX_JITTER_SECONDS,
    )

    return min(
        exponential_delay + jitter,
        MAX_RETRY_DELAY_SECONDS,
    )


def extract_model_response(
    response_data: dict[str, Any],
) -> str:
    try:
        model_response = (
            response_data["choices"][0]["message"]["content"]
        )

    except (KeyError, IndexError, TypeError) as exc:
        raise ValueError(
            "Could not extract the model response from "
            "choices[0].message.content."
        ) from exc

    if not isinstance(model_response, str):
        raise ValueError(
            "The extracted model response was not text."
        )

    if not model_response.strip():
        raise ValueError(
            "The extracted model response was empty."
        )

    return model_response


def parse_and_validate_stage2_response(
    model_response: str,
    expected_recommendation_id: str,
    expected_metric_ids: set[str],
) -> Stage2Result:
    """
    Parse and validate a Stage 2 response, including its
    relationship to the supplied Stage 1 metrics.
    """
    try:
        parsed_response = json.loads(
            model_response
        )

    except json.JSONDecodeError as exc:
        raise ValueError(
            f"{expected_recommendation_id}: model response "
            "was not valid JSON. "
            f"Line {exc.lineno}, column {exc.colno}: "
            f"{exc.msg}"
        ) from exc

    try:
        validated_result = Stage2Result.model_validate(
            parsed_response
        )

    except ValidationError as exc:
        raise ValueError(
            f"{expected_recommendation_id}: model response "
            "did not match the Stage 2 schema.\n"
            f"{exc}"
        ) from exc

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

    returned_metric_ids = {
        result.metric_id
        for result in validated_result.results
    }

    if returned_metric_ids != expected_metric_ids:
        missing_metric_ids = (
            expected_metric_ids - returned_metric_ids
        )

        unexpected_metric_ids = (
            returned_metric_ids - expected_metric_ids
        )

        raise ValueError(
            f"{expected_recommendation_id}: Stage 2 metric "
            "IDs do not match the supplied metrics. "
            f"Missing: {sorted(missing_metric_ids)}. "
            f"Unexpected: "
            f"{sorted(unexpected_metric_ids)}."
        )

    if (
        len(validated_result.results)
        != len(expected_metric_ids)
    ):
        raise ValueError(
            f"{expected_recommendation_id}: Stage 2 returned "
            "duplicate metric IDs."
        )

    return validated_result


async def send_request_with_retries(
    recommendation_id: str,
    client: httpx.AsyncClient,
    semaphore: asyncio.Semaphore,
    url: str,
    headers: dict[str, str],
    payload: dict[str, Any],
) -> httpx.Response:
    """
    Send one Stage 2 request with transient-failure retries.
    """
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            print(
                f"{recommendation_id}: waiting for API access "
                f"(attempt {attempt}/{MAX_ATTEMPTS})"
            )

            async with semaphore:
                print(
                    f"{recommendation_id}: Stage 2 request "
                    f"started "
                    f"(attempt {attempt}/{MAX_ATTEMPTS})"
                )

                response = await client.post(
                    url,
                    headers=headers,
                    json=payload,
                )

            if (
                response.status_code
                in RETRYABLE_STATUS_CODES
            ):
                print(
                    f"{recommendation_id}: transient HTTP "
                    f"{response.status_code}"
                )
                print(response.text[:2000])

                if attempt == MAX_ATTEMPTS:
                    response.raise_for_status()

                delay = calculate_retry_delay(
                    attempt
                )

                print(
                    f"{recommendation_id}: retrying in "
                    f"{delay:.2f} seconds"
                )

                await asyncio.sleep(delay)
                continue

            if response.is_error:
                print(
                    f"{recommendation_id}: non-retryable "
                    f"HTTP {response.status_code}"
                )
                print(response.text[:5000])

                response.raise_for_status()

            print(
                f"{recommendation_id}: Stage 2 request "
                f"completed with HTTP "
                f"{response.status_code}"
            )

            return response

        except (
            httpx.TimeoutException,
            httpx.NetworkError,
        ) as exc:
            print(
                f"{recommendation_id}: "
                f"{type(exc).__name__} on attempt "
                f"{attempt}: {exc}"
            )

            if attempt == MAX_ATTEMPTS:
                raise RuntimeError(
                    f"{recommendation_id}: Stage 2 request "
                    f"failed after {MAX_ATTEMPTS} attempts."
                ) from exc

            delay = calculate_retry_delay(
                attempt
            )

            print(
                f"{recommendation_id}: retrying in "
                f"{delay:.2f} seconds"
            )

            await asyncio.sleep(delay)

        except httpx.HTTPStatusError:
            raise

        except httpx.RequestError as exc:
            raise RuntimeError(
                f"{recommendation_id}: Stage 2 request "
                "could not be completed."
            ) from exc

    raise RuntimeError(
        f"{recommendation_id}: retry loop exited without "
        "returning a response."
    )


async def process_stage2_recommendation(
    item: dict[str, Any],
    supporting_documentation: str,
    system_prompt: str,
    client: httpx.AsyncClient,
    semaphore: asyncio.Semaphore,
    url: str,
    headers: dict[str, str],
) -> Stage2Result:
    recommendation_id = item["recommendation_id"]
    matched_metrics = item["matched_metrics"]

    expected_metric_ids = {
        metric["metric_id"]
        for metric in matched_metrics
    }

    if len(expected_metric_ids) != len(
        matched_metrics
    ):
        raise ValueError(
            f"{recommendation_id}: supplied matched metrics "
            "contain duplicate metric IDs."
        )

    user_prompt = build_stage2_user_prompt(
        recommendation_id=recommendation_id,
        recommendation_text=(
            item["recommendation_text"]
        ),
        matched_metrics=matched_metrics,
        supporting_documentation=(
            supporting_documentation
        ),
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
        "max_completion_tokens": 3000,
    }

    response = await send_request_with_retries(
        recommendation_id=recommendation_id,
        client=client,
        semaphore=semaphore,
        url=url,
        headers=headers,
        payload=payload,
    )

    try:
        response_data = response.json()

    except json.JSONDecodeError as exc:
        raise ValueError(
            f"{recommendation_id}: API response envelope "
            "was not valid JSON."
        ) from exc

    model_response = extract_model_response(
        response_data
    )

    validated_result = parse_and_validate_stage2_response(
        model_response=model_response,
        expected_recommendation_id=recommendation_id,
        expected_metric_ids=expected_metric_ids,
    )

    print(
        f"{recommendation_id}: Stage 2 validation passed"
    )

    return validated_result


async def run_stage2_async_test() -> None:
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

    test_items = [
        {
            "recommendation_id": "REC_TEST_001",
            "recommendation_text": (
                "Where income from grants is low or absent, "
                "review opportunities to identify and apply "
                "for suitable external grants."
            ),
            "matched_metrics": [
                {
                    "metric_id": "I06",
                    "metric_name": (
                        "Other government grants"
                    ),
                    "metric_description": (
                        "This records other government grants "
                        "received by the school."
                    ),
                },
                {
                    "metric_id": "I07",
                    "metric_name": (
                        "Other grants and payments received"
                    ),
                    "metric_description": (
                        "This records other grants and "
                        "payments received by the school."
                    ),
                },
            ],
        },
        {
            "recommendation_id": "REC_TEST_002",
            "recommendation_text": (
                "Where expenditure on teaching staff is high "
                "compared with similar schools, review current "
                "staffing costs."
            ),
            "matched_metrics": [
                {
                    "metric_id": "E01",
                    "metric_name": "Teaching staff",
                    "metric_description": (
                        "This records expenditure on teaching "
                        "staff employed directly by the school."
                    ),
                }
            ],
        },
        {
            "recommendation_id": "REC_TEST_003",
            "recommendation_text": (
                "Where in-year financial balances show an "
                "ongoing decline, review the school's "
                "financial recovery planning."
            ),
            "matched_metrics": [
                {
                    "metric_id": "IN_YEAR_BALANCE",
                    "metric_name": "In-Year Balance",
                    "metric_description": (
                        "This records the difference between "
                        "the school's income and expenditure "
                        "during the financial year."
                    ),
                }
            ],
        },
    ]

    test_items = test_items[:SAMPLE_SIZE]

    supporting_documentation = """
I06: Other government grants
This records other government grants received by the school.

I07: Other grants and payments received
This records other grants and payments received by the school.

E01: Teaching staff
This records expenditure on teaching staff employed directly
by the school.

IN_YEAR_BALANCE: In-Year Balance
This records the difference between the school's income and
expenditure during the financial year.

Business rules:
Low or absent grant income may indicate that suitable external
funding opportunities should be reviewed.

Teaching staff expenditure that is materially higher than the
relevant benchmark may indicate that staffing costs should be
reviewed.

A sustained decline in in-year balance over consecutive years
indicates an adverse financial trend.
""".strip()

    system_prompt = load_stage2_system_prompt()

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

    semaphore = asyncio.Semaphore(
        CONCURRENCY_LIMIT
    )

    timeout = httpx.Timeout(
        connect=30.0,
        read=180.0,
        write=30.0,
        pool=30.0,
    )

    print("Running asynchronous Stage 2 test")
    print("=" * 80)
    print("Deployment:", deployment)
    print("Recommendations:", len(test_items))
    print("Concurrency limit:", CONCURRENCY_LIMIT)
    print()

    async with httpx.AsyncClient(
        timeout=timeout
    ) as client:
        tasks = [
            asyncio.create_task(
                process_stage2_recommendation(
                    item=item,
                    supporting_documentation=(
                        supporting_documentation
                    ),
                    system_prompt=system_prompt,
                    client=client,
                    semaphore=semaphore,
                    url=url,
                    headers=headers,
                )
            )
            for item in test_items
        ]

        outcomes = await asyncio.gather(
            *tasks,
            return_exceptions=True,
        )

    successful_results: list[Stage2Result] = []
    failed_results: list[tuple[str, Exception]] = []

    for item, outcome in zip(
        test_items,
        outcomes,
    ):
        if isinstance(outcome, Exception):
            failed_results.append(
                (
                    item["recommendation_id"],
                    outcome,
                )
            )
        else:
            successful_results.append(outcome)

    print()
    print("STAGE 2 RESULT SUMMARY")
    print("=" * 80)
    print(
        "Successful recommendations:",
        len(successful_results),
    )
    print(
        "Failed recommendations:",
        len(failed_results),
    )

    for result in successful_results:
        print()
        print(result.recommendation_id)
        print("-" * 80)
        print(
            "  Trigger structure:",
            result.trigger_structure.value,
        )
        print(
            "  Trigger logic:",
            result.trigger_logic_summary,
        )

        for metric_result in result.results:
            print(
                f"  {metric_result.metric_id}"
            )
            print(
                "    Role:",
                metric_result.metric_role.value,
            )
            print(
                "    Direction:",
                metric_result.trigger_direction.value,
            )
            print(
                "    Rationale:",
                metric_result.rationale,
            )

    if failed_results:
        print()
        print("FAILURES")
        print("=" * 80)

        for recommendation_id, error in failed_results:
            print(
                f"{recommendation_id}: "
                f"{type(error).__name__}: {error}"
            )

        raise RuntimeError(
            f"{len(failed_results)} Stage 2 "
            "recommendation(s) failed."
        )

    print()
    print(
        "Asynchronous Stage 2 test completed successfully."
    )


if __name__ == "__main__":
    asyncio.run(run_stage2_async_test())