import pandas as pd
from pandas._typing import FilePath, ReadCsvBuffer

from pipeline import input_schemas
from pipeline.utils import log

logger = log.setup_logger(__name__)


def pivot_sen2_caseload_data(
    caseload_filepath_or_buffer: FilePath | ReadCsvBuffer[bytes] | ReadCsvBuffer[str],
    year: int,
) -> pd.DataFrame:
    """
    Transform raw SEN2 `caseload.csv` data into the `sen2_estab_caseload` format.

    :param caseload_filepath_or_buffer: source for raw SEN2 caseload data
    :param year: financial year in question
    :return: unpivoted Local Authority SEN2 caseload data
    """
    schema = input_schemas.get_la_sen2_schema(year)
    if schema.caseload is None:
        raise ValueError(f"SEN2 caseload schema is not configured for year {year}")

    caseload = schema.caseload
    na_values = list(schema.reader.na_values["num_caseload"])
    column_mappings = caseload.column_mappings
    legacy_na_columns = caseload.na_columns
    id_vars = caseload.id_vars
    group_rules = caseload.group_rules
    usecols = id_vars + list(column_mappings.keys())

    df = pd.read_csv(
        caseload_filepath_or_buffer,
        usecols=usecols,
        na_values={col: na_values for col in [*column_mappings, "old_la_code"]},
    )

    academic_year = int(f"{year - 1}{year % 100:02d}")
    df = df[(df["time_period"] == academic_year) & (df["breakdown"] == "All EHC plans")]
    df["breakdown"] = "Total"
    df["time_period"] = year
    df[legacy_na_columns] = pd.NA
    df = df.rename(columns=column_mappings)

    # Combine split establishment columns that map to the same target name
    # (e.g. 2026 special academy and special free school columns).
    for col in df.columns[df.columns.duplicated()].unique():
        combined = df[col].sum(axis=1, min_count=1)
        df = df.drop(columns=[col])
        df[col] = combined

    value_vars = list(column_mappings.values()) + legacy_na_columns
    df = df.melt(
        id_vars=id_vars,
        value_vars=value_vars,
        var_name="establishment_type",
        value_name="num_caseload",
    )

    df["establishment_group"] = df["establishment_type"].map(group_rules).fillna("z")

    df = df.rename(columns={"breakdown": "ehcp_or_statement"})
    output_columns = [
        col for col in id_vars if col != "breakdown" and col in df.columns
    ] + [
        "establishment_group",
        "establishment_type",
        "ehcp_or_statement",
        "num_caseload",
    ]

    return df[output_columns].astype(schema.columns)


def prepare_sen2_data(
    sen2_filepath_or_buffer: FilePath | ReadCsvBuffer[bytes] | ReadCsvBuffer[str],
    year: int,
) -> pd.DataFrame:
    """
    Parse Local Authority SEN2 ECHP plan data.

    Rows of interest are:

    - where `old_la_code` is not NULL
    - where `time_period` equals `year`
    - where `ehcp_or_statement` is `Total`

    :param sen2_filepath_or_buffer: source for LA SEN2 data
    :param year: financial year in question
    :return: Local Authority SEN2 data
    """
    logger.info("Processing Local Authority SEN2 data.")
    schema = input_schemas.get_la_sen2_schema(year)
    if schema.caseload is not None:
        df = pivot_sen2_caseload_data(sen2_filepath_or_buffer, year)
    else:
        df = input_schemas.read_source(sen2_filepath_or_buffer, schema)

    df = df[~df["old_la_code"].isna()]
    df = df[df["time_period"] == str(year)]
    df = df[df["ehcp_or_statement"] == "Total"]

    _pivot = schema.pivot.to_kwargs()
    # Drop any extraneous columns before pivoting.
    df = df[_pivot["index"] + _pivot["columns"] + _pivot["values"]]
    df = df.pivot(**_pivot).reset_index()

    # note: converting columns to strings; tuple-columns resulting from
    # the above pivot cannot be easily renamed.
    df.columns = map(
        lambda column: f"{column[1]}__{column[2]}" if column[1] else column[0],
        df.columns,
    )

    df = input_schemas.apply_column_eval(df, schema.column_eval)

    return df.set_index(schema.index_col)
