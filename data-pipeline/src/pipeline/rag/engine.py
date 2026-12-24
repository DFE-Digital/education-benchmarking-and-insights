import itertools
import os
import sys
import time
from multiprocessing import Pool
from typing import Dict, Iterable, Optional

import pandas as pd

from pipeline.utils.log import setup_logger

from .calculations import RAG_RESULT_COLUMNS, CategoryColumnCache, process_single_urn

logger = setup_logger(__name__)


_WORKER_GLOBALS = {}


def init_worker(processed_data: pd.DataFrame, comparator_map: Dict[str, dict]):
    """
    Initializer for each worker process. Caches data once per process.
    """
    global _WORKER_GLOBALS
    logger.debug(f"Initializing worker process: {os.getpid()}")
    _WORKER_GLOBALS["processed_data"] = processed_data
    _WORKER_GLOBALS["column_cache"] = CategoryColumnCache(processed_data.columns)
    _WORKER_GLOBALS["comparator_map"] = comparator_map


def run_rag_for_urn_worker(school_urn: str) -> list:
    """
    The task for a single worker: wraps the core single-URN processing logic.
    """
    try:
        processed_data = _WORKER_GLOBALS["processed_data"]
        column_cache = _WORKER_GLOBALS["column_cache"]
        comparator_map = _WORKER_GLOBALS["comparator_map"]

        target_school = processed_data.loc[school_urn]
        # Get comparators specific to this URN from the map
        comparators = comparator_map.get(school_urn, {})

        results_generator = process_single_urn(
            school_urn, target_school, processed_data, comparators, column_cache
        )
        return list(results_generator)

    except Exception:
        logger.exception(
            "Error processing URN %s in worker %s", school_urn, os.getpid()
        )
        return []


def _iter_with_progress(
    results_iter: Iterable[list],
    total: int,
    bar_width: int = 20,
) -> list[list]:
    """Collect parallel worker results while showing local TTY or milestone progress."""
    is_tty = sys.stderr.isatty()
    start = time.monotonic()
    last_draw = 0.0
    next_milestone = 25
    collected: list[list] = []

    for done, item in enumerate(results_iter, start=1):
        collected.append(item)
        pct = (done / total) * 100
        now = time.monotonic()

        if is_tty:
            if done == total or (now - last_draw) >= 0.2:
                filled = int(bar_width * done // total)
                bar = "#" * filled + "-" * (bar_width - filled)
                elapsed = now - start
                sys.stderr.write(
                    f"\rRAG [{bar}] {pct:3.0f}% ({done:,}/{total:,}) {elapsed:.1f}s"
                )
                sys.stderr.flush()
                last_draw = now
        elif pct >= next_milestone:
            logger.info("RAG progress: %d/%d schools (%.0f%%)", done, total, pct)
            while next_milestone <= pct:
                next_milestone += 25

    if is_tty and total > 0:
        sys.stderr.write("\n")
        sys.stderr.flush()

    return collected


def _run_rag_computation_engine(
    processed_data: pd.DataFrame,
    comparator_map: dict[str, dict[str, list[int]]],
    target_urn: Optional[int] = None,
) -> pd.DataFrame:
    """
    Core RAG computation engine. Orchestrates serial or parallel execution.
    This function is pure: it takes data in and returns a DataFrame, with no side effects like I/O.
    """
    all_results = []
    empty_rag_df = pd.DataFrame(columns=RAG_RESULT_COLUMNS).set_index("URN")
    column_cache = CategoryColumnCache(processed_data.columns)

    if target_urn:
        # --- Unparallelised ---
        if target_urn not in processed_data.index:
            logger.warning(f"Target URN {target_urn} not found in data")
            return empty_rag_df

        logger.info(f"Processing single target URN {target_urn} serially.")
        try:
            target_school = processed_data.loc[target_urn]
            comparators = comparator_map.get(target_urn, {})
            rag_generator = process_single_urn(
                target_urn, target_school, processed_data, comparators, column_cache
            )
            all_results = list(rag_generator)
        except Exception:
            logger.exception("Failed to calculate RAG for target URN %s", target_urn)
            return empty_rag_df
    else:
        # --- Parallelised ---
        logger.info("Processing all schools in parallel.")
        schools_to_process = list(comparator_map.keys())

        if not schools_to_process:
            logger.warning("No schools to process.")
            return empty_rag_df

        try:
            num_processes = os.cpu_count() or 2
            logger.debug(f"Utilizing {num_processes} worker processes.")
            pool_init_args = (processed_data, comparator_map)
            chunksize = max(1, len(schools_to_process) // (num_processes * 20))

            with Pool(
                processes=num_processes,
                initializer=init_worker,
                initargs=pool_init_args,
            ) as pool:
                results_iter = pool.imap(
                    run_rag_for_urn_worker, schools_to_process, chunksize=chunksize
                )
                results_list_of_lists = _iter_with_progress(
                    results_iter, total=len(schools_to_process)
                )

            all_results = list(itertools.chain.from_iterable(results_list_of_lists))
        except Exception as e:
            logger.error(f"Parallel RAG calculation failed: {e}", exc_info=True)
            return empty_rag_df

    return pd.DataFrame(all_results).set_index("URN") if all_results else empty_rag_df
