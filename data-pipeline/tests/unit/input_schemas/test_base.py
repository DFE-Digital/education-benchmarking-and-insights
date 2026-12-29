from dataclasses import FrozenInstanceError

import pytest

from pipeline.input_schemas import (
    CsvReader,
    DsgSchema,
    ExcelReader,
    HighNeedsPlacesSchema,
    IlrFileSchema,
    InputFileSchema,
    PivotSpec,
    S251FileSchema,
    Sen2CaseloadSpec,
    Sen2FileSchema,
    VersionedSchema,
    strict_year_lookup,
)


def test_input_file_schema_defaults_usecols_and_evolve():
    schema = InputFileSchema(
        columns={"URN": "Int64", "Name": "string"},
        filename="schools.csv",
        index_col="URN",
    )

    assert isinstance(schema.reader, CsvReader)
    assert schema.usecols == ["URN", "Name"]
    assert schema.column_mappings == {}
    assert schema.column_eval == {}

    evolved = schema.evolve(
        filename="schools.xlsx",
        reader=ExcelReader(sheet_name="Data", header=2),
        column_mappings={"Name": "SchoolName"},
    )
    assert evolved.columns == {"URN": "Int64", "Name": "string"}
    assert evolved.filename == "schools.xlsx"
    assert evolved.reader == ExcelReader(sheet_name="Data", header=2)
    assert evolved.column_mappings == {"Name": "SchoolName"}
    assert schema.filename == "schools.csv"

    with pytest.raises(FrozenInstanceError):
        schema.filename = "other.csv"  # type: ignore[misc]


def test_pivot_spec_and_s251_file_schema():
    pivot = PivotSpec(
        index=["old_la_code"],
        columns=["category"],
        values=["net"],
    )
    assert pivot.to_kwargs() == {
        "index": ["old_la_code"],
        "columns": ["category"],
        "values": ["net"],
    }

    s251 = S251FileSchema(
        columns={"old_la_code": "Int64"},
        filename="budget.csv",
        raw_column_mappings={"Local authority number": "old_la_code"},
        pivot=pivot,
        year_digits=4,
    )
    assert s251.pivot is pivot
    assert s251.year_digits == 4
    assert s251.raw_column_mappings == {"Local authority number": "old_la_code"}


def test_sen2_specs_and_evolve():
    caseload = Sen2CaseloadSpec(
        id_vars=["old_la_code"],
        column_mappings={"ehcplans": "Total"},
        group_rules={"Total": "Total"},
        na_columns=["Hospital School"],
    )
    evolved_caseload = caseload.evolve(na_columns=[])
    assert evolved_caseload.na_columns == []
    assert caseload.na_columns == ["Hospital School"]

    sen2 = Sen2FileSchema(
        columns={"old_la_code": "Int64"},
        pivot=PivotSpec(index=["old_la_code"], columns=["type"], values=["num"]),
        caseload=caseload,
    )
    assert sen2.caseload is caseload


def test_ilr_dsg_and_high_needs_places_schemas():
    fsm = InputFileSchema(columns={"UKPRN Current": "Int64"}, reader=ExcelReader())
    ehcp = InputFileSchema(columns={"UKPRN Current": "Int64"}, reader=ExcelReader())
    ilr = IlrFileSchema(
        filename="ILR.xlsx",
        fsm=fsm,
        ehcp=ehcp,
        combined_column_mappings={"Grand Total": "Number of pupils"},
    )
    evolved_ilr = ilr.evolve(filename="ILR_v2.xlsx")
    assert evolved_ilr.filename == "ILR_v2.xlsx"
    assert ilr.filename == "ILR.xlsx"

    dsg = DsgSchema(filename="dsg.ods", high_needs_block_col="Total [H]")
    assert dsg.filename == "dsg.ods"
    assert dsg.high_needs_block_col == "Total [H]"

    hnp = HighNeedsPlacesSchema(
        filename="hnp.xlsx",
        raw_columns=["URN", "6k"],
        normalised_columns=("6k", "10k", "16_18"),
    )
    assert hnp.sheet_name == "High_Needs_Places"
    assert hnp.header == 3
    assert hnp.engine == "calamine"


def test_versioned_schema_resolution():
    static_versioned = VersionedSchema(base="base_only")
    assert static_versioned.for_year(2020) == "base_only"
    assert static_versioned.for_year(2027) == "base_only"

    versioned = VersionedSchema(
        base="v_base",
        versions={2024: "v_2024", 2026: "v_2026"},
    )
    assert versioned.for_year(2022) == "v_base"
    assert versioned.for_year(2024) == "v_2024"
    assert versioned.for_year(2025) == "v_2024"
    assert versioned.for_year(2026) == "v_2026"
    assert versioned.for_year(2027) == "v_2026"


def test_strict_year_lookup():
    filenames = {2025: "f_2025.ods", 2026: "f_2026.ods"}
    assert strict_year_lookup(filenames, 2025, "DSG filename") == "f_2025.ods"

    with pytest.raises(ValueError, match="No DSG filename configured for year 2027"):
        strict_year_lookup(filenames, 2027, "DSG filename")
