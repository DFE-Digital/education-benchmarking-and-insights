from .base import HighNeedsPlacesSchema, VersionedSchema, strict_year_lookup

_HNP_FILENAMES = {
    2023: "High_needs_place_numbers_for_the_2022_to_2023_academic_year_September_2023_FINAL_v1.0.ods",
    2024: "High_needs_place_numbers_for_the_2023_to_2024_academic_year_September_2024_FINAL_v1.0.ods",
    2025: "High_needs_place_numbers_for_the_2024_to_2025_academic_year_September_2025_FINAL_v1.0.ods",
    2026: "High_needs_place_numbers_for_2025_to_2026_AY_October_2026.xlsx",
}

# 2026+ Excel source uses CRLF in multi-line column headers instead of LF
_LINE_BREAK = VersionedSchema(base="\n", versions={2026: "\r\n"})

primary = "Primary"
secondary = "Secondary"

PRIMARY_PLACES_6K = "PrimaryPlaces6000"
PRIMARY_PLACES_10K = "PrimaryPlaces10000"
SECONDARY_PLACES_6K = "SecondaryPlaces6000"
SECONDARY_PLACES_10K = "SecondaryPlaces10000"


def get_high_needs_places_schema(year: int) -> HighNeedsPlacesSchema:
    """Return the High Needs place numbers schema configured for ``year``."""
    filename = strict_year_lookup(_HNP_FILENAMES, year, "high needs places filename")
    lb = _LINE_BREAK.for_year(year)
    raw_columns = [
        "URN",
        f"{year - 1} to {year} mainstream academies and free schools - {lb}pre-16 SEN Unit/RP Places (@£6k)",
        f"{year - 1} to {year} mainstream academies and free schools - {lb}pre-16 SEN Unit/RP Places (@£10k)",
        f"{year - 1} to {year}  mainstream free schools and academies - 16 to 18 places",
    ]
    normalised_columns = (
        f"{year - 1} to {year} mainstream academies and free schools - pre-16 SEN Unit/RP Places (@£6k)",
        f"{year - 1} to {year} mainstream academies and free schools - pre-16 SEN Unit/RP Places (@£10k)",
        f"{year - 1} to {year}  mainstream free schools and academies - 16 to 18 places",
    )
    return HighNeedsPlacesSchema(
        filename=filename,
        raw_columns=raw_columns,
        normalised_columns=normalised_columns,
    )
