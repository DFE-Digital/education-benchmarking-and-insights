import pytest

from pipeline.input_schemas import (
    CsvReader,
    ExcelReader,
    get_aar_academies_schema,
    get_aar_central_services_schema,
    get_bfr_3y_schema,
    get_bfr_sofa_schema,
    get_cfo_schema,
    get_cfr_raw_schema,
    get_gias_schema,
    get_head_teacher_breakdowns_schema,
    get_joined_census_eval,
    get_maintained_schools_master_list_schema,
    get_pupil_census_schema,
    get_workforce_census_schema,
)


def test_aar_academies_schema_evolution():
    s2022 = get_aar_academies_schema(2022)
    s2023 = get_aar_academies_schema(2023)
    s2024 = get_aar_academies_schema(2024)
    s2025 = get_aar_academies_schema(2025)
    s2027 = get_aar_academies_schema(2027)

    assert s2022.filename == "aar.csv"
    assert s2022.index_col == "URN"
    assert s2022.reader == CsvReader(encoding="utf-8")
    assert "BNCH11123-BAI011-A (Academies - Income)" not in s2022.columns
    assert s2022.column_eval == {"BNCH11123-BAI011-A (Academies - Income)": "0.0"}

    assert "BNCH11123-BAI011-A (Academies - Income)" in s2023.columns
    assert s2023.column_eval == {}

    assert "BAI050-T" in s2024.columns
    assert (
        s2024.column_mappings["BAI011-A"] == "BNCH11123-BAI011-A (Academies - Income)"
    )
    assert set(s2024.column_eval.keys()) == {
        "BNCH11110T (EFA Revenue Grants)",
        "BNCH11300T (Voluntary income)",
        "BNCH11400T (Investment income)",
    }
    assert s2025 == s2024
    assert s2027 == s2024


def test_aar_central_services_schema_evolution():
    s2022 = get_aar_central_services_schema(2022)
    s2023 = get_aar_central_services_schema(2023)
    s2024 = get_aar_central_services_schema(2024)
    s2027 = get_aar_central_services_schema(2027)

    assert s2022.filename == "aar_cs.csv"
    assert s2022.index_col == "Lead_UPIN"
    assert "BNCH11123-BTI011-A (MAT Central services - Income)" not in s2022.columns
    assert s2022.column_eval == {
        "BNCH11123-BTI011-A (MAT Central services - Income)": "0.0"
    }

    assert "BNCH11123-BTI011-A (MAT Central services - Income)" in s2023.columns
    assert s2023.column_eval == {}

    assert "BTI050" in s2024.columns
    assert (
        s2024.column_mappings["BTI011-A"]
        == "BNCH11123-BTI011-A (MAT Central services - Income)"
    )
    assert "BNCH11131 (DfE Family Revenue Grants)" in s2024.column_eval
    assert s2027 == s2024


def test_gias_schema_evolution():
    s2023 = get_gias_schema(2023)
    s2024 = get_gias_schema(2024)
    s2025 = get_gias_schema(2025)
    s2027 = get_gias_schema(2027)

    assert s2023.filename == "gias.csv"
    assert s2023.reader == CsvReader(encoding="cp1252")
    assert "OfstedLastInsp" in s2023.columns
    assert "OfstedRating (name)" in s2023.columns

    assert "OfstedLastInsp" not in s2024.columns
    assert "OfstedRating (name)" not in s2024.columns
    assert "EstablishmentStatus (name)" not in s2024.columns

    assert "EstablishmentStatus (name)" in s2025.columns
    assert "Federations (name)" in s2025.columns
    assert s2027 == s2025


def test_pupil_census_and_joined_eval_evolution():
    s2022 = get_pupil_census_schema(2022)
    s2023 = get_pupil_census_schema(2023)
    s2024 = get_pupil_census_schema(2024)
    s2025 = get_pupil_census_schema(2025)
    s2027 = get_pupil_census_schema(2027)

    assert s2022.filename == "census_pupils.csv"
    assert s2022.reader == CsvReader(encoding="cp1252", na_values=("x", "u", "c", "z"))
    assert "number_of_dual_subsidiary_registrations" not in s2022.columns
    assert s2022.column_mappings == {}

    assert "number_of_dual_subsidiary_registrations" in s2023.columns
    assert (
        s2023.column_mappings["number_of_dual_subsidiary_registrations"]
        == "Pupil Dual Registrations"
    )

    assert "urn" in s2024.columns
    assert "URN" not in s2024.columns
    assert s2024.column_mappings["urn"] == "URN"
    assert "total boarders" in s2024.columns

    assert "laestab" in s2025.columns
    assert s2025.column_mappings["laestab"] == "LAEstab"
    assert s2027 == s2025

    assert get_joined_census_eval(2024) == {}
    assert get_joined_census_eval(2025) == {
        "LAEstab": "`LAEstab_workforce`.fillna(`LAEstab_pupil`)"
    }
    assert get_joined_census_eval(2027) == get_joined_census_eval(2025)


def test_workforce_census_and_head_teacher_breakdowns_evolution():
    s2023 = get_workforce_census_schema(2023)
    s2024 = get_workforce_census_schema(2024)
    s2025 = get_workforce_census_schema(2025)
    s2026 = get_workforce_census_schema(2026)
    s2027 = get_workforce_census_schema(2027)

    assert s2023.reader == ExcelReader(
        header=5, engine="calamine", na_values=("x", "u", "c", "z", ":")
    )
    assert len(s2023.column_eval) == 2

    assert s2024.reader.header == 8
    assert "LAEstab" not in s2024.columns
    assert len(s2024.column_eval) == 4
    assert len(s2024.column_mappings) == 5

    assert "LAEstab" in s2025.columns
    assert s2025.reader.header == 8

    assert s2026.reader.header == 0
    assert s2026.columns == s2025.columns
    assert s2027 == s2026

    htb2021 = get_head_teacher_breakdowns_schema(2021)
    htb2025 = get_head_teacher_breakdowns_schema(2025)
    htb2026 = get_head_teacher_breakdowns_schema(2026)

    assert htb2021.filename == "Workforce_2010_2024_fte_hc_nat_reg_la_sch.csv"
    assert htb2021.reader == CsvReader(encoding="latin-1", na_values=("x",))
    assert htb2025 == htb2021
    assert htb2026.filename == "Workforce_2010_2025_fte_hc_sch.csv"
    assert htb2026.reader == CsvReader(encoding=None, na_values=("x",))

    with pytest.raises(
        ValueError, match="No head teacher breakdowns filename configured for year 2027"
    ):
        get_head_teacher_breakdowns_schema(2027)


def test_cfo_schema_evolution():
    s2021 = get_cfo_schema(2021)
    s2023 = get_cfo_schema(2023)
    s2024 = get_cfo_schema(2024)
    s2027 = get_cfo_schema(2027)

    assert s2021.filename == "cfo.xlsx"
    assert s2021.reader == ExcelReader(engine="calamine")
    assert "Title" in s2021.columns
    assert s2023 == s2021

    assert "Title" not in s2024.columns
    assert "CFO forename" in s2024.columns
    assert s2024.column_mappings == {
        "CFO forename": "Forename 1",
        "CFO surname": "Surname",
    }
    assert s2027 == s2024


def test_cfr_raw_schema_evolution():
    s2025 = get_cfr_raw_schema(2025)
    s2026 = get_cfr_raw_schema(2026)
    s2027 = get_cfr_raw_schema(2027)

    assert s2025.filename == "CFR_24-25_Data.csv"
    assert "I18c" in s2025.columns
    assert "I18d" in s2025.columns

    assert s2026.filename == "CFR_25-26_Data.csv"
    assert "I18c" not in s2026.columns
    assert "I18d" not in s2026.columns

    assert s2027.filename == "CFR_26-27_Data.csv"
    assert s2027.columns == s2026.columns


def test_maintained_schools_master_list_schema_evolution():
    s2024 = get_maintained_schools_master_list_schema(2024)
    s2025 = get_maintained_schools_master_list_schema(2025)
    s2027 = get_maintained_schools_master_list_schema(2027)

    assert s2024.filename == "maintained_schools_master_list.csv"
    assert s2024.reader == CsvReader(encoding="unicode-escape")
    assert "E20  ICT learning resources" in s2024.columns
    assert "E20A  Connectivity" not in s2024.columns

    assert "E20  ICT learning resources" not in s2025.columns
    assert "E20A  Connectivity" in s2025.columns
    assert "E20G  IT support" in s2025.columns
    assert (
        "E20A  Connectivity"
        in s2025.column_eval["Educational ICT_ICT learning resources"]
    )
    assert s2027 == s2025


def test_bfr_schemas_evolution():
    sofa_2024 = get_bfr_sofa_schema(2024)
    sofa_2025 = get_bfr_sofa_schema(2025)
    sofa_2027 = get_bfr_sofa_schema(2027)

    assert sofa_2024.filename == "BFR_SOFA_raw.csv"
    assert "Y3P1" not in sofa_2024.columns
    assert "Y3P1" in sofa_2025.columns
    assert "Y3P2" in sofa_2025.columns
    assert sofa_2027 == sofa_2025

    bfr_3y_2024 = get_bfr_3y_schema(2024)
    bfr_3y_2027 = get_bfr_3y_schema(2027)
    assert bfr_3y_2024.filename == "BFR_3Y_raw.csv"
    assert bfr_3y_2024.column_mappings == {"TrustUPIN": "Trust UPIN"}
    assert bfr_3y_2027 == bfr_3y_2024
