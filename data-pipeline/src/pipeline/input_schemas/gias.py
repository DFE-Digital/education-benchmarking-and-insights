from .base import CsvReader, InputFileSchema, VersionedSchema
from .utils import evolve_schema

_BASE = InputFileSchema(
    filename="gias.csv",
    reader=CsvReader(encoding="cp1252"),
    index_col="URN",
    columns={
        "URN": "Int64",
        "UKPRN": "Int64",
        "LA (code)": "Int64",
        "LA (name)": "string",
        "EstablishmentNumber": "Int64",
        "EstablishmentName": "string",
        "TypeOfEstablishment (code)": "Int64",
        "TypeOfEstablishment (name)": "string",
        "OpenDate": "string",
        "CloseDate": "string",
        "PhaseOfEducation (code)": "Int64",
        "PhaseOfEducation (name)": "string",
        "Boarders (code)": "Int64",
        "Boarders (name)": "string",
        "NurseryProvision (name)": "string",
        "OfficialSixthForm (code)": "Int64",
        "OfficialSixthForm (name)": "string",
        "AdmissionsPolicy (code)": "Int64",
        "AdmissionsPolicy (name)": "string",
        "OfstedLastInsp": "string",
        "Postcode": "string",
        "SchoolWebsite": "string",
        "TelephoneNum": "string",
        "GOR (name)": "string",
        "OfstedRating (name)": "string",
        "MSOA (code)": "string",
        "LSOA (code)": "string",
        "StatutoryLowAge": "Int64",
        "StatutoryHighAge": "Int64",
        "Street": "string",
        "Locality": "string",
        "Address3": "string",
        "Town": "string",
        "County (name)": "string",
        "SpecialClasses (name)": "string",
    },
)

# 2024: Ofsted columns removed from GIAS export
_2024 = _BASE.evolve(
    columns=evolve_schema(
        _BASE.columns,
        removals=["OfstedLastInsp", "OfstedRating (name)"],
    ),
)

# 2025+: Establishment status, geography, gender, and federation columns added
_2025 = _2024.evolve(
    columns=evolve_schema(
        _2024.columns,
        additions={
            "EstablishmentStatus (name)": "string",
            "EstablishmentTypeGroup (name)": "string",
            "UrbanRural (name)": "string",
            "Easting": "Int64",
            "Northing": "Int64",
            "Gender (name)": "string",
            "Federations (code)": "string",
            "Federations (name)": "string",
        },
    ),
)

_GIAS = VersionedSchema(
    base=_BASE,
    versions={2024: _2024, 2025: _2025},
)


def get_gias_schema(year: int) -> InputFileSchema:
    """Return the GIAS input schema effective for ``year``."""
    return _GIAS.for_year(year)
