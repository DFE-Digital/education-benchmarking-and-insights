from .base import CsvReader, ExcelReader, PivotSpec, S251FileSchema, VersionedSchema
from .s251_common import S251_DEFAULT_INDEX_COL, S251_NA_VALUES
from .utils import evolve_schema

_BASE = S251FileSchema(
    filename="s251_alleducation_la_regional_national.csv",
    reader=CsvReader(encoding="cp1252", na_values=S251_NA_VALUES),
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
        "category_of_expenditure": "string",
        "early_years_establishments": "float",
        "primary_schools": "float",
        "secondary_schools": "float",
        "sen_and_special_schools": "float",
        "pupil_referral_units_and_alt_provision": "float",
        "post_16": "float",
        "gross_expenditure": "float",
        "income": "float",
        "net_expenditure": "float",
        "net_per_capita_expenditure": "float",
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
        columns=["category_of_expenditure"],
        values=[
            "early_years_establishments",
            "primary_schools",
            "secondary_schools",
            "sen_and_special_schools",
            "pupil_referral_units_and_alt_provision",
            "post_16",
            "gross_expenditure",
            "income",
            "net_expenditure",
            "net_per_capita_expenditure",
        ],
    ),
    column_mappings={
        "1.0.2 High needs place funding within Individual Schools Budget__early_years_establishments": "1.0.2 EarlyYears",
        "1.0.2 High needs place funding within Individual Schools Budget__primary_schools": "1.0.2 Primaries",
        "1.0.2 High needs place funding within Individual Schools Budget__secondary_schools": "1.0.2 Secondary",
        "1.0.2 High needs place funding within Individual Schools Budget__sen_and_special_schools": "1.0.2 SENSpecial",
        "1.0.2 High needs place funding within Individual Schools Budget__pupil_referral_units_and_alt_provision": "1.0.2 APPRU",
        "1.0.2 High needs place funding within Individual Schools Budget__post_16": "1.0.2 PostSchool",
        "1.0.2 High needs place funding within Individual Schools Budget__net_expenditure": "1.0.2 Net total",
        "1.2.3 Top-up and other funding – non-maintained and independent providers__net_expenditure": "1.2.3 Net total",
        "1.2.3 Top-up and other funding – non-maintained and independent providers__early_years_establishments": "1.2.3 EarlyYears",
        "1.2.3 Top-up and other funding – non-maintained and independent providers__primary_schools": "1.2.3 Primaries",
        "1.2.3 Top-up and other funding – non-maintained and independent providers__secondary_schools": "1.2.3 Secondary",
        "1.2.3 Top-up and other funding – non-maintained and independent providers__sen_and_special_schools": "1.2.3 SENSpecial",
        "1.2.3 Top-up and other funding – non-maintained and independent providers__pupil_referral_units_and_alt_provision": "1.2.3 APPRU",
        "1.2.3 Top-up and other funding – non-maintained and independent providers__post_16": "1.2.3 PostSchool",
        "1.2.3 Top-up and other funding – non-maintained and independent providers__income": "1.2.3 Income",
        "1.2.6 Hospital education services__net_expenditure": "1.2.6 Net total",
        "1.2.7 Other alternative provision services__net_expenditure": "1.2.7 Net total",
        "1.2.13 Therapies and other health related services__net_expenditure": "1.2.13 Net total",
        "1.2.1 Top-up funding – maintained schools__early_years_establishments": "1.2.1 Top-up funding - maintained schools__early_years_establishments",
        "1.2.1 Top-up funding – maintained schools__primary_schools": "1.2.1 Top-up funding - maintained schools__primary_schools",
        "1.2.1 Top-up funding – maintained schools__secondary_schools": "1.2.1 Top-up funding - maintained schools__secondary_schools",
        "1.2.1 Top-up funding – maintained schools__sen_and_special_schools": "1.2.1 Top-up funding - maintained schools__sen_and_special_schools",
        "1.2.1 Top-up funding – maintained schools__pupil_referral_units_and_alt_provision": "1.2.1 Top-up funding - maintained schools__pupil_referral_units_and_alt_provision",
        "1.2.1 Top-up funding – maintained schools__post_16": "1.2.1 Top-up funding - maintained schools__post_16",
        "1.2.1 Top-up funding – maintained schools__gross_expenditure": "1.2.1 Top-up funding - maintained schools__gross_expenditure",
        "1.2.1 Top-up funding – maintained schools__income": "1.2.1 Top-up funding - maintained schools__income",
        "1.2.1 Top-up funding – maintained schools__net_expenditure": "1.2.1 Top-up funding - maintained schools__net_expenditure",
        "1.2.1 Top-up funding – maintained schools__net_per_capita_expenditure": "1.2.1 Top-up funding - maintained schools__net_per_capita_expenditure",
        "1.2.2 Top-up funding – academies, free schools and colleges__early_years_establishments": "1.2.2 Top-up funding - academies, free schools and colleges__early_years_establishments",
        "1.2.2 Top-up funding – academies, free schools and colleges__primary_schools": "1.2.2 Top-up funding - academies, free schools and colleges__primary_schools",
        "1.2.2 Top-up funding – academies, free schools and colleges__secondary_schools": "1.2.2 Top-up funding - academies, free schools and colleges__secondary_schools",
        "1.2.2 Top-up funding – academies, free schools and colleges__sen_and_special_schools": "1.2.2 Top-up funding - academies, free schools and colleges__sen_and_special_schools",
        "1.2.2 Top-up funding – academies, free schools and colleges__pupil_referral_units_and_alt_provision": "1.2.2 Top-up funding - academies, free schools and colleges__pupil_referral_units_and_alt_provision",
        "1.2.2 Top-up funding – academies, free schools and colleges__post_16": "1.2.2 Top-up funding - academies, free schools and colleges__post_16",
        "1.2.2 Top-up funding – academies, free schools and colleges__gross_expenditure": "1.2.2 Top-up funding - academies, free schools and colleges__gross_expenditure",
        "1.2.2 Top-up funding – academies, free schools and colleges__income": "1.2.2 Top-up funding - academies, free schools and colleges__income",
        "1.2.2 Top-up funding – academies, free schools and colleges__net_expenditure": "1.2.2 Top-up funding - academies, free schools and colleges__net_expenditure",
        "1.2.2 Top-up funding – academies, free schools and colleges__net_per_capita_expenditure": "1.2.2 Top-up funding - academies, free schools and colleges__net_per_capita_expenditure",
        "1.4.11 SEN transport__net_expenditure": "1.4.11 SEN transport Net total",
        "1.9.3 Dedicated Schools Grant carried forward to next year__gross_expenditure": "1.9.3 DSG Carried Forward",
        "2.1.4 Home to school transport (pre 16): SEN transport expenditure__net_expenditure": "2.1.4 Home to school transport (pre-16)",
        "2.1.6 Home to post-16 provision: SEN/ LLDD transport expenditure (aged 16-18)__net_expenditure": "2.1.6 Home to school transport (16-18)",
        "2.1.7 Home to post-16 provision: SEN/ LLDD transport expenditure (aged 19-25)__net_expenditure": "2.1.7 Home to school transport (19-25)",
        "2.1.1 Educational psychology service__net_expenditure": "2.1.1 Educational psychology service",
        "2.1.2 SEN administration, assessment and coordination and monitoring__net_expenditure": "2.1.2 SEN Admin",
    },
    column_eval={
        "1.0.2 SENSpecial and APPRU": "`1.0.2 SENSpecial`.fillna(0.0) + `1.0.2 APPRU`.fillna(0.0)",
        "1.2.1 + 1.2.2 + 1.2.4 + 1.2.11 Net total": (
            "`1.2.1 Top-up funding - maintained schools__net_expenditure`.fillna(0.0) + "
            "`1.2.11 Direct payments (SEN and disability)__net_expenditure`.fillna(0.0) + "
            "`1.2.2 Top-up funding - academies, free schools and colleges__net_expenditure`.fillna(0.0) + "
            "`1.2.4 Additional high needs targeted funding for mainstream schools and academies__net_expenditure`.fillna(0.0)"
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
            "`1.2.5 SEN support service__net_expenditure`.fillna(0.0) + "
            "`1.2.8 Support for inclusion__net_expenditure`.fillna(0.0) + "
            "`1.2.9 Special schools and PRUs in financial difficulty__net_expenditure`.fillna(0.0)"
        ),
    },
    year_digits=6,
)

# 2025: Added 1.2.5 SEN support services mappings
_2025 = _BASE.evolve(
    column_mappings=evolve_schema(
        _BASE.column_mappings,
        additions={
            "1.2.5 SEN support services__net_expenditure": "1.2.5 SEN support service__net_expenditure",
            "1.2.5 SEN support services__early_years_establishments": "1.2.5 SEN support service__early_years_establishments",
            "1.2.5 SEN support services__primary_schools": "1.2.5 SEN support service__primary_schools",
            "1.2.5 SEN support services__secondary_schools": "1.2.5 SEN support service__secondary_schools",
            "1.2.5 SEN support services__sen_and_special_schools": "1.2.5 SEN support service__sen_and_special_schools",
            "1.2.5 SEN support services__pupil_referral_units_and_alt_provision": "1.2.5 SEN support service__pupil_referral_units_and_alt_provision",
            "1.2.5 SEN support services__post_16": "1.2.5 SEN support service__post_16",
            "1.2.5 SEN support services__income": "1.2.5 SEN support service__income",
        },
    ),
)

# 2026+: Switched from CSV to Excel workbook with updated 1.0.2/1.2.1/1.9.3/2.1.6/2.1.7 lines
_2026 = _2025.evolve(
    filename="outturn-return-local-authority-expenditure-on-schools-other-education-and-community-for-financial-year-2015-to-2016-to-financial-year-2025-to-2026.xlsx",
    reader=ExcelReader(
        sheet_name="LA_expenditure_by_year",
        header=0,
        engine="calamine",
        na_values=S251_NA_VALUES,
    ),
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
        "Description": "string",
        "EarlyYears": "float",
        "Primary": "float",
        "Secondary": "float",
        "SenSpecial": "float",
        "APPru": "float",
        "PostSchool": "float",
        "Gross": "float",
        "Income": "float",
        "Net": "float",
    },
    raw_column_mappings={
        "Description": "category_of_expenditure",
        "EarlyYears": "early_years_establishments",
        "Primary": "primary_schools",
        "Secondary": "secondary_schools",
        "SenSpecial": "sen_and_special_schools",
        "APPru": "pupil_referral_units_and_alt_provision",
        "PostSchool": "post_16",
        "Gross": "gross_expenditure",
        "Income": "income",
        "Net": "net_expenditure",
    },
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
        columns=["category_of_expenditure"],
        values=[
            "early_years_establishments",
            "primary_schools",
            "secondary_schools",
            "sen_and_special_schools",
            "pupil_referral_units_and_alt_provision",
            "post_16",
            "gross_expenditure",
            "income",
            "net_expenditure",
        ],
    ),
    column_mappings=evolve_schema(
        _2025.column_mappings,
        removals=[
            "1.2.1 Top-up funding – maintained schools__net_per_capita_expenditure",
            "1.2.2 Top-up funding – academies, free schools and colleges__net_per_capita_expenditure",
        ],
        renames={
            "1.0.2 High needs place funding within Individual Schools Budget__early_years_establishments": "1.0.2 High needs place funding within Individual Schools Budget (after academies recoupment), including all pre- and post-16 place funding for maintained schools__early_years_establishments",
            "1.0.2 High needs place funding within Individual Schools Budget__primary_schools": "1.0.2 High needs place funding within Individual Schools Budget (after academies recoupment), including all pre- and post-16 place funding for maintained schools__primary_schools",
            "1.0.2 High needs place funding within Individual Schools Budget__secondary_schools": "1.0.2 High needs place funding within Individual Schools Budget (after academies recoupment), including all pre- and post-16 place funding for maintained schools__secondary_schools",
            "1.0.2 High needs place funding within Individual Schools Budget__sen_and_special_schools": "1.0.2 High needs place funding within Individual Schools Budget (after academies recoupment), including all pre- and post-16 place funding for maintained schools__sen_and_special_schools",
            "1.0.2 High needs place funding within Individual Schools Budget__pupil_referral_units_and_alt_provision": "1.0.2 High needs place funding within Individual Schools Budget (after academies recoupment), including all pre- and post-16 place funding for maintained schools__pupil_referral_units_and_alt_provision",
            "1.0.2 High needs place funding within Individual Schools Budget__post_16": "1.0.2 High needs place funding within Individual Schools Budget (after academies recoupment), including all pre- and post-16 place funding for maintained schools__post_16",
            "1.0.2 High needs place funding within Individual Schools Budget__net_expenditure": "1.0.2 High needs place funding within Individual Schools Budget (after academies recoupment), including all pre- and post-16 place funding for maintained schools__net_expenditure",
            "1.2.1 Top-up funding – maintained schools__early_years_establishments": "1.2.1 Top up funding - maintained schools__early_years_establishments",
            "1.2.1 Top-up funding – maintained schools__primary_schools": "1.2.1 Top up funding - maintained schools__primary_schools",
            "1.2.1 Top-up funding – maintained schools__secondary_schools": "1.2.1 Top up funding - maintained schools__secondary_schools",
            "1.2.1 Top-up funding – maintained schools__sen_and_special_schools": "1.2.1 Top up funding - maintained schools__sen_and_special_schools",
            "1.2.1 Top-up funding – maintained schools__pupil_referral_units_and_alt_provision": "1.2.1 Top up funding - maintained schools__pupil_referral_units_and_alt_provision",
            "1.2.1 Top-up funding – maintained schools__post_16": "1.2.1 Top up funding - maintained schools__post_16",
            "1.2.1 Top-up funding – maintained schools__gross_expenditure": "1.2.1 Top up funding - maintained schools__gross_expenditure",
            "1.2.1 Top-up funding – maintained schools__income": "1.2.1 Top up funding - maintained schools__income",
            "1.2.1 Top-up funding – maintained schools__net_expenditure": "1.2.1 Top up funding - maintained schools__net_expenditure",
            "1.9.3 Dedicated Schools Grant carried forward to next year__gross_expenditure": "1.9.3 Dedicated Schools Grant carry forward to 2025-26__gross_expenditure",
            "2.1.6 Home to post-16 provision: SEN/ LLDD transport expenditure (aged 16-18)__net_expenditure": "2.1.6 Home to post-16 provision: SEN/LLDD transport expenditure (aged 16-18)__net_expenditure",
            "2.1.7 Home to post-16 provision: SEN/ LLDD transport expenditure (aged 19-25)__net_expenditure": "2.1.7 Home to post-16 provision: SEN/LLDD transport expenditure (aged 19-25)__net_expenditure",
        },
    ),
)

_S251_OUTTURN = VersionedSchema(
    base=_BASE,
    versions={2025: _2025, 2026: _2026},
)


def get_s251_outturn_schema(year: int) -> S251FileSchema:
    """Return the Section 251 outturn input schema effective for ``year``."""
    return _S251_OUTTURN.for_year(year)
