from collections.abc import Mapping
from typing import Any

import pandas as pd

from .base import CsvReader, InputFileSchema


def _normalise_na_values(
    na_values: tuple[str, ...] | dict[str, tuple[str, ...]] | None,
) -> list[str] | dict[str, list[str]] | None:
    if na_values is None:
        return None
    if isinstance(na_values, dict):
        return {k: list(v) for k, v in na_values.items()}
    return list(na_values)


def read_source(
    source: Any,
    schema: InputFileSchema,
    *,
    apply_dtype: bool = True,
    set_index: bool = False,
) -> pd.DataFrame:
    """Read a CSV or Excel input source using metadata from ``schema``."""
    kwargs: dict[str, Any] = {
        "usecols": schema.usecols,
        "keep_default_na": True,
    }
    if apply_dtype:
        kwargs["dtype"] = schema.columns
    if set_index and schema.index_col is not None:
        kwargs["index_col"] = schema.index_col

    na_values = _normalise_na_values(schema.reader.na_values)
    if na_values is not None:
        kwargs["na_values"] = na_values

    if isinstance(schema.reader, CsvReader):
        if schema.reader.encoding is not None:
            kwargs["encoding"] = schema.reader.encoding
        return pd.read_csv(source, **kwargs)

    kwargs["sheet_name"] = schema.reader.sheet_name
    kwargs["header"] = schema.reader.header
    kwargs["engine"] = schema.reader.engine
    return pd.read_excel(source, **kwargs)


def apply_column_eval(
    df: pd.DataFrame,
    column_eval: Mapping[str, str],
) -> pd.DataFrame:
    """Evaluate derived column expressions onto ``df`` in definition order."""
    for column, expr in column_eval.items():
        df[column] = df.eval(expr)
    return df
