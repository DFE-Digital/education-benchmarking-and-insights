import time
import warnings
from typing import Any, Dict, Generator, List, Optional, Union

import numpy as np
import pandas as pd

from pipeline.config import rag_category_settings
from pipeline.utils.log import setup_logger

from .config import *

logger = setup_logger(__name__)


class CategoryColumnCache:
    """Caches column masks and subcategory lists for faster access."""

    def __init__(self, columns: pd.Index):
        self.base_columns_mask = columns.isin(BASE_COLUMNS)
        self.category_mappings = {}
        for category_name in rag_category_settings:
            category_mask = columns.str.startswith(
                category_name
            ) & columns.str.endswith("_Per Unit")
            self.category_mappings[category_name] = {
                "column_mask": self.base_columns_mask | category_mask,
                "subcategories": columns[category_mask].tolist(),
            }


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


def find_area_close_comparators(
    target_school: pd.Series, comparators: pd.DataFrame
) -> pd.Series:
    """Vectorized function to find comparators with similar building characteristics."""
    # Relative comparison for floor area
    floor_area_is_close = is_close(
        comparators["Total Internal Floor Area"],
        target_school["Total Internal Floor Area"],
        rtol=FLOOR_AREA_PERCENTAGE_TOLERANCE,
    )

    # Absolute comparison for building age score
    age_score_is_close = is_close(
        comparators["Age Average Score"],
        target_school["Age Average Score"],
        atol=BUILDING_AGE_YEAR_TOLERANCE,
    )

    return floor_area_is_close & age_score_is_close


def find_pupil_close_comparators(
    target_school: pd.Series, comparators: pd.DataFrame
) -> pd.Series:
    """Vectorized function to find comparators with similar pupil demographics."""
    pupils_is_close = is_close(
        comparators["Number of pupils"],
        target_school["Number of pupils"],
        rtol=PUPIL_COUNT_PERCENTAGE_TOLERANCE,
    )

    fsm_is_close = is_close(
        comparators["Percentage Free school meals"],
        target_school["Percentage Free school meals"],
        rtol=FSM_PERCENTAGE_TOLERANCE,
    )

    sen_is_close = is_close(
        comparators["Percentage SEN"],
        target_school["Percentage SEN"],
        rtol=SEN_PERCENTAGE_TOLERANCE,
    )

    return pupils_is_close & fsm_is_close & sen_is_close


# --- Core Calculation Logic ---


def calculate_percentile_rank(data_values: np.ndarray, target_value: float) -> float:
    """Calculates the percentile of a value within a numpy array."""
    if len(data_values) == 0:
        return 0.0
    sorted_series = np.sort(data_values, kind="stable")
    rank = np.searchsorted(sorted_series, target_value, side="right")
    return (rank / len(data_values)) * 100


def get_positive_values_series(data: pd.DataFrame, column: str, urn: str) -> pd.Series:
    """Filters a series for positive values, always including the target URN."""
    mask = (data[column] > 0) | (data.index == urn)
    return data.loc[mask, column]


def calculate_category_statistics(
    school_urn: str,
    category_name: str,
    subcategory_name: str,
    category_data: pd.DataFrame,
    ofsted_rating: str,
    rag_settings: Dict[str, Any],
    similar_schools_count: int,
) -> Dict[str, Any]:
    """Calculates all statistical metrics for a single school and category."""
    rating_key = "outstanding" if ofsted_rating.lower() == "outstanding" else "other"
    rating_key += "_10" if similar_schools_count > 10 else ""

    category_series = get_positive_values_series(
        category_data, subcategory_name, school_urn
    )
    school_value = category_series.loc[school_urn]

    percentile_score = calculate_percentile_rank(category_series.values, school_value)
    decile = int(percentile_score / PERCENTILE_TO_DECILE_DIVISOR)
    median_value = np.median(category_series)
    median_difference = school_value - median_value

    percent_difference = 0.0
    if median_value and np.isfinite(median_value):
        percent_difference = (median_difference / median_value) * 100

    subcategory_components = subcategory_name.split("_")

    return {
        "URN": school_urn,
        "Category": category_name,
        "SubCategory": subcategory_components[1],
        "Value": school_value,
        "Median": median_value,
        "DiffMedian": median_difference,
        "Key": rating_key,
        "PercentDiff": percent_difference,
        "Percentile": percentile_score,
        "Decile": decile,
        "RAG": rag_settings[rating_key][min(decile, MAX_DECILE_INDEX)],
    }


def compute_category_rag_statistics(
    school_urn: str,
    category_name: str,
    rag_settings: Dict[str, Any],
    target_school: pd.Series,
    comparator_set: pd.DataFrame,
    column_cache: CategoryColumnCache,
) -> Generator[Dict[str, Any], None, None]:
    """Computes RAG statistics for all subcategories within a main category."""
    ofsted_rating = target_school["OfstedRating (name)"]
    if rag_settings["type"] == "Building":
        similar_mask = find_area_close_comparators(target_school, comparator_set)
    else:
        similar_mask = find_pupil_close_comparators(target_school, comparator_set)
    similar_schools_count = similar_mask.sum()

    category_mapping = column_cache.category_mappings[category_name]
    category_data = comparator_set.loc[:, category_mapping["column_mask"]]

    for subcategory_name in category_mapping["subcategories"]:
        try:
            yield calculate_category_statistics(
                school_urn,
                category_name,
                subcategory_name,
                category_data,
                ofsted_rating,
                rag_settings,
                similar_schools_count,
            )
        except (KeyError, ValueError) as e:
            logger.warning(
                f"Could not calculate stats for {school_urn}, {subcategory_name}: {e}"
            )
            continue


# --- Entrypoints ---


def prepare_data_for_rag(data: pd.DataFrame) -> pd.DataFrame:
    """Prepares and cleans data for RAG calculations."""
    required_cols_mask = (
        data.columns.isin(BASE_COLUMNS)
        | data.columns.str.endswith("_Per Unit")
        | (data.columns == "Partial Years Present")
    )
    return data.loc[:, required_cols_mask].fillna(0.0)


def process_single_urn(
    school_urn: str,
    target_school: pd.Series,
    processed_data: pd.DataFrame,
    comparators: dict,
    column_cache: CategoryColumnCache,
) -> Generator[Dict[str, Any], None, None]:
    """
    Core logic to compute RAG statistics for a single school URN.
    This function is designed to be called by both serial and parallel executors.
    """
    if target_school.get("Partial Years Present", False):
        return

    pupil_urns = comparators.get("Pupil", [])
    building_urns = comparators.get("Building", [])

    for category_name, rag_settings in rag_category_settings.items():
        set_urns = pupil_urns if rag_settings["type"] == "Pupil" else building_urns

        if set_urns is not None and len(set_urns) > 0:
            comparator_set = processed_data[processed_data.index.isin(set_urns)]
            # Yield from the generator to pass results up
            yield from compute_category_rag_statistics(
                school_urn,
                category_name,
                rag_settings,
                target_school,
                comparator_set,
                column_cache,
            )


def calculate_rag(
    data: pd.DataFrame, comparators: Dict, target_urn: Optional[str] = None
) -> Generator[Dict[str, Any], None, None]:
    """
    Performs RAG calculations. Iterates over schools and calls the core processing logic.
    """
    processed_data = prepare_data_for_rag(data)
    column_cache = CategoryColumnCache(processed_data.columns)

    schools_to_process = (
        [target_urn]
        if target_urn and target_urn in processed_data.index
        else processed_data.index
    )
    start_time = time.time()

    with warnings.catch_warnings(), np.errstate(invalid="ignore"):
        warnings.simplefilter("ignore", category=RuntimeWarning)

        for i, school_urn in enumerate(schools_to_process):
            target_school = processed_data.loc[school_urn]

            yield from process_single_urn(
                school_urn, target_school, processed_data, comparators, column_cache
            )

            if i > 0 and i % BATCH_LOG_INTERVAL == 0:
                elapsed = time.time() - start_time
                logger.debug(f"Processed {i} schools in {elapsed:.2f} seconds.")
                start_time = time.time()


def run_user_defined_rag_pipeline(
    data: pd.DataFrame, target_urn: str, comparator_urns: List[int]
) -> Generator[Dict[str, Any], None, None]:
    """Performs user-defined RAG calculation against a specific list of comparators."""
    processed_data = prepare_data_for_rag(data)
    column_cache = CategoryColumnCache(processed_data.columns)

    if target_urn not in processed_data.index:
        logger.error(f"Target URN {target_urn} not found in data for user-defined RAG.")
        return

    target_school = processed_data.loc[target_urn]

    # Filter to only valid comparators that exist in the dataset
    valid_urns = [urn for urn in comparator_urns if urn in processed_data.index]
    if not valid_urns:
        logger.warning(
            f"No valid comparators found for user-defined RAG for {target_urn}."
        )
        return

    comparator_set = processed_data.loc[valid_urns]

    with warnings.catch_warnings(), np.errstate(invalid="ignore"):
        warnings.simplefilter("ignore", category=RuntimeWarning)
        for category_name, rag_settings in rag_category_settings.items():
            yield from compute_category_rag_statistics(
                target_urn,
                category_name,
                rag_settings,
                target_school,
                comparator_set,
                column_cache,
            )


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
    column_cache = CategoryColumnCache(rag_data.columns)

    eligible_urns = [
        urn
        for urn in active_map.keys()
        if urn in rag_data.index and not bool(partial_years.loc[urn])
    ]
    if not eligible_urns:
        return empty_rag_df

    type_to_subcats: dict[str, list[tuple[str, str]]] = {"Pupil": [], "Building": []}
    for category_name, rag_settings in rag_category_settings.items():
        subcats = column_cache.category_mappings[category_name]["subcategories"]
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
