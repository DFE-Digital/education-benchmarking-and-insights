from .base import DsgSchema, strict_year_lookup

_DSG_FILENAMES = {
    2023: "dedicated-schools-grant_2022-to-2023_published-16-03-2023.ods",
    2024: "dedicated-schools-grant_2023-to-2024_published-18-03-2024.ods",
    2025: "dedicated-schools-grant_2024-to-2025_published-31-03-2025.ods",
    2026: "dedicated-schools-grant_2025-to-2026_published-24-03-2026.ods",
}

_HIGH_NEEDS_BLOCK_COLS = {
    2023: "Total high needs block before deductions (£s) [I]  = [A] + ( [B] * [C] ) + [D] + [E] + [F] + [H]",
    2024: "Total high needs block before deductions (£s) [I]  = [A] + ( [B] * [C] ) + [D] + [E] + [F] + [H]",
    2025: "Total high needs block before deductions (£s) [G]  = [A] + ( [B] * [C] ) + [D] + [E] + [F]",
    2026: "Total high needs block before deductions (£s) [H]  = [A] + ( [B] * [C] ) + [D] + [E] + [F] + [G]",
}


def get_dsg_schema(year: int) -> DsgSchema:
    """Return the DSG filename and high needs block column configured for ``year``."""
    return DsgSchema(
        filename=strict_year_lookup(_DSG_FILENAMES, year, "DSG filename"),
        high_needs_block_col=strict_year_lookup(
            _HIGH_NEEDS_BLOCK_COLS, year, "DSG high needs block column"
        ),
    )
