from typing import Optional

import pandas as pd

from pipeline.utils.log import setup_logger

from .calculations import compute_rag_dataframe

logger = setup_logger(__name__)


def _run_rag_computation_engine(
    processed_data: pd.DataFrame,
    comparator_map: dict[str, dict[str, list[int]]],
    target_urn: Optional[int] = None,
) -> pd.DataFrame:
    """
    Core RAG computation engine.
    This function is pure: it takes data in and returns a DataFrame, with no side effects like I/O.
    """
    return compute_rag_dataframe(
        processed_data=processed_data,
        comparator_map=comparator_map,
        target_urn=target_urn,
    )
