"""Order independent comparison engine.

For each table it fetches the selected columns from both databases (applying the
optional RunId and row filters), then compares the two result sets as sets, so
row ordering never matters. Rows are matched by key (an explicit override, the
database primary key, or a keyless whole row comparison when neither is
available). Excluded columns are dropped before comparison.
"""

from __future__ import annotations

import math
from collections import Counter
from dataclasses import dataclass, field

import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Engine

from .options import Options
from .schema import TableName, get_columns, get_primary_key


@dataclass
class TableResult:
    table: str
    status: str = "PASS"  # PASS, FAIL, ERROR
    key: list[str] = field(default_factory=list)
    baseline_rows: int = 0
    modified_rows: int = 0
    missing_rows: int = 0  # present in baseline, absent in modified
    extra_rows: int = 0  # present in modified, absent in baseline
    mismatched_cells: int = 0
    schema_only_columns: list[str] = field(default_factory=list)
    samples: list[dict] = field(default_factory=list)
    note: str = ""
    error: str = ""


def _lookup(mapping: dict, table: TableName):
    return mapping.get(table.key) or mapping.get(table.name.lower())


def _ignored_columns(opts: Options, table: TableName) -> set[str]:
    ignored = set(opts.global_ignore)
    specific = _lookup(opts.table_ignore, table)
    if specific:
        ignored |= specific
    return ignored


def _where_clause(opts: Options, columns_lower: set[str], table: TableName) -> str:
    parts: list[str] = []
    if opts.runids and "runid" in columns_lower:
        quoted = ", ".join("'" + r.replace("'", "''") + "'" for r in opts.runids)
        parts.append(f"CAST([RunId] AS nvarchar(100)) IN ({quoted})")
    predicate = _lookup(opts.filters, table)
    if predicate:
        parts.append(f"({predicate})")
    return (" WHERE " + " AND ".join(parts)) if parts else ""


def _fetch(
    engine: Engine, table: TableName, select_cols: list[str], where: str
) -> pd.DataFrame:
    col_sql = ", ".join(f"[{c}]" for c in select_cols)
    sql = f"SELECT {col_sql} FROM {table.qualified}{where}"
    with engine.connect() as conn:
        return pd.read_sql(text(sql), conn)


def _normalise(df: pd.DataFrame, tolerance: float) -> pd.DataFrame:
    """Round numerics to the tolerance scale, strip strings, canonicalise nulls."""
    out = df.copy()
    for col in out.columns:
        series = out[col]
        if pd.api.types.is_float_dtype(series) or pd.api.types.is_integer_dtype(series):
            if tolerance and tolerance > 0:
                decimals = (
                    max(0, -int(math.floor(math.log10(tolerance))))
                    if tolerance < 1
                    else 0
                )
                out[col] = series.round(decimals)
        elif series.dtype == object:
            out[col] = series.map(lambda v: v.strip() if isinstance(v, str) else v)
    # make missing values compare equal to each other in tuple form
    return out.astype(object).where(pd.notna(out), None)


def _key_repr(row, key_cols: list[str]) -> str:
    return "(" + ", ".join(f"{k}={row[k]!r}" for k in key_cols) + ")"


def _tuple_repr(cols: list[str], values) -> str:
    return "(" + ", ".join(f"{c}={v!r}" for c, v in zip(cols, values)) + ")"


def _cell_diff_mask(baseline, modified, tolerance: float):
    both_null = baseline.isna() & modified.isna()
    # bool counts as numeric in pandas, but subtracting booleans raises in numpy,
    # so treat boolean (SQL bit) columns as exact-match, not numeric-with-tolerance.
    numeric = (
        pd.api.types.is_numeric_dtype(baseline)
        and pd.api.types.is_numeric_dtype(modified)
        and not pd.api.types.is_bool_dtype(baseline)
        and not pd.api.types.is_bool_dtype(modified)
    )
    if numeric:
        numeric_diff = (baseline - modified).abs() > (tolerance or 0)
        one_null = baseline.isna() ^ modified.isna()
        return (numeric_diff | one_null) & ~both_null
    base = baseline.map(lambda v: v.strip() if isinstance(v, str) else v)
    mod = modified.map(lambda v: v.strip() if isinstance(v, str) else v)
    return base.ne(mod) & ~both_null


def _compare_keyed(
    base_df, mod_df, key_cols, value_cols, opts, res: TableResult
) -> None:
    merged = base_df.merge(
        mod_df, on=key_cols, how="outer", suffixes=("__base", "__mod"), indicator=True
    )
    missing = merged[merged["_merge"] == "left_only"]
    extra = merged[merged["_merge"] == "right_only"]
    both = merged[merged["_merge"] == "both"]
    res.missing_rows = len(missing)
    res.extra_rows = len(extra)

    for _, row in missing.head(opts.max_sample_diffs).iterrows():
        res.samples.append(
            {
                "diff_type": "MISSING_ROW",
                "key": _key_repr(row, key_cols),
                "column": "",
                "baseline": "present",
                "modified": "absent",
            }
        )
    for _, row in extra.head(opts.max_sample_diffs).iterrows():
        res.samples.append(
            {
                "diff_type": "EXTRA_ROW",
                "key": _key_repr(row, key_cols),
                "column": "",
                "baseline": "absent",
                "modified": "present",
            }
        )

    for col in value_cols:
        mask = _cell_diff_mask(
            both[col + "__base"], both[col + "__mod"], opts.tolerance
        )
        count = int(mask.sum())
        if not count:
            continue
        res.mismatched_cells += count
        room = max(0, opts.max_sample_diffs - len(res.samples))
        for _, row in both[mask].head(room).iterrows():
            res.samples.append(
                {
                    "diff_type": "VALUE",
                    "key": _key_repr(row, key_cols),
                    "column": col,
                    "baseline": row[col + "__base"],
                    "modified": row[col + "__mod"],
                }
            )


def _compare_keyless(base_df, mod_df, opts, res: TableResult) -> None:
    cols = list(base_df.columns)
    base_counts = Counter(
        _normalise(base_df, opts.tolerance).itertuples(index=False, name=None)
    )
    mod_counts = Counter(
        _normalise(mod_df, opts.tolerance).itertuples(index=False, name=None)
    )
    missing = base_counts - mod_counts
    extra = mod_counts - base_counts
    res.missing_rows = sum(missing.values())
    res.extra_rows = sum(extra.values())

    for values in list(missing)[: opts.max_sample_diffs]:
        res.samples.append(
            {
                "diff_type": "MISSING_ROW",
                "key": _tuple_repr(cols, values),
                "column": "",
                "baseline": "present",
                "modified": "absent",
            }
        )
    for values in list(extra)[: opts.max_sample_diffs]:
        res.samples.append(
            {
                "diff_type": "EXTRA_ROW",
                "key": _tuple_repr(cols, values),
                "column": "",
                "baseline": "absent",
                "modified": "present",
            }
        )


def compare_table(
    base_engine: Engine, mod_engine: Engine, raw_table: str, opts: Options
) -> TableResult:
    table = TableName.parse(raw_table)
    res = TableResult(table=str(table))
    notes: list[str] = []

    try:
        base_cols = get_columns(base_engine, table)
        mod_cols = get_columns(mod_engine, table)
    except Exception as exc:  # noqa: BLE001 - surfaced as an ERROR result
        res.status, res.error = (
            "ERROR",
            f"column introspection failed ({type(exc).__name__})",
        )
        return res
    if not base_cols:
        res.status, res.error = "ERROR", "table not found in baseline"
        return res
    if not mod_cols:
        res.status, res.error = "ERROR", "table not found in modified"
        return res

    ignored = _ignored_columns(opts, table)
    base_map = {c.lower(): c for c in base_cols}
    mod_map = {c.lower(): c for c in mod_cols}
    common_lower = [c for c in base_map if c in mod_map]
    columns_lower = set(common_lower)

    res.schema_only_columns = sorted(
        [base_map[c] for c in base_map if c not in mod_map and c not in ignored]
        + [mod_map[c] for c in mod_map if c not in base_map and c not in ignored]
    )

    compare_lower = [c for c in common_lower if c not in ignored]

    # resolve the key
    override = _lookup(opts.keys, table)
    if override:
        key_cols = [k for k in override if k.lower() in columns_lower]
    else:
        try:
            pk_base = get_primary_key(base_engine, table)
            pk_mod = get_primary_key(mod_engine, table)
        except Exception:  # noqa: BLE001
            pk_base = pk_mod = []
        if pk_base and {c.lower() for c in pk_base} != {c.lower() for c in pk_mod}:
            res.status, res.error = "ERROR", "primary key differs between databases"
            return res
        key_cols = [k for k in pk_base if k.lower() in columns_lower]

    if opts.runids and "runid" not in columns_lower:
        notes.append("no RunId column, compared in full")

    select_lower = list(dict.fromkeys([k.lower() for k in key_cols] + compare_lower))
    select_cols = [base_map[c] for c in select_lower]
    where = _where_clause(opts, columns_lower, table)

    try:
        base_df = _fetch(base_engine, table, select_cols, where)
        mod_df = _fetch(mod_engine, table, select_cols, where)
    except Exception as exc:  # noqa: BLE001
        res.status, res.error = "ERROR", f"query failed ({type(exc).__name__})"
        return res

    res.baseline_rows, res.modified_rows = len(base_df), len(mod_df)

    # duplicate keys would make an outer join over count, so fall back to keyless
    if key_cols and (
        base_df.duplicated(subset=key_cols).any()
        or mod_df.duplicated(subset=key_cols).any()
    ):
        notes.append("duplicate keys, used keyless comparison")
        key_cols = []

    res.key = key_cols
    if key_cols:
        value_cols = [
            base_map[c] for c in compare_lower if c not in {k.lower() for k in key_cols}
        ]
        _compare_keyed(base_df, mod_df, key_cols, value_cols, opts, res)
    else:
        notes.append("keyless comparison (no key)")
        _compare_keyless(base_df, mod_df, opts, res)

    if res.schema_only_columns:
        notes.append("columns on one side only: " + ", ".join(res.schema_only_columns))

    res.note = "; ".join(notes)
    if (
        res.missing_rows
        or res.extra_rows
        or res.mismatched_cells
        or res.schema_only_columns
    ):
        res.status = "FAIL"
    return res


# ---------------------------------------------------------------------------
# Single environment helpers, used by the snapshot (capture / compare) flow.
# ---------------------------------------------------------------------------


def resolve_single(engine: Engine, table: TableName, opts: Options) -> dict:
    """Resolve the select columns, key, and WHERE clause for ONE environment.

    Mirrors the scope resolution in compare_table but for a single database, so
    the snapshot capture selects exactly the same rows and columns a two-env
    comparison would. Raises LookupError if the table does not exist."""
    cols = get_columns(engine, table)
    if not cols:
        raise LookupError("table not found")
    col_map = {c.lower(): c for c in cols}
    columns_lower = set(col_map)
    ignored = _ignored_columns(opts, table)
    compare_lower = [c for c in col_map if c not in ignored]

    override = _lookup(opts.keys, table)
    if override:
        key_cols = [k for k in override if k.lower() in columns_lower]
    else:
        try:
            pk = get_primary_key(engine, table)
        except Exception:  # noqa: BLE001
            pk = []
        key_cols = [k for k in pk if k.lower() in columns_lower]

    note = ""
    if opts.runids and "runid" not in columns_lower:
        note = "no RunId column, captured in full"

    select_lower = list(dict.fromkeys([k.lower() for k in key_cols] + compare_lower))
    return {
        "select_cols": [col_map[c] for c in select_lower],
        "key_cols": key_cols,
        "where": _where_clause(opts, columns_lower, table),
        "note": note,
    }


def fetch_table_frame(
    engine: Engine, table: TableName, select_cols: list[str], where: str
) -> pd.DataFrame:
    """Fetch a table into a DataFrame using an already resolved scope."""
    return _fetch(engine, table, select_cols, where)


def compare_frames(
    table_str: str,
    base_df: pd.DataFrame,
    mod_df: pd.DataFrame,
    key_cols: list[str],
    opts: Options,
) -> TableResult:
    """Compare two already fetched frames (for example a pre-run snapshot as the
    baseline and the current post-run data as the modified side)."""
    res = TableResult(table=table_str)
    res.baseline_rows, res.modified_rows = len(base_df), len(mod_df)
    notes: list[str] = []

    base_map = {c.lower(): c for c in base_df.columns}
    mod_map = {c.lower(): c for c in mod_df.columns}
    common = [base_map[c] for c in base_map if c in mod_map]
    res.schema_only_columns = sorted(
        [base_map[c] for c in base_map if c not in mod_map]
        + [mod_map[c] for c in mod_map if c not in base_map]
    )

    base_df = base_df[common]
    mod_df = mod_df[[base_map[c.lower()] if c.lower() in base_map else c for c in common]]
    mod_df.columns = common  # align casing to the baseline

    kcols = [k for k in key_cols if k.lower() in {c.lower() for c in common}]
    if kcols and (
        base_df.duplicated(subset=kcols).any() or mod_df.duplicated(subset=kcols).any()
    ):
        notes.append("duplicate keys, used keyless comparison")
        kcols = []

    res.key = kcols
    if kcols:
        value_cols = [c for c in common if c.lower() not in {k.lower() for k in kcols}]
        _compare_keyed(base_df, mod_df, kcols, value_cols, opts, res)
    else:
        notes.append("keyless comparison (no key)")
        _compare_keyless(base_df, mod_df, opts, res)

    if res.schema_only_columns:
        notes.append("columns changed since snapshot: " + ", ".join(res.schema_only_columns))

    res.note = "; ".join(notes)
    if (
        res.missing_rows
        or res.extra_rows
        or res.mismatched_cells
        or res.schema_only_columns
    ):
        res.status = "FAIL"
    return res
