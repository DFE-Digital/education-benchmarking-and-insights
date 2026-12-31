from .base import CsvReader, InputFileSchema, VersionedSchema

_BASE = InputFileSchema(
    filename="hospital_schools.csv",
    reader=CsvReader(),
    index_col="LAEstab",
    columns={
        "LAEstab": "Int64",
        "GHSIndicator": "string",
        "TotalHeadcount": "float64",
    },
    column_mappings={},
)

# 2024 only used uppercase LAESTAB and snake-case GHS_indicator
_2024 = _BASE.evolve(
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

_HOSPITAL_SCHOOLS = VersionedSchema(
    base=_BASE,
    versions={
        2024: _2024,
        2025: _BASE,
    },
)


def get_hospital_schools_schema(year: int = 2025) -> InputFileSchema:
    """Return the hospital schools input schema effective for ``year``."""
    return _HOSPITAL_SCHOOLS.for_year(year)
