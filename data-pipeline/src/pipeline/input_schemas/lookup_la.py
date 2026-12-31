from .base import CsvReader, InputFileSchema, VersionedSchema

_BASE = InputFileSchema(
    filename="Lookup_LACodes.csv",
    reader=CsvReader(),
    index_col=None,
    columns={
        "old_la_code": "Int64",
        "LA Name": "string",
        "region_name": "string",
    },
)

_LOOKUP_LA = VersionedSchema(base=_BASE)


def get_lookup_la_schema(year: int = 2025) -> InputFileSchema:
    """Return the LA lookup input schema effective for ``year``."""
    return _LOOKUP_LA.for_year(year)
