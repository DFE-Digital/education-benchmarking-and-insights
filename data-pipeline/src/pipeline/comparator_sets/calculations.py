import logging

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

from .config import *

logger = logging.getLogger(__name__)

BOUNDARY_TIE_TOLERANCE = 1e-12
SMALL_QUERY_THRESHOLD = 64
SPECIAL_BLOCK_SIZE = 256


def prepare_data(data: pd.DataFrame) -> pd.DataFrame:
    """
    Cleans and prepares the data for comparator set calculations.
    This is a standalone utility function.

    :param data: The raw input DataFrame.
    :return: A prepared DataFrame with missing values filled.
    """
    df = data.copy()

    # Map 'Unknown' boarding status
    df[ColumnNames.BOARDERS] = df[ColumnNames.BOARDERS].map(
        lambda x: "Not Boarding" if x == "Unknown" else x
    )

    # Identify all numeric columns that require median filling
    cols_to_fill = [
        ColumnNames.PUPILS,
        ColumnNames.FSM,
        ColumnNames.SEN,
        ColumnNames.GIFA,
        ColumnNames.AGE_SCORE,
    ] + ColumnNames.SEN_NEEDS

    for col in cols_to_fill:
        if col in df.columns:
            df[col] = df[col].fillna(df[col].median())

    return df.sort_index()


class ComparatorCalculator:
    """
    Encapsulates the logic for calculating comparator sets on prepared data.
    """

    def __init__(self, prepared_data: pd.DataFrame):
        """
        Initializes the calculator.

        :param prepared_data: A DataFrame that has already been cleaned
                              by the `prepare_data` function.
        """
        valid_rows = prepared_data[~prepared_data.index.isna()]
        self.prepared_data = valid_rows[
            ~valid_rows.index.duplicated(keep="first")
        ].copy()

    def _delta_range_ratio_squared(self, input_array: np.array) -> np.array:
        """
        Calculates the squared ratio of the absolute difference between
        all combinations in the input, divided by the range of the input.
        """
        with np.errstate(divide="ignore", invalid="ignore"):
            input_range = np.ptp(input_array)
            if input_range == 0:
                return np.zeros((len(input_array), len(input_array)))
            diff_matrix = np.abs(input_array[:, None] - input_array[None, :])
            ratio = diff_matrix / input_range
            return np.power(ratio, 2)

    def _compute_weighted_distance(
        self, group_data: pd.DataFrame, metrics: dict
    ) -> np.ndarray:
        """
        A generic function to compute the square root of the sum of
        weighted, squared-delta-range-ratio calculations.
        """
        distance_components = [
            weight * self._delta_range_ratio_squared(np.array(group_data[col]))
            for col, weight in metrics.items()
        ]
        return np.sqrt(sum(distance_components))

    def _compute_pupils_distance(
        self, phase: str, group_data: pd.DataFrame
    ) -> np.ndarray:
        """Computes pupil distance, delegating to special or standard logic."""
        if phase.lower() == "special":
            base_metrics = {
                ColumnNames.PUPILS: SPECIAL_PUPILS_WEIGHT,
                ColumnNames.FSM: SPECIAL_FSM_WEIGHT,
            }
            pupil_dist = self._compute_weighted_distance(group_data, base_metrics)
            sen_metrics = {col: 1.0 for col in ColumnNames.SEN_NEEDS}
            sen_dist = self._compute_weighted_distance(group_data, sen_metrics)
            return pupil_dist + sen_dist
        else:
            standard_metrics = {
                ColumnNames.PUPILS: PUPILS_WEIGHT,
                ColumnNames.FSM: FSM_WEIGHT,
                ColumnNames.SEN: SEN_WEIGHT,
            }
            return self._compute_weighted_distance(group_data, standard_metrics)

    def _compute_buildings_distance(self, group_data: pd.DataFrame) -> np.ndarray:
        """Computes the building distance metric."""
        metrics = {
            ColumnNames.GIFA: GIFA_WEIGHT,
            ColumnNames.AGE_SCORE: AGE_WEIGHT,
        }
        return self._compute_weighted_distance(group_data, metrics)

    def _rank_priority_urns(
        self,
        target_index: int,
        phase_arrays: dict,
        top_candidate_positions: np.ndarray,
    ) -> np.ndarray:
        """
        Orders up to FINAL_SET_SIZE URNs from the top candidate positions using
        the PFI, Boarding, Region, and fallback distance priority tiers.
        """
        phase_urns = phase_arrays[ColumnNames.URN]
        target_urn = phase_urns[target_index]
        target_pfi = phase_arrays[ColumnNames.PFI][target_index]
        target_boarding = phase_arrays[ColumnNames.BOARDERS][target_index]
        target_region = phase_arrays[ColumnNames.REGION][target_index]

        urns_by_distance = phase_urns[top_candidate_positions]

        # Track selected positions in urns_by_distance so each candidate is added once
        # across PFI, Boarding, Region, and fallback distance tiers.
        selected_mask = np.zeros(len(top_candidate_positions), dtype=bool)
        ordered_groups = [np.array([target_urn], dtype=phase_urns.dtype)]

        if pd.notna(target_pfi) and target_pfi:
            top_pfi = phase_arrays[ColumnNames.PFI][top_candidate_positions]
            pfi_mask = pd.notna(top_pfi) & np.asarray(top_pfi, dtype=bool)
            ordered_groups.append(urns_by_distance[pfi_mask])
            selected_mask |= pfi_mask

        if target_boarding == "Boarding":
            top_boarding = phase_arrays[ColumnNames.BOARDERS][top_candidate_positions]
            boarding_mask = (top_boarding == target_boarding) & ~selected_mask
            ordered_groups.append(urns_by_distance[boarding_mask])
            selected_mask |= boarding_mask

        top_regions = phase_arrays[ColumnNames.REGION][top_candidate_positions]
        region_mask = (top_regions == target_region) & ~selected_mask
        ordered_groups.append(urns_by_distance[region_mask])
        selected_mask |= region_mask

        remaining_mask = ~selected_mask
        ordered_groups.append(urns_by_distance[remaining_mask])

        return np.concatenate(ordered_groups)[:FINAL_SET_SIZE]

    def _select_top_urns(
        self,
        target_index: int,
        phase_arrays: dict,
        distances: np.ndarray,
        include_mask: np.ndarray,
    ) -> np.ndarray:
        """
        Determines the URNs of the most similar schools based on a
        hierarchy of criteria, ensuring each URN appears at most once.
        """
        phase_urns = phase_arrays[ColumnNames.URN]
        target_urn = phase_urns[target_index]

        valid_mask = (
            (np.arange(len(phase_urns)) != target_index)
            & (phase_urns != target_urn)
            & include_mask
        )
        valid_positions = np.flatnonzero(valid_mask)
        other_distances = distances[valid_positions]
        sorted_indices = np.argsort(other_distances, kind="stable")[:BASE_SET_SIZE]
        top_candidate_positions = valid_positions[sorted_indices]

        return self._rank_priority_urns(
            target_index, phase_arrays, top_candidate_positions
        )

    def _scale_metric_coordinates(
        self, group_data: pd.DataFrame, metrics: dict[str, float]
    ) -> np.ndarray:
        """
        Scales phase metric columns by sqrt(weight) / range over the full phase group
        so Euclidean distance equals _compute_weighted_distance.
        """
        coords = np.zeros((len(group_data), len(metrics)), dtype=np.float64)
        for col_idx, (col, weight) in enumerate(metrics.items()):
            values = np.asarray(group_data[col], dtype=np.float64)
            with np.errstate(divide="ignore", invalid="ignore"):
                input_range = np.ptp(values)
            if input_range != 0 and np.isfinite(input_range):
                coords[:, col_idx] = (
                    (values - np.min(values)) / input_range
                ) * np.sqrt(weight)
        return coords

    def _exact_euclidean_distances(
        self, target_coords: np.ndarray, cand_coords: np.ndarray
    ) -> np.ndarray:
        """Computes Euclidean distances between (B, D) targets and (M, D) candidates."""
        dist_sq = np.zeros((len(target_coords), len(cand_coords)), dtype=np.float64)
        for col_idx in range(target_coords.shape[1]):
            diff = target_coords[:, col_idx : col_idx + 1] - cand_coords[:, col_idx]
            dist_sq += diff * diff
        return np.sqrt(dist_sq)

    def _select_top_k_stable(
        self,
        distances_1d: np.ndarray,
        cand_positions: np.ndarray,
        target_pos: int,
        target_urn,
        phase_urns: np.ndarray,
    ) -> np.ndarray:
        """
        Returns up to BASE_SET_SIZE candidate positions sorted stably by
        (distance, phase_position), excluding the target school itself.
        """
        not_self = (cand_positions != target_pos) & (
            phase_urns[cand_positions] != target_urn
        )
        valid_pos = cand_positions[not_self]
        valid_dists = distances_1d[not_self]

        if len(valid_pos) == 0:
            return valid_pos

        if len(valid_pos) <= BASE_SET_SIZE:
            order = np.lexsort((valid_pos, valid_dists))
            return valid_pos[order]

        part_idx = np.argpartition(valid_dists, BASE_SET_SIZE - 1)
        d_kth = valid_dists[part_idx[BASE_SET_SIZE - 1]]
        tie_mask = valid_dists <= d_kth + BOUNDARY_TIE_TOLERANCE
        tied_pos = valid_pos[tie_mask]
        tied_dists = valid_dists[tie_mask]
        order = np.lexsort((tied_pos, tied_dists))[:BASE_SET_SIZE]
        return tied_pos[order]

    def _build_euclidean_sets(
        self,
        group: pd.DataFrame,
        metrics: dict[str, float],
        base_arrays: dict[str, np.ndarray],
        include_mask: np.ndarray,
        generate_mask: np.ndarray,
    ) -> list[np.ndarray]:
        """Builds comparator sets for Euclidean distance phases using cKDTree."""
        phase_urns = base_arrays[ColumnNames.URN]
        empty = np.array([], dtype=phase_urns.dtype)
        sets = [empty for _ in range(len(generate_mask))]

        target_positions = np.flatnonzero(generate_mask)
        cand_positions = np.flatnonzero(include_mask)
        if len(target_positions) == 0 or len(cand_positions) == 0:
            return sets

        coords = self._scale_metric_coordinates(group, metrics)
        if not np.any(coords):
            for target_pos in target_positions:
                target_urn = phase_urns[target_pos]
                not_self = (cand_positions != target_pos) & (
                    phase_urns[cand_positions] != target_urn
                )
                top_pos = cand_positions[not_self][:BASE_SET_SIZE]
                urns = self._rank_priority_urns(target_pos, base_arrays, top_pos)
                if len(urns) > 1:
                    sets[target_pos] = urns
            return sets

        cand_coords = coords[cand_positions]
        target_coords = coords[target_positions]

        if (
            len(target_positions) <= SMALL_QUERY_THRESHOLD
            or len(cand_positions) <= BASE_SET_SIZE + 2
        ):
            dists = self._exact_euclidean_distances(target_coords, cand_coords)
            for row_idx, target_pos in enumerate(target_positions):
                top_pos = self._select_top_k_stable(
                    dists[row_idx],
                    cand_positions,
                    target_pos,
                    phase_urns[target_pos],
                    phase_urns,
                )
                urns = self._rank_priority_urns(target_pos, base_arrays, top_pos)
                if len(urns) > 1:
                    sets[target_pos] = urns
            return sets

        tree = cKDTree(cand_coords)
        k_query = min(BASE_SET_SIZE + 2, len(cand_positions))
        dists, indices = tree.query(target_coords, k=k_query, workers=-1)
        dists = np.atleast_2d(dists)
        indices = np.atleast_2d(indices)

        for row_idx, target_pos in enumerate(target_positions):
            target_urn = phase_urns[target_pos]
            row_indices = indices[row_idx]
            row_dists = dists[row_idx]
            in_bounds = row_indices < len(cand_positions)
            row_pos = cand_positions[row_indices[in_bounds]]
            row_dists = row_dists[in_bounds]

            not_self = (row_pos != target_pos) & (phase_urns[row_pos] != target_urn)
            valid_pos = row_pos[not_self]
            valid_dists = row_dists[not_self]

            if len(valid_pos) <= BASE_SET_SIZE:
                order = np.lexsort((valid_pos, valid_dists))
                top_pos = valid_pos[order]
            elif (
                valid_dists[BASE_SET_SIZE]
                > valid_dists[BASE_SET_SIZE - 1] + BOUNDARY_TIE_TOLERANCE
            ):
                top_pos = valid_pos[:BASE_SET_SIZE]
                top_dists = valid_dists[:BASE_SET_SIZE]
                order = np.lexsort((top_pos, top_dists))
                top_pos = top_pos[order]
            else:
                radius = float(valid_dists[BASE_SET_SIZE - 1]) + BOUNDARY_TIE_TOLERANCE
                ball_idx = np.asarray(
                    tree.query_ball_point(target_coords[row_idx], r=radius),
                    dtype=int,
                )
                ball_pos = cand_positions[ball_idx]
                ball_dists = self._exact_euclidean_distances(
                    target_coords[row_idx : row_idx + 1], cand_coords[ball_idx]
                )[0]
                top_pos = self._select_top_k_stable(
                    ball_dists, ball_pos, target_pos, target_urn, phase_urns
                )

            urns = self._rank_priority_urns(target_pos, base_arrays, top_pos)
            if len(urns) > 1:
                sets[target_pos] = urns

        return sets

    def _build_special_pupil_sets(
        self,
        group: pd.DataFrame,
        base_arrays: dict[str, np.ndarray],
        include_mask: np.ndarray,
        generate_mask: np.ndarray,
        block_size: int = SPECIAL_BLOCK_SIZE,
    ) -> list[np.ndarray]:
        """
        Builds pupil comparator sets for Special schools using blocked distance
        evaluation of the composite pupil_dist + sen_dist metric.
        """
        phase_urns = base_arrays[ColumnNames.URN]
        empty = np.array([], dtype=phase_urns.dtype)
        sets = [empty for _ in range(len(generate_mask))]

        target_positions = np.flatnonzero(generate_mask)
        cand_positions = np.flatnonzero(include_mask)
        if len(target_positions) == 0 or len(cand_positions) == 0:
            return sets

        base_metrics = {
            ColumnNames.PUPILS: SPECIAL_PUPILS_WEIGHT,
            ColumnNames.FSM: SPECIAL_FSM_WEIGHT,
        }
        sen_metrics = {col: 1.0 for col in ColumnNames.SEN_NEEDS}

        base_coords = self._scale_metric_coordinates(group, base_metrics)
        sen_coords = self._scale_metric_coordinates(group, sen_metrics)
        base_cand = base_coords[cand_positions]
        sen_cand = sen_coords[cand_positions]

        for start in range(0, len(target_positions), block_size):
            block_targets = target_positions[start : start + block_size]
            block_dists = self._exact_euclidean_distances(
                base_coords[block_targets], base_cand
            ) + self._exact_euclidean_distances(sen_coords[block_targets], sen_cand)

            for row_idx, target_pos in enumerate(block_targets):
                top_pos = self._select_top_k_stable(
                    block_dists[row_idx],
                    cand_positions,
                    target_pos,
                    phase_urns[target_pos],
                    phase_urns,
                )
                urns = self._rank_priority_urns(target_pos, base_arrays, top_pos)
                if len(urns) > 1:
                    sets[target_pos] = urns

        return sets

    def _process_phase_group(self, phase: str, group: pd.DataFrame) -> pd.DataFrame:
        """
        Processes a single school phase group to generate all its comparator sets.
        """
        not_excluded = ~np.asarray(
            group[ColumnNames.PARTIAL_YEARS], dtype=bool
        ) & ~np.asarray(group[ColumnNames.DID_NOT_SUBMIT], dtype=bool)
        pupil_include_mask = not_excluded & np.asarray(
            group[ColumnNames.PUPIL_DATA], dtype=bool
        )
        building_include_mask = not_excluded & np.asarray(
            group[ColumnNames.BUILDING_DATA], dtype=bool
        )

        base_arrays = {
            ColumnNames.URN: np.array(group.index),
            ColumnNames.PFI: np.array(group[ColumnNames.PFI]),
            ColumnNames.BOARDERS: np.array(group[ColumnNames.BOARDERS]),
            ColumnNames.REGION: np.array(group[ColumnNames.REGION]),
        }

        pupil_generate_mask = np.asarray(group["_GeneratePupilSet"], dtype=bool)
        building_generate_mask = np.asarray(group["_GenerateBuildingSet"], dtype=bool)

        if phase.lower() == "special":
            pupil_sets = self._build_special_pupil_sets(
                group, base_arrays, pupil_include_mask, pupil_generate_mask
            )
        else:
            pupil_metrics = {
                ColumnNames.PUPILS: PUPILS_WEIGHT,
                ColumnNames.FSM: FSM_WEIGHT,
                ColumnNames.SEN: SEN_WEIGHT,
            }
            pupil_sets = self._build_euclidean_sets(
                group,
                pupil_metrics,
                base_arrays,
                pupil_include_mask,
                pupil_generate_mask,
            )

        building_metrics = {
            ColumnNames.GIFA: GIFA_WEIGHT,
            ColumnNames.AGE_SCORE: AGE_WEIGHT,
        }
        building_sets = self._build_euclidean_sets(
            group,
            building_metrics,
            base_arrays,
            building_include_mask,
            building_generate_mask,
        )

        return pd.DataFrame(
            {"Pupil": pupil_sets, "Building": building_sets}, index=group.index
        )

    def calculate_comparator_sets(self, target_urn: int | None = None) -> pd.DataFrame:
        """
        Orchestrates the derivation of comparator sets for all schools.
        """
        df = self.prepared_data
        if target_urn is not None:
            if target_urn not in df.index:
                return pd.DataFrame()
            target_phase = df.loc[target_urn, ColumnNames.PHASE]
            full_df = df[df[ColumnNames.PHASE] == target_phase].copy()
        else:
            full_df = df.copy()

        can_generate = (
            full_df[ColumnNames.FINANCIAL_DATA] & ~full_df[ColumnNames.DID_NOT_SUBMIT]
        )
        if target_urn is not None:
            can_generate = can_generate & (full_df.index == target_urn)

        full_df["_GeneratePupilSet"] = can_generate & full_df[ColumnNames.PUPIL_DATA]
        full_df["_GenerateBuildingSet"] = (
            full_df["_GeneratePupilSet"] & full_df[ColumnNames.BUILDING_DATA]
        )

        grouped = full_df.groupby(ColumnNames.PHASE)
        all_results = [
            self._process_phase_group(phase, group) for phase, group in grouped
        ]

        if not all_results:
            result_df = full_df.copy()
            result_df["Pupil"] = [[] for _ in range(len(full_df))]
            result_df["Building"] = [[] for _ in range(len(full_df))]
        else:
            final_sets = pd.concat(all_results)
            result_df = full_df.join(final_sets)

        result_df = result_df.drop(
            columns=["_GeneratePupilSet", "_GenerateBuildingSet"]
        )

        if target_urn is not None:
            return result_df.loc[[target_urn]]

        return result_df
