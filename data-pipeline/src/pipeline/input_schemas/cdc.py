from .base import CsvReader, InputFileSchema, VersionedSchema

_BASE = InputFileSchema(
    filename="cdc.csv",
    reader=CsvReader(encoding="utf-8"),
    index_col="URN",
    columns={
        "URN": "Int64",
        "GIFA": "float",
        "Block Age": "string",
    },
)

_CDC = VersionedSchema(base=_BASE)


def get_cdc_schema(year: int = 2025) -> InputFileSchema:
    """Return the CDC input schema effective for ``year``."""
    return _CDC.for_year(year)
