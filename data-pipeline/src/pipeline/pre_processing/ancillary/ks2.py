import pandas as pd

from pipeline.input_schemas import ks2_schema
from pipeline.utils.log import setup_logger

logger = setup_logger(__name__)


def prepare_ks2_data(ks2_path):
    if ks2_path is not None:
        ks2 = pd.read_excel(
            ks2_path,
            usecols=list(ks2_schema.keys()),
            dtype=ks2_schema,
            engine="calamine",
        )
        logger.debug(f"KS2 Data raw shape: {ks2.shape}")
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
