import re
import pandas as pd
import json


# ==========================================================
# Thresholds
# ==========================================================

HIGHER_THRESHOLD = 0.9
LOWER_THRESHOLD = 0.1

OUTLIER_LOWER_THRESHOLD = 0.05
OUTLIER_UPPER_THRESHOLD = 0.95

DISPROPORTIONATE_SHARE_THRESHOLD = 0.95

ADVERSE_TREND_THRESHOLD = -0.10
POSITIVE_TREND_THRESHOLD = 0.10

#separated so we can adjust at will without affecting the other thresholds
RECOMMENDATION_RATIO_THRESHOLD = 0.6
RECOMMENDATION_RATIO_THRESHOLD_PRIMARY = 0.6
COMBINED_BOOSTER_RATIO_THRESHOLD = 0.6

###lookup for naming until we have a better way to do this

ADVERSE_TREND_COLUMNS = {
    "No pupils (including dual registrations)": (
        "No pupils Change (2025-26 vs 2024-25)",
        "No pupils Change (2024-25 vs 2023-24)"
    ),
    "InYear Balance": (
        "In-year Balance Change (2025-26 vs 2024-25)",
        "In-year Balance Change (2024-25 vs 2023-24)"
    ),
    "Total Income": (
        "Total Income Change (2025-26 vs 2024-25)",
        "Total Income Change (2024-25 vs 2023-24)"
    ),
    "Total Expenditure": (
        "Total Expenditure Change (2025-26 vs 2024-25)",
        "Total Expenditure Change (2024-25 vs 2023-24)"
    ),
    "Revenue Reserve": (
        "Revenue Reserve Change (2025-26 vs 2024-25)",
        "Revenue Reserve Change (2024-25 vs 2023-24)"
    )
}

POSITIVE_TREND_COLUMNS = {
    "No pupils (including dual registrations)": (
        "No pupils Change (2025-26 vs 2024-25)",
        "No pupils Change (2024-25 vs 2023-24)"
    ),
    "InYear Balance": (
        "In-year Balance Change (2025-26 vs 2024-25)",
        "In-year Balance Change (2024-25 vs 2023-24)"
    ),
    "Total Income": (
        "Total Income Change (2025-26 vs 2024-25)",
        "Total Income Change (2024-25 vs 2023-24)"
    ),
    "Total Expenditure": (
        "Total Expenditure Change (2025-26 vs 2024-25)",
        "Total Expenditure Change (2024-25 vs 2023-24)"
    ),
    "Revenue Reserve": (
        "Revenue Reserve Change (2025-26 vs 2024-25)",
        "Revenue Reserve Change (2024-25 vs 2023-24)"
    )
}


VALUE_COLUMNS = {
    "InYear Balance":
        "In-year Balance: Total Income (I01:I17 - E30) - Total Expenditure (E01:E29 + E31 + E32)",
    "Revenue Reserve":
        "Revenue Reserve: B01 + B02 + B06"
}

# ==========================================================
# Utilities
# ==========================================================

def normalise_metric_id(metric_id):
    """
    I08A   -> I08a
    I08B   -> I08b
    E28A   -> E28a
    E28B   -> E28b
    E28A/B -> E28a/b

    Everything else unchanged.
    """

    if re.match(r"^(I08+|E28+)(A|B)$", metric_id):
        return metric_id[:-1] + metric_id[-1].lower()

    if re.match(r"^(I08+|E28+)A/B$", metric_id):
        return metric_id[:-3] + "a/b"

    return metric_id

def calculate_ratio(hits, total):

    return (
        hits / total
        if total
        else 0
    )


# ==========================================================
# Metric Evaluation
# ==========================================================

def evaluate_metric(
    metric_id,
    metric_role,
    trigger_direction,
    value,
    percentile=None,
    current_change=None,
    previous_change=None
):

    triggered = False
    reason = ""

    PERCENTILE_BASED_TRIGGERS = {
        "HIGHER_THAN_BENCHMARK",
        "LOWER_THAN_BENCHMARK",
        "OUTLIER_BOTH_DIRECTIONS"
    }

    # ==========================================================
    # TRENDS
    # ==========================================================

    if trigger_direction == "ADVERSE_TREND":

        if (
            pd.isna(current_change)
            or pd.isna(previous_change)
        ):
            return {
                "metric_id": metric_id,
                "metric_role": metric_role,
                "trigger_direction": trigger_direction,
                "triggered": False,
                "value": value,
                "percentile": percentile,
                "reason": "Trend values are missing"
            }

        triggered = (
            current_change <= ADVERSE_TREND_THRESHOLD
            and previous_change <= ADVERSE_TREND_THRESHOLD
        )

        reason = (
            f"Changes "
            f"({current_change:.3f}, "
            f"{previous_change:.3f}) "
            f"{'both <= ' if triggered else 'not both <= '}"
            f"{ADVERSE_TREND_THRESHOLD:.3f}"
        )

    elif trigger_direction == "POSITIVE_TREND":

        if (
            pd.isna(current_change)
            or pd.isna(previous_change)
        ):
            return {
                "metric_id": metric_id,
                "metric_role": metric_role,
                "trigger_direction": trigger_direction,
                "triggered": False,
                "value": value,
                "percentile": percentile,
                "reason": "Trend values are missing"
            }

        triggered = (
            current_change >= POSITIVE_TREND_THRESHOLD
            and previous_change >= POSITIVE_TREND_THRESHOLD
        )

        reason = (
            f"Changes "
            f"({current_change:.3f}, "
            f"{previous_change:.3f}) "
            f"{'both >= ' if triggered else 'not both >= '}"
            f"{POSITIVE_TREND_THRESHOLD:.3f}"
        )

    else:

        if pd.isna(value):
            return {
                "metric_id": metric_id,
                "metric_role": metric_role,
                "trigger_direction": trigger_direction,
                "triggered": False,
                "value": value,
                "percentile": percentile,
                "reason": "Metric value is missing"
            }

        if (
            trigger_direction in PERCENTILE_BASED_TRIGGERS
            and pd.isna(percentile)
        ):
            return {
                "metric_id": metric_id,
                "metric_role": metric_role,
                "trigger_direction": trigger_direction,
                "triggered": False,
                "value": value,
                "percentile": percentile,
                "reason": "Percentile is missing"
            }

        if trigger_direction == "HIGHER_THAN_BENCHMARK":

            triggered = (
                percentile >= HIGHER_THRESHOLD
            )

            reason = (
                f"Percentile {percentile:.3f} "
                f"{'>=' if triggered else '<'} "
                f"{HIGHER_THRESHOLD:.3f}"
            )

        elif trigger_direction == "LOWER_THAN_BENCHMARK":

            triggered = (
                percentile <= LOWER_THRESHOLD
            )

            reason = (
                f"Percentile {percentile:.3f} "
                f"{'<=' if triggered else '>'} "
                f"{LOWER_THRESHOLD:.3f}"
            )

        elif trigger_direction == "OUTLIER_BOTH_DIRECTIONS":

            triggered = (
                percentile <= OUTLIER_LOWER_THRESHOLD
                or percentile >= OUTLIER_UPPER_THRESHOLD
            )

            reason = (
                f"Percentile {percentile:.3f} "
                f"{'outside' if triggered else 'within'} "
                f"bounds "
                f"({OUTLIER_LOWER_THRESHOLD:.3f}-"
                f"{OUTLIER_UPPER_THRESHOLD:.3f})"
            )

        elif trigger_direction == "ABSOLUTE_BELOW_ZERO":

            triggered = value < 0

            reason = (
                f"Value {value:.3f} "
                f"{'below' if triggered else 'above'} zero"
            )

        elif trigger_direction == "DISPROPORTIONATE_SHARE":

            triggered = (
                percentile >=
                DISPROPORTIONATE_SHARE_THRESHOLD
            )

            reason = (
                f"Share percentile {percentile:.3f} "
                f"{'>=' if triggered else '<'} "
                f"{DISPROPORTIONATE_SHARE_THRESHOLD:.3f}"
            )

        else:

            raise ValueError(
                f"Unsupported trigger direction: "
                f"{trigger_direction}"
            )

    return {
        "metric_id": metric_id,
        "metric_role": metric_role,
        "trigger_direction": trigger_direction,
        "triggered": triggered,
        "value": value,
        "percentile": percentile,
        "reason": reason
    }

# ==========================================================
# Metric Builder
# ==========================================================

def build_metric_data(
    school_row,
    metric_id,
    trigger_direction,
    metric_role
):

    metric_id_normalised = (
        normalise_metric_id(metric_id)
    )

    # ==========================================================
    # Trend Metrics
    # ==========================================================

    if trigger_direction == "ADVERSE_TREND":

        current_col, previous_col = (
            ADVERSE_TREND_COLUMNS[metric_id]
        )

        return {
            "metric_id": metric_id,
            "metric_role": metric_role,
            "trigger_direction": trigger_direction,
            "value": None,
            "percentile": None,
            "current_change": school_row[current_col],
            "previous_change": school_row[previous_col]
        }

    if trigger_direction == "POSITIVE_TREND":
    
            current_col, previous_col = (
                POSITIVE_TREND_COLUMNS[metric_id]
            )
    
            return {
                "metric_id": metric_id,
                "metric_role": metric_role,
                "trigger_direction": trigger_direction,
                "value": None,
                "percentile": None,
                "current_change": school_row[current_col],
                "previous_change": school_row[previous_col]
            }

    # ==========================================================
    # Absolute Value Metrics
    # ==========================================================

    if metric_id in VALUE_COLUMNS:

        return {
            "metric_id": metric_id,
            "metric_role": metric_role,
            "trigger_direction": trigger_direction,
            "value": school_row[
                VALUE_COLUMNS[metric_id]
            ],
            "percentile": None,
            "current_change": None,
            "previous_change": None
        }

    # ==========================================================
    # Determine Metric Basis
    # ==========================================================

    basis = "by pupil"

    if trigger_direction == "DISPROPORTIONATE_SHARE":

        income_percentile_col = (
            f"{metric_id_normalised} (by income) (percentile)"
        )       

        expenditure_percentile_col = (
            f"{metric_id_normalised} (by expenditure) (percentile)"
        )

        # Income metric exists
        if income_percentile_col in school_row.index:

            return {
                "metric_id": metric_id,
                "metric_role": metric_role,
                "trigger_direction": trigger_direction,
                "value": school_row[
                    f"{metric_id_normalised} (by income)"
                ],
                "percentile": school_row[
                    income_percentile_col
                ],
                "current_change": None,
                "previous_change": None
            }

        # Expenditure metric exists
        if expenditure_percentile_col in school_row.index:

            return {
                "metric_id": metric_id,
                "metric_role": metric_role,
                "trigger_direction": trigger_direction,
                "value": school_row[
                    f"{metric_id_normalised} (by expenditure)"
                ],
                "percentile": school_row[
                    expenditure_percentile_col
                ],
                "current_change": None,
                "previous_change": None
            }

        raise KeyError(
            f"No by income or by expenditure columns found for {metric_id}"
        )

    # ==========================================================
    # Validation
    # ==========================================================

    value_col = (
        f"{metric_id_normalised} "
        f"({basis})"
    )

    percentile_col = (
        f"{metric_id_normalised} "
        f"({basis}) "
        f"(percentile)"
    )

    if value_col not in school_row.index:
        raise KeyError(
            f"Missing dataframe column: "
            f"{value_col}"
        )

    if percentile_col not in school_row.index:
        raise KeyError(
            f"Missing dataframe column: "
            f"{percentile_col}"
        )

    # ==========================================================
    # Standard Percentile-Based Metrics
    # ==========================================================

    return {
        "metric_id": metric_id,
        "metric_role": metric_role,
        "trigger_direction": trigger_direction,
        "value": school_row[value_col],
        "percentile": school_row[percentile_col],
        "current_change": None,
        "previous_change": None
    }

# ==========================================================
# Recommendation Builder
# ==========================================================

def build_recommendation_for_school(
    recommendation_definition,
    school_row
):

    return {
        "recommendation_id":
            recommendation_definition[
                "recommendation_id"
            ],
        "metrics": [
            build_metric_data(
                school_row=school_row,
                metric_id=metric["metric_id"],
                trigger_direction=metric[
                    "trigger_direction"
                ],
                metric_role=metric[
                    "metric_role"
                ]
            )
            for metric in recommendation_definition[
                "metrics"
            ]
        ]
    }


# ==========================================================
# Recommendation Evaluation
# ==========================================================

def evaluate_recommendation(
    recommendation
):

    metric_results = []

    for metric in recommendation["metrics"]:

        metric_results.append(

            evaluate_metric(
                metric_id=metric["metric_id"],
                metric_role=metric["metric_role"],
                trigger_direction=metric["trigger_direction"],
                value=metric["value"],
                percentile=metric["percentile"],
                current_change=metric["current_change"],
                previous_change=metric["previous_change"]
            )

        )

    primary_results = [
        r
        for r in metric_results
        if r["metric_role"]
        == "PRIMARY_TRIGGER"
    ]

    combined_results = [
        r
        for r in metric_results
        if r["metric_role"]
        == "COMBINED_CONDITION"
    ]

    primary_hits = sum(
        r["triggered"]
        for r in primary_results
    )

    combined_hits = sum(
        r["triggered"]
        for r in combined_results
    )

    primary_total = len(primary_results)
    combined_total = len(combined_results)

    primary_ratio = calculate_ratio(
        primary_hits,
        primary_total
    )

    combined_ratio = calculate_ratio(
        combined_hits,
        combined_total
    )

    recommendation_triggered = False

    if primary_total == 1 and combined_total > 0:

        recommendation_triggered = (
            primary_hits == 1
            and combined_ratio
            >= RECOMMENDATION_RATIO_THRESHOLD
        )

    elif primary_total > 1:

        recommendation_triggered = (
            primary_ratio
            >= RECOMMENDATION_RATIO_THRESHOLD_PRIMARY

            or

            (
                primary_hits >= 1
                and combined_ratio
                >= COMBINED_BOOSTER_RATIO_THRESHOLD
            )
        )

    elif primary_total == 1:

        recommendation_triggered = (
            primary_hits == 1
        )

    elif combined_total > 0:

        recommendation_triggered = (
            combined_ratio
            >= COMBINED_BOOSTER_RATIO_THRESHOLD
        )

    return {
        "recommendation_id":
            recommendation[
                "recommendation_id"
            ],
        "triggered":
            recommendation_triggered,
        "primary_hits":
            primary_hits,
        "primary_total":
            primary_total,
        "combined_hits":
            combined_hits,
        "combined_total":
            combined_total,
        "metric_results":
            metric_results
    }


####For testing

# ==========================================================
# Load Processed CFR Dataset
# ==========================================================

combined_df = pd.read_csv(
    "CFR_2025-26_All_Phases_Processed.csv"
)

print(
    f"Loaded {len(combined_df):,} schools"
)

with open(
    "output/stage2_results_sample.json",
    "r",
    encoding="utf-8"
) as f:

    recommendations = json.load(f)

print(
    f"Loaded {len(recommendations)} recommendations"
)


def convert_recommendation(json_rec):

    return {
        "recommendation_id":
            json_rec["recommendation_id"],
        "metrics": [
            {
                "metric_id":
                    metric["metric_id"],
                "metric_role":
                    metric["metric_role"],
                "trigger_direction":
                    metric["trigger_direction"]
            }
            for metric in json_rec["results"]
        ]
    }

def evaluate_recommendation_across_schools(
    recommendation_definition,
    combined_df
):

    triggered_matches = []
    decision_log = []

    for _, school_row in combined_df.iterrows():

        recommendation = (
            build_recommendation_for_school(
                recommendation_definition,
                school_row
            )
        )

        result = evaluate_recommendation(
            recommendation
        )

        urn = school_row["URN"]

        if result["triggered"]:
            fired_metrics = [
                f"{m['metric_id']} ({m['reason']})"
                for m in result["metric_results"]
                if m["triggered"]
            ]
            triggered_matches.append({
                "URN": urn,
                "triggered_metrics": "; ".join(fired_metrics)
            })

        decision_log.append({
            "urn": urn,
            "school_name": school_row.get(
                "School Name",
                None
            ),
            "recommendation_id":
                recommendation_definition[
                    "recommendation_id"
                ],
            "triggered":
                result["triggered"],
            "primary_hits":
                result["primary_hits"],
            "primary_total":
                result["primary_total"],
            "combined_hits":
                result["combined_hits"],
            "combined_total":
                result["combined_total"]
        })

    return {
        "recommendation_id":
            recommendation_definition[
                "recommendation_id"
            ],
        "triggered_matches":
            triggered_matches,
        "decision_log":
            decision_log
    }

# ==========================================================
# Execute Recommendations
# ==========================================================

print("\nRunning recommendations...\n")

all_results = []
all_matches = []

for json_rec in recommendations:

    recommendation_definition = (
        convert_recommendation(
            json_rec
        )
    )

    try:

        results = (
            evaluate_recommendation_across_schools(
                recommendation_definition,
                combined_df
            )
        )

        print(
            f"{results['recommendation_id']}: "
            f"{len(results['triggered_matches']):,} schools"
        )

        all_results.append({
            "recommendation_id":
                results["recommendation_id"],
            "triggered_schools":
                len(results["triggered_matches"])
        })

        for match in results["triggered_matches"]:

            all_matches.append({
                "URN": match["URN"],
                "recommendation_id":
                    results["recommendation_id"],
                "triggered_metrics":
                    match["triggered_metrics"]
            })

    except Exception as e:

        print(
            f"{recommendation_definition['recommendation_id']} FAILED"
        )

        print(
            f"Reason: {e}"
        )

print("\nSummary\n")

summary_df = pd.DataFrame(
    all_results
)

matches_df = pd.DataFrame(
    all_matches
)

matches_df.to_csv(
    "School_Recommendations.csv",
    index=False
)

print(
    f"\nCreated School_Recommendations.csv "
    f"with {len(matches_df):,} rows"
)

print(summary_df.sort_values(
    "recommendation_id"
))
