from .base import CsvReader, InputFileSchema, VersionedSchema

_BASE = InputFileSchema(
    filename="HExP.csv",
    reader=CsvReader(),
    columns={
        "EntityHierarchy": "string",
        "EMLBand": "string",
    },
    column_mappings={
        "EntityHierarchy": "Company Registration Number",
        "EMLBand": "EMLBand",
    },
)

_HIGH_EXEC_PAY = VersionedSchema(base=_BASE)


def get_high_exec_pay_schema(year: int = 2025) -> InputFileSchema:
    """Return the high executive pay input schema effective for ``year``."""
    return _HIGH_EXEC_PAY.for_year(year)
