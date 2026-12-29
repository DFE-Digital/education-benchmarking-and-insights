from .base import CsvReader, InputFileSchema, VersionedSchema
from .utils import evolve_schema

_SOFA_BASE = InputFileSchema(
    filename="BFR_SOFA_raw.csv",
    reader=CsvReader(encoding="unicode-escape"),
    columns={
        "TrustUPIN": "Int64",
        "Title": "string",
        "EFALineNo": "Int64",
        "Y1P1": "float",
        "Y1P2": "float",
        "Y2P1": "float",
        "Y2P2": "float",
    },
    column_mappings={"TrustUPIN": "Trust UPIN", "Title": "Category"},
)

# 2025+: Y3P1 and Y3P2 forecast columns added
_SOFA_2025 = _SOFA_BASE.evolve(
    columns=evolve_schema(
        _SOFA_BASE.columns,
        additions={"Y3P1": "float", "Y3P2": "float"},
    ),
)

_BFR_SOFA = VersionedSchema(
    base=_SOFA_BASE,
    versions={2025: _SOFA_2025},
)

_BFR_3Y = VersionedSchema(
    base=InputFileSchema(
        filename="BFR_3Y_raw.csv",
        reader=CsvReader(encoding="unicode-escape"),
        columns={
            "TrustUPIN": "Int64",
            "EFALineNo": "Int64",
            "Y2": "float",
            "Y3": "float",
            "Y4": "float",
        },
        column_mappings={"TrustUPIN": "Trust UPIN"},
    ),
)


def get_bfr_sofa_schema(year: int) -> InputFileSchema:
    """Return the BFR SOFA input schema effective for ``year``."""
    return _BFR_SOFA.for_year(year)


def get_bfr_3y_schema(year: int = 2025) -> InputFileSchema:
    """Return the BFR 3-year forecast input schema effective for ``year``."""
    return _BFR_3Y.for_year(year)
