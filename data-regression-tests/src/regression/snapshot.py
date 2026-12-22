"""Before/after snapshot flow for a single environment.

`capture` takes a typed copy of the selected tables (one pickle per table) plus a
`meta.json` recording the scope, into a local snapshot directory. After the
pipeline has run, `compare` re-reads the same tables from the same environment
and diffs the current data against the captured snapshot.
"""

from __future__ import annotations

import json
import os
import shutil
from datetime import datetime

import pandas as pd
from sqlalchemy.engine import Engine

from .comparison import (
    TableResult,
    compare_frames,
    fetch_table_frame,
    resolve_single,
)
from .options import Options
from .schema import TableName, get_columns

META_FILE = "meta.json"


def snapshot_path(opts: Options) -> str:
    return os.path.join(opts.snapshot_dir, f"{(opts.env or '').lower()}__{opts.label}")


def capture(engine: Engine, tables: list[TableName], opts: Options) -> dict:
    """Snapshot each table to a pickle and write meta.json. Overwrites any
    existing snapshot for the same env and label."""
    path = snapshot_path(opts)
    if os.path.isdir(path):
        shutil.rmtree(path)
    os.makedirs(path, exist_ok=True)

    table_meta: list[dict] = []
    for table in tables:
        try:
            scope = resolve_single(engine, table, opts)
            frame = fetch_table_frame(engine, table, scope["select_cols"], scope["where"])
        except Exception as exc:  # noqa: BLE001 - skip a bad table, keep going
            print(f"  skipped {table}: {type(exc).__name__}")
            continue
        file_name = str(table).replace(".", "_") + ".pkl"
        frame.to_pickle(os.path.join(path, file_name))
        table_meta.append(
            {
                "table": str(table),
                "file": file_name,
                "key": scope["key_cols"],
                "columns": list(frame.columns),
                "where": scope["where"],
                "rows": len(frame),
            }
        )
        print(f"  captured {table}: {len(frame)} rows")

    meta = {
        "env": opts.env,
        "label": opts.label,
        "captured_at": datetime.now().isoformat(timespec="seconds"),
        "runids": opts.runids,
        "tables": table_meta,
    }
    with open(os.path.join(path, META_FILE), "w") as handle:
        json.dump(meta, handle, indent=2)
    return meta


def load_meta(opts: Options) -> dict:
    meta_file = os.path.join(snapshot_path(opts), META_FILE)
    if not os.path.isfile(meta_file):
        raise SystemExit(
            f"no snapshot found for env '{opts.env}' label '{opts.label}' in "
            f"'{opts.snapshot_dir}'. Run 'regression capture' before the pipeline run first."
        )
    with open(meta_file) as handle:
        return json.load(handle)


def compare(engine: Engine, opts: Options) -> list[TableResult]:
    """Diff the current data against the captured snapshot (pre = snapshot,
    post = current)."""
    meta = load_meta(opts)
    path = snapshot_path(opts)
    results: list[TableResult] = []

    for entry in meta["tables"]:
        table = TableName.parse(entry["table"])
        res = TableResult(table=str(table))
        try:
            pre_df = pd.read_pickle(os.path.join(path, entry["file"]))
        except Exception as exc:  # noqa: BLE001
            res.status, res.error = "ERROR", f"could not load snapshot ({type(exc).__name__})"
            results.append(res)
            continue
        try:
            current_lower = {c.lower() for c in get_columns(engine, table)}
            if not current_lower:
                res.status, res.error = "ERROR", "table no longer exists"
                results.append(res)
                continue
            select_cols = [c for c in entry["columns"] if c.lower() in current_lower]
            if not select_cols:
                res.status, res.error = "ERROR", "none of the snapshot columns still exist"
                results.append(res)
                continue
            post_df = fetch_table_frame(engine, table, select_cols, entry["where"])
        except Exception as exc:  # noqa: BLE001
            res.status, res.error = "ERROR", f"query failed ({type(exc).__name__})"
            results.append(res)
            continue
        results.append(compare_frames(str(table), pre_df, post_df, entry["key"], opts))

    return results
