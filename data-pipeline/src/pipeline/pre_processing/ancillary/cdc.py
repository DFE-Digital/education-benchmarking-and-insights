import logging

import pandas as pd

import pipeline.config as config
import pipeline.pre_processing.common.mappings as mappings
from pipeline.input_schemas import get_cdc_schema, read_source

logger = logging.getLogger("fbit-data-pipeline")


def prepare_cdc_data(cdc_file_path, current_year):
    cdc = read_source(cdc_file_path, get_cdc_schema(current_year), set_index=True)
    logger.info(f"CDC Data raw {current_year=} shape: {cdc.shape}")

    cdc["Total Internal Floor Area"] = cdc.groupby(by=["URN"])["GIFA"].sum()
    cdc["Proportion Area"] = cdc["GIFA"] / cdc["Total Internal Floor Area"]
    cdc["Indicative Age"] = (
        cdc["Block Age"].fillna("").map(mappings.map_block_age).astype("Int64")
    )
    cdc["Age Score"] = cdc["Proportion Area"] * (current_year - cdc["Indicative Age"])
    cdc["Age Average Score"] = cdc.groupby(by=["URN"])["Age Score"].sum()
    cdc["Building Age"] = (
        cdc.groupby(by=["URN"])["Indicative Age"].mean().astype("Int64")
    )
    cdc_generated = cdc[config.cdc_generated_columns]
    cdc_generated_no_dupes = cdc_generated[
        ~cdc_generated.index.duplicated(keep="first")
    ]

    return cdc_generated_no_dupes
