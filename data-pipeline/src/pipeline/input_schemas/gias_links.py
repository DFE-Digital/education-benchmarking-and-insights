from .base import CsvReader, InputFileSchema, VersionedSchema

_BASE = InputFileSchema(
    filename="gias_links.csv",
    reader=CsvReader(encoding="cp1252"),
    index_col="URN",
    columns={
        "URN": "Int64",
        "LinkURN": "Int64",
        "LinkName": "string",
        "LinkType": "string",
        "LinkEstablishedDate": "string",
    },
)

_GIAS_LINKS = VersionedSchema(base=_BASE)


def get_gias_links_schema(year: int = 2025) -> InputFileSchema:
    """Return the GIAS links input schema effective for ``year``."""
    return _GIAS_LINKS.for_year(year)
