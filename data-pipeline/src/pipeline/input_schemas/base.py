from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from typing import Any, Generic, Self, TypeVar

T = TypeVar("T")


@dataclass(frozen=True)
class CsvReader:
    """Reader settings for CSV input files."""

    encoding: str | None = None
    na_values: tuple[str, ...] | dict[str, tuple[str, ...]] | None = None


@dataclass(frozen=True)
class ExcelReader:
    """Reader settings for Excel or ODS input files."""

    sheet_name: str | int = 0
    header: int | list[int] | None = 0
    engine: str = "calamine"
    na_values: tuple[str, ...] | dict[str, tuple[str, ...]] | None = None


ReaderConfig = CsvReader | ExcelReader


@dataclass(frozen=True)
class InputFileSchema:
    """Declarative column contract, normalisation rules, and reader metadata."""

    columns: dict[str, str]
    filename: str | None = None
    reader: ReaderConfig = field(default_factory=CsvReader)
    index_col: str | list[str] | None = None
    column_mappings: dict[str, str] = field(default_factory=dict)
    column_eval: dict[str, str] = field(default_factory=dict)

    @property
    def usecols(self) -> list[str]:
        """Return the ordered list of expected raw column names."""
        return list(self.columns.keys())

    def evolve(self, **changes: Any) -> Self:
        """Return a shallow copy with the given field overrides applied."""
        return replace(self, **changes)


@dataclass(frozen=True)
class PivotSpec:
    """Column specification for pivoting long-format datasets."""

    index: list[str]
    columns: list[str]
    values: list[str]

    def to_kwargs(self) -> dict[str, list[str]]:
        """Return keyword arguments suitable for ``DataFrame.pivot``."""
        return {
            "index": self.index,
            "columns": self.columns,
            "values": self.values,
        }


@dataclass(frozen=True)
class S251FileSchema(InputFileSchema):
    """Schema specification for Section 251 budget and outturn files."""

    raw_column_mappings: dict[str, str] = field(default_factory=dict)
    pivot: PivotSpec | None = None
    year_digits: int = 6


@dataclass(frozen=True)
class Sen2CaseloadSpec:
    """Transformation rules for post-2024 SEN2 caseload CSV files."""

    id_vars: list[str]
    column_mappings: dict[str, str]
    group_rules: dict[str, str]
    na_columns: list[str]
    output_columns: dict[str, str] = field(default_factory=dict)

    def evolve(self, **changes: Any) -> Self:
        """Return a shallow copy with the given field overrides applied."""
        return replace(self, **changes)


@dataclass(frozen=True)
class Sen2FileSchema(InputFileSchema):
    """Schema specification for Local Authority SEN2 data."""

    pivot: PivotSpec | None = None
    caseload: Sen2CaseloadSpec | None = None


@dataclass(frozen=True)
class IlrFileSchema:
    """Combined schema specification for multi-sheet ILR workbooks."""

    filename: str
    fsm: InputFileSchema
    ehcp: InputFileSchema
    combined_column_mappings: dict[str, str]

    def evolve(self, **changes: Any) -> Self:
        """Return a shallow copy with the given field overrides applied."""
        return replace(self, **changes)


@dataclass(frozen=True)
class DsgSchema:
    """Schema metadata for Dedicated Schools Grant ODS files."""

    filename: str
    high_needs_block_col: str


@dataclass(frozen=True)
class HighNeedsPlacesSchema:
    """Schema metadata for High Needs place numbers workbooks."""

    filename: str
    raw_columns: list[str]
    normalised_columns: tuple[str, str, str]
    sheet_name: str = "High_Needs_Places"
    header: int = 3
    engine: str = "calamine"


@dataclass(frozen=True)
class VersionedSchema(Generic[T]):
    """Resolves the schema effective for a given year via carry-forward."""

    base: T
    versions: dict[int, T] = field(default_factory=dict)

    def for_year(self, year: int) -> T:
        """Return the latest version effective at or before ``year``, or ``base``."""
        applicable = [y for y in self.versions if y <= year]
        return self.versions[max(applicable)] if applicable else self.base


def strict_year_lookup(mapping: Mapping[int, T], year: int, label: str) -> T:
    """Look up an exact year entry, raising ``ValueError`` if unconfigured."""
    if year not in mapping:
        raise ValueError(
            f"No {label} configured for year {year}. "
            f"Configured years: {sorted(mapping.keys())}"
        )
    return mapping[year]
