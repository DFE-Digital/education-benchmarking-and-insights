from .base import ExcelReader, InputFileSchema, VersionedSchema

_BASE = InputFileSchema(
    filename="ks2.xlsx",
    reader=ExcelReader(engine="calamine"),
    columns={
        "URN": "Int64",
        "READPROG": "string",
        "WRITPROG": "string",
        "MATPROG": "string",
        "PTRWM_EXP": "string",
    },
)

_KS2 = VersionedSchema(base=_BASE)


def get_ks2_schema(year: int = 2025) -> InputFileSchema:
    """Return the KS2 input schema effective for ``year``."""
    return _KS2.for_year(year)
