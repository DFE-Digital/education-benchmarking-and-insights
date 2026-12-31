import numpy as np
import pandas as pd
import pytest

from pipeline.config import rag_category_settings
from pipeline.rag.calculations import (
    _compute_similar_school_counts,
    compute_rag_dataframe,
    is_close,
    prepare_data_for_rag,
)
from pipeline.rag.config import (
    BUILDING_AGE_YEAR_TOLERANCE,
    FLOOR_AREA_PERCENTAGE_TOLERANCE,
    FSM_PERCENTAGE_TOLERANCE,
    MAX_DECILE_INDEX,
    PERCENTILE_TO_DECILE_DIVISOR,
    PUPIL_COUNT_PERCENTAGE_TOLERANCE,
    RAG_RESULT_COLUMNS,
    SEN_PERCENTAGE_TOLERANCE,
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


def _scalar_rag_reference(
    processed_data: pd.DataFrame,
    comparator_map: dict,
    target_urn: int | None = None,
) -> pd.DataFrame:
    """Self-contained per-URN scalar reference implementation of the RAG spec."""
    empty_rag_df = pd.DataFrame(columns=RAG_RESULT_COLUMNS).set_index("URN")
    rag_data = prepare_data_for_rag(processed_data)

    if target_urn is not None:
        if target_urn not in rag_data.index:
            return empty_rag_df
        urns = [target_urn]
    else:
        urns = list(comparator_map.keys())

    per_unit_cols = [
        col
        for col in rag_data.columns
        if isinstance(col, str) and col.endswith("_Per Unit")
    ]

    rows = []
    for urn in urns:
        if urn not in rag_data.index:
            continue
        target_school = rag_data.loc[urn]
        if target_school.get("Partial Years Present", False):
            continue

        comparators = comparator_map.get(urn, {})
        ofsted_rating = target_school["OfstedRating (name)"]
        is_outstanding = (
            isinstance(ofsted_rating, str) and ofsted_rating.lower() == "outstanding"
        )

        for category_name, rag_settings in rag_category_settings.items():
            set_urns = (
                comparators.get("Pupil", [])
                if rag_settings["type"] == "Pupil"
                else comparators.get("Building", [])
            )
            if set_urns is None or len(set_urns) == 0:
                continue

            comparator_set = rag_data[rag_data.index.isin(set_urns)]
            if urn not in comparator_set.index:
                continue

            if rag_settings["type"] == "Building":
                similar_mask = is_close(
                    comparator_set["Total Internal Floor Area"],
                    target_school["Total Internal Floor Area"],
                    rtol=FLOOR_AREA_PERCENTAGE_TOLERANCE,
                ) & is_close(
                    comparator_set["Age Average Score"],
                    target_school["Age Average Score"],
                    atol=BUILDING_AGE_YEAR_TOLERANCE,
                )
            else:
                similar_mask = (
                    is_close(
                        comparator_set["Number of pupils"],
                        target_school["Number of pupils"],
                        rtol=PUPIL_COUNT_PERCENTAGE_TOLERANCE,
                    )
                    & is_close(
                        comparator_set["Percentage Free school meals"],
                        target_school["Percentage Free school meals"],
                        rtol=FSM_PERCENTAGE_TOLERANCE,
                    )
                    & is_close(
                        comparator_set["Percentage SEN"],
                        target_school["Percentage SEN"],
                        rtol=SEN_PERCENTAGE_TOLERANCE,
                    )
                )

            similar_schools_count = int(similar_mask.sum())
            rating_key = "outstanding" if is_outstanding else "other"
            if similar_schools_count > 10:
                rating_key += "_10"

            subcategories = [
                col for col in per_unit_cols if col.startswith(category_name)
            ]
            for subcategory_name in subcategories:
                pos_mask = (comparator_set[subcategory_name] > 0) | (
                    comparator_set.index == urn
                )
                category_series = comparator_set.loc[pos_mask, subcategory_name]
                school_value = category_series.loc[urn]

                sorted_vals = np.sort(category_series.values, kind="stable")
                rank = np.searchsorted(sorted_vals, school_value, side="right")
                percentile_score = (rank / len(category_series.values)) * 100
                decile = int(percentile_score / PERCENTILE_TO_DECILE_DIVISOR)
                median_value = np.median(category_series)
                median_difference = school_value - median_value

                percent_difference = 0.0
                if median_value and np.isfinite(median_value):
                    percent_difference = (median_difference / median_value) * 100

                rows.append(
                    {
                        "URN": urn,
                        "Category": category_name,
                        "SubCategory": subcategory_name.split("_")[1],
                        "Value": school_value,
                        "Median": median_value,
                        "DiffMedian": median_difference,
                        "Key": rating_key,
                        "PercentDiff": percent_difference,
                        "Percentile": percentile_score,
                        "Decile": decile,
                        "RAG": rag_settings[rating_key][min(decile, MAX_DECILE_INDEX)],
                    }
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


def test_compute_rag_dataframe_matches_reference():
    processed_data, comparator_map = _build_parity_fixture()

    expected = _scalar_rag_reference(processed_data, comparator_map)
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
def test_compute_rag_dataframe_single_target_urn_matches_reference(target_urn: int):
    processed_data, comparator_map = _build_parity_fixture()

    expected = _scalar_rag_reference(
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


def test_compute_rag_dataframe_exact_metrics():
    """Verify exact statistical outputs and RAG lookup on a controlled 5-school set."""
    urns = [1, 2, 3, 4, 5]
    df = pd.DataFrame(
        {
            "URN": urns,
            "Total Internal Floor Area": [1000.0] * 5,
            "Age Average Score": [1990.0] * 5,
            "OfstedRating (name)": ["Outstanding"] + ["Good"] * 4,
            "Percentage SEN": [10.0] * 5,
            "Percentage Free school meals": [20.0] * 5,
            "Number of pupils": [500.0] * 5,
            "Teaching and Teaching support staff_Teaching staff_Per Unit": [
                10.0,
                20.0,
                30.0,
                40.0,
                50.0,
            ],
        }
    ).set_index("URN")
    comparator_map = {1: {"Pupil": urns}}

    actual = compute_rag_dataframe(df, comparator_map, target_urn=1)

    assert len(actual) == 1
    row = actual.iloc[0]
    assert row["Category"] == "Teaching and Teaching support staff"
    assert row["SubCategory"] == "Teaching staff"
    assert row["Value"] == 10.0
    assert row["Median"] == 30.0
    assert row["DiffMedian"] == -20.0
    assert row["PercentDiff"] == pytest.approx(-20.0 / 30.0 * 100.0)
    assert row["Percentile"] == 20.0
    assert row["Decile"] == 2
    assert row["Key"] == "outstanding"
    assert row["RAG"] == "amber"


def test_compute_rag_dataframe_keeps_target_zero_and_excludes_non_positive_comparators():
    """Target zero is retained while non-positive comparator peers are excluded."""
    urns = [1, 2, 3, 4, 5]
    df = pd.DataFrame(
        {
            "URN": urns,
            "Total Internal Floor Area": [1000.0] * 5,
            "Age Average Score": [1990.0] * 5,
            "OfstedRating (name)": ["Good"] * 5,
            "Percentage SEN": [10.0] * 5,
            "Percentage Free school meals": [20.0] * 5,
            "Number of pupils": [500.0] * 5,
            "Teaching and Teaching support staff_Teaching staff_Per Unit": [
                0.0,
                -10.0,
                0.0,
                10.0,
                20.0,
            ],
        }
    ).set_index("URN")
    comparator_map = {1: {"Pupil": urns}}

    actual = compute_rag_dataframe(df, comparator_map, target_urn=1)

    assert len(actual) == 1
    row = actual.iloc[0]
    assert row["Value"] == 0.0
    assert row["Median"] == 10.0
    assert row["Percentile"] == pytest.approx(100.0 / 3.0)


def test_compute_similar_school_counts_building_and_pupil_tolerances(
    sample_school_data,
):
    """Verify building and pupil closeness tolerances and grouped summation."""
    target_pos = np.zeros(4, dtype=np.int64)
    comp_pos = np.array([1, 2, 3, 4], dtype=np.int64)
    per_comp_urns = pd.Series([2, 3, 4, 5])
    grouped_urns = pd.Series([1, 1, 1, 1])

    # Building: schools 2 (1050, 1985) and 4 (950, 1975) are close to school 1 (1000, 1980);
    # schools 3 (1200, 2010) and 5 (800, 1950) are outside tolerance.
    building_per_comp = _compute_similar_school_counts(
        target_pos, comp_pos, per_comp_urns, sample_school_data, "Building"
    )
    assert building_per_comp.to_dict() == {2: 1, 3: 0, 4: 1, 5: 0}
    building_total = _compute_similar_school_counts(
        target_pos, comp_pos, grouped_urns, sample_school_data, "Building"
    )
    assert building_total.loc[1] == 2

    # Pupil: schools 2 and 3 are close to school 1;
    # school 4 (pupils 650 >25% diff) and school 5 (sen 0.15 >10% diff) are excluded.
    pupil_per_comp = _compute_similar_school_counts(
        target_pos, comp_pos, per_comp_urns, sample_school_data, "Pupil"
    )
    assert pupil_per_comp.to_dict() == {2: 1, 3: 1, 4: 0, 5: 0}
    pupil_total = _compute_similar_school_counts(
        target_pos, comp_pos, grouped_urns, sample_school_data, "Pupil"
    )
    assert pupil_total.loc[1] == 2
