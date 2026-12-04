from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent

STAGE1_SYSTEM_PROMPT_PATH = (
    PROJECT_ROOT
    / "prompts"
    / "stage1_system.txt"
)

STAGE2_SYSTEM_PROMPT_PATH = (
    PROJECT_ROOT
    / "prompts"
    / "stage2_system.txt"
)

def load_stage1_system_prompt() -> str:
    """
    Load the stable Stage 1 system prompt.
    """
    if not STAGE1_SYSTEM_PROMPT_PATH.exists():
        raise FileNotFoundError(
            "Stage 1 system prompt not found at: "
            f"{STAGE1_SYSTEM_PROMPT_PATH}"
        )

    system_prompt = STAGE1_SYSTEM_PROMPT_PATH.read_text(
        encoding="utf-8"
    ).strip()

    if not system_prompt:
        raise ValueError(
            "The Stage 1 system prompt is empty."
        )

    return system_prompt


def build_stage1_user_prompt(
    recommendation_id: str,
    recommendation_text: str,
    metric_documentation: str,
) -> str:
    """
    Build the variable user prompt for one recommendation.
    """
    recommendation_id = recommendation_id.strip()
    recommendation_text = recommendation_text.strip()
    metric_documentation = metric_documentation.strip()

    if not recommendation_id:
        raise ValueError(
            "recommendation_id must not be empty."
        )

    if not recommendation_text:
        raise ValueError(
            "recommendation_text must not be empty."
        )

    if not metric_documentation:
        raise ValueError(
            "metric_documentation must not be empty."
        )

    return f"""Evaluate the following recommendation against the supplied metric documentation.

<recommendation>
<recommendation_id>{recommendation_id}</recommendation_id>
<recommendation_text>
{recommendation_text}
</recommendation_text>
</recommendation>

<metric_documentation>
{metric_documentation}
</metric_documentation>

Return the Stage 1 result as valid JSON using the output contract specified in the system instructions."""

def load_stage2_system_prompt() -> str:
    """
    Load the stable Stage 2 system prompt.
    """
    if not STAGE2_SYSTEM_PROMPT_PATH.exists():
        raise FileNotFoundError(
            "Stage 2 system prompt not found at: "
            f"{STAGE2_SYSTEM_PROMPT_PATH}"
        )

    system_prompt = STAGE2_SYSTEM_PROMPT_PATH.read_text(
        encoding="utf-8"
    ).strip()

    if not system_prompt:
        raise ValueError(
            "The Stage 2 system prompt is empty."
        )

    return system_prompt


def build_stage2_user_prompt(
    recommendation_id: str,
    recommendation_text: str,
    matched_metrics: list[dict[str, str]],
    supporting_documentation: str,
) -> str:
    """
    Build the Stage 2 user prompt for one recommendation.
    """
    recommendation_id = recommendation_id.strip()
    recommendation_text = recommendation_text.strip()
    supporting_documentation = (
        supporting_documentation.strip()
    )

    if not recommendation_id:
        raise ValueError(
            "recommendation_id must not be empty."
        )

    if not recommendation_text:
        raise ValueError(
            "recommendation_text must not be empty."
        )

    if not matched_metrics:
        raise ValueError(
            "matched_metrics must contain at least one metric."
        )

    if not supporting_documentation:
        raise ValueError(
            "supporting_documentation must not be empty."
        )

    metric_blocks: list[str] = []

    for index, metric in enumerate(
        matched_metrics,
        start=1,
    ):
        metric_id = str(
            metric.get("metric_id", "")
        ).strip()

        metric_name = str(
            metric.get("metric_name", "")
        ).strip()

        metric_description = str(
            metric.get("metric_description", "")
        ).strip()

        if not metric_id:
            raise ValueError(
                f"Matched metric {index} has no metric_id."
            )

        if not metric_name:
            raise ValueError(
                f"Matched metric {index} has no metric_name."
            )

        if not metric_description:
            raise ValueError(
                f"Matched metric {metric_id!r} has no "
                "metric_description."
            )

        metric_blocks.append(
            "\n".join(
                [
                    "<metric>",
                    f"<metric_id>{metric_id}</metric_id>",
                    (
                        "<metric_name>"
                        f"{metric_name}"
                        "</metric_name>"
                    ),
                    "<metric_description>",
                    metric_description,
                    "</metric_description>",
                    "</metric>",
                ]
            )
        )

    formatted_metrics = "\n\n".join(
        metric_blocks
    )

    return f"""Determine the trigger logic for the supplied recommendation and pre-selected metrics.

<recommendation>
<recommendation_id>{recommendation_id}</recommendation_id>
<recommendation_text>
{recommendation_text}
</recommendation_text>
</recommendation>

<pre_selected_metrics>
{formatted_metrics}
</pre_selected_metrics>

<supporting_documentation>
{supporting_documentation}
</supporting_documentation>

Return the Stage 2 result as valid JSON using the output contract specified in the system instructions."""
