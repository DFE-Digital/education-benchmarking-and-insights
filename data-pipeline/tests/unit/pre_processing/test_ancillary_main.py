from unittest.mock import MagicMock

import pandas as pd
import pytest

from pipeline.pre_processing.ancillary import main as ancillary_main


@pytest.mark.parametrize("year", [2021, 2022])
def test_pre_process_high_needs_places_unconfigured_year_returns_none(
    monkeypatch, year
):
    try_get_blob = MagicMock()
    monkeypatch.setattr(ancillary_main, "try_get_blob", try_get_blob)

    assert ancillary_main.pre_process_high_needs_places(year) is None
    try_get_blob.assert_not_called()


@pytest.mark.parametrize("year", [2021, 2022])
def test_pre_process_dsg_unconfigured_year_returns_none(monkeypatch, year):
    try_get_blob = MagicMock()
    monkeypatch.setattr(ancillary_main, "try_get_blob", try_get_blob)

    assert ancillary_main.pre_process_dsg(year) is None
    try_get_blob.assert_not_called()


def test_pre_process_census_unconfigured_htb_year_skips_lookup(monkeypatch):
    workforce_blob = object()
    pupil_blob = object()
    expected_df = pd.DataFrame({"URN": [100001]})

    get_blob = MagicMock(side_effect=[workforce_blob, pupil_blob])
    try_get_blob = MagicMock()
    prepare_census_data = MagicMock(return_value=expected_df)
    write_blob = MagicMock()

    monkeypatch.setattr(ancillary_main, "get_blob", get_blob)
    monkeypatch.setattr(ancillary_main, "try_get_blob", try_get_blob)
    monkeypatch.setattr(ancillary_main, "prepare_census_data", prepare_census_data)
    monkeypatch.setattr(ancillary_main, "write_blob", write_blob)

    result = ancillary_main.pre_process_census("default", 2020, "run-1")

    try_get_blob.assert_not_called()
    prepare_census_data.assert_called_once_with(
        workforce_blob,
        None,
        pupil_blob,
        2020,
    )
    assert result is expected_df
