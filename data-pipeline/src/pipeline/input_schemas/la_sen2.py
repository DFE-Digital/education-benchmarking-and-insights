from .base import (
    CsvReader,
    PivotSpec,
    Sen2CaseloadSpec,
    Sen2FileSchema,
    VersionedSchema,
)
from .utils import evolve_schema

_BASE = Sen2FileSchema(
    filename="sen2_estab_caseload.csv",
    reader=CsvReader(na_values={"num_caseload": ("x", "z"), "pc_caseload": ("x", "z")}),
    index_col=["new_la_code", "old_la_code"],
    columns={
        "time_period": "string",
        "new_la_code": "string",
        "old_la_code": "Int64",
        "establishment_group": "string",
        "establishment_type": "string",
        "ehcp_or_statement": "string",
        "num_caseload": "Int64",
    },
    pivot=PivotSpec(
        index=[
            "new_la_code",
            "old_la_code",
        ],
        columns=[
            "establishment_group",
            "establishment_type",
        ],
        values=[
            "num_caseload",
        ],
    ),
    column_eval={
        "EHCPTotal": "`Total__Total`",
        "EHCPMainstream": (
            "`Mainstream school__Mainstream - LA maintained` + "
            "`Mainstream school__Mainstream - Free school` + "
            "`Mainstream school__Mainstream - Academy`"
        ),
        "EHCPResourced": (
            "`Mainstream school__Mainstream - Academy - Resourced Provision` + "
            "`Mainstream school__Mainstream - Academy - SEN unit` + "
            "`Mainstream school__Mainstream - Free school - Resourced provision` + "
            "`Mainstream school__Mainstream - Free school - SEN unit` + "
            "`Mainstream school__Mainstream - LA maintained - Resourced provision` + "
            "`Mainstream school__Mainstream - LA maintained - SEN unit`"
        ),
        "EHCPSpecial": (
            "`Special school__Special - LA maintained` + "
            "`Special school__Special - Academy/free`"
        ),
        "EHCPIndependent": (
            "`Mainstream school__Mainstream - Independent` + "
            "`Special school__Special - Independent` + "
            "`Special school__Special - Non-maintained`"
        ),
        "EHCPHospital": (
            "`Alternative provision/Pupil referral unit__AP/PRU - Academy` + "
            "`Alternative provision/Pupil referral unit__AP/PRU - Free school` + "
            "`Alternative provision/Pupil referral unit__AP/PRU - LA maintained` + "
            "`Special school__Hospital School`"
        ),
        "EHCPPost16": (
            "`Further education__General FE and tertiary colleges/HE` + "
            "`Further education__Other FE` + "
            "`Further education__Sixth form college` + "
            "`Further education__Specialist post-16 institutions`"
        ),
        "EHCPOther": (
            "`EHCPTotal` - "
            "`EHCPMainstream` - "
            "`EHCPResourced` - "
            "`EHCPSpecial` - "
            "`EHCPIndependent` - "
            "`EHCPHospital` - "
            "`EHCPPost16`"
        ),
    },
    caseload=None,
)

_CASELOAD_2025 = Sen2CaseloadSpec(
    id_vars=[
        "time_period",
        "time_identifier",
        "geographic_level",
        "country_code",
        "country_name",
        "region_code",
        "region_name",
        "new_la_code",
        "old_la_code",
        "la_name",
        "breakdown",
    ],
    column_mappings={
        "ehcplans": "Total",
        "mainstream_la_maintained": "Mainstream - LA maintained",
        "mainstream_academy": "Mainstream - Academy",
        "mainstream_la_maintained_resourced_provision": "Mainstream - LA maintained - Resourced provision",
        "ap_pru_academy": "AP/PRU - Academy",
        "ap_pru_free_school": "AP/PRU - Free school",
        "ap_pru_la_maintained": "AP/PRU - LA maintained",
        "general_fe_tertiary_colleges": "General FE and tertiary colleges/HE",
        "mainstream_la_maintained_senunit": "Mainstream - LA maintained - SEN unit",
        "mainstream_academy_senunit": "Mainstream - Academy - SEN unit",
        "mainstream_academy_resourced_provision": "Mainstream - Academy - Resourced Provision",
        "mainstream_free_school_senunit": "Mainstream - Free school - SEN unit",
        "mainstream_free_school_resourced_provision": "Mainstream - Free school - Resourced provision",
        "mainstream_free_school": "Mainstream - Free school",
        "mainstream_independent": "Mainstream - Independent",
        "special_independent": "Special - Independent",
        "special_non_maintained": "Special - Non-maintained",
        "special_la_maintained": "Special - LA maintained",
        "special_academy_free": "Special - Academy/free",
        "specialist_post_16_institutions": "Specialist post-16 institutions",
    },
    group_rules={
        "Total": "Total",
        "Mainstream - LA maintained": "Mainstream school",
        "Mainstream - Academy": "Mainstream school",
        "Mainstream - LA maintained - Resourced provision": "Mainstream school",
        "Mainstream - LA maintained - SEN unit": "Mainstream school",
        "Mainstream - Academy - SEN unit": "Mainstream school",
        "Mainstream - Academy - Resourced Provision": "Mainstream school",
        "Mainstream - Free school - SEN unit": "Mainstream school",
        "Mainstream - Free school - Resourced provision": "Mainstream school",
        "Mainstream - Free school": "Mainstream school",
        "Mainstream - Independent": "Mainstream school",
        "Special - Independent": "Special school",
        "Special - Non-maintained": "Special school",
        "Special - LA maintained": "Special school",
        "Special - Academy/free": "Special school",
        "Hospital School": "Special school",
        "AP/PRU - Academy": "Alternative provision/Pupil referral unit",
        "AP/PRU - Free school": "Alternative provision/Pupil referral unit",
        "AP/PRU - LA maintained": "Alternative provision/Pupil referral unit",
        "General FE and tertiary colleges/HE": "Further education",
        "Specialist post-16 institutions": "Further education",
        "Sixth form college": "Further education",
        "Other FE": "Further education",
    },
    na_columns=[
        "Sixth form college",
        "Other FE",
        "Hospital School",
    ],
    output_columns=_BASE.columns,
)

_CASELOAD_ID_VAR_DTYPES: dict[str, str] = {
    "time_period": "Int64",
    "time_identifier": "string",
    "geographic_level": "string",
    "country_code": "string",
    "country_name": "string",
    "region_code": "string",
    "region_name": "string",
    "new_la_code": "string",
    "old_la_code": "Int64",
    "la_name": "string",
    "breakdown": "string",
}


def _build_caseload_columns(caseload: Sen2CaseloadSpec) -> dict[str, str]:
    return {
        **{col: _CASELOAD_ID_VAR_DTYPES[col] for col in caseload.id_vars},
        **{col: "Int64" for col in caseload.column_mappings},
    }


def _build_caseload_reader(caseload: Sen2CaseloadSpec) -> CsvReader:
    return CsvReader(
        na_values={
            col: ("x", "z") for col in [*caseload.column_mappings, "old_la_code"]
        }
    )


# 2025: Switched to caseload.csv wide format and dropped Hospital School / Other FE / Sixth form from eval
_2025 = _BASE.evolve(
    filename="caseload.csv",
    reader=_build_caseload_reader(_CASELOAD_2025),
    columns=_build_caseload_columns(_CASELOAD_2025),
    caseload=_CASELOAD_2025,
    column_eval=evolve_schema(
        _BASE.column_eval,
        updates={
            "EHCPHospital": (
                "`Alternative provision/Pupil referral unit__AP/PRU - Academy` + "
                "`Alternative provision/Pupil referral unit__AP/PRU - Free school` + "
                "`Alternative provision/Pupil referral unit__AP/PRU - LA maintained`"
            ),
            "EHCPPost16": (
                "`Further education__General FE and tertiary colleges/HE` + "
                "`Further education__Specialist post-16 institutions`"
            ),
        },
    ),
)

# 2026+: special_academy_free split into special_academy and special_free_school
_CASELOAD_2026 = _CASELOAD_2025.evolve(
    column_mappings=evolve_schema(
        _CASELOAD_2025.column_mappings,
        removals=["special_academy_free"],
        additions={
            "special_academy": "Special - Academy/free",
            "special_free_school": "Special - Academy/free",
        },
    ),
)

_2026 = _2025.evolve(
    reader=_build_caseload_reader(_CASELOAD_2026),
    columns=_build_caseload_columns(_CASELOAD_2026),
    caseload=_CASELOAD_2026,
)

_LA_SEN2 = VersionedSchema(
    base=_BASE,
    versions={2025: _2025, 2026: _2026},
)


def get_la_sen2_schema(year: int) -> Sen2FileSchema:
    """Return the Local Authority SEN2 input schema effective for ``year``."""
    return _LA_SEN2.for_year(year)
