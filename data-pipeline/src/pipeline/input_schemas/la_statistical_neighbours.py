from .base import ExcelReader, InputFileSchema, VersionedSchema

# The raw statistical neighbours workbook contains duplicate column names.
# Pandas appends numeric suffixes (e.g., SN1.1) on read; column_mappings normalises them.
_BASE = InputFileSchema(
    filename="High-needs-local-authority-benchmarking-tool.xlsm",
    reader=ExcelReader(sheet_name="SNsWithNewDorsetBCP", engine="calamine"),
    index_col="LA number",
    columns={
        "LA number": "Int64",
        "SN1": "string",
        "SN1.1": "string",
        "SN2": "string",
        "SN2.1": "string",
        "SN3": "string",
        "SN3.1": "string",
        "SN4": "string",
        "SN4.1": "string",
        "SN5": "string",
        "SN5.1": "string",
        "SN6": "string",
        "SN6.1": "string",
        "SN7": "string",
        "SN7.1": "string",
        "SN8": "string",
        "SN8.1": "string",
        "SN9": "string",
        "SN9.1": "string",
        "SN10": "string",
        "SN10.1": "string",
        "SN1.2": "Int64",
        "SN2.2": "Int64",
        "SN3.2": "Int64",
        "SN4.2": "Int64",
        "SN5.2": "Int64",
        "SN6.2": "Int64",
        "SN7.2": "Int64",
        "SN8.2": "Int64",
        "SN9.2": "Int64",
        "SN10.2": "Int64",
    },
    column_mappings={
        "SN1.1": "SN1Prox",
        "SN2.1": "SN2Prox",
        "SN3.1": "SN3Prox",
        "SN4.1": "SN4Prox",
        "SN5.1": "SN5Prox",
        "SN6.1": "SN6Prox",
        "SN7.1": "SN7Prox",
        "SN8.1": "SN8Prox",
        "SN9.1": "SN9Prox",
        "SN10.1": "SN10Prox",
        "SN1.2": "SN1Code",
        "SN2.2": "SN2Code",
        "SN3.2": "SN3Code",
        "SN4.2": "SN4Code",
        "SN5.2": "SN5Code",
        "SN6.2": "SN6Code",
        "SN7.2": "SN7Code",
        "SN8.2": "SN8Code",
        "SN9.2": "SN9Code",
        "SN10.2": "SN10Code",
    },
)

_LA_STATISTICAL_NEIGHBOURS = VersionedSchema(base=_BASE)


def get_la_statistical_neighbours_schema(year: int) -> InputFileSchema:
    """Return the LA statistical neighbours input schema effective for ``year``."""
    return _LA_STATISTICAL_NEIGHBOURS.for_year(year)
