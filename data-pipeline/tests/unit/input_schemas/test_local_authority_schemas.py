from pipeline.input_schemas import (
    CsvReader,
    ExcelReader,
    get_la_sen2_schema,
    get_la_statistical_neighbours_schema,
    get_ons_population_schema,
    get_s251_budget_schema,
    get_s251_common_schema,
    get_s251_outturn_schema,
)


def test_s251_common_schema():
    s2024 = get_s251_common_schema(2024)
    s2027 = get_s251_common_schema(2027)

    assert s2024.index_col == ["new_la_code", "old_la_code"]
    assert len(s2024.column_mappings) == 32
    assert "TotalHighNeeds" in s2024.column_eval
    assert len(s2024.output_columns) == 33
    assert s2027 == s2024


def test_s251_budget_schema_evolution():
    s2024 = get_s251_budget_schema(2024)
    s2025 = get_s251_budget_schema(2025)
    s2026 = get_s251_budget_schema(2026)
    s2027 = get_s251_budget_schema(2027)

    assert isinstance(s2024.reader, CsvReader)
    assert s2024.reader.encoding == "utf-8"
    assert s2024.year_digits == 6
    assert s2024.index_col == ["new_la_code", "old_la_code"]
    assert s2024.raw_column_mappings == {}
    assert s2025 == s2024

    assert isinstance(s2026.reader, ExcelReader)
    assert s2026.reader.sheet_name == "Planned_expenditure"
    assert s2026.reader.header == 1
    assert s2026.year_digits == 4
    assert s2026.index_col == ["old_la_code"]
    assert "Financial year" in s2026.columns
    assert s2026.raw_column_mappings["Financial year"] == "time_period"
    assert (
        "1.2.5 SEN support services__net_planned_expenditure" in s2026.column_mappings
    )
    assert (
        "1.2.1 Top-up funding – maintained schools__net_per_capita_planned_expenditure"
        not in s2026.column_mappings
    )
    assert s2027 == s2026


def test_s251_outturn_schema_evolution():
    s2024 = get_s251_outturn_schema(2024)
    s2025 = get_s251_outturn_schema(2025)
    s2026 = get_s251_outturn_schema(2026)
    s2027 = get_s251_outturn_schema(2027)

    assert isinstance(s2024.reader, CsvReader)
    assert s2024.reader.encoding == "cp1252"
    assert s2024.year_digits == 6
    assert "1.2.5 SEN support services__net_expenditure" not in s2024.column_mappings

    assert isinstance(s2025.reader, CsvReader)
    assert "1.2.5 SEN support services__net_expenditure" in s2025.column_mappings
    assert len(s2025.column_mappings) == len(s2024.column_mappings) + 8

    assert isinstance(s2026.reader, ExcelReader)
    assert s2026.reader.sheet_name == "LA_expenditure_by_year"
    assert s2026.reader.header == 0
    assert "Description" in s2026.columns
    assert s2026.raw_column_mappings["Description"] == "category_of_expenditure"
    assert (
        "1.2.1 Top-up funding – maintained schools__net_per_capita_expenditure"
        not in s2026.column_mappings
    )
    assert "1.2.5 SEN support services__net_expenditure" in s2026.column_mappings
    assert s2027 == s2026


def test_la_sen2_schema_evolution():
    s2024 = get_la_sen2_schema(2024)
    s2025 = get_la_sen2_schema(2025)
    s2026 = get_la_sen2_schema(2026)
    s2027 = get_la_sen2_schema(2027)

    assert s2024.filename == "sen2_estab_caseload.csv"
    assert s2024.caseload is None
    assert "`Special school__Hospital School`" in s2024.column_eval["EHCPHospital"]

    assert s2025.filename == "caseload.csv"
    assert s2025.caseload is not None
    assert "special_academy_free" in s2025.caseload.column_mappings
    assert "special_academy_free" in s2025.columns
    assert "special_academy_free" in s2025.reader.na_values
    assert "old_la_code" in s2025.reader.na_values
    assert s2025.caseload.output_columns == s2024.columns
    assert "`Special school__Hospital School`" not in s2025.column_eval["EHCPHospital"]

    assert s2026.filename == "caseload.csv"
    assert s2026.caseload is not None
    assert "special_academy_free" not in s2026.caseload.column_mappings
    assert "special_academy_free" not in s2026.columns
    assert "special_academy_free" not in s2026.reader.na_values
    assert "special_academy" in s2026.caseload.column_mappings
    assert "special_academy" in s2026.columns
    assert "special_academy" in s2026.reader.na_values
    assert "special_free_school" in s2026.caseload.column_mappings
    assert "special_free_school" in s2026.columns
    assert "special_free_school" in s2026.reader.na_values
    assert s2026.caseload.output_columns == s2024.columns
    assert s2027 == s2026


def test_la_statistical_neighbours_schema():
    s2024 = get_la_statistical_neighbours_schema(2024)
    s2027 = get_la_statistical_neighbours_schema(2027)

    assert s2024.filename == "High-needs-local-authority-benchmarking-tool.xlsm"
    assert isinstance(s2024.reader, ExcelReader)
    assert s2024.reader.sheet_name == "SNsWithNewDorsetBCP"
    assert s2024.index_col == "LA number"
    assert s2024.column_mappings["SN1.1"] == "SN1Prox"
    assert s2027 == s2024


def test_la_ons_population_schema_does_not_mutate_shared_state():
    s2024 = get_ons_population_schema(2024)
    s2025 = get_ons_population_schema(2025)

    assert s2024.filename == "2018 SNPP Population persons.csv"
    assert s2024.index_col == "AREA_CODE"
    assert s2024.columns == {
        "AREA_CODE": "string",
        "AGE_GROUP": "string",
        "2023": "float",
    }
    assert s2025.columns == {
        "AREA_CODE": "string",
        "AGE_GROUP": "string",
        "2024": "float",
    }
    assert "2024" not in s2024.columns
