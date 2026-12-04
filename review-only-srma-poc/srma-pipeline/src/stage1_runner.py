import asyncio
import json
import os
import random
from pathlib import Path
from typing import Any

import httpx
from dotenv import load_dotenv
from pydantic import ValidationError

from data_loader import (
    load_metric_document,
    load_recommendations,
)
from prompt_builder import (
    build_stage1_user_prompt,
    load_stage1_system_prompt,
)
from schemas import Stage1Result


# Dry-run protection.
SAMPLE_SIZE = 10

# Keep this at 1 until testing demonstrates that a higher
# value is safe.
CONCURRENCY_LIMIT = 1

# Includes the initial request.
MAX_ATTEMPTS = 3

INITIAL_RETRY_DELAY_SECONDS = 2.0
MAX_RETRY_DELAY_SECONDS = 70.0
MAX_JITTER_SECONDS = 1.0

RETRYABLE_STATUS_CODES = {
    408,
    429,
    500,
    502,
    503,
    504,
}


PROJECT_ROOT = Path(__file__).resolve().parent.parent

# File paths for input data
RECOMMENDATIONS_PATH = (
    PROJECT_ROOT
    / "data"
    / "recommendations"
    / "recommendations.csv"
)

METRICS_DIRECTORY = (
    PROJECT_ROOT
    / "data"
    / "metrics"
)

STAGE1_OUTPUT_PATH = (
    PROJECT_ROOT
    / "output"
    / "stage1_results_sample.json"
)

load_dotenv()

def get_required_environment_variable(name: str) -> str:
    """
    Read one required environment variable.
    """
    value = os.getenv(name)

    if not value or not value.strip():
        raise ValueError(
            f"Required environment variable is missing: {name}"
        )

    return value.strip()


def load_all_metric_documents(
    metrics_directory: Path,
) -> str:
    """
    Load and combine all UTF-8 text files in the metrics
    directory.

    A source-document label is added before every document so
    the model can return the correct source_document value.
    """
    if not metrics_directory.exists():
        raise FileNotFoundError(
            "Metrics directory not found: "
            f"{metrics_directory}"
        )

    if not metrics_directory.is_dir():
        raise ValueError(
            "The configured metrics path is not a directory: "
            f"{metrics_directory}"
        )

    metric_paths = sorted(
        metrics_directory.glob("*.txt"),
        key=lambda path: path.name.lower(),
    )

    if not metric_paths:
        raise ValueError(
            "No .txt metric documents were found in: "
            f"{metrics_directory}"
        )

    documents: list[str] = []

    for metric_path in metric_paths:
        content = load_metric_document(
            str(metric_path)
        )

        labelled_document = (
            f"Source document: {metric_path.name}\n\n"
            f"{content}"
        )

        documents.append(labelled_document)

    return "\n\n" + ("\n\n" + "=" * 80 + "\n\n").join(
        documents
    )


def prepare_recommendations(
    file_path: Path,
) -> list[dict[str, str]]:
    """
    Load, validate, normalise, and sample recommendations.
    """
    dataframe = load_recommendations(
        str(file_path)
    )

    sampled_dataframe = dataframe.head(
        SAMPLE_SIZE
    ).copy()

    recommendations: list[dict[str, str]] = []

    for row_number, row in sampled_dataframe.iterrows():
        recommendation_id = row["id"]
        recommendation_text = row["text"]

        if recommendation_id is None:
            raise ValueError(
                f"Row {row_number} has no recommendation ID."
            )

        if recommendation_text is None:
            raise ValueError(
                f"Row {row_number} has no recommendation text."
            )

        recommendation_id = str(
            recommendation_id
        ).strip()

        recommendation_text = str(
            recommendation_text
        ).strip()

        if not recommendation_id:
            raise ValueError(
                f"Row {row_number} has an empty "
                "recommendation ID."
            )

        if not recommendation_text:
            raise ValueError(
                f"Recommendation {recommendation_id!r} "
                "has empty recommendation text."
            )

        recommendations.append(
            {
                "id": recommendation_id,
                "text": recommendation_text,
            }
        )

    if not recommendations:
        raise ValueError(
            "No recommendations remained after applying "
            "the dry-run sample limit."
        )

    return recommendations


def save_stage1_results(
    results: list[Stage1Result],
    output_path: Path,
) -> None:
    """
    Save validated Stage 1 results as UTF-8 JSON.

    A temporary file is written first and then renamed to the
    final path. This reduces the risk of leaving a partially
    written output file if writing fails.
    """
    if not results:
        raise ValueError(
            "There are no validated Stage 1 results to save."
        )

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_data = [
        result.model_dump(mode="json")
        for result in results
    ]

    temporary_path = output_path.with_suffix(
        output_path.suffix + ".tmp"
    )

    temporary_path.write_text(
        json.dumps(
            output_data,
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    temporary_path.replace(output_path)

def extract_model_response(
    response_data: dict[str, Any],
) -> str:
    """
    Extract model-generated content from the API envelope.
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

def extract_token_usage(
    response_data: dict[str, Any],
) -> dict[str, int]:
    """
    Extract token usage from the API response envelope.

    Returns zero for optional usage details that are not
    supplied by the deployment.
    """
    usage = response_data.get("usage")

    if not isinstance(usage, dict):
        raise ValueError(
            "The API response did not contain token usage."
        )

    input_tokens = usage.get(
        "prompt_tokens",
        usage.get("input_tokens", 0),
    )

    output_tokens = usage.get(
        "completion_tokens",
        usage.get("output_tokens", 0),
    )

    total_tokens = usage.get(
        "total_tokens",
        input_tokens + output_tokens,
    )

    prompt_details = usage.get(
        "prompt_tokens_details"
    )

    if not isinstance(prompt_details, dict):
        prompt_details = {}

    completion_details = usage.get(
        "completion_tokens_details"
    )

    if not isinstance(completion_details, dict):
        completion_details = {}

    return {
        "input_tokens": int(input_tokens or 0),
        "output_tokens": int(output_tokens or 0),
        "total_tokens": int(total_tokens or 0),
        "cached_input_tokens": int(
            prompt_details.get("cached_tokens", 0) or 0
        ),
        "reasoning_tokens": int(
            completion_details.get(
                "reasoning_tokens",
                0,
            )
            or 0
        ),
    }

def parse_and_validate_stage1_response(
    model_response: str,
    expected_recommendation_id: str,
) -> Stage1Result:
    """
    Parse and validate one Stage 1 model response.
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
        validated_result = Stage1Result.model_validate(
            parsed_response
        )

    except ValidationError as exc:
        raise ValueError(
            f"{expected_recommendation_id}: model response "
            "did not match the Stage 1 schema.\n"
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

    return validated_result


def get_retry_after_seconds(
    response: httpx.Response | None,
) -> float | None:
    """
    Return a numeric Retry-After value when supplied.
    """
    if response is None:
        return None

    retry_after = response.headers.get(
        "Retry-After"
    )

    if retry_after is None:
        return None

    try:
        seconds = float(retry_after)

    except ValueError:
        return None

    if seconds < 0:
        return None

    return min(
        seconds,
        MAX_RETRY_DELAY_SECONDS,
    )


def calculate_retry_delay(
    attempt: int,
    response: httpx.Response | None = None,
) -> float:
    """
    Calculate exponential backoff with jitter.
    """
    retry_after = get_retry_after_seconds(
        response
    )

    if retry_after is not None:
        return retry_after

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
    Send one request with transient-failure retries.
    """
    for attempt in range(1, MAX_ATTEMPTS + 1):
        response: httpx.Response | None = None

        try:
            print(
                f"{recommendation_id}: waiting for API access "
                f"(attempt {attempt}/{MAX_ATTEMPTS})"
            )

            async with semaphore:
                print(
                    f"{recommendation_id}: request started "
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

                print(
                    f"{recommendation_id}: "
                    f"{response.text[:2000]}"
                )

                if attempt == MAX_ATTEMPTS:
                    response.raise_for_status()

                delay = calculate_retry_delay(
                    attempt=attempt,
                    response=response,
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
                f"{recommendation_id}: request completed "
                f"with HTTP {response.status_code}"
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
                    f"{recommendation_id}: request failed "
                    f"after {MAX_ATTEMPTS} attempts."
                ) from exc

            delay = calculate_retry_delay(
                attempt=attempt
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
                f"{recommendation_id}: API request could "
                "not be completed."
            ) from exc

    raise RuntimeError(
        f"{recommendation_id}: retry loop exited "
        "without returning a response."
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
    Process and validate one real recommendation.
    """
    recommendation_id = recommendation["id"]

    user_prompt = build_stage1_user_prompt(
        recommendation_id=recommendation_id,
        recommendation_text=recommendation["text"],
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
        "max_completion_tokens": 4000,

        "reasoning_effort": "low",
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

    token_usage = extract_token_usage(
        response_data
    )

    validated_result = parse_and_validate_stage1_response(
        model_response=model_response,
        expected_recommendation_id=recommendation_id,
    )

    validated_result = validated_result.model_copy(
        update={
            "token_usage": token_usage,
        }
    )

    print(
        f"{recommendation_id}: validation passed "
        f"({token_usage['total_tokens']} total tokens)"
    )

    return validated_result


async def run_stage1() -> None:
    """
    Run Stage 1 against a small sample of real data.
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

    recommendations = prepare_recommendations(
        RECOMMENDATIONS_PATH
    )

    metric_documentation = load_all_metric_documents(
        METRICS_DIRECTORY
    )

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
        read=180.0,
        write=30.0,
        pool=30.0,
    )

    print("Running Stage 1 with real input data")
    print("=" * 80)
    print("Recommendations file:", RECOMMENDATIONS_PATH)
    print("Metrics directory:", METRICS_DIRECTORY)
    print("Recommendations selected:", len(recommendations))
    print("Sample size:", SAMPLE_SIZE)
    print("Concurrency limit:", CONCURRENCY_LIMIT)
    print("Deployment:", deployment)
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

        outcomes = await asyncio.gather(
            *tasks,
            return_exceptions=True,
        )

    successful_results: list[Stage1Result] = []
    failed_results: list[tuple[str, Exception]] = []

    for recommendation, outcome in zip(
        recommendations,
        outcomes,
    ):
        if isinstance(outcome, Exception):
            failed_results.append(
                (
                    recommendation["id"],
                    outcome,
                )
            )
        else:
            successful_results.append(outcome)

    print()
    print("STAGE 1 RESULT SUMMARY")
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

        if not result.recommended_metrics:
            print("  No metrics recommended.")

        for metric in result.recommended_metrics:
            print(
                f"  {metric.metric_id}: "
                f"{metric.metric_name}"
            )
            print(
                f"    Source: {metric.source_document}"
            )
            print(
                f"    Confidence: "
                f"{metric.confidence.value}"
            )
            print(
                f"    Rationale: {metric.rationale}"
            )

        if result.limitations_and_gaps:
            print("  Limitations and gaps:")

            for gap in result.limitations_and_gaps:
                print(
                    f"    - {gap.missing_data_item}: "
                    f"{gap.reason}"
                )
        else:
            print("  Limitations and gaps: none")

        if failed_results:
            print("FAILURES")
            print("=" * 80)

            for recommendation_id, error in failed_results:
                print(
                    f"{recommendation_id}: "
                    f"{type(error).__name__}: {error}"
                )

            print()
            print(
                "No output file was written because one or more "
            "recommendations failed."
            )

            raise RuntimeError(
                f"{len(failed_results)} recommendation(s) "
                f"failed during the real-data Stage 1 test."
            )

        save_stage1_results(
            results=successful_results,
            output_path=STAGE1_OUTPUT_PATH,
        )

        print()
        print("Validated Stage 1 results saved to:")
        print(STAGE1_OUTPUT_PATH)

        print()
        print(
            "Real-data Stage 1 dry run completed successfully."
        )


if __name__ == "__main__":
    asyncio.run(run_stage1())