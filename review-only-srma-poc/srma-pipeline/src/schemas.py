from enum import Enum
from typing import List

from pydantic import BaseModel


class MatchConfidence(str, Enum):
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class MetricMatch(BaseModel):
    metric_id: str
    metric_name: str
    source_document: str
    confidence: MatchConfidence
    rationale: str


class LimitationGap(BaseModel):
    missing_data_item: str
    reason: str


class TokenUsage(BaseModel):
    input_tokens: int
    output_tokens: int
    total_tokens: int
    cached_input_tokens: int = 0
    reasoning_tokens: int = 0

class Stage1Result(BaseModel):
    recommendation_id: str
    recommended_metrics: List[MetricMatch]
    limitations_and_gaps: List[LimitationGap]
    token_usage: TokenUsage | None = None


class TriggerStructure(str, Enum):
    SINGLE_METRIC = "SINGLE_METRIC"
    COMBINED = "COMBINED"


class MetricRole(str, Enum):
    PRIMARY_TRIGGER = "PRIMARY_TRIGGER"
    COMBINED_CONDITION = "COMBINED_CONDITION"
    SUPPORTING_CONTEXT = "SUPPORTING_CONTEXT"


class TriggerDirection(str, Enum):
    HIGHER_THAN_BENCHMARK = "HIGHER_THAN_BENCHMARK"
    LOWER_THAN_BENCHMARK = "LOWER_THAN_BENCHMARK"
    OUTLIER_BOTH_DIRECTIONS = "OUTLIER_BOTH_DIRECTIONS"
    ABSOLUTE_BELOW_ZERO = "ABSOLUTE_BELOW_ZERO"
    ZERO_OR_MISSING = "ZERO_OR_MISSING"
    ADVERSE_TREND = "ADVERSE_TREND"
    POSITIVE_TREND = "POSITIVE_TREND"
    DISPROPORTIONATE_SHARE = "DISPROPORTIONATE_SHARE"


class MetricTriggerResult(BaseModel):
    metric_id: str
    metric_role: MetricRole
    trigger_direction: TriggerDirection
    rationale: str


class Stage2Result(BaseModel):
    recommendation_id: str
    trigger_structure: TriggerStructure
    trigger_logic_summary: str
    results: List[MetricTriggerResult]
    token_usage: TokenUsage | None = None

class FinalMetricResult(BaseModel):
    metric_id: str
    metric_name: str
    source_document: str
    confidence: MatchConfidence

    match_rationale: str

    metric_role: MetricRole
    trigger_direction: TriggerDirection

    trigger_rationale: str


class FinalRecommendationResult(BaseModel):
    recommendation_id: str

    trigger_structure: TriggerStructure

    trigger_logic_summary: str

    limitations_and_gaps: List[LimitationGap]

    metrics: List[FinalMetricResult]
