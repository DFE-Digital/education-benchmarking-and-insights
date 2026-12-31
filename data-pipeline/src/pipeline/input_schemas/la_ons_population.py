from .base import CsvReader, InputFileSchema, VersionedSchema
from .utils import evolve_schema

_BASE = InputFileSchema(
    filename="2018 SNPP Population persons.csv",
    reader=CsvReader(),
    index_col="AREA_CODE",
    columns={
        "AREA_CODE": "string",
        "AGE_GROUP": "string",
    },
)

_LA_ONS_POPULATION = VersionedSchema(base=_BASE)


def get_ons_population_schema(year: int) -> InputFileSchema:
    """Return the ONS LA population input schema for ``year`` (using ``year - 1`` column)."""
    base = _LA_ONS_POPULATION.for_year(year)
    return base.evolve(
        columns=evolve_schema(base.columns, additions={str(year - 1): "float"}),
    )
