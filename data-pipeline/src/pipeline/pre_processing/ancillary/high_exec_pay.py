import logging

import pandas as pd
from pandas._typing import FilePath, ReadCsvBuffer

from pipeline.input_schemas import get_high_exec_pay_schema, read_source

logger = logging.getLogger("fbit-data-pipeline")


def build_high_exec_pay_data(
    filepath_or_buffer: FilePath | ReadCsvBuffer[bytes] | ReadCsvBuffer[str],
    year: int,
) -> pd.DataFrame:
    """
    Build the high exec pay dataset.

    :param filepath_or_buffer: source for high exec pay data
    :param year: financial year in question
    :return: high exec pay data
    """
    schema = get_high_exec_pay_schema(year)

    high_exec_pay_data_raw = read_source(filepath_or_buffer, schema)
    logger.info(f"High exec pay raw {year=} shape: {high_exec_pay_data_raw.shape}")

    high_exec_pay_data = high_exec_pay_data_raw.rename(columns=schema.column_mappings)

    # The raw file has a "C" preceding all CRNs which will intefere with joins
    high_exec_pay_data["Company Registration Number"] = high_exec_pay_data[
        "Company Registration Number"
    ].str[1:]

    return high_exec_pay_data
