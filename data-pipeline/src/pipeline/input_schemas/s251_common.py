from dataclasses import dataclass

from .base import VersionedSchema

S251_DEFAULT_INDEX_COL = ["new_la_code", "old_la_code"]
S251_NA_VALUES = ("c", "x", "z", ":", "u")


@dataclass(frozen=True)
class S251CommonSchema:
    """Shared post-pivot Section 251 rules and database output projections."""

    index_col: list[str]
    na_values: tuple[str, ...]
    category_prefixes: tuple[str, ...]
    column_mappings: dict[str, str]
    column_eval: dict[str, str]
    output_columns: list[str]


_BASE = S251CommonSchema(
    index_col=S251_DEFAULT_INDEX_COL,
    na_values=S251_NA_VALUES,
    category_prefixes=(
        "1.0.2 ",
        "1.2.1 ",
        "1.2.10 ",
        "1.2.11 ",
        "1.2.13 ",
        "1.2.2 ",
        "1.2.3 ",
        "1.2.4 ",
        "1.2.5 ",
        "1.2.6 ",
        "1.2.7 ",
        "1.2.8 ",
        "1.2.8 ",
        "1.2.9 ",
        "1.4.11 ",
        "1.9.3 ",
        "2.1.4 ",
        "2.1.6 ",
        "2.1.7 ",
        "2.1.1 ",
        "2.1.2 ",
    ),
    column_mappings={
        "1.0.2 SENSpecial and APPRU": "TotalPlaceFunding",
        "1.2.1 + 1.2.2 + 1.2.4 + 1.2.11 Net total": "TotalTopUpFundingMaintained",
        "1.2.3 Net total": "TotalTopUpFundingNonMaintained",
        "1.2.5 + 1.2.8 + 1.2.9 Net total": "TotalSenServices",
        "1.2.7 Net total": "TotalAlternativeProvisionServices",
        "1.2.6 Net total": "TotalHospitalServices",
        "1.2.13 Net total": "TotalOtherHealthServices",
        "1.2.1 + 1.2.2 + 1.2.4 + 1.2.11 EarlyYears": "TopFundingMaintainedEarlyYears",
        "1.2.1 + 1.2.2 + 1.2.4 + 1.2.11 Primaries": "TopFundingMaintainedPrimary",
        "1.2.1 + 1.2.2 + 1.2.4 + 1.2.11 Secondary": "TopFundingMaintainedSecondary",
        "1.2.1 + 1.2.2 + 1.2.4 + 1.2.11 SENSpecial": "TopFundingMaintainedSpecial",
        "1.2.1 + 1.2.2 + 1.2.4 + 1.2.11 APPRU": "TopFundingMaintainedAlternativeProvision",
        "1.2.1 + 1.2.2 + 1.2.4 + 1.2.11 PostSchool": "TopFundingMaintainedPostSchool",
        "1.2.1 + 1.2.2 + 1.2.4 + 1.2.11 Income": "TopFundingMaintainedIncome",
        "1.2.3 EarlyYears": "TopFundingNonMaintainedEarlyYears",
        "1.2.3 Primaries": "TopFundingNonMaintainedPrimary",
        "1.2.3 Secondary": "TopFundingNonMaintainedSecondary",
        "1.2.3 SENSpecial": "TopFundingNonMaintainedSpecial",
        "1.2.3 APPRU": "TopFundingNonMaintainedAlternativeProvision",
        "1.2.3 PostSchool": "TopFundingNonMaintainedPostSchool",
        "1.2.3 Income": "TopFundingNonMaintainedIncome",
        "1.0.2 Primaries": "PlaceFundingPrimary",
        "1.0.2 Secondary": "PlaceFundingSecondary",
        "1.0.2 SENSpecial": "PlaceFundingSpecial",
        "1.0.2 APPRU": "PlaceFundingAlternativeProvision",
        "1.9.3 DSG Carried Forward": "DSGCarriedForward",
        "1.4.11 SEN transport Net total": "SENTransportDSG",
        "2.1.4 Home to school transport (pre-16)": "HometoSchoolTransportPre16",
        "2.1.6 Home to school transport (16-18)": "HometoSchoolTransport1618",
        "2.1.7 Home to school transport (19-25)": "HometoSchoolTransport1925",
        "2.1.1 Educational psychology service": "EdPsychologyService",
        "2.1.2 SEN Admin": "SENAdmin",
    },
    column_eval={
        "TotalHighNeeds": (
            "TotalTopUpFundingMaintained + "
            "TotalTopUpFundingNonMaintained + "
            "TotalSenServices + "
            "TotalAlternativeProvisionServices + "
            "TotalHospitalServices + "
            "TotalOtherHealthServices + "
            "`1.0.2 Net total` + "
            "SENTransportDSG"
        ),
    },
    output_columns=[
        "TotalHighNeeds",
        "TotalPlaceFunding",
        "TotalTopUpFundingMaintained",
        "TotalTopUpFundingNonMaintained",
        "TotalSenServices",
        "TotalAlternativeProvisionServices",
        "TotalHospitalServices",
        "TotalOtherHealthServices",
        "TopFundingMaintainedEarlyYears",
        "TopFundingMaintainedPrimary",
        "TopFundingMaintainedSecondary",
        "TopFundingMaintainedSpecial",
        "TopFundingMaintainedAlternativeProvision",
        "TopFundingMaintainedPostSchool",
        "TopFundingMaintainedIncome",
        "TopFundingNonMaintainedEarlyYears",
        "TopFundingNonMaintainedPrimary",
        "TopFundingNonMaintainedSecondary",
        "TopFundingNonMaintainedSpecial",
        "TopFundingNonMaintainedAlternativeProvision",
        "TopFundingNonMaintainedPostSchool",
        "TopFundingNonMaintainedIncome",
        "PlaceFundingPrimary",
        "PlaceFundingSecondary",
        "PlaceFundingSpecial",
        "PlaceFundingAlternativeProvision",
        "DSGCarriedForward",
        "SENTransportDSG",
        "HometoSchoolTransportPre16",
        "HometoSchoolTransport1618",
        "HometoSchoolTransport1925",
        "EdPsychologyService",
        "SENAdmin",
    ],
)

_S251_COMMON = VersionedSchema(base=_BASE)


def get_s251_common_schema(year: int) -> S251CommonSchema:
    """Return the shared Section 251 post-pivot schema effective for ``year``."""
    return _S251_COMMON.for_year(year)
