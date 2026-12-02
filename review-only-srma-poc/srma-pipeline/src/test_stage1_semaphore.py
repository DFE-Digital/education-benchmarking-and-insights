import asyncio
import json
import os
import random
from typing import Any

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

# Keep this at 1 until testing demonstrates that a higher
# concurrency level is safe.
CONCURRENCY_LIMIT = 1

# Maximum number of API attempts per recommendation,
# including the first attempt.
MAX_ATTEMPTS = 3

# Initial retry delay. Later delays increase exponentially.
INITIAL_RETRY_DELAY_SECONDS = 2.0

# Prevent unexpectedly long waits.
MAX_RETRY_DELAY_SECONDS = 30.0

# Small random delay reduces the chance that several failed
# requests are repeated at exactly the same time.
MAX_JITTER_SECONDS = 1.0

# Only these HTTP responses are considered transient.
RETRYABLE_STATUS_CODES = {
    408,  # Request Timeout
    429,  # Too Many Requests
    500,  # Internal Server Error
    502,  # Bad Gateway
    503,  # Service Unavailable
    504,  # Gateway Timeout
}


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

    Validation failures are not retried in this phase because
    they are not necessarily transient API failures.
    """
    try:
        parsed_response = json.loads(model_response)

    except json.JSONDecodeError as exc:
        raise ValueError(
            "The model response was not valid JSON. "
            f"Error at line {exc.lineno}, "
            f"column {exc.colno}: {exc.msg}"
        ) from exc

    try:
        validated_result = Stage1Result.model_validate(
            parsed_response
        )

    except ValidationError as exc:
        raise ValueError(
            "The model response did not match the "
            "Stage 1 schema."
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

    return validated_result


def extract_model_response(
    response_data: dict[str, Any],
) -> str:
    """
    Extract the model-generated content from the API envelope.
    """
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


def get_retry_after_seconds(
    response: httpx.Response | None,
) -> float | None:
    """
    Read a numeric Retry-After header where available.

    This implementation supports Retry-After values expressed
    as a number of seconds. It does not attempt to parse an
    HTTP date.
    """
    if response is None:
        return None

    retry_after = response.headers.get("Retry-After")

    if retry_after is None:
        return None

    try:
        retry_after_seconds = float(retry_after)

    except ValueError:
        return None

    if retry_after_seconds < 0:
        return None

    return min(
        retry_after_seconds,
        MAX_RETRY_DELAY_SECONDS,
    )


def calculate_retry_delay(
    attempt: int,
    response: httpx.Response | None = None,
) -> float:
    """
    Calculate the wait before the next attempt.

    A valid Retry-After header takes priority. Otherwise,
    exponential backoff with jitter is used.
    """
    retry_after_seconds = get_retry_after_seconds(
        response
    )

    if retry_after_seconds is not None:
        return retry_after_seconds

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


async def send_request_with_retries(
    recommendation_id: str,
    client: httpx.AsyncClient,
    semaphore: asyncio.Semaphore,
    url: str,
    headers: dict[str, str],
    payload: dict[str, Any],
) -> httpx.Response:
    """
    Send one API request and retry transient failures.

    The semaphore applies separately to each API attempt.
    It is released before waiting for the retry delay.
    """
    for attempt in range(1, MAX_ATTEMPTS + 1):
        response: httpx.Response | None = None

        try:
            print(
                f"{recommendation_id}: "
                f"waiting for API access "
                f"(attempt {attempt}/{MAX_ATTEMPTS})"
            )

            async with semaphore:
                print(
                    f"{recommendation_id}: "
                    f"API request started "
                    f"(attempt {attempt}/{MAX_ATTEMPTS})"
                )

                response = await client.post(
                    url,
                    headers=headers,
                    json=payload,
                )

            if response.status_code in RETRYABLE_STATUS_CODES:
                print(
                    f"{recommendation_id}: "
                    f"transient HTTP "
                    f"{response.status_code} "
                    f"on attempt {attempt}"
                )
                print(
                    f"{recommendation_id}: "
                    "response body:"
                )
                print(response.text[:2000])

                if attempt == MAX_ATTEMPTS:
                    response.raise_for_status()

                delay = calculate_retry_delay(
                    attempt=attempt,
                    response=response,
                )

                print(
                    f"{recommendation_id}: "
                    f"retrying in {delay:.2f} seconds"
                )

                await asyncio.sleep(delay)
                continue

            # Permanent HTTP errors, such as most 4xx
            # responses, fail immediately.
            if response.is_error:
                print(
                    f"{recommendation_id}: "
                    f"non-retryable HTTP "
                    f"{response.status_code}"
                )
                print(
                    f"{recommendation_id}: "
                    "response body:"
                )
                print(response.text[:5000])

                response.raise_for_status()

            print(
                f"{recommendation_id}: "
                f"API request completed with HTTP "
                f"{response.status_code} "
                f"on attempt {attempt}"
            )

            return response

        except (
            httpx.TimeoutException,
            httpx.NetworkError,
        ) as exc:
            print(
                f"{recommendation_id}: "
                f"{type(exc).__name__} "
                f"on attempt {attempt}: {exc}"
            )

            if attempt == MAX_ATTEMPTS:
                raise RuntimeError(
                    f"{recommendation_id}: API request "
                    f"failed after {MAX_ATTEMPTS} attempts."
                ) from exc

            delay = calculate_retry_delay(
                attempt=attempt
            )

            print(
                f"{recommendation_id}: "
                f"retrying in {delay:.2f} seconds"
            )

            await asyncio.sleep(delay)

        except httpx.HTTPStatusError:
            # A non-retryable HTTP status, or an exhausted
            # retryable status, is allowed to propagate.
            raise

        except httpx.RequestError as exc:
            # Other request errors are not automatically
            # assumed to be transient.
            raise RuntimeError(
                f"{recommendation_id}: "
                "the API request could not be completed."
            ) from exc

    raise RuntimeError(
        f"{recommendation_id}: retry loop exited "
        "without producing a response."
    )


async def process_recommendation(
    recommendation: dict[str, str],
    metric_documentation: str,
    system_prompt: str,
    client: httpx.AsyncClient,
    semaphore: asyncio.Semaphore,
    url: str,
    headers: dict[str, str],
) -> Stage1Result:
    """
    Process and validate one recommendation.
    """
    recommendation_id = recommendation["id"]
    recommendation_text = recommendation["text"]

    user_prompt = build_stage1_user_prompt(
        recommendation_id=recommendation_id,
        recommendation_text=recommendation_text,
        metric_documentation=metric_documentation,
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
            f"{recommendation_id}: the API response "
            "envelope was not valid JSON."
        ) from exc

    model_response = extract_model_response(
        response_data
    )

    validated_result = parse_and_validate_stage1_response(
        model_response=model_response,
        expected_recommendation_id=recommendation_id,
    )

    print(
        f"{recommendation_id}: validation passed"
    )

    return validated_result


async def run_retry_test() -> None:
    """
    Process three synthetic recommendations using semaphore
    control and transient-failure retries.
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

    recommendations = [
        {
            "id": "REC_TEST_001",
            "text": (
                "Where income from grants is low or absent, "
                "review opportunities to identify and apply "
                "for suitable external grants."
            ),
        },
        {
            "id": "REC_TEST_002",
            "text": (
                "Where expenditure on teaching staff is high "
                "compared with similar schools, review current "
                "staffing costs."
            ),
        },
        {
            "id": "REC_TEST_003",
            "text": (
                "Where in-year financial balances show an "
                "ongoing decline, review the school's financial "
                "recovery planning."
            ),
        },
    ]

    # Enforce the mandatory dry-run limit.
    recommendations = recommendations[:SAMPLE_SIZE]

    metric_documentation = """
Source document: fbit-income.txt

I06: Other government grants
This records other government grants received by the school.

I07: Other grants and payments received
This records other grants and payments received by the school.

IN_YEAR_BALANCE: In-Year Balance
This records the difference between the school's income and
expenditure during the financial year.

Source document: fbit-expenditure.txt

E01: Teaching staff
This records expenditure on teaching staff employed directly
by the school.

E02: Supply teaching staff
This records expenditure on supply teaching staff.
""".strip()

    system_prompt = load_stage1_system_prompt()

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
        read=120.0,
        write=30.0,
        pool=30.0,
    )

    print("Running Stage 1 retry test")
    print("=" * 80)
    print("Deployment:", deployment)
    print("Recommendations:", len(recommendations))
    print("Concurrency limit:", CONCURRENCY_LIMIT)
    print("Maximum attempts:", MAX_ATTEMPTS)
    print(
        "Retryable status codes:",
        sorted(RETRYABLE_STATUS_CODES),
    )
    print()

    async with httpx.AsyncClient(
        timeout=timeout
    ) as client:
        tasks = [
            asyncio.create_task(
                process_recommendation(
                    recommendation=recommendation,
                    metric_documentation=metric_documentation,
                    system_prompt=system_prompt,
                    client=client,
                    semaphore=semaphore,
                    url=url,
                    headers=headers,
                )
            )
            for recommendation in recommendations
        ]

        task_outcomes = await asyncio.gather(
            *tasks,
            return_exceptions=True,
        )

    successful_results: list[Stage1Result] = []
    failed_results: list[tuple[str, Exception]] = []

    for recommendation, outcome in zip(
        recommendations,
        task_outcomes,
    ):
        recommendation_id = recommendation["id"]

        if isinstance(outcome, Exception):
            failed_results.append(
                (recommendation_id, outcome)
            )
        else:
            successful_results.append(outcome)

    print()
    print("RESULT SUMMARY")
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
        print(
            f"{result.recommendation_id}: "
            f"{len(result.recommended_metrics)} "
            "recommended metric(s)"
        )

        for metric in result.recommended_metrics:
            print(
                f"  - {metric.metric_id}: "
                f"{metric.metric_name} "
                f"({metric.confidence.value})"
            )

        print(
            "  Limitations and gaps:",
            len(result.limitations_and_gaps),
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
            f"{len(failed_results)} recommendation(s) "
            "failed during the retry test."
        )

    print()
    print(
        "Stage 1 retry test completed successfully."
    )


if __name__ == "__main__":
    asyncio.run(run_retry_test())