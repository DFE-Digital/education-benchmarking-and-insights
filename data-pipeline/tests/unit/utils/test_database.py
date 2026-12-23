import uuid
from unittest.mock import MagicMock, patch

import pandas as pd
import pytest

from pipeline.utils import database


def test_unique_temp_table_names():
    random_run_id = str(uuid.uuid4())
    table_names = [
        "ComparatorSet",
        "MetricRAG",
        "School",
        "LocalAuthority",
        "Trust",
        "NonFinancial",
        "Financial",
        "TrustFinancial",
        "BudgetForecastReturnMetric",
        "BudgetForecastReturn",
    ]

    temp_tables = [
        temp_table
        for table in table_names
        for temp_table in [
            database._get_temp_table_name(table, "2021"),
            database._get_temp_table_name(table, random_run_id),
            database._get_temp_table_name(table, str(uuid.uuid4())),
        ]
    ]

    assert len(temp_tables) == len(set(temp_tables))


def test_unpivot_statistical_neighbour_column():
    df = pd.DataFrame(
        {
            "LaCode": ["100", "101", "102"],
            "1Suffix": ["a", "b", "c"],
            "2Suffix": ["c", "b", "a"],
        }
    )

    result = database._unpivot_statistical_neighbour_column(df, "Suffix", "NewColumn")

    pd.testing.assert_frame_equal(
        result,
        pd.DataFrame(
            {
                "LaCode": ["100", "101", "102", "100", "101", "102"],
                "NeighbourPosition": [1, 1, 1, 2, 2, 2],
                "NewColumn": ["a", "b", "c", "c", "b", "a"],
            }
        ),
    )


def test_same_second_temp_table_names_are_unique():
    first = database._get_temp_table_name("MetricRAG", "2025")
    second = database._get_temp_table_name("MetricRAG", "2025")

    assert first != second
    assert first.startswith("_MetricRAG_2025_")
    assert first.endswith("_temp")


def test_write_data_drops_temp_table_on_failure_and_avoids_nested_transaction():
    df = pd.DataFrame({"RunId": ["2025"], "URN": [100001]})
    mock_engine = MagicMock()
    mock_cnx = MagicMock()
    mock_engine.begin.return_value.__enter__.return_value = mock_cnx
    mock_cnx.execute.side_effect = [RuntimeError("insert failed"), None]

    temp_table = database.TempTable(
        name="_MetricRAG_2025_1_abc_temp",
        target="MetricRAG",
        columns=["RunId", "URN"],
    )

    with (
        patch.object(database, "_get_temp_table", return_value=temp_table),
        patch.object(pd.DataFrame, "to_sql") as mock_to_sql,
        pytest.raises(RuntimeError, match="insert failed"),
    ):
        database._write_data(df, "MetricRAG", "2025", engine=mock_engine)

    mock_to_sql.assert_called_once()
    executed_sqls = [str(call.args[0]) for call in mock_cnx.execute.call_args_list]
    assert "BEGIN TRANSACTION" not in executed_sqls[0]
    assert "COMMIT" not in executed_sqls[0]
    assert f"DROP TABLE IF EXISTS [{temp_table.name}];" in executed_sqls[1]


def test_upsert_drops_temp_table_on_failure_and_preserves_caller_df():
    df = pd.DataFrame({"URN": [100001, 100001], "SchoolName": ["A", "A"]})
    original_df = df.copy()

    mock_engine = MagicMock()
    mock_cnx = MagicMock()
    mock_engine.begin.return_value.__enter__.return_value = mock_cnx
    mock_cnx.execute.side_effect = [RuntimeError("merge failed"), None]

    with (
        patch.object(
            database, "_get_temp_table_name", return_value="_School_2025_1_abc_temp"
        ),
        patch.object(pd.DataFrame, "to_sql") as mock_to_sql,
        pytest.raises(RuntimeError, match="merge failed"),
    ):
        database.upsert(df, "School", "2025", keys=["URN"], engine=mock_engine)

    pd.testing.assert_frame_equal(df, original_df)
    assert mock_to_sql.call_args.kwargs["index"] is False
    assert "chunksize" in mock_to_sql.call_args.kwargs

    executed_sqls = [str(call.args[0]) for call in mock_cnx.execute.call_args_list]
    assert "MERGE [School] WITH (HOLDLOCK) AS dest" in executed_sqls[0]
    assert "DROP TABLE IF EXISTS [_School_2025_1_abc_temp];" in executed_sqls[1]


def test_get_engine_is_cached():
    database.get_engine.cache_clear()
    with (
        patch.object(database, "create_engine", return_value=MagicMock()) as mock_ce,
        patch.object(database.event, "listens_for", return_value=lambda fn: fn),
    ):
        first = database.get_engine()
        second = database.get_engine()

    assert first is second
    mock_ce.assert_called_once()
    database.get_engine.cache_clear()
