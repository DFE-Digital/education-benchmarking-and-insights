from .base import CsvReader, InputFileSchema, VersionedSchema

_BASE = InputFileSchema(
    filename="pru.csv",
    reader=CsvReader(),
    index_col="LAEstab",
    columns={
        "LAEstab": "Int64",
        "Headcount": "float64",
    },
    column_mappings={
        "Headcount": "PRU_Headcount",
    },
)

_PRU = VersionedSchema(base=_BASE)


def get_pru_schema(year: int = 2025) -> InputFileSchema:
    """Return the PRU input schema effective for ``year``."""
    return _PRU.for_year(year)
