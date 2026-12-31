import pandas as pd

from pipeline import input_schemas


def prepare_lookup_la_data(lookup_la_blob, year: int = 2025):
    return input_schemas.read_source(
        lookup_la_blob, input_schemas.get_lookup_la_schema(year)
    )
