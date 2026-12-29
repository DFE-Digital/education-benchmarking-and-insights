import logging

import pandas as pd

from pipeline import input_schemas

logger = logging.getLogger("fbit-data-pipeline")


def build_cfo_data(cfo_data_path, year: int) -> pd.DataFrame:
    """
    Read Chief Financial Officer (CFO) details.

    Note: CFO details are at Trust level.

    :param cfo_data_path: from which to read data
    :param year: financial year in question
    :return: CFO DataFrame
    """
    schema = input_schemas.get_cfo_schema(year)
    cfo_data = input_schemas.read_source(cfo_data_path, schema).rename(
        columns=schema.column_mappings,
    )
    logger.info(f"CFO raw {year=} data shape: {cfo_data.shape}")

    cfo_data = input_schemas.apply_column_eval(cfo_data, schema.column_eval)

    return cfo_data[["Companies House Number", "CFO name", "CFO email"]]
