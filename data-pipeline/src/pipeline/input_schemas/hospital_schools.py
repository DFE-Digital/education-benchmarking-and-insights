from .base import CsvReader, InputFileSchema, VersionedSchema

# Pre-2025 used uppercase LAESTAB and snake-case GHS_indicator
_BASE = InputFileSchema(
    filename="hospital_schools.csv",
    reader=CsvReader(),
    index_col="LAEstab",
    columns={
        "LAESTAB": "Int64",
        "GHS_indicator": "string",
        "TotalHeadcount": "float64",
    },
    column_mappings={
        "LAESTAB": "LAEstab",
        "GHS_indicator": "GHSIndicator",
    },
)

# 2025+: Source columns normalised to LAEstab and GHSIndicator
_2025 = _BASE.evolve(
    columns={
        "LAEstab": "Int64",
        "GHSIndicator": "string",
        "TotalHeadcount": "float64",
    },
    column_mappings={},
)

_HOSPITAL_SCHOOLS = VersionedSchema(
    base=_BASE,
    versions={2025: _2025},
)


def get_hospital_schools_schema(year: int = 2025) -> InputFileSchema:
    """Return the hospital schools input schema effective for ``year``."""
    return _HOSPITAL_SCHOOLS.for_year(year)
