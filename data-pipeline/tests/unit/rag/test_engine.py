import warnings

import numpy as np
import pandas as pd
import pytest

from pipeline.rag.calculations import CategoryColumnCache, process_single_urn
from pipeline.rag.config import RAG_RESULT_COLUMNS
from pipeline.rag.engine import _run_rag_computation_engine


def _legacy_rag_reference(
    processed_data: pd.DataFrame,
    comparator_map: dict,
    target_urn: int | None = None,
) -> pd.DataFrame:
    """Reference implementation using the original per-URN generator loop."""
    empty_rag_df = pd.DataFrame(columns=RAG_RESULT_COLUMNS).set_index("URN")
    column_cache = CategoryColumnCache(processed_data.columns)

    if target_urn is not None:
        if target_urn not in processed_data.index:
            return empty_rag_df
        urns = [target_urn]
    else:
        urns = list(comparator_map.keys())

    rows = []
    with warnings.catch_warnings(), np.errstate(invalid="ignore"):
        warnings.simplefilter("ignore", category=RuntimeWarning)
        for urn in urns:
            if urn not in processed_data.index:
                continue
            target_school = processed_data.loc[urn]
            comparators = comparator_map.get(urn, {})
            rows.extend(
                process_single_urn(
                    urn, target_school, processed_data, comparators, column_cache
                )
            )

    return pd.DataFrame(rows).set_index("URN") if rows else empty_rag_df


def _build_parity_fixture():
    """Build a multi-school dataset exercising RAG boundary and edge conditions."""
    urns = list(range(101, 117))
    n = len(urns)

    ofsted = ["Good"] * n
    ofsted[0] = "Outstanding"
    ofsted[1] = "Outstanding"
    ofsted[2] = ""

    partial_years = [False] * n
    partial_years[13] = True

    # Schools 101..112 are close on pupil and building metrics; 113..116 are far
    pupils = [500.0] * 12 + [1200.0] * 4
    fsm = [20.0] * 12 + [60.0] * 4
    sen = [10.0] * 12 + [40.0] * 4
    floor_area = [1000.0] * 12 + [3000.0] * 4
    age_score = [1990.0] * 12 + [1900.0] * 4

    teaching = [float(100 + i * 10) for i in range(n)]
    teaching[3] = 0.0  # Target has 0 value
    teaching[4] = -5.0  # Negative comparator value excluded
    teaching[5] = 0.0  # Zero comparator value excluded

    supply = [float(50 + i * 5) for i in range(n)]
    premises = [float(200 + i * 20) for i in range(n)]
    energy = [0.0] * n  # Causes Median == 0 -> PercentDiff == 0.0
    energy[2] = 0.0

    data = {
        "URN": urns,
        "Total Internal Floor Area": floor_area,
        "Age Average Score": age_score,
        "OfstedRating (name)": ofsted,
        "Percentage SEN": sen,
        "Percentage Free school meals": fsm,
        "Number of pupils": pupils,
        "Partial Years Present": partial_years,
        "Teaching and Teaching support staff_Teaching staff_Per Unit": teaching,
        "Teaching and Teaching support staff_Supply teaching staff_Per Unit": supply,
        "Premises staff and services_Premises staff_Per Unit": premises,
        "Utilities_Energy_Per Unit": energy,
        "Unused Extra Column": ["x"] * n,
    }
    df = pd.DataFrame(data).set_index("URN")

    comparator_map = {
        # 12 close peers -> similar_schools_count == 12 (> 10 -> outstanding_10)
        101: {
            "Pupil": np.array(list(range(101, 113)) + [101, 9999]),  # dup + unknown
            "Building": np.array(list(range(101, 113))),
        },
        # 10 peers -> similar_schools_count == 10 (<= 10 -> outstanding)
        102: {
            "Pupil": list(range(101, 111)),
            "Building": list(range(101, 111)),
        },
        # Empty Ofsted string -> other / other_10; all energy == 0 -> Median == 0
        103: {
            "Pupil": [103, 104, 105, 106],
            "Building": [103, 104, 105, 106],
        },
        # Target 104 has value 0 kept via is_self; 105 has negative value excluded
        104: {
            "Pupil": [101, 102, 104, 105, 106],
            "Building": [101, 102, 104, 105, 106],
        },
        # Max value -> Percentile == 100.0 -> Decile == 10 (RAG capped at index 9)
        116: {
            "Pupil": list(range(101, 117)),
            "Building": list(range(101, 117)),
        },
        # Partial Years Present == True -> skipped
        114: {
            "Pupil": [114, 101, 102],
            "Building": [114, 101, 102],
        },
        # Empty Building set, valid Pupil set
        107: {
            "Pupil": [107, 108, 109],
            "Building": np.array([], dtype=np.int64),
        },
        # Target missing from its own comparator set -> skipped with warning
        108: {
            "Pupil": [101, 102],
            "Building": [101, 102],
        },
    }
    return df, comparator_map


def _normalise_rag_frame(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.reset_index()
        .sort_values(["URN", "Category", "SubCategory"])
        .reset_index(drop=True)
    )


def test_run_rag_computation_engine_matches_legacy_reference():
    processed_data, comparator_map = _build_parity_fixture()

    expected = _legacy_rag_reference(processed_data, comparator_map)
    actual = _run_rag_computation_engine(processed_data, comparator_map)

    assert list(actual.columns) == list(expected.columns)
    assert actual.index.name == "URN"
    assert pd.api.types.is_integer_dtype(actual["Decile"])

    pd.testing.assert_frame_equal(
        _normalise_rag_frame(actual),
        _normalise_rag_frame(expected),
        check_dtype=False,
        rtol=1e-12,
        atol=1e-12,
    )


@pytest.mark.parametrize("target_urn", [101, 103, 107, 114, 116, 999999])
def test_run_rag_computation_engine_single_target_urn_matches_legacy(target_urn: int):
    processed_data, comparator_map = _build_parity_fixture()

    expected = _legacy_rag_reference(
        processed_data, comparator_map, target_urn=target_urn
    )
    actual = _run_rag_computation_engine(
        processed_data, comparator_map, target_urn=target_urn
    )

    assert list(actual.columns) == list(expected.columns)
    assert actual.index.name == "URN"
    pd.testing.assert_frame_equal(
        _normalise_rag_frame(actual),
        _normalise_rag_frame(expected),
        check_dtype=False,
        rtol=1e-12,
        atol=1e-12,
    )


def test_run_rag_computation_engine_empty_comparator_map():
    processed_data, _ = _build_parity_fixture()
    actual = _run_rag_computation_engine(processed_data, {})

    assert actual.empty
    assert actual.index.name == "URN"
    assert list(actual.columns) == [c for c in RAG_RESULT_COLUMNS if c != "URN"]


def test_run_rag_computation_engine_handles_nan_ofsted_and_missing_partial_years():
    processed_data, comparator_map = _build_parity_fixture()
    df = processed_data.drop(columns=["Partial Years Present"]).copy()
    df.loc[103, "OfstedRating (name)"] = np.nan

    actual = _run_rag_computation_engine(df, {103: comparator_map[103]})

    assert not actual.empty
    assert (actual["Key"] == "other").all()
