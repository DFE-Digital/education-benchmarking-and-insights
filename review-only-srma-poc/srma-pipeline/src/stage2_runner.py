import asyncio
import json
import os
import random
import re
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
    build_stage2_user_prompt,
    load_stage2_system_prompt,
)
from schemas import (
    Stage1Result,
    Stage2Result,
)


# Dry-run protection.
SAMPLE_SIZE = 10

# Keep at 1 until testing demonstrates that a higher value
# is safe.
CONCURRENCY_LIMIT = 1

# Includes the initial request.
MAX_ATTEMPTS = 6

INITIAL_RETRY_DELAY_SECONDS = 4.0
MAX_RETRY_DELAY_SECONDS = 70.0
MAX_JITTER_SECONDS = 2.0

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

STAGE1_INPUT_PATH = (
    PROJECT_ROOT
    / "output"
    / "stage1_results_sample.json"
)

STAGE2_OUTPUT_PATH = (
    PROJECT_ROOT
    / "output"
    / "stage2_results_sample.json"
)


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


def load_stage1_results(
    input_path: Path,
) -> list[Stage1Result]:
    """
    Load and validate the saved Stage 1 sample results.
    """
    if not input_path.exists():
        raise FileNotFoundError(
            f"Stage 1 results file not found: {input_path}"
        )

    try:
        raw_data = json.loads(
            input_path.read_text(encoding="utf-8")
        )

    except json.JSONDecodeError as exc:
        raise ValueError(
            "The Stage 1 results file is not valid JSON. "
            f"Line {exc.lineno}, column {exc.colno}: "
            f"{exc.msg}"
        ) from exc

    if not isinstance(raw_data, list):
        raise ValueError(
            "The Stage 1 results file must contain a JSON list."
        )

    if not raw_data:
        raise ValueError(
            "The Stage 1 results file contains no results."
        )

    validated_results: list[Stage1Result] = []

    for index, item in enumerate(raw_data, start=1):
        try:
            result = Stage1Result.model_validate(item)

        except ValidationError as exc:
            raise ValueError(
                f"Stage 1 result {index} does not match "
                f"the Stage1Result schema:\n{exc}"
            ) from exc

        validated_results.append(result)

    return validated_results[:SAMPLE_SIZE]


def load_recommendation_lookup(
    file_path: Path,
) -> dict[str, str]:
    """
    Load recommendation text keyed by recommendation ID.
    """
    dataframe = load_recommendations(
        str(file_path)
    )

    lookup: dict[str, str] = {}

    for row_number, row in dataframe.iterrows():
        recommendation_id = str(
            row["id"]
        ).strip()

        recommendation_text = str(
            row["text"]
        ).strip()

        if not recommendation_id:
            raise ValueError(
                f"Row {row_number} has an empty recommendation ID."
            )

        if not recommendation_text:
            raise ValueError(
                f"Recommendation {recommendation_id!r} "
                "has empty text."
            )

        if recommendation_id in lookup:
            raise ValueError(
                "Duplicate recommendation ID found: "
                f"{recommendation_id}"
            )

        lookup[recommendation_id] = recommendation_text

    return lookup


def load_metric_document_lookup(
    metrics_directory: Path,
) -> dict[str, str]:
    """
    Load metric-document text keyed by filename.
    """
    if not metrics_directory.exists():
        raise FileNotFoundError(
            f"Metrics directory not found: {metrics_directory}"
        )

    metric_paths = sorted(
        metrics_directory.glob("*.txt"),
        key=lambda path: path.name.lower(),
    )

    if not metric_paths:
        raise ValueError(
            "No .txt metric documents found in: "
            f"{metrics_directory}"
        )

    return {
        metric_path.name: load_metric_document(
            str(metric_path)
        )
        for metric_path in metric_paths
    }


def find_metric_description(
    metric_id: str,
    metric_name: str,
    document_text: str,
) -> str:
    """
    Attempt to extract a metric definition.

    If a reliable definition cannot be isolated, return the
    complete source document so that Stage 2 can locate and
    interpret the supplied metric itself.

    Local extraction is an optimisation, not a requirement.
    """
    lines = document_text.splitlines()

    metric_id_normalised = metric_id.strip().casefold()
    metric_name_normalised = metric_name.strip().casefold()

    colon_heading_pattern = re.compile(
        r"^\s*([^:]+?)\s*:\s*(.+?)\s*$"
    )

    start_index: int | None = None
    heading_style: str | None = None

    # First try structured headings 
    for index, line in enumerate(lines):
        match = colon_heading_pattern.match(line)

        if not match:
            continue

        candidate_id = match.group(1).strip().casefold()
        candidate_name = match.group(2).strip().casefold()

        if (
            candidate_id == metric_id_normalised
            or candidate_name == metric_name_normalised
        ):
            start_index = index
            heading_style = "colon"
            break

    # Then try standalone headings
    if start_index is None:
        for index, line in enumerate(lines):
            candidate = line.strip().casefold()

            if candidate in {
                metric_id_normalised,
                metric_name_normalised,
            }:
                start_index = index
                heading_style = "standalone"
                break

    if start_index is not None:
        extracted_lines = [lines[start_index]]

        for index in range(
            start_index + 1,
            len(lines),
        ):
            line = lines[index]

            if heading_style == "colon":
                if colon_heading_pattern.match(line):
                    break

            elif not line.strip():
                break

            extracted_lines.append(line)

        non_empty_definition_lines = [
            line
            for line in extracted_lines[1:]
            if line.strip()
        ]

        if non_empty_definition_lines:
            return "\n".join(
                extracted_lines
            ).strip()

    print(
        f"{metric_id}: unable to isolate a reliable "
        "definition; using the full source document."
    )

    return (
        "LOCAL LOOKUP NOTE\n"
        "The local parser could not isolate a reliable "
        "definition for the supplied metric. Use the complete "
        "source document below to locate and interpret it.\n\n"
        "SUPPLIED METRIC\n"
        f"metric_id: {metric_id}\n"
        f"metric_name: {metric_name}\n\n"
        "Do not select, reject, replace, rename, combine, or "
        "infer a different metric. If the supplied metric "
        "cannot be reliably grounded in the source document, "
        "state that limitation in the rationale rather than "
        "inventing information.\n\n"
        "COMPLETE SOURCE DOCUMENT\n"
        "========================\n"
        f"{document_text}"
    )

def prepare_stage2_items(
    stage1_results: list[Stage1Result],
    recommendation_lookup: dict[str, str],
    metric_document_lookup: dict[str, str],
) -> tuple[list[dict[str, Any]], list[str]]:
    """
    Join Stage 1 results to recommendation text and metric
    definitions.

    Recommendations with no matched metrics are skipped.
    """
    stage2_items: list[dict[str, Any]] = []
    skipped_ids: list[str] = []

    for stage1_result in stage1_results:
        recommendation_id = (
            stage1_result.recommendation_id
        )

        if not stage1_result.recommended_metrics:
            skipped_ids.append(recommendation_id)
            continue

        try:
            recommendation_text = recommendation_lookup[
                recommendation_id
            ]

        except KeyError as exc:
            raise ValueError(
                "Recommendation text not found for "
                f"{recommendation_id!r}."
            ) from exc

        matched_metrics: list[dict[str, str]] = []
        supporting_documents: dict[str, str] = {}

        for metric in stage1_result.recommended_metrics:
            try:
                document_text = metric_document_lookup[
                    metric.source_document
                ]

            except KeyError as exc:
                available_documents = sorted(
                    metric_document_lookup
                )

                raise ValueError(
                    f"{recommendation_id}: source document "
                    f"{metric.source_document!r} was not found. "
                    "Available documents: "
                    f"{available_documents}"
                ) from exc

            metric_description = find_metric_description(
                metric_id=metric.metric_id,
                metric_name=metric.metric_name,
                document_text=document_text,
            )

            matched_metrics.append(
                {
                    "metric_id": metric.metric_id,
                    "metric_name": metric.metric_name,
                    "metric_description": metric_description,
                }
            )

            supporting_documents[
                metric.source_document
            ] = document_text

        supporting_documentation = "\n\n".join(
            f"Source document: {filename}\n\n{content}"
            for filename, content in supporting_documents.items()
        )

        stage2_items.append(
            {
                "recommendation_id": recommendation_id,
                "recommendation_text": recommendation_text,
                "matched_metrics": matched_metrics,
                "supporting_documentation": (
                    supporting_documentation
                ),
            }
        )

    return stage2_items, skipped_ids


def extract_model_response(
    response_data: dict[str, Any],
) -> str:
    """
    Extract generated content from the API envelope.
    """
    try:
        model_response = (
            response_data["choices"][0]["message"]["content"]
        )

    except (KeyError, IndexError, TypeError) as exc:
        raise ValueError(
            "Could not extract choices[0].message.content."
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

def parse_and_validate_stage2_response(
    model_response: str,
    expected_recommendation_id: str,
    expected_metric_ids: list[str],
) -> Stage2Result:
    """
    Parse and validate one Stage 2 response, including
    cross-stage metric-ID consistency checks.
    """
    try:
        parsed_response = json.loads(model_response)

    except json.JSONDecodeError as exc:
        raise ValueError(
            f"{expected_recommendation_id}: Stage 2 response "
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
            f"{expected_recommendation_id}: Stage 2 response "
            f"did not match the schema:\n{exc}"
        ) from exc

    if (
        validated_result.recommendation_id
        != expected_recommendation_id
    ):
        raise ValueError(
            "Returned recommendation_id does not match. "
            f"Expected {expected_recommendation_id!r}, "
            f"received "
            f"{validated_result.recommendation_id!r}."
        )

    returned_metric_ids = [
        result.metric_id
        for result in validated_result.results
    ]

    if len(returned_metric_ids) != len(
        set(returned_metric_ids)
    ):
        raise ValueError(
            f"{expected_recommendation_id}: Stage 2 returned "
            "a metric more than once."
        )

    if set(returned_metric_ids) != set(
        expected_metric_ids
    ):
        missing_ids = sorted(
            set(expected_metric_ids)
            - set(returned_metric_ids)
        )

        unexpected_ids = sorted(
            set(returned_metric_ids)
            - set(expected_metric_ids)
        )

        raise ValueError(
            f"{expected_recommendation_id}: Stage 2 metric "
            "IDs do not match Stage 1. "
            f"Missing: {missing_ids}; "
            f"unexpected: {unexpected_ids}."
        )

    return validated_result


def get_retry_after_seconds(
    response: httpx.Response | None,
) -> float | None:
    """
    Return a numeric Retry-After value if available.
    """
    if response is None:
        return None

    value = response.headers.get("Retry-After")

    if value is None:
        return None

    try:
        seconds = float(value)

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
    retry_after = get_retry_after_seconds(response)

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
                    f"started (attempt {attempt}/{MAX_ATTEMPTS})"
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
                f"{recommendation_id}: Stage 2 request "
                f"completed with HTTP {response.status_code}"
            )

            return response

        except (
            httpx.TimeoutException,
            httpx.NetworkError,
        ) as exc:
            print(
                f"{recommendation_id}: "
                f"{type(exc).__name__} on attempt {attempt}: "
                f"{exc}"
            )

            if attempt == MAX_ATTEMPTS:
                raise RuntimeError(
                    f"{recommendation_id}: request failed "
                    f"after {MAX_ATTEMPTS} attempts."
                ) from exc

            delay = calculate_retry_delay(attempt)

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


async def process_stage2_item(
    item: dict[str, Any],
    system_prompt: str,
    client: httpx.AsyncClient,
    semaphore: asyncio.Semaphore,
    url: str,
    headers: dict[str, str],
) -> Stage2Result:
    """
    Process one recommendation through Stage 2.
    """
    recommendation_id = item["recommendation_id"]

    user_prompt = build_stage2_user_prompt(
        recommendation_id=recommendation_id,
        recommendation_text=item["recommendation_text"],
        matched_metrics=item["matched_metrics"],
        supporting_documentation=(
            item["supporting_documentation"]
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

    expected_metric_ids = [
        metric["metric_id"]
        for metric in item["matched_metrics"]
    ]

    result = parse_and_validate_stage2_response(
        model_response=model_response,
        expected_recommendation_id=recommendation_id,
        expected_metric_ids=expected_metric_ids,
    )

    result = result.model_copy(
        update={
            "token_usage": token_usage,
        }
    )

    print(
        f"{recommendation_id}: Stage 2 validation passed "
        f"({token_usage['total_tokens']} total tokens)"
    )

    return result


def save_stage2_results(
    results: list[Stage2Result],
    output_path: Path,
) -> None:
    """
    Save validated Stage 2 results using an atomic replacement.
    """
    if not results:
        raise ValueError(
            "There are no Stage 2 results to save."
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


async def run_stage2() -> None:
    """
    Run Stage 2 against the saved Stage 1 sample.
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

    stage1_results = load_stage1_results(
        STAGE1_INPUT_PATH
    )

    recommendation_lookup = load_recommendation_lookup(
        RECOMMENDATIONS_PATH
    )

    metric_document_lookup = (
        load_metric_document_lookup(
            METRICS_DIRECTORY
        )
    )

    stage2_items, skipped_ids = prepare_stage2_items(
        stage1_results=stage1_results,
        recommendation_lookup=recommendation_lookup,
        metric_document_lookup=metric_document_lookup,
    )

    if not stage2_items:
        print(
            "No Stage 2 calls are required because none of "
            "the sampled Stage 1 results contain matched metrics."
        )
        return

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

    print("Running Stage 2 from Stage 1 sample JSON")
    print("=" * 80)
    print("Stage 1 input:", STAGE1_INPUT_PATH)
    print("Stage 2 output:", STAGE2_OUTPUT_PATH)
    print("Stage 1 results loaded:", len(stage1_results))
    print("Stage 2 calls required:", len(stage2_items))
    print("Skipped without matched metrics:", len(skipped_ids))
    print("Concurrency limit:", CONCURRENCY_LIMIT)
    print("Deployment:", deployment)

    if skipped_ids:
        print("Skipped IDs:", ", ".join(skipped_ids))

    print()

    async with httpx.AsyncClient(
        timeout=timeout
    ) as client:
        tasks = [
            asyncio.create_task(
                process_stage2_item(
                    item=item,
                    system_prompt=system_prompt,
                    client=client,
                    semaphore=semaphore,
                    url=url,
                    headers=headers,
                )
            )
            for item in stage2_items
        ]

        outcomes = await asyncio.gather(
            *tasks,
            return_exceptions=True,
        )

    successful_results: list[Stage2Result] = []
    failed_results: list[tuple[str, Exception]] = []

    for item, outcome in zip(stage2_items, outcomes):
        recommendation_id = item["recommendation_id"]

        if isinstance(outcome, Exception):
            failed_results.append(
                (recommendation_id, outcome)
            )
        else:
            successful_results.append(outcome)

    print()
    print("STAGE 2 RESULT SUMMARY")
    print("=" * 80)
    print("Successful:", len(successful_results))
    print("Failed:", len(failed_results))
    print("Skipped:", len(skipped_ids))

    for result in successful_results:
        print()
        print(result.recommendation_id)
        print("-" * 80)
        print(
            "Trigger structure:",
            result.trigger_structure.value,
        )
        print(
            "Trigger logic:",
            result.trigger_logic_summary,
        )

        for metric_result in result.results:
            print(
                f"  {metric_result.metric_id}: "
                f"{metric_result.metric_role.value} / "
                f"{metric_result.trigger_direction.value}"
            )
            print(
                f"    {metric_result.rationale}"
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

        print()
        print(
            "No Stage 2 output was written because one or "
            "more recommendations failed."
        )

        raise RuntimeError(
            f"{len(failed_results)} Stage 2 "
            "recommendation(s) failed."
        )

    save_stage2_results(
        results=successful_results,
        output_path=STAGE2_OUTPUT_PATH,
    )

    print()
    print("Validated Stage 2 results saved to:")
    print(STAGE2_OUTPUT_PATH)

    print()
    print(
        "Stage 2 sample run completed successfully."
    )


if __name__ == "__main__":
    asyncio.run(run_stage2())