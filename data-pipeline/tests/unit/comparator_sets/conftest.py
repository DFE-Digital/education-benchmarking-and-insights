import pandas as pd
import pytest

from pipeline.comparator_sets.config import ColumnNames

sample_data_length = 26
half_sample_data_length = int(sample_data_length / 2)


@pytest.fixture
def sample_data() -> pd.DataFrame:
    """Provides a base DataFrame for testing."""
    data = {
        ColumnNames.URN: [f"URN{i}" for i in range(sample_data_length)],
        ColumnNames.PUPILS: [100 + i * 10 for i in range(sample_data_length)],
        ColumnNames.FSM: [5 + i * 0.5 for i in range(sample_data_length)],
        ColumnNames.SEN: [2 + i * 0.2 for i in range(sample_data_length)],
        ColumnNames.BOARDERS: ["Boarding", "Not Boarding"] * half_sample_data_length,
        ColumnNames.PFI: [True, False] * half_sample_data_length,
        ColumnNames.REGION: ["Region A"] * half_sample_data_length
        + ["Region B"] * half_sample_data_length,
        ColumnNames.GIFA: [1000 + i * 50 for i in range(sample_data_length)],
        ColumnNames.AGE_SCORE: [20 + i for i in range(sample_data_length)],
        ColumnNames.PHASE: ["Primary"] * sample_data_length,
        ColumnNames.DID_NOT_SUBMIT: [False] * sample_data_length,
        ColumnNames.PARTIAL_YEARS: [False] * sample_data_length,
        ColumnNames.FINANCIAL_DATA: [True] * sample_data_length,
        ColumnNames.PUPIL_DATA: [True] * sample_data_length,
        ColumnNames.BUILDING_DATA: [True] * sample_data_length,
    }
    for col in ColumnNames.SEN_NEEDS:
        data[col] = [1 + i * 0.1 for i in range(sample_data_length)]

    df = pd.DataFrame(data)
    df = df.set_index(ColumnNames.URN)
    return df
