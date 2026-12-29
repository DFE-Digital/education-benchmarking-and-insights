from .base import ExcelReader, IlrFileSchema, InputFileSchema, VersionedSchema

_BASE = IlrFileSchema(
    filename="ILR R06 cut with FSM and EHCP.xlsx",
    fsm=InputFileSchema(
        reader=ExcelReader(sheet_name="FSM", header=[9, 11], engine="calamine"),
        index_col="UKPRN Current",
        columns={
            "UKPRN Current": "Int64",
            "16-19 year old learner is eligible for and in receipt of free meals": "float",
            "Grand Total": "float",
        },
        column_eval={
            "Percentage Free school meals": (
                "(`16-19 year old learner is eligible for and in receipt of free meals` * 100) / `Grand Total`"
            ),
        },
    ),
    ehcp=InputFileSchema(
        reader=ExcelReader(sheet_name="EHCP", header=[9, 11], engine="calamine"),
        index_col="UKPRN Current",
        columns={
            "UKPRN Current": "Int64",
            "Learner has an Education Health Care plan": "float",
            "Grand Total": "float",
        },
        column_eval={
            "Percentage SEN": "(`Learner has an Education Health Care plan` * 100) / `Grand Total`",
        },
    ),
    combined_column_mappings={
        "URN": "URN",
        "UKPRN": "UKPRN",
        "Percentage Free school meals": "Percentage Free school meals",
        "Percentage SEN": "Percentage SEN",
        "Grand Total": "Number of pupils",
    },
)

_ILR = VersionedSchema(base=_BASE)


def get_ilr_schema(year: int = 2025) -> IlrFileSchema:
    """Return the ILR workbook schema effective for ``year``."""
    return _ILR.for_year(year)
