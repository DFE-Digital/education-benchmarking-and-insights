from .base import CsvReader, InputFileSchema, VersionedSchema

_BASE = InputFileSchema(
    filename="sen.csv",
    reader=CsvReader(encoding="cp1252"),
    index_col="URN",
    columns={
        "URN": "Int64",
        "Total pupils": "float",
        "EHC plan": "float",
        "SEN support": "float",
        "EHC_Primary_need_spld": "float",
        "SUP_Primary_need_spld": "float",
        "EHC_Primary_need_mld": "float",
        "SUP_Primary_need_mld": "float",
        "EHC_Primary_need_sld": "float",
        "SUP_Primary_need_sld": "float",
        "EHC_Primary_need_pmld": "float",
        "SUP_Primary_need_pmld": "float",
        "EHC_Primary_need_semh": "float",
        "SUP_Primary_need_semh": "float",
        "EHC_Primary_need_slcn": "float",
        "SUP_Primary_need_slcn": "float",
        "EHC_Primary_need_hi": "float",
        "SUP_Primary_need_hi": "float",
        "EHC_Primary_need_vi": "float",
        "SUP_Primary_need_vi": "float",
        "EHC_Primary_need_msi": "float",
        "SUP_Primary_need_msi": "float",
        "EHC_Primary_need_pd": "float",
        "SUP_Primary_need_pd": "float",
        "EHC_Primary_need_asd": "float",
        "SUP_Primary_need_asd": "float",
        "EHC_Primary_need_oth": "float",
        "SUP_Primary_need_oth": "float",
    },
)

_SEN = VersionedSchema(base=_BASE)


def get_sen_schema(year: int = 2025) -> InputFileSchema:
    """Return the SEN input schema effective for ``year``."""
    return _SEN.for_year(year)
