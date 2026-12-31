import pandas as pd
from pandas._typing import FilePath, ReadCsvBuffer

from pipeline import input_schemas
from pipeline.input_schemas import S251FileSchema
from pipeline.utils import log

logger = log.setup_logger(__name__)


def _load_s251_source(
    filepath_or_buffer: FilePath | ReadCsvBuffer[bytes] | ReadCsvBuffer[str],
    year: int,
    schema: S251FileSchema,
) -> pd.DataFrame:
    df = input_schemas.read_source(filepath_or_buffer, schema)

    if schema.raw_column_mappings:
        df = df.rename(columns=schema.raw_column_mappings)

    if schema.year_digits == 4:
        df["time_period"] = f"{year // 100}" + df["time_period"]

    return df


def load_s251_budget(
    filepath_or_buffer: FilePath | ReadCsvBuffer[bytes] | ReadCsvBuffer[str],
    year: int,
) -> pd.DataFrame:
    """Load and normalise raw Section 251 planned expenditure data into a DataFrame."""
    df = _load_s251_source(
        filepath_or_buffer,
        year,
        schema=input_schemas.get_s251_budget_schema(year),
    )
    logger.info(f"Loaded S251 budget raw shape: {df.shape}")
    return df


def load_s251_outturn(
    filepath_or_buffer: FilePath | ReadCsvBuffer[bytes] | ReadCsvBuffer[str],
    year: int,
) -> pd.DataFrame:
    """Load and normalise raw Section 251 outturn data into a DataFrame."""
    df = _load_s251_source(
        filepath_or_buffer,
        year,
        schema=input_schemas.get_s251_outturn_schema(year),
    )
    logger.info(f"Loaded S251 outturn raw shape: {df.shape}")
    return df
