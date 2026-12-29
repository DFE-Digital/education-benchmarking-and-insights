import logging

import pandas as pd

from pipeline.input_schemas import get_ks2_schema, read_source

logger = logging.getLogger(__name__)


def prepare_ks2_data(ks2_path, year: int = 2025):
    if ks2_path is not None:
        ks2 = read_source(ks2_path, get_ks2_schema(year))
        logger.info(f"KS2 Data raw shape: {ks2.shape}")
        ks2["READPROG"] = ks2["READPROG"].replace({"SUPP": "0", "LOWCOV": "0"})
        ks2["MATPROG"] = ks2["MATPROG"].replace({"SUPP": "0", "LOWCOV": "0"})
        ks2["WRITPROG"] = ks2["WRITPROG"].replace({"SUPP": "0", "LOWCOV": "0"})
        ks2["PTRWM_EXP"] = (
            ks2["PTRWM_EXP"]
            .replace({"SUPP": "0", "LOWCOV": "0"})
            .str.replace("%", "")
            .astype(float)
        )

        ks2["Ks2Progress"] = (
            ks2["READPROG"].astype(float)
            + ks2["MATPROG"].astype(float)
            + ks2["WRITPROG"].astype(float)
        )
        ks2 = (
            ks2[["URN", "Ks2Progress", "PTRWM_EXP"]]
            .dropna(subset="URN")
            .drop_duplicates()
        )
    else:
        ks2 = pd.DataFrame(
            {
                "URN": pd.Series(dtype="Int64"),
                "Ks2Progress": pd.Series(dtype="float"),
                "PTRWM_EXP": pd.Series(dtype="float"),
            }
        )

    ks2_with_index = ks2.set_index("URN")

    return ks2_with_index
