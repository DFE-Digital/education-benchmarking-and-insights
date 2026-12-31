from typing import Any, Dict, Optional, Union

import numpy as np
import pandas as pd

from pipeline.config import rag_category_settings
from pipeline.utils.log import setup_logger

from .config import (
    BASE_COLUMNS,
    BUILDING_AGE_YEAR_TOLERANCE,
    FLOOR_AREA_PERCENTAGE_TOLERANCE,
    FSM_PERCENTAGE_TOLERANCE,
    MAX_DECILE_INDEX,
    PERCENTILE_TO_DECILE_DIVISOR,
    PUPIL_COUNT_PERCENTAGE_TOLERANCE,
    RAG_RESULT_COLUMNS,
    SEN_PERCENTAGE_TOLERANCE,
)

logger = setup_logger(__name__)


def is_close(
    a: Union[np.ndarray, float],
    b: Union[np.ndarray, float],
    rtol: float = 1e-9,
    atol: float = 0.0,
) -> np.ndarray:
    """A vectorized equivalent of math.isclose."""
    relative_component = rtol * np.maximum(np.abs(a), np.abs(b))
    tolerance = np.maximum(relative_component, atol)
    return np.abs(a - b) <= tolerance


def prepare_data_for_rag(data: pd.DataFrame) -> pd.DataFrame:
    """Prepares and cleans data for RAG calculations."""
    required_cols_mask = (
        data.columns.isin(BASE_COLUMNS)
        | data.columns.str.endswith("_Per Unit")
        | (data.columns == "Partial Years Present")
    )
    return data.loc[:, required_cols_mask].fillna(0.0)


def _is_valid_comparator_sequence(comp_urns: Any) -> bool:
    """Return True when comparator URNs form a non-empty sequence or array."""
    if comp_urns is None:
        return False
    if isinstance(comp_urns, float) and np.isnan(comp_urns):
        return False
    return len(comp_urns) > 0


def _build_comparator_pairs(
    comparator_map: Dict[Any, Dict[str, Any]],
    eligible_urns: list[Any],
    comparator_type: str,
    valid_index: pd.Index,
) -> pd.DataFrame:
    """
    Expand comparator lists for eligible URNs into a deduplicated (URN, ComparatorURN)
    DataFrame, keeping only valid comparator URNs and targets present in their own set.
    """
    records = {
        urn: list(comp_urns)
        for urn in eligible_urns
        if _is_valid_comparator_sequence(
            comp_urns := comparator_map.get(urn, {}).get(comparator_type)
        )
    }
    if not records:
        return pd.DataFrame(columns=["URN", "ComparatorURN"])

    pairs = (
        pd.Series(records, name="ComparatorURN")
        .rename_axis("URN")
        .explode()
        .reset_index()
    )
    pairs = pairs[pairs["ComparatorURN"].isin(valid_index)]
    if pairs.empty:
        return pd.DataFrame(columns=["URN", "ComparatorURN"])

    pairs["URN"] = pairs["URN"].astype(valid_index.dtype)
    pairs["ComparatorURN"] = pairs["ComparatorURN"].astype(valid_index.dtype)
    pairs = pairs.drop_duplicates(subset=["URN", "ComparatorURN"], keep="first")

    has_self = (
        (pairs["URN"] == pairs["ComparatorURN"]).groupby(pairs["URN"], sort=False).any()
    )
    missing_self_urns = has_self.index[~has_self]
    if len(missing_self_urns) > 0:
        for urn in missing_self_urns:
            logger.warning(
                f"Target URN {urn} is missing from its {comparator_type} comparator set"
            )
        valid_self_urns = has_self.index[has_self]
        pairs = pairs[pairs["URN"].isin(valid_self_urns)]

    return pairs.reset_index(drop=True)


def _compute_similar_school_counts(
    target_pos: np.ndarray,
    comp_pos: np.ndarray,
    pair_urns: pd.Series,
    rag_data: pd.DataFrame,
    comparator_type: str,
) -> pd.Series:
    """Count close comparators once per URN for a given comparator type."""
    if comparator_type == "Building":
        floor_area = rag_data["Total Internal Floor Area"].to_numpy()
        age_score = rag_data["Age Average Score"].to_numpy()
        similar_mask = is_close(
            floor_area[comp_pos],
            floor_area[target_pos],
            rtol=FLOOR_AREA_PERCENTAGE_TOLERANCE,
        ) & is_close(
            age_score[comp_pos],
            age_score[target_pos],
            atol=BUILDING_AGE_YEAR_TOLERANCE,
        )
    else:
        pupils = rag_data["Number of pupils"].to_numpy()
        fsm = rag_data["Percentage Free school meals"].to_numpy()
        sen = rag_data["Percentage SEN"].to_numpy()
        similar_mask = (
            is_close(
                pupils[comp_pos],
                pupils[target_pos],
                rtol=PUPIL_COUNT_PERCENTAGE_TOLERANCE,
            )
            & is_close(
                fsm[comp_pos],
                fsm[target_pos],
                rtol=FSM_PERCENTAGE_TOLERANCE,
            )
            & is_close(
                sen[comp_pos],
                sen[target_pos],
                rtol=SEN_PERCENTAGE_TOLERANCE,
            )
        )

    return (
        pd.Series(similar_mask.astype(np.int64), index=pair_urns.index)
        .groupby(pair_urns, sort=False)
        .sum()
    )


def _build_rag_lookup(categories: list[str]) -> dict[tuple[str, str, int], str]:
    """Build a flat lookup dictionary from (Category, Key, Decile) to RAG label."""
    lookup: dict[tuple[str, str, int], str] = {}
    for category_name in categories:
        settings = rag_category_settings[category_name]
        for key in ("outstanding", "outstanding_10", "other", "other_10"):
            ratings = settings[key]
            for decile_idx, rag_value in enumerate(ratings):
                lookup[(category_name, key, decile_idx)] = rag_value
    return lookup


def _compute_type_statistics(
    pairs: pd.DataFrame,
    rag_data: pd.DataFrame,
    category_subcats: list[tuple[str, str]],
    comparator_type: str,
    ofsted_is_outstanding: pd.Series,
) -> pd.DataFrame:
    """Compute RAG statistics in vectorised form for all subcategories of one type."""
    target_pos = rag_data.index.get_indexer(pairs["URN"])
    comp_pos = rag_data.index.get_indexer(pairs["ComparatorURN"])
    pair_urns = pairs["URN"]

    similar_counts = _compute_similar_school_counts(
        target_pos, comp_pos, pair_urns, rag_data, comparator_type
    )

    subcat_cols = [subcat for _, subcat in category_subcats]
    col_categories = [category for category, _ in category_subcats]
    col_subcategories = [subcat.split("_")[1] for subcat in subcat_cols]

    values_matrix = rag_data[subcat_cols].to_numpy(dtype=np.float64, copy=False)
    comp_vals = values_matrix[comp_pos]
    target_vals = values_matrix[target_pos]
    is_self = (target_pos == comp_pos)[:, None]
    pos_mask = (comp_vals > 0) | is_self

    comp_pos_df = pd.DataFrame(
        np.where(pos_mask, comp_vals, np.nan), columns=subcat_cols
    )
    medians = comp_pos_df.groupby(pair_urns, sort=False).median()

    n_pos = (
        pd.DataFrame(pos_mask, columns=subcat_cols).groupby(pair_urns, sort=False).sum()
    )
    le_mask = pos_mask & (comp_vals <= target_vals)
    le_counts = (
        pd.DataFrame(le_mask, columns=subcat_cols).groupby(pair_urns, sort=False).sum()
    )

    urns = medians.index
    school_values = rag_data.loc[urns, subcat_cols].to_numpy(dtype=np.float64)
    medians_arr = medians.to_numpy(dtype=np.float64)
    diff_medians = school_values - medians_arr
    with np.errstate(divide="ignore", invalid="ignore"):
        percent_diffs = np.where(
            (medians_arr != 0) & np.isfinite(medians_arr),
            (diff_medians / medians_arr) * 100.0,
            0.0,
        )
    percentiles = (
        le_counts.to_numpy(dtype=np.float64) / n_pos.to_numpy(dtype=np.float64)
    ) * 100.0
    deciles = (percentiles / PERCENTILE_TO_DECILE_DIVISOR).astype(int)

    n_urns = len(urns)
    n_subcats = len(subcat_cols)

    urn_outstanding = ofsted_is_outstanding.reindex(urns, fill_value=False).to_numpy()
    urn_similar = similar_counts.reindex(urns, fill_value=0).to_numpy()
    urn_keys = np.where(urn_outstanding, "outstanding", "other")
    urn_keys = np.where(urn_similar > 10, np.char.add(urn_keys, "_10"), urn_keys)

    flat_urns = np.repeat(urns.to_numpy(), n_subcats)
    flat_categories = np.tile(np.array(col_categories, dtype=object), n_urns)
    flat_subcategories = np.tile(np.array(col_subcategories, dtype=object), n_urns)
    flat_keys = np.repeat(urn_keys, n_subcats)
    flat_deciles = deciles.ravel()

    rag_lookup = _build_rag_lookup(list(dict.fromkeys(col_categories)))
    clipped_deciles = np.minimum(flat_deciles, MAX_DECILE_INDEX)
    flat_rag = [
        rag_lookup[(cat, key, int(dec))]
        for cat, key, dec in zip(flat_categories, flat_keys, clipped_deciles)
    ]

    return pd.DataFrame(
        {
            "URN": flat_urns,
            "Category": flat_categories,
            "SubCategory": flat_subcategories,
            "Value": school_values.ravel(),
            "Median": medians_arr.ravel(),
            "DiffMedian": diff_medians.ravel(),
            "Key": flat_keys,
            "PercentDiff": percent_diffs.ravel(),
            "Percentile": percentiles.ravel(),
            "Decile": flat_deciles,
            "RAG": flat_rag,
        }
    )


def compute_rag_dataframe(
    processed_data: pd.DataFrame,
    comparator_map: dict,
    target_urn: Optional[int] = None,
) -> pd.DataFrame:
    """
    Compute RAG statistics for all eligible schools (or a single target URN)
    using vectorised Pandas operations.
    """
    empty_rag_df = pd.DataFrame(columns=RAG_RESULT_COLUMNS).set_index("URN")

    if target_urn is not None:
        if target_urn not in processed_data.index:
            logger.warning(f"Target URN {target_urn} not found in data")
            return empty_rag_df
        logger.info(f"Processing single target URN {target_urn}.")
        active_map = {target_urn: comparator_map.get(target_urn, {})}
    else:
        logger.info("Processing all schools using vectorised RAG computation.")
        active_map = comparator_map

    if not active_map:
        logger.warning("No schools to process.")
        return empty_rag_df

    if "OfstedRating (name)" in processed_data.columns:
        ofsted_is_outstanding = (
            processed_data["OfstedRating (name)"].fillna("").astype(str).str.lower()
            == "outstanding"
        )
    else:
        ofsted_is_outstanding = pd.Series(False, index=processed_data.index)

    if "Partial Years Present" in processed_data.columns:
        partial_years = (
            processed_data["Partial Years Present"].fillna(False).astype(bool)
        )
    else:
        partial_years = pd.Series(False, index=processed_data.index)

    rag_data = prepare_data_for_rag(processed_data)

    eligible_urns = [
        urn
        for urn in active_map.keys()
        if urn in rag_data.index and not bool(partial_years.loc[urn])
    ]
    if not eligible_urns:
        return empty_rag_df

    per_unit_cols = [
        col
        for col in rag_data.columns
        if isinstance(col, str) and col.endswith("_Per Unit")
    ]
    type_to_subcats: dict[str, list[tuple[str, str]]] = {"Pupil": [], "Building": []}
    for category_name, rag_settings in rag_category_settings.items():
        subcats = [col for col in per_unit_cols if col.startswith(category_name)]
        if subcats:
            type_to_subcats[rag_settings["type"]].extend(
                (category_name, subcat) for subcat in subcats
            )

    result_frames = []
    for comparator_type in ("Pupil", "Building"):
        category_subcats = type_to_subcats[comparator_type]
        if not category_subcats:
            continue

        pairs = _build_comparator_pairs(
            active_map, eligible_urns, comparator_type, rag_data.index
        )
        if pairs.empty:
            continue

        result_frames.append(
            _compute_type_statistics(
                pairs,
                rag_data,
                category_subcats,
                comparator_type,
                ofsted_is_outstanding,
            )
        )

    if not result_frames:
        return empty_rag_df

    combined = pd.concat(result_frames, ignore_index=True)
    return combined[RAG_RESULT_COLUMNS].set_index("URN")
