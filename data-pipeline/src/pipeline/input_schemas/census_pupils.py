from .base import CsvReader, InputFileSchema, VersionedSchema
from .utils import evolve_schema

_BASE = InputFileSchema(
    filename="census_pupils.csv",
    reader=CsvReader(encoding="cp1252", na_values=("x", "u", "c", "z")),
    index_col="URN",
    columns={
        "URN": "Int64",
        "% of pupils known to be eligible for free school meals": "float",
        "headcount of pupils": "float",
        "fte pupils": "float",
        "Number of early year pupils (years E1 and E2)": "float",
        "Number of nursery pupils (years N1 and N2)": "float",
        "Full time boys Year group 12": "float",
        "Full time girls Year group 12": "float",
        "Full time boys Year group 13": "float",
        "Full time girls Year group 13": "float",
    },
)

# 2023: Dual subsidiary registrations column added
_2023 = _BASE.evolve(
    columns=evolve_schema(
        _BASE.columns,
        additions={"number_of_dual_subsidiary_registrations": "float"},
    ),
    column_mappings={
        "number_of_dual_subsidiary_registrations": "Pupil Dual Registrations",
    },
)

# 2024: Lowercase urn, sixth-form column renames, plus EAL % and boarders
_2024 = _2023.evolve(
    columns=evolve_schema(
        _2023.columns,
        renames={
            "URN": "urn",
            "Full time boys Year group 12": "full-time male Year group 12",
            "Full time girls Year group 12": "full-time female Year group 12",
            "Full time boys Year group 13": "full-time male Year group 13",
            "Full time girls Year group 13": "full-time female Year group 13",
        },
        additions={
            "% of pupils whose first language is known or believed to be other than English": "float",
            "total boarders": "float",
        },
    ),
    column_mappings=evolve_schema(
        _2023.column_mappings,
        additions={
            "urn": "URN",
            "full-time male Year group 12": "Full time boys Year group 12",
            "full-time female Year group 12": "Full time girls Year group 12",
            "full-time male Year group 13": "Full time boys Year group 13",
            "full-time female Year group 13": "Full time girls Year group 13",
        },
    ),
)

# 2025+: Added laestab and raw FSM/EAL pupil counts
_2025 = _2024.evolve(
    columns=evolve_schema(
        _2024.columns,
        additions={
            "laestab": "Int64",
            "number of pupils known to be eligible for free school meals": "float",
            "number of pupils whose first language is known or believed to be other than English": "float",
        },
    ),
    column_mappings=evolve_schema(
        _2024.column_mappings,
        additions={"laestab": "LAEstab"},
    ),
)

_PUPIL_CENSUS = VersionedSchema(
    base=_BASE,
    versions={2023: _2023, 2024: _2024, 2025: _2025},
)

_JOINED_CENSUS_EVAL: VersionedSchema[dict[str, str]] = VersionedSchema(
    base={},
    versions={2025: {"LAEstab": "`LAEstab_workforce`.fillna(`LAEstab_pupil`)"}},
)


def get_pupil_census_schema(year: int) -> InputFileSchema:
    """Return the pupil census input schema effective for ``year``."""
    return _PUPIL_CENSUS.for_year(year)


def get_joined_census_eval(year: int) -> dict[str, str]:
    """Return post-join eval expressions for merged census data for ``year``."""
    return _JOINED_CENSUS_EVAL.for_year(year)
