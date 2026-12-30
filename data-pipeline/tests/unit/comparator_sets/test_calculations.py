import numpy as np
import pandas as pd
import pytest

from pipeline.comparator_sets.calculations import ComparatorCalculator, prepare_data
from pipeline.comparator_sets.config import (
    AGE_WEIGHT,
    BASE_SET_SIZE,
    FINAL_SET_SIZE,
    FSM_WEIGHT,
    GIFA_WEIGHT,
    PUPILS_WEIGHT,
    SEN_WEIGHT,
    SPECIAL_FSM_WEIGHT,
    SPECIAL_PUPILS_WEIGHT,
    ColumnNames,
)

from .conftest import sample_data_length


class TestPrepareData:
    def test_prepare_data_fills_na(self):
        """Verify that NaN values in specified columns are filled with the median."""
        data = {
            ColumnNames.PUPILS: [100, 200, np.nan, 400],
            ColumnNames.FSM: [10, np.nan, 30, 40],
            ColumnNames.BOARDERS: ["Boarding", "Unknown", "Not Boarding", "Boarding"],
        }
        df = pd.DataFrame(data)
        prepared_df = prepare_data(df)

        assert prepared_df[ColumnNames.PUPILS].isnull().sum() == 0
        assert prepared_df[ColumnNames.FSM].isnull().sum() == 0
        # The median of [100, 200, 400] is 200
        pd.testing.assert_series_equal(
            prepared_df[ColumnNames.PUPILS],
            pd.Series([100.0, 200.0, 200.0, 400.0], name=ColumnNames.PUPILS),
            check_names=False,
        )

    def test_prepare_data_maps_unknown_boarders(self):
        """Ensure 'Unknown' boarder status is mapped to 'Not Boarding'."""
        df = pd.DataFrame(
            {ColumnNames.BOARDERS: ["Boarding", "Unknown", "Not Boarding"]}
        )
        prepared_df = prepare_data(df)
        expected = pd.Series(
            ["Boarding", "Not Boarding", "Not Boarding"], name=ColumnNames.BOARDERS
        )
        pd.testing.assert_series_equal(prepared_df[ColumnNames.BOARDERS], expected)


def _build_monotonic_school_df(
    urns: list[str],
    pfi: list[bool],
    boarders: list[str],
    regions: list[str],
    phase: str = "Primary",
) -> pd.DataFrame:
    """Builds a DataFrame where distance from index 0 increases strictly with row index."""
    count = len(urns)
    data = {
        ColumnNames.URN: urns,
        ColumnNames.PUPILS: [100 + i * 10 for i in range(count)],
        ColumnNames.FSM: [5.0 + i * 0.5 for i in range(count)],
        ColumnNames.SEN: [2.0 + i * 0.2 for i in range(count)],
        ColumnNames.BOARDERS: boarders,
        ColumnNames.PFI: pfi,
        ColumnNames.REGION: regions,
        ColumnNames.GIFA: [1000 + i * 50 for i in range(count)],
        ColumnNames.AGE_SCORE: [20 + i for i in range(count)],
        ColumnNames.PHASE: [phase] * count,
        ColumnNames.DID_NOT_SUBMIT: [False] * count,
        ColumnNames.PARTIAL_YEARS: [False] * count,
        ColumnNames.FINANCIAL_DATA: [True] * count,
        ColumnNames.PUPIL_DATA: [True] * count,
        ColumnNames.BUILDING_DATA: [True] * count,
    }
    for col in ColumnNames.SEN_NEEDS:
        data[col] = [1.0 + i * 0.1 for i in range(count)]

    return pd.DataFrame(data).set_index(ColumnNames.URN)


class TestComparatorCalculator:
    def test_calculate_all_sets_generation_logic(self, sample_data: pd.DataFrame):
        """
        Tests the logic that determines if pupil and building sets should be generated.
        """
        df = sample_data.copy()

        # URN1: Cannot generate any set
        df.loc["URN1", ColumnNames.FINANCIAL_DATA] = False
        # URN2: Can generate pupil, but not building
        df.loc["URN2", ColumnNames.BUILDING_DATA] = False
        # URN3: Cannot generate due to Did Not Submit
        df.loc["URN3", ColumnNames.DID_NOT_SUBMIT] = True

        calculator = ComparatorCalculator(prepare_data(df))
        results = calculator.calculate_comparator_sets()

        # URN3 did not submit (excluded from both pools), and URN2 lacks building data
        expected_pupil_size = min(FINAL_SET_SIZE, sample_data_length - 1)
        expected_building_size = min(FINAL_SET_SIZE, sample_data_length - 2)

        # Set for URN0 should include each valid peer once
        assert len(results.loc["URN0"]["Pupil"]) == expected_pupil_size
        assert len(results.loc["URN0"]["Building"]) == expected_building_size

        # URN1 has no financial data
        assert len(results.loc["URN1"]["Pupil"]) == 0
        assert len(results.loc["URN1"]["Building"]) == 0

        # URN2 has no building data, so building set is empty
        assert len(results.loc["URN2"]["Pupil"]) == expected_pupil_size
        assert len(results.loc["URN2"]["Building"]) == 0

        # URN3 did not submit
        assert len(results.loc["URN3"]["Pupil"]) == 0
        assert len(results.loc["URN3"]["Building"]) == 0

    def test_calculate_comparator_sets_with_target_urn(self, sample_data: pd.DataFrame):
        """
        Test that processing a single URN results in a correctly formed set,
        using its peers for comparison.
        """
        calculator = ComparatorCalculator(prepare_data(sample_data))
        # This will filter the dataframe inside the method to only contain URN5
        results = calculator.calculate_comparator_sets(target_urn="URN5")

        assert len(results) == 1
        assert results.index[0] == "URN5"
        assert len(results.iloc[0]["Pupil"]) == sample_data_length
        assert len(results.iloc[0]["Building"]) == sample_data_length

    # regression-test: bug comparator-set-duplicate-urns
    @pytest.mark.parametrize("phase", ["Primary", "Special"])
    def test_calculate_comparator_sets_deduplicates_overlapping_criteria_and_top_up(
        self, phase: str
    ):
        """
        Ensure schools matching multiple criteria (PFI, Boarding, Region) or
        outside the target region are added once in strict priority order.
        """
        urns = ["S0", "S1", "S2", "S3", "S4", "S5"]
        pfi = [True, False, False, True, False, True]
        boarders = [
            "Boarding",
            "Not Boarding",
            "Not Boarding",
            "Boarding",
            "Boarding",
            "Not Boarding",
        ]
        regions = ["North", "South", "North", "North", "North", "South"]
        df = prepare_data(
            _build_monotonic_school_df(urns, pfi, boarders, regions, phase)
        )

        results = ComparatorCalculator(df).calculate_comparator_sets(target_urn="S0")

        # Priority order: S0 (target), S3 & S5 (PFI), S4 (Boarding), S2 (Region), S1 (fallback)
        expected_order = np.array(["S0", "S3", "S5", "S4", "S2", "S1"])
        np.testing.assert_array_equal(results.loc["S0", "Pupil"], expected_order)
        np.testing.assert_array_equal(results.loc["S0", "Building"], expected_order)

    # regression-test: bug comparator-set-duplicate-urns
    def test_calculate_comparator_sets_fills_full_unique_set_when_priority_peers_overlap(
        self,
    ):
        """
        Ensure overlapping PFI/Boarding/Region matches do not consume duplicate
        slots and displace remaining candidates from reaching FINAL_SET_SIZE unique URNs.
        """
        total_schools = 40
        urns = [f"S{i}" for i in range(total_schools)]
        pfi = [True] * 13 + [False] * 27
        boarders = ["Boarding"] * 13 + ["Not Boarding"] * 27
        regions = ["North"] * 13 + ["South"] * 27
        df = prepare_data(_build_monotonic_school_df(urns, pfi, boarders, regions))

        results = ComparatorCalculator(df).calculate_comparator_sets(target_urn="S0")

        expected_urns = np.array([f"S{i}" for i in range(FINAL_SET_SIZE)])
        np.testing.assert_array_equal(results.loc["S0", "Pupil"], expected_urns)
        np.testing.assert_array_equal(results.loc["S0", "Building"], expected_urns)

    def test_calculate_comparator_sets_deduplicates_duplicate_index_urns(self):
        """
        Ensure duplicate URN rows in prepared_data are deduplicated in __init__
        without duplicating rows in the output or comparator sets.
        """
        urns = ["S0", "S1", "S1", "S2"]
        pfi = [True, True, True, False]
        boarders = ["Not Boarding"] * 4
        regions = ["North"] * 4
        df = prepare_data(_build_monotonic_school_df(urns, pfi, boarders, regions))

        results = ComparatorCalculator(df).calculate_comparator_sets()

        assert list(results.index) == ["S0", "S1", "S2"]
        np.testing.assert_array_equal(
            results.loc["S0", "Pupil"], np.array(["S0", "S1", "S2"])
        )

    def test_calculate_comparator_sets_handles_single_school_phase_with_no_peers(self):
        """
        Ensure a school with no valid peers receives empty comparator arrays.
        """
        df = prepare_data(
            _build_monotonic_school_df(["S0"], [True], ["Boarding"], ["North"])
        )

        results = ComparatorCalculator(df).calculate_comparator_sets()

        assert len(results.loc["S0", "Pupil"]) == 0
        assert len(results.loc["S0", "Building"]) == 0

    def test_calculate_comparator_sets_partitions_top_base_set_size_on_large_phase(
        self,
    ):
        """
        Ensure phases larger than BASE_SET_SIZE (60) include priority matches inside
        rank 60 while excluding priority matches beyond rank 60.
        """
        total_schools = 70
        urns = [f"S{i:02d}" for i in range(total_schools)]
        pfi = [i in (0, 50, 65) for i in range(total_schools)]
        boarders = ["Not Boarding"] * total_schools
        regions = ["North"] + ["South"] * (total_schools - 1)
        df = prepare_data(_build_monotonic_school_df(urns, pfi, boarders, regions))

        results = ComparatorCalculator(df).calculate_comparator_sets(target_urn="S00")

        expected_urns = np.array(["S00", "S50", *[f"S{i:02d}" for i in range(1, 29)]])
        np.testing.assert_array_equal(results.loc["S00", "Pupil"], expected_urns)
        np.testing.assert_array_equal(results.loc["S00", "Building"], expected_urns)

    def test_calculate_comparator_sets_preserves_stable_order_on_boundary_ties(self):
        """
        Ensure exact distance ties straddling rank BASE_SET_SIZE (60) break ties
        stably by index order rather than arbitrary partition order.
        """
        total_schools = 70
        urns = [f"S{i:02d}" for i in range(total_schools)]
        pfi = [False] * total_schools
        boarders = ["Not Boarding"] * total_schools
        regions = ["North"] + ["South"] * 57 + ["North"] * 12
        raw_df = _build_monotonic_school_df(urns, pfi, boarders, regions)

        # Make S58..S65 identical on all numeric metrics so they tie across rank 60
        tied_urns = [f"S{i:02d}" for i in range(58, 66)]
        numeric_cols = [
            ColumnNames.PUPILS,
            ColumnNames.FSM,
            ColumnNames.SEN,
            ColumnNames.GIFA,
            ColumnNames.AGE_SCORE,
            *ColumnNames.SEN_NEEDS,
        ]
        for col in numeric_cols:
            raw_df.loc[tied_urns, col] = raw_df.loc["S58", col]

        df = prepare_data(raw_df)
        results = ComparatorCalculator(df).calculate_comparator_sets(target_urn="S00")

        # Only S58, S59, S60 fall within the top-60 window and match North region
        expected_urns = np.array(
            ["S00", "S58", "S59", "S60", *[f"S{i:02d}" for i in range(1, 27)]]
        )
        np.testing.assert_array_equal(results.loc["S00", "Pupil"], expected_urns)
        np.testing.assert_array_equal(results.loc["S00", "Building"], expected_urns)


def _naive_delta_range_ratio_squared(input_array: np.ndarray) -> np.ndarray:
    """Computes full O(N^2) pairwise squared delta-range ratios."""
    input_range = np.ptp(input_array)
    if input_range == 0:
        return np.zeros((len(input_array), len(input_array)), dtype=np.float64)
    diff_matrix = np.abs(input_array[:, None] - input_array[None, :])
    return np.power(diff_matrix / input_range, 2)


def _naive_weighted_distance(
    group_data: pd.DataFrame, metrics: dict[str, float]
) -> np.ndarray:
    """Computes sqrt of sum of weighted pairwise squared delta-range ratios."""
    components = [
        weight
        * _naive_delta_range_ratio_squared(np.asarray(group_data[col], dtype=float))
        for col, weight in metrics.items()
    ]
    return np.sqrt(sum(components))


def _naive_select_top_urns(
    target_index: int,
    phase_arrays: dict[str, np.ndarray],
    distances: np.ndarray,
    include_mask: np.ndarray,
) -> np.ndarray:
    """Selects top BASE_SET_SIZE peers and ranks up to FINAL_SET_SIZE unique URNs."""
    phase_urns = phase_arrays[ColumnNames.URN]
    target_urn = phase_urns[target_index]
    target_pfi = phase_arrays[ColumnNames.PFI][target_index]
    target_boarding = phase_arrays[ColumnNames.BOARDERS][target_index]
    target_region = phase_arrays[ColumnNames.REGION][target_index]

    valid_positions = np.flatnonzero(
        (np.arange(len(phase_urns)) != target_index)
        & (phase_urns != target_urn)
        & include_mask
    )
    sorted_indices = np.argsort(distances[valid_positions], kind="stable")[
        :BASE_SET_SIZE
    ]
    top_pos = valid_positions[sorted_indices]
    urns_by_distance = phase_urns[top_pos]

    selected_mask = np.zeros(len(top_pos), dtype=bool)
    ordered_groups = [np.array([target_urn], dtype=phase_urns.dtype)]

    if pd.notna(target_pfi) and target_pfi:
        top_pfi = phase_arrays[ColumnNames.PFI][top_pos]
        pfi_mask = pd.notna(top_pfi) & np.asarray(top_pfi, dtype=bool)
        ordered_groups.append(urns_by_distance[pfi_mask])
        selected_mask |= pfi_mask

    if target_boarding == "Boarding":
        top_boarding = phase_arrays[ColumnNames.BOARDERS][top_pos]
        boarding_mask = (top_boarding == target_boarding) & ~selected_mask
        ordered_groups.append(urns_by_distance[boarding_mask])
        selected_mask |= boarding_mask

    top_regions = phase_arrays[ColumnNames.REGION][top_pos]
    region_mask = (top_regions == target_region) & ~selected_mask
    ordered_groups.append(urns_by_distance[region_mask])
    selected_mask |= region_mask

    ordered_groups.append(urns_by_distance[~selected_mask])
    return np.concatenate(ordered_groups)[:FINAL_SET_SIZE]


def _naive_reference_sets(df: pd.DataFrame) -> pd.DataFrame:
    """Naive O(N^2) reference implementation for golden parity tests."""
    work = df.copy()
    can_gen = work[ColumnNames.FINANCIAL_DATA] & ~work[ColumnNames.DID_NOT_SUBMIT]
    work["_GenPupil"] = can_gen & work[ColumnNames.PUPIL_DATA]
    work["_GenBuilding"] = work["_GenPupil"] & work[ColumnNames.BUILDING_DATA]

    frames = []
    for phase, group in work.groupby(ColumnNames.PHASE):
        if phase.lower() == "special":
            pupil_dists = _naive_weighted_distance(
                group,
                {
                    ColumnNames.PUPILS: SPECIAL_PUPILS_WEIGHT,
                    ColumnNames.FSM: SPECIAL_FSM_WEIGHT,
                },
            ) + _naive_weighted_distance(
                group, {col: 1.0 for col in ColumnNames.SEN_NEEDS}
            )
        else:
            pupil_dists = _naive_weighted_distance(
                group,
                {
                    ColumnNames.PUPILS: PUPILS_WEIGHT,
                    ColumnNames.FSM: FSM_WEIGHT,
                    ColumnNames.SEN: SEN_WEIGHT,
                },
            )
        building_dists = _naive_weighted_distance(
            group,
            {
                ColumnNames.GIFA: GIFA_WEIGHT,
                ColumnNames.AGE_SCORE: AGE_WEIGHT,
            },
        )

        not_excluded = ~np.asarray(
            group[ColumnNames.PARTIAL_YEARS], dtype=bool
        ) & ~np.asarray(group[ColumnNames.DID_NOT_SUBMIT], dtype=bool)
        pupil_inc = not_excluded & np.asarray(group[ColumnNames.PUPIL_DATA], dtype=bool)
        building_inc = not_excluded & np.asarray(
            group[ColumnNames.BUILDING_DATA], dtype=bool
        )
        base_arrays = {
            ColumnNames.URN: np.array(group.index),
            ColumnNames.PFI: np.array(group[ColumnNames.PFI]),
            ColumnNames.BOARDERS: np.array(group[ColumnNames.BOARDERS]),
            ColumnNames.REGION: np.array(group[ColumnNames.REGION]),
        }
        empty = np.array([], dtype=base_arrays[ColumnNames.URN].dtype)
        pupil_sets = [empty for _ in range(len(group))]
        building_sets = [empty for _ in range(len(group))]
        for i in np.flatnonzero(np.asarray(group["_GenPupil"], dtype=bool)):
            urns = _naive_select_top_urns(i, base_arrays, pupil_dists[i], pupil_inc)
            if len(urns) > 1:
                pupil_sets[i] = urns
        for i in np.flatnonzero(np.asarray(group["_GenBuilding"], dtype=bool)):
            urns = _naive_select_top_urns(
                i, base_arrays, building_dists[i], building_inc
            )
            if len(urns) > 1:
                building_sets[i] = urns
        frames.append(
            pd.DataFrame(
                {"Pupil": pupil_sets, "Building": building_sets}, index=group.index
            )
        )
    return pd.concat(frames)


def _build_large_parity_df(n: int, phase: str, seed: int) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    urns = [f"{phase[:3].upper()}{i:04d}" for i in range(n)]
    data = {
        ColumnNames.URN: urns,
        ColumnNames.PUPILS: rng.integers(50, 1200, n).astype(float),
        ColumnNames.FSM: rng.uniform(0.0, 60.0, n),
        ColumnNames.SEN: rng.uniform(0.0, 35.0, n),
        ColumnNames.BOARDERS: rng.choice(
            ["Boarding", "Not Boarding", "Unknown"], n, p=[0.1, 0.85, 0.05]
        ),
        ColumnNames.PFI: rng.choice([True, False], n, p=[0.15, 0.85]),
        ColumnNames.REGION: rng.choice(["North", "South", "East", "West"], n),
        ColumnNames.GIFA: rng.uniform(500.0, 8000.0, n),
        ColumnNames.AGE_SCORE: rng.uniform(1920.0, 2022.0, n),
        ColumnNames.PHASE: [phase] * n,
        ColumnNames.DID_NOT_SUBMIT: rng.choice([True, False], n, p=[0.05, 0.95]),
        ColumnNames.PARTIAL_YEARS: rng.choice([True, False], n, p=[0.05, 0.95]),
        ColumnNames.FINANCIAL_DATA: rng.choice([True, False], n, p=[0.95, 0.05]),
        ColumnNames.PUPIL_DATA: rng.choice([True, False], n, p=[0.95, 0.05]),
        ColumnNames.BUILDING_DATA: rng.choice([True, False], n, p=[0.9, 0.1]),
    }
    for col in ColumnNames.SEN_NEEDS:
        data[col] = rng.uniform(0.0, 20.0, n)

    df = pd.DataFrame(data).set_index(ColumnNames.URN)

    # Inject duplicate metric rows so exact distance ties occur both inside top-60 and at boundary
    tie_cols = [
        ColumnNames.PUPILS,
        ColumnNames.FSM,
        ColumnNames.SEN,
        ColumnNames.GIFA,
        ColumnNames.AGE_SCORE,
        *ColumnNames.SEN_NEEDS,
    ]
    for idx in range(55, 70):
        df.loc[urns[idx], tie_cols] = df.loc[urns[55], tie_cols]
    for idx in range(5, 10):
        df.loc[urns[idx], tie_cols] = df.loc[urns[5], tie_cols]

    return df


class TestComparatorGoldenParity:
    @pytest.mark.parametrize(
        "phase,n,seed", [("Primary", 200, 11), ("Special", 120, 22)]
    )
    def test_fast_comparator_sets_match_naive_reference(
        self, phase: str, n: int, seed: int
    ):
        raw_df = _build_large_parity_df(n=n, phase=phase, seed=seed)
        prepared = prepare_data(raw_df)
        calculator = ComparatorCalculator(prepared)

        actual = calculator.calculate_comparator_sets()
        expected = _naive_reference_sets(calculator.prepared_data)

        for urn in actual.index:
            np.testing.assert_array_equal(
                actual.loc[urn, "Pupil"], expected.loc[urn, "Pupil"]
            )
            np.testing.assert_array_equal(
                actual.loc[urn, "Building"], expected.loc[urn, "Building"]
            )

    @pytest.mark.parametrize(
        "constant_all", [False, True], ids=["one_constant_col", "all_constant_cols"]
    )
    def test_zero_range_constant_columns_match_naive(self, constant_all: bool):
        raw_df = _build_large_parity_df(n=90, phase="Primary", seed=33)
        raw_df[ColumnNames.SEN] = 5.0
        if constant_all:
            for col in (
                ColumnNames.PUPILS,
                ColumnNames.FSM,
                ColumnNames.GIFA,
                ColumnNames.AGE_SCORE,
            ):
                raw_df[col] = 10.0

        prepared = prepare_data(raw_df)
        calculator = ComparatorCalculator(prepared)
        actual = calculator.calculate_comparator_sets()
        expected = _naive_reference_sets(calculator.prepared_data)

        for urn in actual.index:
            np.testing.assert_array_equal(
                actual.loc[urn, "Pupil"], expected.loc[urn, "Pupil"]
            )
            np.testing.assert_array_equal(
                actual.loc[urn, "Building"], expected.loc[urn, "Building"]
            )

    @pytest.mark.parametrize(
        "phase,n,seed", [("Primary", 180, 44), ("Special", 100, 55)]
    )
    def test_single_target_urn_matches_full_run(self, phase: str, n: int, seed: int):
        raw_df = _build_large_parity_df(n=n, phase=phase, seed=seed)
        prepared = prepare_data(raw_df)
        calculator = ComparatorCalculator(prepared)

        full_results = calculator.calculate_comparator_sets()
        eligible = full_results[full_results["Pupil"].map(len) > 0].index[0]

        single_result = calculator.calculate_comparator_sets(target_urn=eligible)
        assert list(single_result.index) == [eligible]
        np.testing.assert_array_equal(
            single_result.loc[eligible, "Pupil"], full_results.loc[eligible, "Pupil"]
        )
        np.testing.assert_array_equal(
            single_result.loc[eligible, "Building"],
            full_results.loc[eligible, "Building"],
        )
