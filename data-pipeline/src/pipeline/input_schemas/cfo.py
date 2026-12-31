from .base import ExcelReader, InputFileSchema, VersionedSchema

_BASE = InputFileSchema(
    filename="cfo.xlsx",
    reader=ExcelReader(engine="calamine"),
    columns={
        "Companies House Number": "string",
        "Title": "string",
        "Forename 1": "string",
        "Surname": "string",
        "Direct email address": "string",
    },
    column_mappings={
        "Direct email address": "CFO email",
    },
    column_eval={
        "CFO name": "`Title`.str.cat([`Forename 1`, `Surname`], sep=' ')",
    },
)

# 2024+: Title dropped and columns prefixed with "CFO "
_2024 = _BASE.evolve(
    columns={
        "Companies House Number": "string",
        "CFO forename": "string",
        "CFO surname": "string",
        "CFO email": "string",
    },
    column_mappings={
        "CFO forename": "Forename 1",
        "CFO surname": "Surname",
    },
    column_eval={
        "CFO name": "`Forename 1`.str.cat(`Surname`, sep=' ')",
    },
)

_CFO = VersionedSchema(
    base=_BASE,
    versions={2024: _2024},
)


def get_cfo_schema(year: int) -> InputFileSchema:
    """Return the CFO input schema effective for ``year``."""
    return _CFO.for_year(year)
