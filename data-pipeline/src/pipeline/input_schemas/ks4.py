from .base import ExcelReader, InputFileSchema, VersionedSchema

_BASE = InputFileSchema(
    filename="ks4.xlsx",
    reader=ExcelReader(
        engine="calamine",
        na_values=("NP", "NE", "SUPP", "LOWCOV"),
    ),
    index_col="URN",
    columns={
        "URN": "Int64",
        "ATT8SCR": "float",
        "P8MEA": "float",
        "P8_BANDING": "string",
        "RECTYPE": "Int64",
        "LEA": "Int64",
    },
    column_mappings={
        "ATT8SCR": "AverageAttainment",
        "P8MEA": "Progress8Measure",
        "P8_BANDING": "Progress8Banding",
    },
)

_KS4 = VersionedSchema(base=_BASE)


def get_ks4_schema(year: int = 2025) -> InputFileSchema:
    """Return the KS4 input schema effective for ``year``."""
    return _KS4.for_year(year)
