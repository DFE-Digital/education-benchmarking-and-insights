import pandas as pd
from pandas._typing import FilePath, ReadCsvBuffer

from pipeline.input_schemas import get_high_needs_places_schema


def prepare_high_needs_places_data(
    place_numbers_data: FilePath | ReadCsvBuffer[bytes] | ReadCsvBuffer[str],
    s251_year: int,
):
    """SEN place numbers per school"""
    schema = get_high_needs_places_schema(s251_year)
    place_numbers = pd.read_excel(
        place_numbers_data,
        sheet_name=schema.sheet_name,
        engine=schema.engine,
        usecols=schema.raw_columns,
        header=schema.header,
        skiprows=None,
    )
    place_numbers.columns = place_numbers.columns.astype(str).str.replace(
        r"[\r\n]+", "", regex=True
    )
    return place_numbers
