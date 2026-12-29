import pandas as pd
from pandas._typing import FilePath, ReadCsvBuffer

from pipeline import input_schemas
from pipeline.pre_processing.common.part_year import map_has_pupil_comparator_data
from pipeline.utils import log

from . import gias

logger = log.setup_logger(__name__)


def _build_ilr_sheet(
    filepath_or_buffer: FilePath | ReadCsvBuffer[bytes] | ReadCsvBuffer[str],
    sheet_schema: input_schemas.InputFileSchema,
    year: int,
) -> pd.DataFrame:
    """
    Build an ILR worksheet dataset (`FSM` or `EHCP`).

    Note: the headers are split across 3 different lines and as such,
    require some manipulation.

    :param filepath_or_buffer: source for ILR data
    :param sheet_schema: schema specification for the target worksheet
    :param year: financial year in question
    :return: processed ILR worksheet data
    """
    df = pd.read_excel(
        filepath_or_buffer,
        header=sheet_schema.reader.header,
        sheet_name=sheet_schema.reader.sheet_name,
        engine=sheet_schema.reader.engine,
    )
    logger.info(f"ILR {sheet_schema.reader.sheet_name} raw {year=} shape: {df.shape}")
    # fix the multi-index columns.
    df.columns = [b if not b.startswith("Unnamed") else a for a, b in df.columns]
    df = (
        df[sheet_schema.usecols]
        .astype(sheet_schema.columns)
        .dropna(subset=[sheet_schema.index_col])
        .set_index(sheet_schema.index_col)
    )

    return input_schemas.apply_column_eval(df, sheet_schema.column_eval)


def build_ilr_data(
    filepath_or_buffer: FilePath | ReadCsvBuffer[bytes] | ReadCsvBuffer[str],
    gias: pd.DataFrame,
    year: int,
) -> pd.DataFrame:
    """
    Build the ILR dataset.

    - derives its initial data from the FSM and EHCP components of
      the ILR data
    - provide a UKPRN/URN mapping via the `schools` data

    :param filepath_or_buffer: source for ILR data
    :param schools: schools data for UKPRN/URN resolution
    :param year: financial year in question
    :return: ILR data
    """
    ilr_schema = input_schemas.get_ilr_schema(year)
    columns = ilr_schema.combined_column_mappings

    combined_ilr_data = (
        _build_ilr_sheet(filepath_or_buffer, ilr_schema.fsm, year)
        .join(
            _build_ilr_sheet(filepath_or_buffer, ilr_schema.ehcp, year),
            how="inner",
            lsuffix="",
            rsuffix="_ehcp",
        )
        .reset_index()
        .merge(
            gias.reset_index()[["URN", "UKPRN"]],
            how="inner",
            left_on="UKPRN Current",
            right_on="UKPRN",
        )
        .rename(columns=columns)[columns.values()]
    )

    return combined_ilr_data


def patch_missing_sixth_form_data(
    df: pd.DataFrame,
    ilr: pd.DataFrame,
    gias_links: pd.DataFrame,
):
    """
    Patch any missing sixth-form census data with ILR.

    Note: the value of `Pupil Comparator Data Present` is recalculated
    due to the update.

    :param df: dataset to be patched (Academy or Maintained)
    :param ilr: ILR data
    :param gias_links: GIAS-links data for predecessor lookups
    :return: data with missing sixth-form data patched where possible
    """
    df_indexed = df
    if "URN" in df.columns and df.index.name != "URN":
        df_indexed = df.set_index("URN")

    sixth_form_schools = df_indexed[
        df_indexed["SchoolPhaseType"].isin(
            [
                "Post-16",
                "University Technical College",
            ]
        )
    ]
    logger.info(
        f"{len(sixth_form_schools.index)} sixth-form orgs. in {len(df_indexed.index)} records."
    )
    sixth_form_schools = sixth_form_schools[
        (sixth_form_schools["Number of pupils"].isna())
        | (sixth_form_schools["Percentage Free school meals"].isna())
        | (sixth_form_schools["Percentage SEN"].isna())
    ]
    logger.info(
        f"{len(sixth_form_schools.index)} sixth-form orgs. have missing census data."
    )

    ilr_linked = gias.link_data(
        sixth_form_schools,
        ilr,
        gias_links,
    )
    sixth_form_schools.update(ilr_linked.set_index("URN"), overwrite=False)
    result = df_indexed.combine_first(sixth_form_schools)

    result_with_comparator_suitability_flag = map_has_pupil_comparator_data(
        result
    ).reset_index()

    return result_with_comparator_suitability_flag
