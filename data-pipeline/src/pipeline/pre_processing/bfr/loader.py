import logging

import pandas as pd

from pipeline.input_schemas import get_bfr_3y_schema, get_bfr_sofa_schema, read_source

logger = logging.getLogger(__name__)


def load_bfr_sofa(bfr_sofa_data_path, current_year) -> pd.DataFrame:
    schema = get_bfr_sofa_schema(current_year)
    bfr_sofa = read_source(bfr_sofa_data_path, schema).rename(
        columns=schema.column_mappings
    )
    logger.info(f"BFR sofa raw shape: {bfr_sofa.shape}")

    return bfr_sofa


def load_bfr_3y(bfr_3y_data_path) -> pd.DataFrame:
    schema = get_bfr_3y_schema()
    bfr_3y = read_source(bfr_3y_data_path, schema).rename(
        columns=schema.column_mappings
    )
    logger.info(f"BFR 3y raw shape: {bfr_3y.shape}")
    return bfr_3y
