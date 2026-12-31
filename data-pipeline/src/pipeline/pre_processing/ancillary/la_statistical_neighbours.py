import pandas as pd
from pandas._typing import FilePath, ReadCsvBuffer

from pipeline import input_schemas
from pipeline.utils import log

logger = log.setup_logger(__name__)


def prepare_la_statistical_neighbours(
    filepath_or_buffer: FilePath | ReadCsvBuffer[bytes] | ReadCsvBuffer[str], year: int
):
    """
    Prepare the Local Authority statistical neighbours data.
    This is mostly processed as-is from the raw data however
    some mapping to deal with duplicate column names takes place using
    the mapping set out in the input schemas.
    Also removes rows where LA number is absent (due to extraneous
    rows in the input file).

    :param filepath_or_buffer: source for LA statistical neighbours data
    :param year: financial year in question
    :return: Local Authority statistical neighbours data
    """
    logger.info("Processing Local Authority statistical neighbours data.")
    schema = input_schemas.get_la_statistical_neighbours_schema(year)
    df = input_schemas.read_source(filepath_or_buffer, schema, set_index=True).rename(
        columns=schema.column_mappings
    )

    return df[~df.index.isna()]
