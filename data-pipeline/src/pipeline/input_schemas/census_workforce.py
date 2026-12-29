from .base import (
    CsvReader,
    ExcelReader,
    InputFileSchema,
    VersionedSchema,
    strict_year_lookup,
)
from .utils import evolve_schema

_WORKFORCE_NA = ("x", "u", "c", "z", ":")

_BASE = InputFileSchema(
    filename="census_workforce.xlsx",
    reader=ExcelReader(header=5, engine="calamine", na_values=_WORKFORCE_NA),
    index_col="URN",
    columns={
        "URN": "Int64",
        "Total Number of Non-Classroom-based School Support Staff, (Other school support staff plus Administrative staff plus Technicians and excluding Auxiliary staff (Full-Time Equivalent)": "float",
        "Total Number of Non Classroom-based School Support Staff, Excluding Auxiliary Staff (Headcount)": "float",
        "Teachers with Qualified Teacher Status (%) (Headcount)": "float",
        "Total Number of Teaching Assistants (Full-Time Equivalent)": "float",
        "Total Number of Teaching Assistants (Headcount)": "float",
        "Total School Workforce (Full-Time Equivalent)": "float",
        "Total Number of Teachers (Full-Time Equivalent)": "float",
        "Total Number of Teachers (Headcount)": "float",
        "Total Number of Teachers in the Leadership Group (Headcount)": "float",
        "Total Number of Teachers in the Leadership Group (Full-time Equivalent)": "float",
        "Total Number of Auxiliary Staff (Full-Time Equivalent)": "float",
        "Total Number of Auxiliary Staff (Headcount)": "float",
        "Total School Workforce (Headcount)": "float",
    },
    column_eval={
        "SeniorLeadershipHeadcount": "`Total Number of Teachers in the Leadership Group (Headcount)`",
        "SeniorLeadershipFTE": "`Total Number of Teachers in the Leadership Group (Full-time Equivalent)`",
    },
)

# 2024: Header shifted to row 8 and support-staff / FTE columns were split
_2024 = _BASE.evolve(
    reader=ExcelReader(header=8, engine="calamine", na_values=_WORKFORCE_NA),
    columns={
        "URN": "Int64",
        "Total Number of Other School Support Staff (FTE)": "float",
        "Total Number of Other School Support Staff (Headcount)": "float",
        "Total Number of Technicians (FTE)": "float",
        "Total Number of Technicians (Headcount)": "float",
        "Total Number of Leadership Non-Teachers (FTE)": "float",
        "Total Number of Leadership Non-Teachers (Headcount)": "float",
        "Total Number of School Business Professionals (FTE)": "float",
        "Total Number of School Business Professionals (Headcount)": "float",
        "Total Number of Administrative Staff (FTE)": "float",
        "Total Number of Administrative Staff (Headcount)": "float",
        "Teachers with Qualified Teacher Status (%) (Headcount)": "float",
        "Total Number of Teaching Assistants (FTE)": "float",
        "Total Number of Teaching Assistants (Headcount)": "float",
        "Total School Workforce (FTE)": "float",
        "Total School Workforce (Headcount)": "float",
        "Total Number of Teachers (FTE)": "float",
        "Total Number of Teachers (Headcount)": "float",
        "Total Number of Teachers in the Leadership Group (FTE)": "float",
        "Total Number of Teachers in the Leadership Group (Headcount)": "float",
        "Total Number of Auxiliary Staff (FTE)": "float",
        "Total Number of Auxiliary Staff (Headcount)": "float",
    },
    column_mappings={
        "Total Number of Teaching Assistants (FTE)": "Total Number of Teaching Assistants (Full-Time Equivalent)",
        "Total School Workforce (FTE)": "Total School Workforce (Full-Time Equivalent)",
        "Total Number of Teachers (FTE)": "Total Number of Teachers (Full-Time Equivalent)",
        "Total Number of Teachers in the Leadership Group (FTE)": "Total Number of Teachers in the Leadership Group (Full-time Equivalent)",
        "Total Number of Auxiliary Staff (FTE)": "Total Number of Auxiliary Staff (Full-Time Equivalent)",
    },
    column_eval={
        "Total Number of Non-Classroom-based School Support Staff, (Other school support staff plus Administrative staff plus Technicians and excluding Auxiliary staff (Full-Time Equivalent)": "`Total Number of Other School Support Staff (FTE)` + `Total Number of Technicians (FTE)` + `Total Number of Leadership Non-Teachers (FTE)` + `Total Number of School Business Professionals (FTE)` + `Total Number of Administrative Staff (FTE)`",
        "Total Number of Non Classroom-based School Support Staff, Excluding Auxiliary Staff (Headcount)": "`Total Number of Other School Support Staff (Headcount)` + `Total Number of Technicians (Headcount)` + `Total Number of Leadership Non-Teachers (Headcount)` + `Total Number of School Business Professionals (Headcount)` + `Total Number of Administrative Staff (Headcount)`",
        "SeniorLeadershipHeadcount": "`Total Number of Teachers in the Leadership Group (Headcount)` + `Total Number of Leadership Non-Teachers (Headcount)`",
        "SeniorLeadershipFTE": "`Total Number of Teachers in the Leadership Group (Full-time Equivalent)` + `Total Number of Leadership Non-Teachers (FTE)`",
    },
)

# 2025: Added LAEstab column
_2025 = _2024.evolve(
    columns=evolve_schema(_2024.columns, additions={"LAEstab": "Int64"}),
)

# 2026+: Header shifted to row 0
_2026 = _2025.evolve(
    reader=ExcelReader(header=0, engine="calamine", na_values=_WORKFORCE_NA),
)

_WORKFORCE_CENSUS = VersionedSchema(
    base=_BASE,
    versions={2024: _2024, 2025: _2025, 2026: _2026},
)

# Pre-2026 uses the historical 2010-2024 extract; 2026 moved to 2010-2025 UTF-8 CSV
_HTB_FILENAMES = {
    2021: "Workforce_2010_2024_fte_hc_nat_reg_la_sch.csv",
    2022: "Workforce_2010_2024_fte_hc_nat_reg_la_sch.csv",
    2023: "Workforce_2010_2024_fte_hc_nat_reg_la_sch.csv",
    2024: "Workforce_2010_2024_fte_hc_nat_reg_la_sch.csv",
    2025: "Workforce_2010_2024_fte_hc_nat_reg_la_sch.csv",
    2026: "Workforce_2010_2025_fte_hc_sch.csv",
}

_HTB_BASE = InputFileSchema(
    reader=CsvReader(encoding="latin-1", na_values=("x",)),
    columns={
        "time_period": "Int64",
        "school_urn": "Int64",
        "fte_head_teachers": "float",
        "fte_deputy_head_teachers": "float",
        "fte_assistant_head_teachers": "float",
        "hc_head_teachers": "float",
        "hc_deputy_head_teachers": "float",
        "hc_assistant_head_teachers": "float",
    },
)

_HTB_2026 = _HTB_BASE.evolve(
    reader=CsvReader(encoding=None, na_values=("x",)),
)

_HEAD_TEACHER_BREAKDOWNS = VersionedSchema(
    base=_HTB_BASE,
    versions={2026: _HTB_2026},
)


def get_workforce_census_schema(year: int) -> InputFileSchema:
    """Return the workforce census input schema effective for ``year``."""
    return _WORKFORCE_CENSUS.for_year(year)


def get_head_teacher_breakdowns_schema(year: int) -> InputFileSchema:
    """Return the head teacher breakdowns schema configured for ``year``."""
    filename = strict_year_lookup(
        _HTB_FILENAMES, year, "head teacher breakdowns filename"
    )
    return _HEAD_TEACHER_BREAKDOWNS.for_year(year).evolve(filename=filename)
