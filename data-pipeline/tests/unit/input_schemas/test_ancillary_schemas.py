import pytest

from pipeline.input_schemas import (
    CsvReader,
    ExcelReader,
    get_cdc_schema,
    get_dsg_schema,
    get_gias_links_schema,
    get_high_exec_pay_schema,
    get_high_needs_places_schema,
    get_hospital_schools_schema,
    get_ilr_schema,
    get_ks2_schema,
    get_ks4_schema,
    get_lookup_la_schema,
    get_pru_schema,
    get_sen_schema,
)


def test_static_csv_and_excel_ancillary_schemas():
    cdc = get_cdc_schema(2026)
    assert cdc.filename == "cdc.csv"
    assert cdc.reader == CsvReader(encoding="utf-8")
    assert cdc.index_col == "URN"
    assert get_cdc_schema(2027) == cdc

    gias_links = get_gias_links_schema(2026)
    assert gias_links.filename == "gias_links.csv"
    assert gias_links.reader == CsvReader(encoding="cp1252")
    assert gias_links.index_col == "URN"
    assert get_gias_links_schema(2027) == gias_links

    sen = get_sen_schema(2026)
    assert sen.filename == "sen.csv"
    assert sen.reader == CsvReader(encoding="cp1252")
    assert sen.index_col == "URN"
    assert len(sen.columns) == 28
    assert get_sen_schema(2027) == sen

    ks2 = get_ks2_schema(2026)
    assert ks2.filename == "ks2.xlsx"
    assert ks2.reader == ExcelReader(engine="calamine")
    assert list(ks2.columns.keys()) == [
        "URN",
        "READPROG",
        "WRITPROG",
        "MATPROG",
        "PTRWM_EXP",
    ]
    assert get_ks2_schema(2027) == ks2

    ks4 = get_ks4_schema(2026)
    assert ks4.filename == "ks4.xlsx"
    assert ks4.reader == ExcelReader(
        engine="calamine", na_values=("NP", "NE", "SUPP", "LOWCOV")
    )
    assert ks4.column_mappings["ATT8SCR"] == "AverageAttainment"
    assert get_ks4_schema(2027) == ks4

    hexp = get_high_exec_pay_schema(2026)
    assert hexp.filename == "HExP.csv"
    assert hexp.column_mappings["EntityHierarchy"] == "Company Registration Number"
    assert get_high_exec_pay_schema(2027) == hexp

    pru = get_pru_schema(2026)
    assert pru.filename == "pru.csv"
    assert pru.index_col == "LAEstab"
    assert pru.column_mappings == {"Headcount": "PRU_Headcount"}
    assert get_pru_schema(2027) == pru

    lookup_la = get_lookup_la_schema(2026)
    assert lookup_la.filename == "Lookup_LACodes.csv"
    assert lookup_la.index_col is None
    assert get_lookup_la_schema(2027) == lookup_la


def test_hospital_schools_schema_evolution():
    s2023 = get_hospital_schools_schema(2023)
    s2024 = get_hospital_schools_schema(2024)
    s2025 = get_hospital_schools_schema(2025)
    s2027 = get_hospital_schools_schema(2027)

    assert s2023.filename == "hospital_schools.csv"
    assert "LAEstab" in s2023.columns
    assert "GHSIndicator" in s2023.columns
    assert s2023.column_mappings == {}

    assert s2024.filename == "hospital_schools.csv"
    assert "LAESTAB" in s2024.columns
    assert s2024.column_mappings == {
        "LAESTAB": "LAEstab",
        "GHS_indicator": "GHSIndicator",
    }

    assert s2025 == s2023
    assert s2027 == s2025


def test_ilr_schema():
    ilr = get_ilr_schema(2026)
    assert ilr.filename == "ILR R06 cut with FSM and EHCP.xlsx"
    assert ilr.fsm.reader == ExcelReader(
        sheet_name="FSM", header=[9, 11], engine="calamine"
    )
    assert ilr.ehcp.reader == ExcelReader(
        sheet_name="EHCP", header=[9, 11], engine="calamine"
    )
    assert "Percentage Free school meals" in ilr.fsm.column_eval
    assert "Percentage SEN" in ilr.ehcp.column_eval
    assert ilr.combined_column_mappings["Grand Total"] == "Number of pupils"
    assert get_ilr_schema(2027) == ilr


def test_dsg_schema_strict_years():
    s2023 = get_dsg_schema(2023)
    s2026 = get_dsg_schema(2026)

    assert (
        s2023.filename
        == "dedicated-schools-grant_2022-to-2023_published-16-03-2023.ods"
    )
    assert "[I]" in s2023.high_needs_block_col
    assert (
        s2026.filename
        == "dedicated-schools-grant_2025-to-2026_published-24-03-2026.ods"
    )
    assert "[H]" in s2026.high_needs_block_col

    with pytest.raises(ValueError, match="No DSG filename configured for year 2027"):
        get_dsg_schema(2027)


def test_high_needs_places_schema_evolution_and_strict_years():
    s2025 = get_high_needs_places_schema(2025)
    s2026 = get_high_needs_places_schema(2026)

    assert (
        s2025.filename
        == "High_needs_place_numbers_for_the_2024_to_2025_academic_year_September_2025_FINAL_v1.0.ods"
    )
    assert "\npre-16" in s2025.raw_columns[1]
    assert "\r\npre-16" not in s2025.raw_columns[1]
    assert (
        s2025.normalised_columns[0]
        == "2024 to 2025 mainstream academies and free schools - pre-16 SEN Unit/RP Places (@£6k)"
    )

    assert (
        s2026.filename
        == "High_needs_place_numbers_for_2025_to_2026_AY_October_2026.xlsx"
    )
    assert "\r\npre-16" in s2026.raw_columns[1]
    assert (
        s2026.normalised_columns[0]
        == "2025 to 2026 mainstream academies and free schools - pre-16 SEN Unit/RP Places (@£6k)"
    )

    with pytest.raises(
        ValueError, match="No high needs places filename configured for year 2027"
    ):
        get_high_needs_places_schema(2027)
