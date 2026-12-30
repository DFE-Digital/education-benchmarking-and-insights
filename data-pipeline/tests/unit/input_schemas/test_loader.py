import io

import pandas as pd

from pipeline.input_schemas import (
    CsvReader,
    ExcelReader,
    InputFileSchema,
    apply_column_eval,
    read_source,
)


def test_read_source_csv_with_dtypes_index_encoding_and_na_values():
    csv_buf = io.StringIO("URN,Value,Extra\n1001,12.5,ignored\n1002,x,ignored\n")
    schema = InputFileSchema(
        columns={"URN": "Int64", "Value": "float"},
        index_col="URN",
        reader=CsvReader(encoding="utf-8", na_values=("x", "z")),
    )

    df = read_source(csv_buf, schema, apply_dtype=True, set_index=True)

    assert df.index.name == "URN"
    assert list(df.columns) == ["Value"]
    assert df["Value"].dtype == "float64"
    assert df.loc[1001, "Value"] == 12.5
    assert pd.isna(df.loc[1002, "Value"])


def test_read_source_csv_without_dtype_encoding_index_or_na_values():
    csv_buf = io.StringIO("URN,Code\n1001,007\n")
    schema = InputFileSchema(
        columns={"URN": "Int64", "Code": "string"},
        index_col="URN",
        reader=CsvReader(encoding=None, na_values=None),
    )

    df = read_source(csv_buf, schema, apply_dtype=False, set_index=False)

    assert df.index.name is None
    assert list(df.columns) == ["URN", "Code"]


def test_read_source_csv_dict_na_values_and_no_index_col():
    csv_buf = io.StringIO("A,B\nx,1\n2,z\n")
    schema = InputFileSchema(
        columns={"A": "float", "B": "float"},
        index_col=None,
        reader=CsvReader(na_values={"A": ("x",), "B": ("z",)}),
    )

    df = read_source(csv_buf, schema, set_index=True)

    assert df.index.name is None
    assert pd.isna(df.loc[0, "A"])
    assert df.loc[0, "B"] == 1.0
    assert df.loc[1, "A"] == 2.0
    assert pd.isna(df.loc[1, "B"])


def test_read_source_excel_dispatches_expected_kwargs(monkeypatch):
    captured: dict = {}
    expected_df = pd.DataFrame({"URN": [1001], "Score": [9.5]})

    def fake_read_excel(source, **kwargs):
        captured["source"] = source
        captured["kwargs"] = kwargs
        return expected_df

    monkeypatch.setattr(pd, "read_excel", fake_read_excel)

    schema = InputFileSchema(
        columns={"URN": "Int64", "Score": "float"},
        index_col="URN",
        reader=ExcelReader(
            sheet_name="Planned_expenditure",
            header=1,
            engine="calamine",
            na_values=("c", "x"),
        ),
    )

    result = read_source("dummy.xlsx", schema, set_index=True)

    assert result is expected_df
    assert captured["source"] == "dummy.xlsx"
    assert captured["kwargs"] == {
        "usecols": ["URN", "Score"],
        "dtype": {"URN": "Int64", "Score": "float"},
        "index_col": "URN",
        "na_values": ["c", "x"],
        "keep_default_na": True,
        "sheet_name": "Planned_expenditure",
        "header": 1,
        "engine": "calamine",
    }


def test_apply_column_eval_empty_and_expressions():
    df = pd.DataFrame({"a": [2.0, 4.0], "b": [3.0, 5.0]})

    assert apply_column_eval(df, {}) is df
    assert list(df.columns) == ["a", "b"]

    result = apply_column_eval(df, {"sum_ab": "a + b", "double_sum": "sum_ab * 2"})
    assert list(result["sum_ab"]) == [5.0, 9.0]
    assert list(result["double_sum"]) == [10.0, 18.0]
