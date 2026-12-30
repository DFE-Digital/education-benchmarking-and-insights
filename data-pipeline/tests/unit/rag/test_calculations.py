import warnings
from unittest.mock import MagicMock, patch

import numpy as np
import pandas as pd
import pytest

from pipeline.config import rag_category_settings
from pipeline.rag.calculations import (
    CategoryColumnCache,
    calculate_category_statistics,
    calculate_percentile_rank,
    compute_rag_dataframe,
    find_area_close_comparators,
    find_pupil_close_comparators,
    get_positive_values_series,
    is_close,
    prepare_data_for_rag,
    process_single_urn,
)
from pipeline.rag.config import RAG_RESULT_COLUMNS


@patch("pipeline.rag.calculations.compute_category_rag_statistics")
def test_process_single_urn_propagates_exception_after_yield(
    mock_compute_category, target_school, sample_school_data
):
    expected_result = {"URN": 1, "RAG": "amber"}
    error = RuntimeError("RAG calculation failed")

    def failing_statistics(*args):
        yield expected_result
        raise error

    mock_compute_category.side_effect = failing_statistics
    results = process_single_urn(
        school_urn=1,
        target_school=target_school,
        processed_data=sample_school_data,
        comparators={"Pupil": [1, 2], "Building": [1, 2]},
        column_cache=MagicMock(),
    )

    assert next(results) == expected_result
    with pytest.raises(RuntimeError, match="RAG calculation failed") as exc_info:
        next(results)
    assert exc_info.value is error
    mock_compute_category.assert_called_once()


# --- Tests for Comparator Functions ---


def test_find_area_close_comparators_positive(target_school, sample_school_data):
    """Tests that a school within tolerance is correctly identified."""
    comparators = sample_school_data.drop(1)
    # School 2: Floor area 1050 (within 10% of 1000), Age 1985 (within 20 years of 1980)
    # School 4: Floor area 950 (within 10% of 1000), Age 1975 (within 20 years of 1980)
    expected = pd.Series([True, False, True, False], index=[2, 3, 4, 5])
    expected.rename_axis("URN", inplace=True)
    result = find_area_close_comparators(target_school, comparators)
    pd.testing.assert_series_equal(result, expected)


def test_find_area_close_comparators_negative(target_school, sample_school_data):
    """Tests that schools outside of tolerance are not identified."""
    comparators = sample_school_data.drop(1)
    # School 3: Floor area 1200 (>10% diff), Age 2010 (>20 years diff)
    # School 5: Floor area 800 (>10% diff), Age 1950 (>20 years diff)
    result = find_area_close_comparators(target_school, comparators)
    assert not result[3]
    assert not result[5]


def test_find_pupil_close_comparators_positive(target_school, sample_school_data):
    """Tests finding comparators with similar pupil demographics."""
    comparators = sample_school_data.drop(1)
    expected = pd.Series([True, True, False, False], index=[2, 3, 4, 5])
    expected.rename_axis("URN", inplace=True)
    result = find_pupil_close_comparators(target_school, comparators)
    pd.testing.assert_series_equal(result, expected)


def test_find_pupil_close_comparators_negative(target_school, sample_school_data):
    """Tests exclusion of schools with dissimilar pupil demographics."""
    comparators = sample_school_data.drop(1)
    # School 4: pupils 650 (>25% diff)
    # School 5: sen 0.15 (just outside 0.1 rtol of 0.1)
    result = find_pupil_close_comparators(target_school, comparators)
    assert not result[4]


# --- Tests for Calculation Logic ---


def test_calculate_percentile_rank():
    """Tests the percentile rank calculation."""
    data = np.array([10, 20, 30, 40, 50])
    assert calculate_percentile_rank(data, 35) == 60.0
    assert calculate_percentile_rank(data, 50) == 100.0
    assert calculate_percentile_rank(data, 5) == 0.0


def test_calculate_percentile_rank_empty_input():
    """Tests percentile rank with empty data, expecting 0."""
    assert calculate_percentile_rank(np.array([]), 100) == 0.0


def test_get_positive_values_series():
    """Tests filtering for positive values, always keeping the target URN."""
    data = pd.DataFrame({"Value": [-10, 0, 10, 20]}, index=[1, 2, 3, 4])
    result = get_positive_values_series(data, "Value", 2)  # URN 2 has a value of 0
    expected = pd.Series([0, 10, 20], index=[2, 3, 4], name="Value")
    pd.testing.assert_series_equal(result, expected)


def test_calculate_category_statistics_positive():
    """Tests a standard calculation for a single category."""
    category_data = pd.DataFrame(
        {"CategoryA_Sub1_Per Unit": [10, 20, 30, 40, 50]}, index=[1, 2, 3, 4, 5]
    )

    result = calculate_category_statistics(
        school_urn=1,
        category_name="CategoryA",
        subcategory_name="CategoryA_Sub1_Per Unit",
        category_data=category_data,
        ofsted_rating="Outstanding",
        rag_settings=rag_category_settings["Teaching and Teaching support staff"],
        similar_schools_count=12,
    )
    assert result["URN"] == 1
    assert result["Category"] == "CategoryA"
    assert result["SubCategory"] == "Sub1"
    assert result["Value"] == 10
    assert result["Median"] == 30.0
    assert np.isclose(result["PercentDiff"], -66.666666)
    assert result["Decile"] == 2
    assert result["Key"] == "outstanding_10"
    assert result["RAG"] == "amber"


def test_calculate_category_statistics_key_error():
    """Tests that a KeyError for a missing URN is handled gracefully (returns nothing)."""
    category_data = pd.DataFrame(
        {"CategoryA_Sub1_Per Unit": [10, 20, 30, 40, 50]}, index=[1, 2, 3, 4, 5]
    )

    # Expecting the function to raise KeyError because URN 99 is not in category_data
    with pytest.raises(KeyError):
        calculate_category_statistics(
            school_urn=99,
            category_name="CategoryA",
            subcategory_name="CategoryA_Sub1_Per Unit",
            category_data=category_data,
            ofsted_rating="Good",
            rag_settings=rag_category_settings["Teaching and Teaching support staff"],
            similar_schools_count=5,
        )


# --- Tests for Data Preparation ---


def test_prepare_data_for_rag(sample_school_data):
    """Tests data cleaning and preparation."""
    # Add NaN to test filling
    sample_school_data.loc[1, "Total Internal Floor Area"] = np.nan
    prepared_data = prepare_data_for_rag(sample_school_data)

    # Check that NaN is filled
    assert prepared_data.loc[1, "Total Internal Floor Area"] == 0.0
    # Check that extra column is dropped
    assert "Extra Column" not in prepared_data.columns
    # Check that per unit columns are kept
    assert "CategoryA_Sub1_Per Unit" in prepared_data.columns


# A small value to test boundaries just over/under the tolerance
EPSILON = 1e-9


@pytest.mark.parametrize(
    "a, b, rtol, atol, expected",
    [
        # --- Basic & Default Cases ---
        pytest.param(1.0, 1.0, 1e-9, 0.0, True, id="identity"),
        pytest.param(1.0, 1.0 + 1e-10, 1e-9, 0.0, True, id="default rtol: just within"),
        pytest.param(
            1.0, 1.0 + 1e-8, 1e-9, 0.0, False, id="default rtol: just outside"
        ),
        # --- Absolute Tolerance (atol) Boundaries ---
        pytest.param(100, 105, 0, 5.0, True, id="atol: on boundary"),
        pytest.param(
            100, 105.0 + EPSILON, 0, 5.0, False, id="atol: just over boundary"
        ),
        pytest.param(
            -100, -105.0 - EPSILON, 0, 5.0, False, id="atol: negative, just over"
        ),
        # --- Relative Tolerance (rtol) Boundaries ---
        pytest.param(100, 110, 0.1, 0, True, id="rtol: on boundary (10%)"),
        # For a=100, b=111.1, rtol=0.1, tolerance is 0.1 * 111.1 = 11.11. Difference is 11.1.
        pytest.param(100, 111.1, 0.1, 0, True, id="rtol: just within boundary"),
        pytest.param(100, 111.2, 0.1, 0, False, id="rtol: just over boundary"),
        # --- Interaction between rtol and atol ---
        pytest.param(50, 52, 0.01, 3.0, True, id="interaction: atol is dominant"),
        pytest.param(
            50, 54, 0.01, 3.0, False, id="interaction: atol dominant, outside"
        ),
        pytest.param(100, 102, 0.03, 1.0, True, id="interaction: rtol is dominant"),
        pytest.param(
            100, 104, 0.03, 1.0, False, id="interaction: rtol dominant, outside"
        ),
    ],
)
def test_is_close_scalar_logic(a, b, rtol, atol, expected):
    """Tests various scalar boundary conditions for the is_close function."""
    assert is_close(a, b, rtol=rtol, atol=atol) == expected


def test_is_close_vectorized():
    """Tests that is_close works correctly on NumPy arrays."""
    a = np.array([100, 100, -50, 200])
    b = np.array(
        [
            101.9,  # Within atol=2
            102.1,  # Outside atol=2
            -50.5 - EPSILON,  # Within rtol=0.01 (tol=0.505)
            220,  # Outside rtol=0.01 (tol=2.2)
        ]
    )
    expected = np.array([True, False, True, False])

    result = is_close(a, b, rtol=0.01, atol=2.0)

    np.testing.assert_array_equal(result, expected)


# --- Tests for Vectorised RAG Computation ---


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


def test_compute_rag_dataframe_matches_legacy_reference():
    processed_data, comparator_map = _build_parity_fixture()

    expected = _legacy_rag_reference(processed_data, comparator_map)
    actual = compute_rag_dataframe(processed_data, comparator_map)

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
def test_compute_rag_dataframe_single_target_urn_matches_legacy(target_urn: int):
    processed_data, comparator_map = _build_parity_fixture()

    expected = _legacy_rag_reference(
        processed_data, comparator_map, target_urn=target_urn
    )
    actual = compute_rag_dataframe(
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


def test_compute_rag_dataframe_empty_comparator_map():
    processed_data, _ = _build_parity_fixture()
    actual = compute_rag_dataframe(processed_data, {})

    assert actual.empty
    assert actual.index.name == "URN"
    assert list(actual.columns) == [c for c in RAG_RESULT_COLUMNS if c != "URN"]


def test_compute_rag_dataframe_handles_nan_ofsted_and_missing_partial_years():
    processed_data, comparator_map = _build_parity_fixture()
    df = processed_data.drop(columns=["Partial Years Present"]).copy()
    df.loc[103, "OfstedRating (name)"] = np.nan

    actual = compute_rag_dataframe(df, {103: comparator_map[103]})

    assert not actual.empty
    assert (actual["Key"] == "other").all()
