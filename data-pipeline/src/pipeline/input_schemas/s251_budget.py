from .base import CsvReader, ExcelReader, PivotSpec, S251FileSchema, VersionedSchema
from .s251_common import S251_DEFAULT_INDEX_COL, S251_NA_VALUES
from .utils import evolve_schema

_BASE = S251FileSchema(
    filename="plannedexpenditure_schools_other_education_la_unrounded_data.csv",
    reader=CsvReader(encoding="utf-8", na_values=S251_NA_VALUES),
    index_col=S251_DEFAULT_INDEX_COL,
    columns={
        "time_period": "string",
        "time_identifier": "string",
        "geographic_level": "string",
        "country_name": "string",
        "country_code": "string",
        "region_name": "string",
        "region_code": "string",
        "la_name": "string",
        "old_la_code": "Int64",
        "new_la_code": "string",
        "category_of_planned_expenditure": "string",
        "early_years_establishments": "float",
        "primary_schools": "float",
        "secondary_schools": "float",
        "sen_and_special_schools": "float",
        "pupil_referral_units_and_alt_provision": "float",
        "post_16": "float",
        "gross_planned_expenditure": "float",
        "income": "float",
        "net_planned_expenditure": "float",
        "net_per_capita_planned_expenditure": "float",
    },
    raw_column_mappings={},
    pivot=PivotSpec(
        index=[
            "time_period",
            "time_identifier",
            "geographic_level",
            "country_name",
            "country_code",
            "region_name",
            "region_code",
            "la_name",
            "old_la_code",
            "new_la_code",
        ],
        columns=["category_of_planned_expenditure"],
        values=[
            "early_years_establishments",
            "primary_schools",
            "secondary_schools",
            "sen_and_special_schools",
            "pupil_referral_units_and_alt_provision",
            "post_16",
            "gross_planned_expenditure",
            "income",
            "net_planned_expenditure",
            "net_per_capita_planned_expenditure",
        ],
    ),
    column_mappings={
        "1.0.2 High needs place funding within Individual Schools Budget, including all pre- and post-16 place funding for maintained schools and academies__early_years_establishments": "1.0.2 EarlyYears",
        "1.0.2 High needs place funding within Individual Schools Budget, including all pre- and post-16 place funding for maintained schools and academies__primary_schools": "1.0.2 Primaries",
        "1.0.2 High needs place funding within Individual Schools Budget, including all pre- and post-16 place funding for maintained schools and academies__secondary_schools": "1.0.2 Secondary",
        "1.0.2 High needs place funding within Individual Schools Budget, including all pre- and post-16 place funding for maintained schools and academies__sen_and_special_schools": "1.0.2 SENSpecial",
        "1.0.2 High needs place funding within Individual Schools Budget, including all pre- and post-16 place funding for maintained schools and academies__pupil_referral_units_and_alt_provision": "1.0.2 APPRU",
        "1.0.2 High needs place funding within Individual Schools Budget, including all pre- and post-16 place funding for maintained schools and academies__post_16": "1.0.2 PostSchool",
        "1.0.2 High needs place funding within Individual Schools Budget, including all pre- and post-16 place funding for maintained schools and academies__net_planned_expenditure": "1.0.2 Net total",
        "1.2.3 Top-up and other funding – non-maintained and independent providers__net_planned_expenditure": "1.2.3 Net total",
        "1.2.3 Top-up and other funding – non-maintained and independent providers__early_years_establishments": "1.2.3 EarlyYears",
        "1.2.3 Top-up and other funding – non-maintained and independent providers__primary_schools": "1.2.3 Primaries",
        "1.2.3 Top-up and other funding – non-maintained and independent providers__secondary_schools": "1.2.3 Secondary",
        "1.2.3 Top-up and other funding – non-maintained and independent providers__sen_and_special_schools": "1.2.3 SENSpecial",
        "1.2.3 Top-up and other funding – non-maintained and independent providers__pupil_referral_units_and_alt_provision": "1.2.3 APPRU",
        "1.2.3 Top-up and other funding – non-maintained and independent providers__post_16": "1.2.3 PostSchool",
        "1.2.3 Top-up and other funding – non-maintained and independent providers__income": "1.2.3 Income",
        "1.2.6 Hospital education services__net_planned_expenditure": "1.2.6 Net total",
        "1.2.7 Other alternative provision services__net_planned_expenditure": "1.2.7 Net total",
        "1.2.13 Therapies and other health related services__net_planned_expenditure": "1.2.13 Net total",
        "1.2.1 Top-up funding – maintained schools__early_years_establishments": "1.2.1 Top-up funding - maintained schools__early_years_establishments",
        "1.2.1 Top-up funding – maintained schools__primary_schools": "1.2.1 Top-up funding - maintained schools__primary_schools",
        "1.2.1 Top-up funding – maintained schools__secondary_schools": "1.2.1 Top-up funding - maintained schools__secondary_schools",
        "1.2.1 Top-up funding – maintained schools__sen_and_special_schools": "1.2.1 Top-up funding - maintained schools__sen_and_special_schools",
        "1.2.1 Top-up funding – maintained schools__pupil_referral_units_and_alt_provision": "1.2.1 Top-up funding - maintained schools__pupil_referral_units_and_alt_provision",
        "1.2.1 Top-up funding – maintained schools__post_16": "1.2.1 Top-up funding - maintained schools__post_16",
        "1.2.1 Top-up funding – maintained schools__gross_planned_expenditure": "1.2.1 Top-up funding - maintained schools__gross_planned_expenditure",
        "1.2.1 Top-up funding – maintained schools__income": "1.2.1 Top-up funding - maintained schools__income",
        "1.2.1 Top-up funding – maintained schools__net_planned_expenditure": "1.2.1 Top-up funding - maintained schools__net_planned_expenditure",
        "1.2.1 Top-up funding – maintained schools__net_per_capita_planned_expenditure": "1.2.1 Top-up funding - maintained schools__net_per_capita_planned_expenditure",
        "1.2.2 Top-up funding – academies, free schools and colleges__early_years_establishments": "1.2.2 Top-up funding - academies, free schools and colleges__early_years_establishments",
        "1.2.2 Top-up funding – academies, free schools and colleges__primary_schools": "1.2.2 Top-up funding - academies, free schools and colleges__primary_schools",
        "1.2.2 Top-up funding – academies, free schools and colleges__secondary_schools": "1.2.2 Top-up funding - academies, free schools and colleges__secondary_schools",
        "1.2.2 Top-up funding – academies, free schools and colleges__sen_and_special_schools": "1.2.2 Top-up funding - academies, free schools and colleges__sen_and_special_schools",
        "1.2.2 Top-up funding – academies, free schools and colleges__pupil_referral_units_and_alt_provision": "1.2.2 Top-up funding - academies, free schools and colleges__pupil_referral_units_and_alt_provision",
        "1.2.2 Top-up funding – academies, free schools and colleges__post_16": "1.2.2 Top-up funding - academies, free schools and colleges__post_16",
        "1.2.2 Top-up funding – academies, free schools and colleges__gross_planned_expenditure": "1.2.2 Top-up funding - academies, free schools and colleges__gross_planned_expenditure",
        "1.2.2 Top-up funding – academies, free schools and colleges__income": "1.2.2 Top-up funding - academies, free schools and colleges__income",
        "1.2.2 Top-up funding – academies, free schools and colleges__net_planned_expenditure": "1.2.2 Top-up funding - academies, free schools and colleges__net_planned_expenditure",
        "1.2.2 Top-up funding – academies, free schools and colleges__net_per_capita_planned_expenditure": "1.2.2 Top-up funding - academies, free schools and colleges__net_per_capita_planned_expenditure",
        "1.4.11 SEN transport__net_planned_expenditure": "1.4.11 SEN transport Net total",
        "1.9.3 Dedicated Schools Grant carried forward to next year__gross_planned_expenditure": "1.9.3 DSG Carried Forward",
        "2.1.4 Home to school transport (pre 16): SEN transport expenditure__net_planned_expenditure": "2.1.4 Home to school transport (pre-16)",
        "2.1.6 Home to post-16 provision: SEN/ LLDD transport expenditure (aged 16-18)__net_planned_expenditure": "2.1.6 Home to school transport (16-18)",
        "2.1.7 Home to post-16 provision: SEN/ LLDD transport expenditure (aged 19-25)__net_planned_expenditure": "2.1.7 Home to school transport (19-25)",
        "2.1.1 Educational psychology service__net_planned_expenditure": "2.1.1 Educational psychology service",
        "2.1.2 SEN administration, assessment and coordination and monitoring__net_planned_expenditure": "2.1.2 SEN Admin",
    },
    column_eval={
        "1.0.2 SENSpecial and APPRU": "`1.0.2 SENSpecial`.fillna(0.0) + `1.0.2 APPRU`.fillna(0.0)",
        "1.2.1 + 1.2.2 + 1.2.4 + 1.2.11 Net total": (
            "`1.2.1 Top-up funding - maintained schools__net_planned_expenditure`.fillna(0.0) + "
            "`1.2.11 Direct payments (SEN and disability)__net_planned_expenditure`.fillna(0.0) + "
            "`1.2.2 Top-up funding - academies, free schools and colleges__net_planned_expenditure`.fillna(0.0) + "
            "`1.2.4 Additional high needs targeted funding for mainstream schools and academies__net_planned_expenditure`.fillna(0.0)"
        ),
        "1.2.1 + 1.2.2 + 1.2.4 + 1.2.11 EarlyYears": (
            "`1.2.1 Top-up funding - maintained schools__early_years_establishments`.fillna(0.0) + "
            "`1.2.11 Direct payments (SEN and disability)__early_years_establishments`.fillna(0.0) + "
            "`1.2.2 Top-up funding - academies, free schools and colleges__early_years_establishments`.fillna(0.0) + "
            "`1.2.4 Additional high needs targeted funding for mainstream schools and academies__early_years_establishments`.fillna(0.0)"
        ),
        "1.2.1 + 1.2.2 + 1.2.4 + 1.2.11 Primaries": (
            "`1.2.1 Top-up funding - maintained schools__primary_schools`.fillna(0.0) + "
            "`1.2.11 Direct payments (SEN and disability)__primary_schools`.fillna(0.0) + "
            "`1.2.2 Top-up funding - academies, free schools and colleges__primary_schools`.fillna(0.0) + "
            "`1.2.4 Additional high needs targeted funding for mainstream schools and academies__primary_schools`.fillna(0.0)"
        ),
        "1.2.1 + 1.2.2 + 1.2.4 + 1.2.11 Secondary": (
            "`1.2.1 Top-up funding - maintained schools__secondary_schools`.fillna(0.0) + "
            "`1.2.11 Direct payments (SEN and disability)__secondary_schools`.fillna(0.0) + "
            "`1.2.2 Top-up funding - academies, free schools and colleges__secondary_schools`.fillna(0.0) + "
            "`1.2.4 Additional high needs targeted funding for mainstream schools and academies__secondary_schools`.fillna(0.0)"
        ),
        "1.2.1 + 1.2.2 + 1.2.4 + 1.2.11 SENSpecial": (
            "`1.2.1 Top-up funding - maintained schools__sen_and_special_schools`.fillna(0.0) + "
            "`1.2.11 Direct payments (SEN and disability)__sen_and_special_schools`.fillna(0.0) + "
            "`1.2.2 Top-up funding - academies, free schools and colleges__sen_and_special_schools`.fillna(0.0) + "
            "`1.2.4 Additional high needs targeted funding for mainstream schools and academies__sen_and_special_schools`.fillna(0.0)"
        ),
        "1.2.1 + 1.2.2 + 1.2.4 + 1.2.11 APPRU": (
            "`1.2.1 Top-up funding - maintained schools__pupil_referral_units_and_alt_provision`.fillna(0.0) + "
            "`1.2.11 Direct payments (SEN and disability)__pupil_referral_units_and_alt_provision`.fillna(0.0) + "
            "`1.2.2 Top-up funding - academies, free schools and colleges__pupil_referral_units_and_alt_provision`.fillna(0.0) + "
            "`1.2.4 Additional high needs targeted funding for mainstream schools and academies__pupil_referral_units_and_alt_provision`.fillna(0.0)"
        ),
        "1.2.1 + 1.2.2 + 1.2.4 + 1.2.11 PostSchool": (
            "`1.2.1 Top-up funding - maintained schools__post_16`.fillna(0.0) + "
            "`1.2.11 Direct payments (SEN and disability)__post_16`.fillna(0.0) + "
            "`1.2.2 Top-up funding - academies, free schools and colleges__post_16`.fillna(0.0) + "
            "`1.2.4 Additional high needs targeted funding for mainstream schools and academies__post_16`.fillna(0.0)"
        ),
        "1.2.1 + 1.2.2 + 1.2.4 + 1.2.11 Income": (
            "`1.2.1 Top-up funding - maintained schools__income`.fillna(0.0) + "
            "`1.2.11 Direct payments (SEN and disability)__income`.fillna(0.0) + "
            "`1.2.2 Top-up funding - academies, free schools and colleges__income`.fillna(0.0) + "
            "`1.2.4 Additional high needs targeted funding for mainstream schools and academies__income`.fillna(0.0)"
        ),
        "1.2.5 + 1.2.8 + 1.2.9 Net total": (
            "`1.2.5 SEN support service__net_planned_expenditure`.fillna(0.0) + "
            "`1.2.8 Support for inclusion__net_planned_expenditure`.fillna(0.0) + "
            "`1.2.9 Special schools and PRUs in financial difficulty__net_planned_expenditure`.fillna(0.0)"
        ),
    },
    year_digits=6,
)

# 2026+: Switched from CSV to ODS workbook with 4-digit financial year and updated 1.0.2/1.9.3/1.2.5 lines
_2026 = _BASE.evolve(
    filename="Local_authority_planned_expenditure_on_education_and_children_s_services_2015_to_2016_financial_year_to_2025_to_2026_financial_year.ods",
    reader=ExcelReader(
        sheet_name="Planned_expenditure",
        header=1,
        engine="calamine",
        na_values=S251_NA_VALUES,
    ),
    index_col=["old_la_code"],
    columns={
        "Financial year": "string",
        "Local authority number": "Int64",
        "Local authority name": "string",
        "Description": "string",
        "Early years": "float",
        "Primaries": "float",
        "Secondary": "float",
        "Special educational needs (SEN) special": "float",
        "Alternative Provision(AP)/ Pupil referral unit (PRU)": "float",
        "Post school": "float",
        "Gross": "float",
        "Income": "float",
        "Net": "float",
    },
    raw_column_mappings={
        "Financial year": "time_period",
        "Local authority number": "old_la_code",
        "Local authority name": "la_name",
        "Description": "category_of_planned_expenditure",
        "Early years": "early_years_establishments",
        "Primaries": "primary_schools",
        "Secondary": "secondary_schools",
        "Special educational needs (SEN) special": "sen_and_special_schools",
        "Alternative Provision(AP)/ Pupil referral unit (PRU)": "pupil_referral_units_and_alt_provision",
        "Post school": "post_16",
        "Gross": "gross_planned_expenditure",
        "Income": "income",
        "Net": "net_planned_expenditure",
    },
    pivot=PivotSpec(
        index=[
            "time_period",
            "la_name",
            "old_la_code",
        ],
        columns=["category_of_planned_expenditure"],
        values=[
            "early_years_establishments",
            "primary_schools",
            "secondary_schools",
            "sen_and_special_schools",
            "pupil_referral_units_and_alt_provision",
            "post_16",
            "gross_planned_expenditure",
            "income",
            "net_planned_expenditure",
        ],
    ),
    column_mappings=evolve_schema(
        _BASE.column_mappings,
        removals=[
            "1.2.1 Top-up funding – maintained schools__net_per_capita_planned_expenditure",
            "1.2.2 Top-up funding – academies, free schools and colleges__net_per_capita_planned_expenditure",
        ],
        renames={
            "1.0.2 High needs place funding within Individual Schools Budget, including all pre- and post-16 place funding for maintained schools and academies__early_years_establishments": "1.0.2 High needs place funding within Individual Schools Budget (before academy recoupment), excluding funding for 16-19 academies and free schools and FE colleges and independent learning providers__early_years_establishments",
            "1.0.2 High needs place funding within Individual Schools Budget, including all pre- and post-16 place funding for maintained schools and academies__primary_schools": "1.0.2 High needs place funding within Individual Schools Budget (before academy recoupment), excluding funding for 16-19 academies and free schools and FE colleges and independent learning providers__primary_schools",
            "1.0.2 High needs place funding within Individual Schools Budget, including all pre- and post-16 place funding for maintained schools and academies__secondary_schools": "1.0.2 High needs place funding within Individual Schools Budget (before academy recoupment), excluding funding for 16-19 academies and free schools and FE colleges and independent learning providers__secondary_schools",
            "1.0.2 High needs place funding within Individual Schools Budget, including all pre- and post-16 place funding for maintained schools and academies__sen_and_special_schools": "1.0.2 High needs place funding within Individual Schools Budget (before academy recoupment), excluding funding for 16-19 academies and free schools and FE colleges and independent learning providers__sen_and_special_schools",
            "1.0.2 High needs place funding within Individual Schools Budget, including all pre- and post-16 place funding for maintained schools and academies__pupil_referral_units_and_alt_provision": "1.0.2 High needs place funding within Individual Schools Budget (before academy recoupment), excluding funding for 16-19 academies and free schools and FE colleges and independent learning providers__pupil_referral_units_and_alt_provision",
            "1.0.2 High needs place funding within Individual Schools Budget, including all pre- and post-16 place funding for maintained schools and academies__post_16": "1.0.2 High needs place funding within Individual Schools Budget (before academy recoupment), excluding funding for 16-19 academies and free schools and FE colleges and independent learning providers__post_16",
            "1.0.2 High needs place funding within Individual Schools Budget, including all pre- and post-16 place funding for maintained schools and academies__net_planned_expenditure": "1.0.2 High needs place funding within Individual Schools Budget (before academy recoupment), excluding funding for 16-19 academies and free schools and FE colleges and independent learning providers__net_planned_expenditure",
            "1.9.3 Dedicated Schools Grant carried forward to next year__gross_planned_expenditure": "1.9.3 Dedicated Schools Grant carry forward to 2026-27__gross_planned_expenditure",
        },
        additions={
            "1.2.5 SEN support services__net_planned_expenditure": "1.2.5 SEN support service__net_planned_expenditure",
        },
    ),
    year_digits=4,
)

_S251_BUDGET = VersionedSchema(
    base=_BASE,
    versions={2026: _2026},
)


def get_s251_budget_schema(year: int) -> S251FileSchema:
    """Return the Section 251 budget input schema effective for ``year``."""
    return _S251_BUDGET.for_year(year)
