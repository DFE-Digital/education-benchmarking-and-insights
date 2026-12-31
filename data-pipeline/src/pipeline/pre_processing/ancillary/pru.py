import pandas as pd

from pipeline import input_schemas


def prepare_pru_data(pru_blob, year: int = 2025):
    schema = input_schemas.get_pru_schema(year)
    return input_schemas.read_source(pru_blob, schema).rename(
        columns=schema.column_mappings
    )
